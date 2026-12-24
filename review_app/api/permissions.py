from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    def has_permission(self, request, view):
        if request.method == "POST":
            return request.user.type == "customer"
        return True
