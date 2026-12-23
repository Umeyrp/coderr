from rest_framework.permissions import BasePermission


class IsBusinessUser(BasePermission):
    def has_permission(self, request, view):
        if request.method == "POST":
            return request.user.type == "business"
        return True


class IsOfferOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method == "PATCH" or request.method == "DELETE":
            return request.user == obj.user
        return True
