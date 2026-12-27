from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import IsAuthenticated
from .permissions import IsCustomerUser, IsOwnReview
from review_app.models import Review
from .serializers import ReviewSerializer, ReviewUpdateSerializer
from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin
from rest_framework.generics import GenericAPIView


class ReviewListCreateView(ListCreateAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated, IsCustomerUser]

    def perform_create(self, serializer):
        serializer.save(reviewer=self.request.user)


class ReviewUpdateDeleteView(DestroyModelMixin, UpdateModelMixin, GenericAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewUpdateSerializer
    permission_classes = [IsAuthenticated, IsOwnReview]

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)
