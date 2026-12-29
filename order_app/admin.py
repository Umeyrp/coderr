from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_user", "offer_detail", "status", "created_at", "updated_at")
    list_filter = ("status", "created_at")
    search_fields = ("customer_user__username", "customer_user__email", "offer_detail__title")
    autocomplete_fields = ("customer_user", "offer_detail")
    readonly_fields = ("created_at", "updated_at")
