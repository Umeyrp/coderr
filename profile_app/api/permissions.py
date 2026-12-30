from rest_framework.permissions import BasePermission


class IsOwnProfile(BasePermission):
    """Allow users to modify only their own profile."""

    def has_object_permission(self, request, view, obj):
        """Allow safe reads and require ownership for every write method."""
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return request.user == obj.user
