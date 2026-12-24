from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import IsAuthenticated
from order_app.models import Order
from .serializers import OrderSerializer
from rest_framework.filters import OrderingFilter, SearchFilter
from .permissions import IsCustomerUser


class OrderListCreateView(ListCreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomerUser]

    def perform_create(self, serializer):
        serializer.save(customer_user=self.request.user)
