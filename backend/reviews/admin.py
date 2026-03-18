from __future__ import annotations

from django.contrib import admin
from django.db.models import Case, IntegerField, Value, When
from django.utils import timezone

from reviews.enums import ReviewStatus
from reviews.models import Review


@admin.action(description="Одобрить выбранные (approve)")
def approve_reviews(modeladmin, request, queryset):  # type: ignore[no-untyped-def]
    now = timezone.now()
    queryset.update(
        status=ReviewStatus.APPROVED,
        moderated_by=request.user,
        moderated_at=now,
    )


@admin.action(description="Отклонить выбранные (reject)")
def reject_reviews(modeladmin, request, queryset):  # type: ignore[no-untyped-def]
    now = timezone.now()
    queryset.update(
        status=ReviewStatus.REJECTED,
        moderated_by=request.user,
        moderated_at=now,
    )


@admin.action(description="Скрыть со стены (soft-delete)")
def soft_delete_reviews(modeladmin, request, queryset):  # type: ignore[no-untyped-def]
    now = timezone.now()
    queryset.update(
        status=ReviewStatus.DELETED,
        moderated_by=request.user,
        moderated_at=now,
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "status",
        "short_text",
        "author_name",
        "doctor_name",
        "department",
        "moderated_by",
        "moderated_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("text", "author_name", "doctor_name", "department")
    # Итоговую сортировку задаём в get_queryset (чтобы pending шли первыми)
    actions = [approve_reviews, reject_reviews, soft_delete_reviews]

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
        "submitter_ip_hash",
        "user_agent_hash",
        "ai_verdict",
        "ai_reason_codes",
        "ai_explanation_for_moderator",
        "ai_confidence",
        "ai_model",
        "prompt_version",
        "ai_checked_at",
        "moderated_by",
        "moderated_at",
    )

    fieldsets = (
        ("Отзыв", {"fields": ("id", "created_at", "updated_at", "status", "text", "author_name", "doctor_name", "department")}),
        ("Модерация (аудит)", {"fields": ("moderated_by", "moderated_at", "moderator_comment")}),
        ("AI-метаданные", {"fields": ("ai_verdict", "ai_reason_codes", "ai_explanation_for_moderator", "ai_confidence", "ai_model", "prompt_version", "ai_checked_at")}),
        ("Антиспам (хэши)", {"fields": ("submitter_ip_hash", "user_agent_hash")}),
    )

    @admin.display(description="Текст (кратко)")
    def short_text(self, obj: Review) -> str:
        text = (obj.text or "").strip()
        return text[:80] + ("…" if len(text) > 80 else "")

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Очередь pending — важнее всего в админке (MVP).
        status_order = Case(
            When(status=ReviewStatus.PENDING, then=Value(0)),
            When(status=ReviewStatus.APPROVED, then=Value(1)),
            When(status=ReviewStatus.REJECTED, then=Value(2)),
            When(status=ReviewStatus.DELETED, then=Value(3)),
            default=Value(99),
            output_field=IntegerField(),
        )
        return qs.annotate(_status_order=status_order).order_by("_status_order", "-created_at")

