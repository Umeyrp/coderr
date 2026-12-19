from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import authenticate
from profile_app.models import Profile

User = get_user_model()


class RegistrationSerializer(serializers.ModelSerializer):
    """Validate registration data and create a user with a hashed password."""

    TYPE_CHOICES = [("customer", "Customer"), ("business", "Business")]
    type = serializers.ChoiceField(choices=TYPE_CHOICES)
    repeated_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "repeated_password", "type"]
        extra_kwargs = {
            "password": {"write_only": True},
            "email": {"required": True},
            "type": {"write_only": True},
        }

    def validate_email(self, value):
        """Reject email addresses already used by another account."""
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def validate(self, data):
        """Ensure both password values match and meet Django's password rules."""
        if data["password"] != data["repeated_password"]:
            raise serializers.ValidationError(
                {"repeated_password": "Password does not match."}
            )
        validate_password(data["password"])
        return data

    def create(self, validated_data):
        """Create a user after removing the confirmation-only password and type field."""
        validated_data.pop("repeated_password")
        type = validated_data.pop("type")

        user = User(
            username=validated_data["username"],
            email=validated_data["email"],
            type=type,
        )
        user.set_password(validated_data["password"])
        user.save()

        Profile.objects.create(user=user)

        return user


class LoginSerializer(serializers.Serializer):
    """Validate email and password credentials against Django authentication."""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate(self, data):
        """Authenticate submitted credentials and expose the signed-in user."""
        user = authenticate(
            request=self.context.get("request"),
            username=data["username"],
            password=data["password"],
        )

        if not user:
            raise serializers.ValidationError("Invalid username or password.")

        data["user"] = user
        return data
