from __future__ import annotations

import hashlib

from django.conf import settings


def stable_hash(value: str | None) -> str | None:
    """
    Хэшируем строку, чтобы не хранить ПДн (IP/UA) в явном виде.

    MVP: sha256(value + SECRET_KEY).
    """

    if value is None:
        return None
    value = value.strip()
    if value == "":
        return None
    payload = (value + "|" + settings.SECRET_KEY).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()

