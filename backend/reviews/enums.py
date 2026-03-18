from __future__ import annotations

from django.db import models


class ReviewStatus(models.TextChoices):
    PENDING = "pending", "Ожидает модерации"
    APPROVED = "approved", "Одобрено"
    REJECTED = "rejected", "Отклонено"
    DELETED = "deleted", "Удалено (soft-delete)"


class AiVerdict(models.TextChoices):
    ALLOW = "allow", "Разрешить"
    BLOCK_INSULT = "block_insult", "Авто-блок: оскорбления/мат/угрозы"
    BLOCK_SENSITIVE = "block_sensitive", "Авто-блок: чувствительные данные"
    NEEDS_HUMAN_REVIEW = "needs_human_review", "Нужна проверка человеком"

