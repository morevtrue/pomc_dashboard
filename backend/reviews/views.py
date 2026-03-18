from __future__ import annotations

from django.db.models import QuerySet
from django.utils import timezone
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from reviews.ai_moderation import moderate_text
from reviews.constants import (
    DEFAULT_PAGE,
    DEFAULT_PAGE_SIZE,
    MAX_PAGE_SIZE,
    TEXT_MAX_LENGTH,
    TEXT_MIN_LENGTH,
)
from reviews.enums import AiVerdict, ReviewStatus
from reviews.models import Review
from reviews.throttles import ReviewPostRateThrottle
from reviews.utils import stable_hash


class ReviewsAPIView(APIView):
    """
    GET /api/reviews  — публичная стена (только approved), пагинация
    POST /api/reviews — приём отзыва, валидация, pending, rate limit, AI-заглушка
    """

    authentication_classes: list = []
    permission_classes: list = []

    def get_throttles(self):
        if self.request.method.upper() == "POST":
            return [ReviewPostRateThrottle()]
        return []

    def _approved_queryset(self) -> QuerySet[Review]:
        return Review.objects.filter(status=ReviewStatus.APPROVED).order_by("-created_at")

    def get(self, request: Request) -> Response:
        # Параметры пагинации (MVP: максимально терпимы к ошибкам ввода)
        try:
            page = int(request.query_params.get("page", DEFAULT_PAGE))
        except ValueError:
            page = DEFAULT_PAGE
        try:
            page_size = int(request.query_params.get("page_size", DEFAULT_PAGE_SIZE))
        except ValueError:
            page_size = DEFAULT_PAGE_SIZE

        if page < 1:
            page = DEFAULT_PAGE
        if page_size < 1:
            page_size = DEFAULT_PAGE_SIZE
        if page_size > MAX_PAGE_SIZE:
            page_size = MAX_PAGE_SIZE

        qs = self._approved_queryset()
        total = qs.count()
        offset = (page - 1) * page_size
        items = qs[offset : offset + page_size]

        result_items = []
        for r in items:
            author_name = (r.author_name or "").strip() or "Анонимно"
            result_items.append(
                {
                    "id": str(r.id),
                    "created_at": r.created_at.isoformat().replace("+00:00", "Z"),
                    "text": r.text,
                    "author_name": author_name,
                    "doctor_name": r.doctor_name,
                    "department": r.department,
                }
            )

        return Response(
            {
                "page": page,
                "page_size": page_size,
                "total": total,
                "items": result_items,
            }
        )

    def post(self, request: Request) -> Response:
        data = request.data if isinstance(request.data, dict) else {}

        raw_text = data.get("text")
        if raw_text is None:
            return Response({"error": "validation_error", "fields": {"text": "text_required"}}, status=400)
        if not isinstance(raw_text, str):
            raw_text = str(raw_text)
        text = raw_text.strip()
        if text == "":
            return Response({"error": "validation_error", "fields": {"text": "text_required"}}, status=400)
        if len(text) < TEXT_MIN_LENGTH:
            return Response({"error": "validation_error", "fields": {"text": "text_too_short"}}, status=400)
        if len(text) > TEXT_MAX_LENGTH:
            return Response({"error": "validation_error", "fields": {"text": "text_too_long"}}, status=400)

        author_name = data.get("author_name")
        doctor_name = data.get("doctor_name")
        department = data.get("department")

        def _opt_str(v):
            if v is None:
                return None
            if not isinstance(v, str):
                v = str(v)
            v = v.strip()
            return v if v != "" else None

        author_name = _opt_str(author_name)
        doctor_name = _opt_str(doctor_name)
        department = _opt_str(department)

        # AI-модерация (Phase 02: правила + GitHub Models). Fail-safe по master spec:
        # при сбое AI/таймауте/невалидном JSON — не блокируем, сохраняем pending + needs_human_review
        ai_checked_at = timezone.now()
        try:
            ai = moderate_text(text)
        except Exception:
            ai = None

        if ai is None:
            ai_verdict = AiVerdict.NEEDS_HUMAN_REVIEW
            ai_reason_codes = ["ai_unavailable"]
            ai_explanation_for_moderator = "AI недоступен/ошибка (Phase 02). Требуется ручная проверка."
            ai_confidence = 0.0
            ai_model = "github-models"
            prompt_version = "phase-02"
        else:
            ai_verdict = ai.verdict
            ai_reason_codes = ai.reason_codes
            ai_explanation_for_moderator = ai.explanation_for_moderator
            ai_confidence = ai.confidence
            ai_model = ai.model
            prompt_version = ai.prompt_version

        # Авто-блок (критично): blocked_* не сохраняем
        if ai_verdict == AiVerdict.BLOCK_INSULT:
            return Response({"result": "blocked", "user_message_key": "blocked_insult"})
        if ai_verdict == AiVerdict.BLOCK_SENSITIVE:
            return Response({"result": "blocked", "user_message_key": "blocked_sensitive"})

        # Антиспам-метаданные: сохраняем только хэши (без ПДн)
        ip_hash = stable_hash(request.META.get("REMOTE_ADDR"))
        ua_hash = stable_hash(request.META.get("HTTP_USER_AGENT"))

        Review.objects.create(
            text=text,
            author_name=author_name,
            doctor_name=doctor_name,
            department=department,
            status=ReviewStatus.PENDING,
            ai_verdict=ai_verdict,
            ai_reason_codes=ai_reason_codes,
            ai_explanation_for_moderator=ai_explanation_for_moderator,
            ai_confidence=ai_confidence,
            ai_model=ai_model,
            prompt_version=prompt_version,
            ai_checked_at=ai_checked_at,
            submitter_ip_hash=ip_hash,
            user_agent_hash=ua_hash,
        )

        return Response({"result": "pending", "user_message_key": "review_submitted_pending"})

