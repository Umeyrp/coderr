from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    RetrieveAPIView,
)
from rest_framework.permissions import IsAuthenticated
from .permissions import IsBusinessUser, IsOfferOwner
from offer_app.models import Offer, OfferDetail
from .serializers import (
    OfferSerializer,
    OfferCreateSerializer,
    OfferDetailSerializer,
    OfferSerializerRetrieve,
    OfferPatchSerializer,
)
from django.db.models import Min
from django_filters.rest_framework import DjangoFilterBackend
from .filters import OfferFilter
from .pagination import OfferPagination
from rest_framework.filters import OrderingFilter, SearchFilter


class OfferListCreateView(ListCreateAPIView):
    serializer_class = OfferSerializer
    permission_classes = [IsAuthenticated, IsBusinessUser]
    pagination_class = OfferPagination

    filter_backends = [
        DjangoFilterBackend,
        OrderingFilter,
        SearchFilter,
    ]
    filterset_class = OfferFilter

    ordering_fields = ["updated_at", "min_price"]
    search_fields = ["title", "description"]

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
    permission_classes = [IsAuthenticated, IsOfferOwner]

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
        if self.request.method == "PATCH":
            return OfferPatchSerializer

        return OfferSerializer


class OfferDetailRetrieveView(RetrieveAPIView):
    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
    permission_classes = [IsAuthenticated]
