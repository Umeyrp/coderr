from rest_framework.generics import CreateAPIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .serializers import RegistrationSerializer, LoginSerializer
from rest_framework.authtoken.views import ObtainAuthToken

User = get_user_model()


class RegistrationView(CreateAPIView):
    """Register a user account and return an authentication token."""

    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        """Create a user after validation and return its tokenized profile."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        token, created = Token.objects.get_or_create(user=user)

        return Response(
            {
                "token": token.key,
                "username": user.username,
                "email": user.email,
                "user_id": user.id,
            },
            status=201,
        )


class LoginView(ObtainAuthToken):
    """Authenticate a user and return their token and public profile data."""

    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        """Validate credentials and create a token when the user has none."""
        serializer = self.serializer_class(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, created = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "username": user.username,
                "email": user.email,
                "user_id": user.pk,
            }
        )
