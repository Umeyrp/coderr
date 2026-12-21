from rest_framework.permissions import BasePermission


class IsBusinessUser(BasePermission):
    def has_permission(self, request, view):
        if request.method == "POST":
            return request.user.type == "business"
        return True
