from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    """Allow only customers to create orders."""

    def has_permission(self, request, view):
        """Check account type for POST requests."""
        if request.method == "POST":
            return request.user.type == "customer"
        return True


class IsBusinessUser(BasePermission):
    """Allow only business users to update order status."""

    def has_permission(self, request, view):
        """Check account type for full or partial updates."""
        if request.method in ("PUT", "PATCH"):
            return request.user.type == "business"
        return True
