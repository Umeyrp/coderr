from django.urls import path
from .views import ReviewListCreateView, ReviewUpdateDeleteView

urlpatterns = [
    path("", ReviewListCreateView.as_view(), name="review-list-create"),
    path(
        "<int:pk>/",
        ReviewUpdateDeleteView.as_view(),
        name="review-update-delete",
    ),
]
