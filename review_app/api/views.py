from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import IsAuthenticated
from .permissions import IsCustomerUser
from review_app.models import Review
from .serializers import ReviewSerializer


class ReviewListCreateView(ListCreateAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated, IsCustomerUser]

    def perform_create(self, serializer):
        serializer.save(reviewer=self.request.user)
