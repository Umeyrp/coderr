from rest_framework import serializers
from review_app.models import Review
from django.contrib.auth import get_user_model

User = get_user_model()


class ReviewSerializer(serializers.ModelSerializer):
    """Accept review content and expose reviewer and business identifiers."""

    business_user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(type="business")
    )
    reviewer = serializers.IntegerField(source="reviewer.id", read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "business_user",
            "reviewer",
            "rating",
            "description",
            "created_at",
            "updated_at",
        ]


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """Prevent review edits from changing either user association."""

    class Meta(ReviewSerializer.Meta):
        read_only_fields = ["reviewer", "business_user"]
