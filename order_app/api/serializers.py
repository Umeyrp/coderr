from django.db import transaction
from rest_framework import serializers
from offer_app.models import Offer, OfferDetail
from django.contrib.auth import get_user_model
from order_app.models import Order

User = get_user_model()


class OrderSerializer(serializers.ModelSerializer):
    """Accept a package ID and expose its order and package information."""

    offer_detail_id = serializers.PrimaryKeyRelatedField(
        source="offer_detail", queryset=OfferDetail.objects.all(), write_only=True
    )
    customer_user = serializers.IntegerField(source="customer_user.id", read_only=True)
    business_user = serializers.IntegerField(
        source="offer_detail.offer.user.id", read_only=True
    )
    title = serializers.CharField(source="offer_detail.title", read_only=True)
    revisions = serializers.IntegerField(
        source="offer_detail.revisions", read_only=True
    )
    delivery_time_in_days = serializers.IntegerField(
        source="offer_detail.delivery_time_in_days", read_only=True
    )
    price = serializers.CharField(source="offer_detail.price", read_only=True)
    features = serializers.CharField(source="offer_detail.features", read_only=True)
    offer_type = serializers.CharField(source="offer_detail.offer_type", read_only=True)

    class Meta:
        model = Order
        fields = [
            "offer_detail_id",
            "id",
            "customer_user",
            "business_user",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = ["status"]


class OrderStatusUpdateSerializer(OrderSerializer):
    """Use the order representation for status update requests."""

    class Meta:
        model = Order
        fields = [
            "offer_detail_id",
            "id",
            "customer_user",
            "business_user",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
            "status",
            "created_at",
            "updated_at",
        ]
