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
        """Check ownership for edits and deletion; allow read access here."""
        if request.method == "PATCH" or request.method == "DELETE":
            return request.user == obj.user
        return True
