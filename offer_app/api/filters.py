import django_filters
from offer_app.models import Offer


class OfferFilter(django_filters.FilterSet):
    """Filter offers by creator, minimum price, and maximum delivery time."""

    creator_id = django_filters.NumberFilter(
        field_name="user_id",
        lookup_expr="exact",
    )
    min_price = django_filters.NumberFilter(
        field_name="min_price",
        lookup_expr="exact",
    )
    max_delivery_time = django_filters.NumberFilter(
        field_name="min_delivery_time",
        lookup_expr="exact",
    )

    class Meta:
        model = Offer
        fields = []
