from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import IsAuthenticated
from order_app.models import Order
from .serializers import 
from rest_framework.filters import OrderingFilter, SearchFilter

class OrderListCreateView(ListCreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]