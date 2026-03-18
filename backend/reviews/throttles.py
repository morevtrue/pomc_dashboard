from __future__ import annotations

from rest_framework.throttling import SimpleRateThrottle


class ReviewPostRateThrottle(SimpleRateThrottle):
    """
    Минимальный антиспам по master spec: rate limit на POST /api/reviews.

    Ключим по IP (если IP не определяется, throttling не применится).
    """

    scope = "review_post"

    def get_cache_key(self, request, view):  # type: ignore[override]
        ip = self.get_ident(request)
        if not ip:
            return None
        return self.cache_format % {"scope": self.scope, "ident": ip}

