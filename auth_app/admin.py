from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Account type", {"fields": ("type",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Account type", {"fields": ("type",)}),)
    list_display = ("username", "email", "type", "is_staff", "is_active")
    list_filter = ("type", "is_staff", "is_active", "is_superuser")
    search_fields = ("username", "email", "first_name", "last_name")
