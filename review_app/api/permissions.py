from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    """Allow only customers to submit reviews."""

    def has_permission(self, request, view):
        """Check account type when a review is being created."""
        if request.method == "POST":
            return request.user.type == "customer"
        return True


class IsOwnReview(BasePermission):
    """Restrict review changes to the user who wrote the review."""

    def has_object_permission(self, request, view, obj):
        """Grant access only when the authenticated user is the reviewer."""
        if obj.reviewer_id == request.user.id:
            return True
