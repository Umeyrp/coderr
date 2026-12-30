from django.db import models
from django.conf import settings
from offer_app.models import OfferDetail


class Order(models.Model):
    """A customer's purchase of one offer package."""

    STATUS_CHOICES = [
        ("in_progress", "In progress"),
        ("completed", "Comleted"),
        ("cancelled", "Cancelled"),
    ]
    business_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="offer_orders",
    )

    customer_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    offer_detail = models.ForeignKey(
        OfferDetail, on_delete=models.CASCADE, related_name="orders"
    )
    # New orders remain active until a business user changes their status.
    status = models.CharField(default="in_progress", choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.pk} - {self.status}"
