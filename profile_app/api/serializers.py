from rest_framework import serializers
from profile_app.models import Profile
from rest_framework.exceptions import PermissionDenied


class ProfileSerializer(serializers.ModelSerializer):
    """Serialize editable profile fields and read-only account metadata."""

    user = serializers.IntegerField(source="user.id", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    type = serializers.CharField(source="user.type", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    created_at = serializers.DateTimeField(source="user.date_joined", read_only=True)

    def validate(self, attrs):
        """Prevent a user from changing another user's profile."""
        if self.context["request"].user != self.instance.user:
            raise PermissionDenied("You can only edit your own profile.")
        return attrs

    class Meta:
        model = Profile
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "location",
            "tel",
            "description",
            "working_hours",
            "type",
            "email",
            "created_at",
        ]


class ProfileUserTypeListSerializer(ProfileSerializer):
    """Expose the public profile fields used in user directory lists."""

    class Meta(ProfileSerializer.Meta):
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "location",
            "tel",
            "description",
            "working_hours",
            "type",
        ]
