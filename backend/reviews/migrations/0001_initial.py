from __future__ import annotations

import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Review",
            fields=[
                ("id", models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("text", models.TextField()),
                ("author_name", models.CharField(max_length=255, null=True, blank=True)),
                ("doctor_name", models.CharField(max_length=255, null=True, blank=True)),
                ("department", models.CharField(max_length=255, null=True, blank=True)),
                ("status", models.CharField(max_length=20, default="pending", db_index=True)),
                ("moderated_at", models.DateTimeField(null=True, blank=True)),
                ("moderator_comment", models.TextField(null=True, blank=True)),
                ("ai_verdict", models.CharField(max_length=32, null=True, blank=True)),
                ("ai_reason_codes", models.JSONField(null=True, blank=True)),
                ("ai_explanation_for_moderator", models.TextField(null=True, blank=True)),
                ("ai_confidence", models.FloatField(null=True, blank=True)),
                ("ai_model", models.CharField(max_length=128, null=True, blank=True)),
                ("prompt_version", models.CharField(max_length=64, null=True, blank=True)),
                ("ai_checked_at", models.DateTimeField(null=True, blank=True)),
                ("submitter_ip_hash", models.CharField(max_length=64, null=True, blank=True)),
                ("user_agent_hash", models.CharField(max_length=64, null=True, blank=True)),
                (
                    "moderated_by",
                    models.ForeignKey(
                        null=True,
                        blank=True,
                        to=settings.AUTH_USER_MODEL,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="moderated_reviews",
                    ),
                ),
            ],
            options={
                "verbose_name": "Отзыв",
                "verbose_name_plural": "Отзывы",
            },
        ),
        migrations.AddIndex(
            model_name="review",
            index=models.Index(fields=["status", "created_at"], name="reviews_status_created_at_idx"),
        ),
    ]

