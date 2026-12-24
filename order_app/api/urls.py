from django.urls import path
from .views import OrderListCreateView, OrderUpdateView

urlpatterns = [
    path(
        "",
        OrderListCreateView.as_view(),
        name="order-list-create",
    ),
    path(
        "<int:pk>/",
        OrderUpdateView.as_view(),
        name="order-update",
    ),
]
