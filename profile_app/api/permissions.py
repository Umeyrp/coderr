from rest_framework.permissions import BasePermission


class IsOwnProfile(BasePermission):
    """Restrict offer modifications to the user who created the offer."""

    def has_object_permission(self, request, view, obj):
        """Check ownership for edits and deletion; allow read access here."""
        if request.method == "PATCH":
            return request.user == obj.user
        return True
