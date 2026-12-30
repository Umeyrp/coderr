from rest_framework.generics import RetrieveUpdateAPIView, ListAPIView
from rest_framework.permissions import IsAuthenticated
from .serializers import (
    ProfileSerializer,
    ProfileCustomerTypeListSerializer,
    ProfileBusinessTypeListSerializer,
)
from profile_app.models import Profile
from rest_framework.response import Response
from .permissions import IsOwnProfile


class ProfileRetrieveUpdate(RetrieveUpdateAPIView):
    """Retrieve a profile or update it when the requester owns it."""

    queryset = Profile.objects.select_related("user", "file")
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated, IsOwnProfile]
    lookup_field = "user__id"
    lookup_url_kwarg = "pk"


class ProfileBusinessList(ListAPIView):
    """List profiles belonging to business users."""

    queryset = Profile.objects.select_related("user", "file").filter(
        user__type="business"
    )
    serializer_class = ProfileBusinessTypeListSerializer
    permission_classes = [IsAuthenticated]


class ProfileCustomerList(ListAPIView):
    """List profiles belonging to customer users."""

    queryset = Profile.objects.select_related("user", "file").filter(
        user__type="customer"
    )
    serializer_class = ProfileCustomerTypeListSerializer
    permission_classes = [IsAuthenticated]
