from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from .permissions import IsBusinessUser
from offer_app.models import Offer
from .serializers import (
    OfferSerializer,
    OfferCreateSerializer,
    OfferSerializerRetrieve,
)
from django.db.models import Min


class OfferListCreateView(ListCreateAPIView):
    queryset = Offer.objects.select_related("user").prefetch_related("details")
    serializer_class = OfferSerializer
    permission_classes = [IsAuthenticated, IsBusinessUser]

    def get_queryset(self):
        return (
            Offer.objects.select_related("user")
            .prefetch_related("details")
            .annotate(
                min_price=Min("details__price"),
                min_delivery_time=Min("details__delivery_time_in_days"),
            )
        )

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OfferCreateSerializer
        return OfferSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class OfferRetrieveUpdateDeleteView(RetrieveUpdateDestroyAPIView):
    serializer_class = OfferSerializerRetrieve
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Offer.objects.select_related("user")
            .prefetch_related("details")
            .annotate(
                min_price=Min("details__price"),
                min_delivery_time=Min("details__delivery_time_in_days"),
            )
        )
