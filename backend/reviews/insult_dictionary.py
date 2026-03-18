from __future__ import annotations

import re


def _normalize(text: str) -> str:
    # MVP-нормализация: нижний регистр + унификация ё/е
    return text.lower().replace("ё", "е")


_TOKEN_RE = re.compile(r"[a-zа-я]+", re.IGNORECASE)


# MVP словарь “жёстких” оскорблений/мата/угроз.
# Важно: авто-блок по master spec допустим только для мат/оскорбления/угрозы.
# Этот список можно расширять по реальным данным (false negative/false positive).
#
# Примечание: здесь специально НЕ перечисляем этнические/расовые/религиозные и иные “групповые” оскорбления,
# чтобы не плодить список hate-лексики в коде. Если это потребуется для защиты — добавим отдельным решением.
INSULT_WORDS: set[str] = {
    # мат (основные формы)
    "бля",
    "блять",
    "сука",
    "хуй",
    "хуи",
    "пизда",
    "пиздец",
    # прямые оскорбления
    "урод",
    "идиот",
    "дебил",
    "кретин",
    "мудак",
    "козел",
    "козел",  # нормализуется ё->е, но оставим
    "сволочь",
    "тварь",
}


# Стемы для морфологии/словоформ (проверяем token.startswith(stem)).
# Старайся держать стемы достаточно “специфичными”, чтобы не ловить случайные слова.
INSULT_STEMS: list[str] = [
    # мат/производные
    "бляд",
    "пизд",
    "хуе",
    "хуё",
    "хуи",
    "ебан",
    "ебат",
    "ебл",
    "ебуч",
    # оскорбления/унижения
    "урод",
    "мраз",
    "муда",
    "долбо",
    "говн",
    "суч",
    # угрозы
    "убью",
    "убьем",
    "убь",
    "зареж",
    "взорв",
    "сожг",
    "застрел",
]


def find_insult_hits(text: str) -> list[str]:
    """
    Возвращает найденные токены/стемы.
    """

    norm = _normalize(text)
    tokens = [t for t in _TOKEN_RE.findall(norm) if t]

    hits: list[str] = []
    seen: set[str] = set()

    for token in tokens:
        if token in INSULT_WORDS and token not in seen:
            hits.append(token)
            seen.add(token)
            continue

        for stem in INSULT_STEMS:
            if token.startswith(stem) and stem not in seen:
                hits.append(stem)
                seen.add(stem)
                break

    return hits


def contains_insult(text: str) -> bool:
    return len(find_insult_hits(text)) > 0

