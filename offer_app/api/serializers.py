from django.db import transaction
from rest_framework import serializers
from offer_app.models import Offer, OfferDetail
from django.contrib.auth import get_user_model
from profile_app.models import Profile

User = get_user_model()


class OfferDetailSerializer(serializers.ModelSerializer):
    """Serialize the editable fields of a single offer package."""

    class Meta:
        model = OfferDetail
        fields = [
            "id",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
        ]


class OfferDetailSerializerUrl(serializers.ModelSerializer):
    """Represent an offer package by its relative API path."""

    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = ["id", "url"]

    def get_url(self, obj):
        return f"/offerdetails/{obj.id}/"


class OfferDetailSerializerUrlRetrieve(serializers.ModelSerializer):
    """Represent an offer package by an absolute API URL."""

    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = ["id", "url"]

    def get_url(self, obj):
        request = self.context.get("request")
        return request.build_absolute_uri(f"/api/offerdetails/{obj.id}/")


class UserDetailSerializer(serializers.ModelSerializer):
    """Expose the public name fields for an offer's owner."""

    username = serializers.CharField(source="user", read_only=True)

    class Meta:
        model = Profile
        fields = ["first_name", "last_name", "username"]


class OfferSerializer(serializers.ModelSerializer):
    """Serialize offers for list responses, including related summaries."""

    details = OfferDetailSerializerUrl(many=True)
    user = serializers.IntegerField(source="user.id", read_only=True)
    min_price = serializers.IntegerField(read_only=True)
    min_delivery_time = serializers.IntegerField(read_only=True)
    user_details = UserDetailSerializer(source="user.profile", read_only=True)

    class Meta:
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
            "user_details",
        ]


class OfferPatchSerializer(OfferSerializer):
    """Update offer fields and any supplied package details."""

    details = OfferDetailSerializer(many=True, required=False)

    class Meta(OfferSerializer.Meta):
        fields = [
            "id",
            "title",
            "image",
            "description",
            "details",
        ]

    def update(self, instance, validated_data):
        """Update supplied details by package type, leaving others untouched."""
        details_data = validated_data.pop("details", [])

        instance = super().update(instance, validated_data)

        for data in details_data:
            detail = instance.details.get(offer_type=data["offer_type"])

            for key, value in data.items():
                setattr(detail, key, value)

            detail.save()

        return instance


class OfferCreateSerializer(serializers.ModelSerializer):
    """Create an offer and its required nested package details."""

    details = OfferDetailSerializer(many=True)

    class Meta(OfferSerializer.Meta):
        fields = [
            "id",
            "title",
            "image",
            "description",
            "details",
        ]

    def create(self, validated_data):
        """Save the offer first, then attach each validated package to it."""
        details_data = validated_data.pop("details")
        offer = Offer.objects.create(**validated_data)

        for detail in details_data:
            OfferDetail.objects.create(offer=offer, **detail)

        return offer


class OfferSerializerRetrieve(OfferSerializer):
    """Serialize a single offer with absolute links to its package details."""

    details = OfferDetailSerializerUrlRetrieve(many=True, read_only=True)
    user_details = None

    class Meta(OfferSerializer.Meta):
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
        ]
