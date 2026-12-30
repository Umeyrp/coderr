from rest_framework import serializers
from profile_app.models import Profile, ProfilePicture


class ProfileSerializer(serializers.ModelSerializer):
    """Serialize profile fields, writable email, and read-only account metadata."""

    user = serializers.IntegerField(source="user.id", read_only=True)
    file = serializers.FileField(source="file.file", required=False, allow_null=True)
    username = serializers.CharField(source="user.username", read_only=True)
    type = serializers.CharField(source="user.type", read_only=True)
    email = serializers.EmailField(source="user.email")
    created_at = serializers.DateTimeField(source="user.date_joined", read_only=True)

    def update(self, instance, validated_data):
        """Update profile data, its optional picture, and the linked user's email."""
        user_data = validated_data.pop("user", {})
        file_data = validated_data.pop("file", {})

        if "email" in user_data:
            instance.user.email = user_data["email"]
            instance.user.save()

        if "file" in file_data:
            if instance.file:
                picture = instance.file
            else:
                picture = ProfilePicture.objects.create()
                instance.file = picture

            picture.file = file_data["file"]
            picture.save()
            instance.file = picture

        instance.save()
        return super().update(instance, validated_data)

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


class ProfileBusinessTypeListSerializer(ProfileSerializer):
    """Expose the public profile fields used in user directory lists."""

    class Meta(ProfileSerializer.Meta):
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
        ]


class ProfileCustomerTypeListSerializer(ProfileSerializer):
    """Expose the public profile fields used in user directory lists."""

    uploaded_at = serializers.DateTimeField(
        source="file.uploaded_at", read_only=True, allow_null=True
    )

    class Meta(ProfileSerializer.Meta):
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "uploaded_at",
            "type",
        ]
