from rest_framework.generics import ListCreateAPIView, UpdateAPIView
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from order_app.models import Order
from .serializers import OrderSerializer, OrderStatusUpdateSerializer
from rest_framework.filters import OrderingFilter, SearchFilter
from .permissions import IsCustomerUser, IsBusinessUser
from rest_framework.response import Response
from offer_app.models import OfferDetail
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model

User = get_user_model()


class OrderListCreateView(ListCreateAPIView):
    """List orders and let customer accounts create new orders."""

    queryset = Order.objects.select_related(
        "business_user", "customer_user", "offer_detail"
    )
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomerUser]

    def perform_create(self, serializer):
        """Set the customer from the authenticated request, not the payload."""
        offer_detail = OfferDetail.objects.get(
            id=self.request.data.get("offer_detail_id")
        )

        serializer.save(
            customer_user=self.request.user,
            business_user=offer_detail.offer.user,
        )


class OrderUpdateView(UpdateAPIView):
    """Update an order using the business user's status update serializer."""

    queryset = Order.objects.select_related(
        "business_user", "customer_user", "offer_detail"
    )
    serializer_class = OrderStatusUpdateSerializer
    permission_classes = [IsAuthenticated, IsBusinessUser]


class OrderInProgressCount(APIView):
    """Return the number of in-progress orders for a business user."""

    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        """Count in-progress orders after confirming the business user exists."""
        business_user = get_object_or_404(
            User,
            id=kwargs["business_user_id"],
        )
        count = Order.objects.filter(
            business_user=business_user,
            status="in_progress",
        ).count()
        return Response({"order_count": count})


class OrderCompletedCount(APIView):
    """Return the number of completed orders for a business user."""

    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        """Count in-progress orders after confirming the business user exists."""
        business_user = get_object_or_404(
            User,
            id=kwargs["business_user_id"],
        )
        """Count completed orders associated with the requested business user."""
        count = Order.objects.filter(
            business_user=business_user,
            status="completed",
        ).count()
        return Response({"completed_order_count": count})
