from __future__ import annotations

from rest_framework.exceptions import Throttled
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler


def exception_handler(exc: Exception, context: dict) -> Response | None:
    """
    Единая точка преобразования исключений DRF в ответы API (MVP).

    Критично: пользовательские сообщения отдаём только по ключам из master spec.
    """

    if isinstance(exc, Throttled):
        return Response({"user_message_key": "rate_limited"}, status=429)

    return drf_exception_handler(exc, context)

