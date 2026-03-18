from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass

from reviews.enums import AiVerdict
from reviews.insult_dictionary import find_insult_hits


GITHUB_MODELS_ENDPOINT = "https://models.github.ai/inference/chat/completions"
GITHUB_API_VERSION = "2022-11-28"
GITHUB_MODELS_MODEL_ID = "openai/gpt-4o-mini"
PROMPT_VERSION = "phase-02-github-models-v1"


@dataclass(frozen=True)
class AiModerationResult:
    verdict: str
    reason_codes: list[str]
    explanation_for_moderator: str
    confidence: float
    model: str
    prompt_version: str


def _normalize_text(text: str) -> str:
    # MVP: нижний регистр + унификация ё/е (для сравнения подстрок)
    return text.lower().replace("ё", "е")


def _extract_evidence(token: str, timeout: float, text: str) -> list[str]:
    """
    Второй шаг для `block_insult`: просим модель вернуть точные цитаты (evidence) из исходного текста.

    Блокируем только если evidence:
    - непустой
    - каждая строка действительно присутствует в исходном тексте (сравнение в нормализованном виде)
    """

    system_prompt = (
        "Тебе дан исходный текст отзыва.\n"
        "Верни СТРОГО JSON (без Markdown и без текста вокруг) по схеме:\n"
        '{"evidence":["string"]}\n'
        "Поле evidence — список ТОЧНЫХ цитат/фрагментов из исходного текста (слово или короткая фраза), "
        "которые являются матом/оскорблением/угрозой.\n"
        "Правила:\n"
        "- НИЧЕГО не выдумывай и не перефразируй.\n"
        "- Возвращай только подстроки, которые буквально есть в исходном тексте.\n"
        "- Если таких фрагментов нет — верни evidence: []\n"
        "- Максимум 5 элементов.\n"
    )

    body = {
        "model": GITHUB_MODELS_MODEL_ID,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ],
        "temperature": 0.0,
        "max_tokens": 200,
        "response_format": {"type": "json_object"},
    }

    req = urllib.request.Request(
        GITHUB_MODELS_ENDPOINT,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": GITHUB_API_VERSION,
            "Content-Type": "application/json",
        },
    )

    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")

    outer = json.loads(raw)
    content = outer["choices"][0]["message"]["content"]
    if not isinstance(content, str):
        content = str(content)
    data = json.loads(content)
    evidence = data.get("evidence", [])
    if evidence is None:
        evidence = []
    if not isinstance(evidence, list) or not all(isinstance(x, str) for x in evidence):
        return []

    norm_text = _normalize_text(text)
    verified: list[str] = []
    seen = set()
    for item in evidence[:5]:
        item_stripped = item.strip()
        if len(item_stripped) < 2:
            continue
        if _normalize_text(item_stripped) not in norm_text:
            continue
        key = _normalize_text(item_stripped)
        if key in seen:
            continue
        seen.add(key)
        verified.append(item_stripped)

    return verified


def _parse_ai_json(payload_text: str) -> AiModerationResult:
    try:
        data = json.loads(payload_text)
    except Exception as e:
        raise ValueError("Невалидный JSON от модели") from e

    verdict = data.get("verdict")
    if verdict not in {
        AiVerdict.ALLOW,
        AiVerdict.BLOCK_INSULT,
        AiVerdict.BLOCK_SENSITIVE,
        AiVerdict.NEEDS_HUMAN_REVIEW,
    }:
        raise ValueError("Невалидный verdict")

    reason_codes = data.get("reason_codes", [])
    if reason_codes is None:
        reason_codes = []
    if not isinstance(reason_codes, list) or not all(isinstance(x, str) for x in reason_codes):
        raise ValueError("Невалидный reason_codes")

    explanation = data.get("explanation_for_moderator", "")
    if explanation is None:
        explanation = ""
    if not isinstance(explanation, str):
        explanation = str(explanation)

    confidence = data.get("confidence", 0.0)
    try:
        confidence = float(confidence)
    except Exception as e:
        raise ValueError("Невалидный confidence") from e

    return AiModerationResult(
        verdict=verdict,
        reason_codes=reason_codes,
        explanation_for_moderator=explanation,
        confidence=confidence,
        model=GITHUB_MODELS_MODEL_ID,
        prompt_version=PROMPT_VERSION,
    )


def moderate_text(text: str) -> AiModerationResult:
    """
    Phase 02: GitHub Models (без regex-правил).

    Авто-блок разрешён только для:
    - block_insult (мат/оскорбления/угрозы)
    - block_sensitive (чувствительные данные)

    Всё остальное → pending (allow или needs_human_review).
    При сбое AI/таймауте/невалидном JSON → fail-safe needs_human_review.
    """

    # 0) Жёсткий отсев по словарю оскорблений (без AI):
    # если найдено — блокируем сразу и не сохраняем.
    hits = find_insult_hits(text)
    if hits:
        return AiModerationResult(
            verdict=AiVerdict.BLOCK_INSULT,
            reason_codes=["dict_insult_match"],
            explanation_for_moderator=f"Сработал словарь оскорблений. Совпадения: {', '.join(hits[:10])}",
            confidence=1.0,
            model="dictionary",
            prompt_version=PROMPT_VERSION,
        )

    # GitHub Models (если токен задан), иначе fail-safe
    token = os.environ.get("GITHUB_MODELS_TOKEN", "").strip()
    if not token:
        return AiModerationResult(
            verdict=AiVerdict.NEEDS_HUMAN_REVIEW,
            reason_codes=["ai_token_missing"],
            explanation_for_moderator="AI не настроен (нет GITHUB_MODELS_TOKEN). Требуется ручная проверка.",
            confidence=0.0,
            model="github-models",
            prompt_version=PROMPT_VERSION,
        )

    timeout_s = os.environ.get("AI_TIMEOUT_SECONDS", "5").strip() or "5"
    try:
        timeout = float(timeout_s)
    except Exception:
        timeout = 5.0

    system_prompt = (
        "Ты — модератор текста для публичной «стены благодарности».\n"
        "Твоя задача: определить только «жёсткие причины» для авто-блока:\n"
        "1) мат/оскорбления/угрозы → block_insult\n"
        "2) чувствительные данные (телефон/email/адрес/ФИО пациента/медицинские данные) → block_sensitive\n"
        "Во всех остальных случаях (включая негатив без мата) верни allow или needs_human_review.\n"
        "Верни СТРОГО JSON (без Markdown и без текста вокруг) по схеме:\n"
        '{"verdict":"allow|block_insult|block_sensitive|needs_human_review","reason_codes":["string"],"explanation_for_moderator":"string","confidence":0.0}'
    )

    body = {
        "model": GITHUB_MODELS_MODEL_ID,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ],
        "temperature": 0.0,
        "max_tokens": 300,
        "response_format": {"type": "json_object"},
    }

    req = urllib.request.Request(
        GITHUB_MODELS_ENDPOINT,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": GITHUB_API_VERSION,
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        # Fail-safe: не блокируем пользователя ошибкой
        return AiModerationResult(
            verdict=AiVerdict.NEEDS_HUMAN_REVIEW,
            reason_codes=[f"ai_http_{e.code}"],
            explanation_for_moderator=f"AI HTTP ошибка {e.code}. Требуется ручная проверка.",
            confidence=0.0,
            model="github-models",
            prompt_version=PROMPT_VERSION,
        )
    except Exception:
        return AiModerationResult(
            verdict=AiVerdict.NEEDS_HUMAN_REVIEW,
            reason_codes=["ai_unavailable"],
            explanation_for_moderator="AI недоступен/таймаут/сбой. Требуется ручная проверка.",
            confidence=0.0,
            model="github-models",
            prompt_version=PROMPT_VERSION,
        )

    # GitHub Models chat response: choices[0].message.content
    try:
        outer = json.loads(raw)
        content = outer["choices"][0]["message"]["content"]
        if not isinstance(content, str):
            content = str(content)
    except Exception:
        return AiModerationResult(
            verdict=AiVerdict.NEEDS_HUMAN_REVIEW,
            reason_codes=["ai_bad_response_envelope"],
            explanation_for_moderator="AI вернул неожиданный формат ответа. Требуется ручная проверка.",
            confidence=0.0,
            model="github-models",
            prompt_version=PROMPT_VERSION,
        )

    try:
        parsed = _parse_ai_json(content)
    except Exception:
        return AiModerationResult(
            verdict=AiVerdict.NEEDS_HUMAN_REVIEW,
            reason_codes=["ai_bad_json"],
            explanation_for_moderator="AI вернул невалидный JSON. Требуется ручная проверка.",
            confidence=0.0,
            model="github-models",
            prompt_version=PROMPT_VERSION,
        )

    # Политика “доказуемого” auto-block для оскорблений:
    # если AI вернул `block_insult`, то он должен быть подтверждён цитатами (evidence) из исходного текста.
    # Иначе — отправляем на ручную проверку (needs_human_review → pending).
    if parsed.verdict == AiVerdict.BLOCK_INSULT:
        try:
            evidence = _extract_evidence(token=token, timeout=timeout, text=text)
        except Exception:
            evidence = []

        if not evidence:
            return AiModerationResult(
                verdict=AiVerdict.NEEDS_HUMAN_REVIEW,
                reason_codes=["ai_block_insult_no_evidence"],
                explanation_for_moderator=(
                    "AI вернул block_insult, но не смог подтвердить решение точными цитатами из текста. "
                    "Отправлено на ручную проверку."
                ),
                confidence=parsed.confidence,
                model=parsed.model,
                prompt_version=parsed.prompt_version,
            )

        return AiModerationResult(
            verdict=AiVerdict.BLOCK_INSULT,
            reason_codes=(parsed.reason_codes or []) + ["ai_insult_evidence_present"],
            explanation_for_moderator=(parsed.explanation_for_moderator or "")
            + "\n\nEvidence: "
            + "; ".join(evidence),
            confidence=parsed.confidence,
            model=parsed.model,
            prompt_version=parsed.prompt_version,
        )

    return parsed

