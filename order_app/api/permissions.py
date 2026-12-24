from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    def has_permission(self, request, view):
        if request.method == "POST":
            return request.user.type == "customer"
        return True


class IsBusinessUser(BasePermission):
    def has_permission(self, request, view):
        if request.method in ("PUT", "PATCH"):
            return request.user.type == "business"
        return True
