from django.urls import path
from .views import OfferListCreateView, OfferRetrieveUpdateDeleteView

urlpatterns = [
    path("", OfferListCreateView.as_view(), name="offer-list-create"),
    path(
        "<int:pk>/",
        OfferRetrieveUpdateDeleteView.as_view(),
        name="offer-retrieve-update-delete",
    ),
]
