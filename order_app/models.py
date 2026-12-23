from django.db import models
from django.conf import settings
from offer_app.models import OfferDetail


# Create your models here.
class Order(models.Model):
    STATUS_CHOICES = [
        ("in_progress", "In progress"),
        ("completed", "Comleted"),
        ("cancelled", "Cancelled"),
    ]
    customer_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    offer_detail = models.ForeignKey(
        OfferDetail, on_delete=models.PROTECT, related_name="orders"
    )
    status = models.CharField(default="in_progress", choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
