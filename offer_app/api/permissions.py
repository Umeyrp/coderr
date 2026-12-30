from rest_framework.permissions import BasePermission


class IsBusinessUser(BasePermission):
    """Restrict offer creation to authenticated business accounts."""

    def has_permission(self, request, view):
        """Check account type on creation; other methods pass this check."""
        if request.method == "POST":
            return request.user.type == "business"
        return True


class IsOfferOwner(BasePermission):
    """Restrict offer modifications to the user who created the offer."""

    def has_object_permission(self, request, view, obj):
        """Allow safe reads and require ownership for every write method."""
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return request.user == obj.user
