from django.db import models
from django.conf import settings


class ProfilePicture(models.Model):
    """An optional uploaded picture that can be attached to a profile."""

    file = models.FileField(
        upload_to="profile_pictures/", null=True, blank=True, default=None
    )
    uploaded_at = models.DateTimeField(auto_now=True, null=True, blank=True)


class Profile(models.Model):
    """Additional public and contact information for one user account."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    first_name = models.CharField(max_length=100, blank=True, default="")
    last_name = models.CharField(max_length=100, blank=True, default="")
    file = models.OneToOneField(
        ProfilePicture,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="profile",
    )
    location = models.CharField(max_length=255, blank=True, default="")
    tel = models.CharField(max_length=30, blank=True, default="")
    description = models.TextField(blank=True, default="")
    working_hours = models.CharField(max_length=255, blank=True, default="")

    def __str__(self):
        return self.first_name
