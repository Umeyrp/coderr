from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

# from .serializers import (
# )
from rest_framework.response import Response
from review_app.models import Review
from offer_app.models import Offer
from django.contrib.auth import get_user_model
from django.db.models import Avg

User = get_user_model()


class BaseInfoView(APIView):
    """Expose public aggregate statistics used by the frontend landing page."""

    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        """Return marketplace totals and the average review rating."""
        review_count = Review.objects.count()
        average_rating = round(
            Review.objects.aggregate(average=Avg("rating"))["average"] or 0,
            1,
        )
        business_profile_count = User.objects.filter(type="business").count()
        offer_count = Offer.objects.count()

        return Response(
            {
                "review_count": review_count,
                "average_rating": average_rating,
                "business_profile_count": business_profile_count,
                "offer_count": offer_count,
            }
        )
