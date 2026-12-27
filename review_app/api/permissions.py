from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    def has_permission(self, request, view):
        if request.method == "POST":
            return request.user.type == "customer"
        return True


class IsOwnReview(BasePermission):
    def has_object_permission(self, request, view, obj):
        if obj.reviewer_id == request.user.id:
            return True
