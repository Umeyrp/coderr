from rest_framework.generics import RetrieveUpdateAPIView, ListAPIView
from rest_framework.permissions import IsAuthenticated
from .serializers import ProfileSerializer, ProfileUserTypeListSerializer
from profile_app.models import Profile
from rest_framework.response import Response


class ProfileRetrieveUpdate(RetrieveUpdateAPIView):
    """Retrieve a profile or update it when the requester owns it."""

    queryset = Profile.objects.select_related("user")
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "user__id"
    lookup_url_kwarg = "pk"


class ProfileBusinessList(ListAPIView):
    """List profiles belonging to business users."""

    queryset = Profile.objects.select_related("user").filter(user__type="business")
    serializer_class = ProfileUserTypeListSerializer
    permission_classes = [IsAuthenticated]


class ProfileCustomerList(ListAPIView):
    """List profiles belonging to customer users."""

    queryset = Profile.objects.select_related("user").filter(user__type="customer")
    serializer_class = ProfileUserTypeListSerializer
    permission_classes = [IsAuthenticated]
