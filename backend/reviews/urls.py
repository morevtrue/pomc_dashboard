from __future__ import annotations

from django.urls import path

from reviews.views import ReviewsAPIView

urlpatterns = [
    path("reviews", ReviewsAPIView.as_view(), name="reviews"),
]

