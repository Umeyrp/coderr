from rest_framework.generics import ListCreateAPIView, UpdateAPIView
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from order_app.models import Order
from .serializers import OrderSerializer, OrderStatusUpdateSerializer
from rest_framework.filters import OrderingFilter, SearchFilter
from .permissions import IsCustomerUser, IsBusinessUser
from rest_framework.response import Response


class OrderListCreateView(ListCreateAPIView):
    """List orders and let customer accounts create new orders."""

    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomerUser]

    def perform_create(self, serializer):
        """Set the customer from the authenticated request, not the payload."""
        serializer.save(customer_user=self.request.user)


class OrderUpdateView(UpdateAPIView):
    """Update an order using the business user's status update serializer."""

    queryset = Order.objects.all()
    serializer_class = OrderStatusUpdateSerializer
    permission_classes = [IsAuthenticated, IsBusinessUser]


class OrderInProgressCount(APIView):
    """Return the number of in-progress orders for a business user."""

    queryset = Order.objects.all()
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        """Count orders whose offer belongs to the requested business user."""
        count = Order.objects.filter(
            offer_detail__offer__user_id=kwargs["business_user_id"],
            status="in_progress",
        ).count()
        return Response({"order_count": count})


class OrderCompletedCount(APIView):
    """Return the number of completed orders for a business user."""

    queryset = Order.objects.all()
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        """Count completed orders whose offer belongs to the requested user."""
        count = Order.objects.filter(
            offer_detail__offer__user_id=kwargs["business_user_id"],
            status="completed",
        ).count()
        return Response({"completed_order_count": count})
