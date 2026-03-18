from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models

from reviews.enums import AiVerdict, ReviewStatus


class Review(models.Model):
    """
    Отзыв (благодарность) для стены.

    Важно по master spec:
    - любой принятый отзыв создаём со статусом `pending`
    - авто-блокированные (`blocked_*`) не сохраняем
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    text = models.TextField()
    author_name = models.CharField(max_length=255, null=True, blank=True)
    doctor_name = models.CharField(max_length=255, null=True, blank=True)
    department = models.CharField(max_length=255, null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=ReviewStatus.choices,
        default=ReviewStatus.PENDING,
        db_index=True,
    )

    moderated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="moderated_reviews",
    )
    moderated_at = models.DateTimeField(null=True, blank=True)
    moderator_comment = models.TextField(null=True, blank=True)

    # AI-метаданные (контракт зафиксирован в master spec; сама AI-логика появится в Phase 02)
    ai_verdict = models.CharField(max_length=32, choices=AiVerdict.choices, null=True, blank=True)
    ai_reason_codes = models.JSONField(null=True, blank=True)
    ai_explanation_for_moderator = models.TextField(null=True, blank=True)
    ai_confidence = models.FloatField(null=True, blank=True)
    ai_model = models.CharField(max_length=128, null=True, blank=True)
    prompt_version = models.CharField(max_length=64, null=True, blank=True)
    ai_checked_at = models.DateTimeField(null=True, blank=True)

    # Антиспам (без хранения ПДн)
    submitter_ip_hash = models.CharField(max_length=64, null=True, blank=True)
    user_agent_hash = models.CharField(max_length=64, null=True, blank=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        indexes = [
            models.Index(fields=["status", "created_at"], name="reviews_status_created_at_idx"),
        ]

    def __str__(self) -> str:
        return f"Review {self.id} ({self.status})"

