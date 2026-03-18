from __future__ import annotations

from dataclasses import dataclass

from reviews.enums import AiVerdict


@dataclass(frozen=True)
class AiModerationResult:
    verdict: str
    reason_codes: list[str]
    explanation_for_moderator: str
    confidence: float


def moderate_text_stub(text: str) -> AiModerationResult:
    """
    Заглушка AI для Phase 01.

    В Phase 02 будет интеграция с GitHub Models (OpenAI `gpt-4o-mini`) по контракту master spec.
    Важно: негатив не блокируем автоматически, поэтому для MVP возвращаем allow.
    """

    _ = text
    return AiModerationResult(
        verdict=AiVerdict.ALLOW,
        reason_codes=[],
        explanation_for_moderator="",
        confidence=1.0,
    )

