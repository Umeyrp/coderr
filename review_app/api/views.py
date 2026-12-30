from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import IsAuthenticated
from .permissions import IsCustomerUser, IsOwnReview
from review_app.models import Review
from .serializers import ReviewSerializer, ReviewUpdateSerializer
from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin
from rest_framework.generics import GenericAPIView
from rest_framework.filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend


class ReviewListCreateView(ListCreateAPIView):
    """List reviews and let customers submit new reviews."""

    queryset = Review.objects.select_related("business_user", "reviewer")
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated, IsCustomerUser]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["business_user__id", "reviewer__id"]

    ordering_fields = ["updated_at", "rating"]

    def perform_create(self, serializer):
        """Set the reviewer from the authenticated request."""
        serializer.save(reviewer=self.request.user)


class ReviewUpdateDeleteView(DestroyModelMixin, UpdateModelMixin, GenericAPIView):
    """Allow a review's author to edit or delete their review."""

    queryset = Review.objects.all()
    serializer_class = ReviewUpdateSerializer
    permission_classes = [IsAuthenticated, IsOwnReview]

    def patch(self, request, *args, **kwargs):
        """Apply a partial update to the selected review."""
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        """Delete the selected review."""
        return self.destroy(request, *args, **kwargs)
