from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    RetrieveAPIView,
)
from rest_framework.permissions import IsAuthenticated, AllowAny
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
    """List searchable offers and create offers for business users."""

    serializer_class = OfferSerializer
    pagination_class = OfferPagination

    filter_backends = [
        DjangoFilterBackend,
        OrderingFilter,
        SearchFilter,
    ]
    filterset_class = OfferFilter

    ordering_fields = ["updated_at", "min_price"]
    search_fields = ["title", "description"]

    def get_permissions(self):
        """Allow public reads and require a business account to create offers."""
        if self.request.method == "POST":
            return [IsAuthenticated(), IsBusinessUser()]

        return [AllowAny()]

    def get_queryset(self):
        """Load related data and price/delivery aggregates for each offer."""
        return (
            Offer.objects.select_related("user")
            .prefetch_related("details")
            .annotate(
                min_price=Min("details__price"),
                min_delivery_time=Min("details__delivery_time_in_days"),
            )
        )

    def get_serializer_class(self):
        """Use the nested write serializer only when creating an offer."""
        if self.request.method == "POST":
            return OfferCreateSerializer
        return OfferSerializer

    def perform_create(self, serializer):
        """Associate the new offer with the authenticated business user."""
        serializer.save(user=self.request.user)


class OfferRetrieveUpdateDeleteView(RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete an offer subject to owner permissions."""

    serializer_class = OfferSerializerRetrieve
    permission_classes = [IsAuthenticated, IsOfferOwner]

    def get_queryset(self):
        """Include related details and aggregates used in offer responses."""
        return (
            Offer.objects.select_related("user")
            .prefetch_related("details")
            .annotate(
                min_price=Min("details__price"),
                min_delivery_time=Min("details__delivery_time_in_days"),
            )
        )

    def get_serializer_class(self):
        """Allow nested detail edits for PATCH requests."""
        if self.request.method == "PATCH":
            return OfferPatchSerializer

        return OfferSerializer


class OfferDetailRetrieveView(RetrieveAPIView):
    """Return one package detail belonging to an offer."""

    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
    permission_classes = [IsAuthenticated]
