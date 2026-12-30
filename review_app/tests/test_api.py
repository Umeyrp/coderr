from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from offer_app.models import Offer
from review_app.models import Review

User = get_user_model()


class ReviewAPITestCaseHappy(APITestCase):
    def setUp(self):
        self.business_user = User.objects.create_user(
            username="businessuser",
            email="business@web.de",
            password="Testpassword",
            type="business",
        )
        self.customer_user = User.objects.create_user(
            username="customeruser",
            email="customer@web.de",
            password="Testpassword",
            type="customer",
        )
        self.review = Review.objects.create(
            business_user=self.business_user,
            reviewer=self.customer_user,
            rating=4,
            description="Sehr gute Zusammenarbeit.",
        )
        self.authenticate(self.customer_user)

    def authenticate(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token.key)

    def test_review_list(self):
        response = self.client.get(reverse("review-list-create"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["id"], self.review.id)

    def test_review_create(self):
        response = self.client.post(
            reverse("review-list-create"),
            {
                "business_user": self.business_user.id,
                "rating": 5,
                "description": "Empfehlenswert.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["reviewer"], self.customer_user.id)
        self.assertEqual(response.data["business_user"], self.business_user.id)

    def test_review_patch(self):
        response = self.client.patch(
            reverse("review-update-delete", kwargs={"pk": self.review.id}),
            {"rating": 5, "description": "Noch besser als erwartet."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.review.refresh_from_db()
        self.assertEqual(self.review.rating, 5)
        self.assertEqual(self.review.description, "Noch besser als erwartet.")

    def test_review_delete(self):
        response = self.client.delete(
            reverse("review-update-delete", kwargs={"pk": self.review.id})
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Review.objects.filter(pk=self.review.id).exists())


class ReviewAPITestCaseUnhappy(APITestCase):
    def setUp(self):
        self.business_user = User.objects.create_user(
            username="businessuser",
            email="business@web.de",
            password="Testpassword",
            type="business",
        )
        self.customer_user = User.objects.create_user(
            username="customeruser",
            email="customer@web.de",
            password="Testpassword",
            type="customer",
        )
        self.other_customer = User.objects.create_user(
            username="othercustomer",
            email="other@web.de",
            password="Testpassword",
            type="customer",
        )
        self.review = Review.objects.create(
            business_user=self.business_user,
            reviewer=self.customer_user,
            rating=4,
            description="Sehr gute Zusammenarbeit.",
        )

    def authenticate(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token.key)

    def test_review_list_unauthenticated(self):
        response = self.client.get(reverse("review-list-create"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_review_create_unauthenticated(self):
        response = self.client.post(reverse("review-list-create"), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_review_create_forbidden_for_business_user(self):
        self.authenticate(self.business_user)
        response = self.client.post(
            reverse("review-list-create"),
            {
                "business_user": self.business_user.id,
                "rating": 5,
                "description": "Nicht erlaubt.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_review_create_invalid_data(self):
        self.authenticate(self.customer_user)
        response = self.client.post(
            reverse("review-list-create"),
            {"business_user": self.business_user.id, "rating": "schlecht"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_review_patch_unauthenticated(self):
        response = self.client.patch(
            reverse("review-update-delete", kwargs={"pk": self.review.id}),
            {"rating": 5},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_review_patch_forbidden_for_non_owner(self):
        self.authenticate(self.other_customer)
        response = self.client.patch(
            reverse("review-update-delete", kwargs={"pk": self.review.id}),
            {"rating": 5},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_review_patch_not_found(self):
        self.authenticate(self.customer_user)
        response = self.client.patch(
            reverse("review-update-delete", kwargs={"pk": 999}),
            {"rating": 5},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_review_patch_invalid_data(self):
        self.authenticate(self.customer_user)
        response = self.client.patch(
            reverse("review-update-delete", kwargs={"pk": self.review.id}),
            {"rating": "schlecht"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_review_delete_forbidden_for_non_owner(self):
        self.authenticate(self.other_customer)
        response = self.client.delete(
            reverse("review-update-delete", kwargs={"pk": self.review.id})
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_review_delete_unauthenticated(self):
        response = self.client.delete(reverse("review-update-delete", kwargs={"pk": self.review.id}))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_review_delete_not_found(self):
        self.authenticate(self.customer_user)
        response = self.client.delete(reverse("review-update-delete", kwargs={"pk": 999}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class BaseInfoAPITestCase(APITestCase):
    def test_base_info_returns_aggregated_data(self):
        business_user = User.objects.create_user(
            username="businessuser",
            email="business@web.de",
            password="Testpassword",
            type="business",
        )
        second_business_user = User.objects.create_user(
            username="businessuser2",
            email="business2@web.de",
            password="Testpassword",
            type="business",
        )
        customer_user = User.objects.create_user(
            username="customeruser",
            email="customer@web.de",
            password="Testpassword",
            type="customer",
        )
        Offer.objects.create(
            user=business_user, title="Design-Paket", description="Ein Design-Paket."
        )
        Review.objects.create(
            business_user=business_user,
            reviewer=customer_user,
            rating=4,
            description="Gut.",
        )
        Review.objects.create(
            business_user=second_business_user,
            reviewer=customer_user,
            rating=5,
            description="Sehr gut.",
        )

        response = self.client.get(reverse("base-info"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "review_count": 2,
                "average_rating": 4.5,
                "business_profile_count": 2,
                "offer_count": 1,
            },
        )

    def test_base_info_returns_zero_values_without_data(self):
        response = self.client.get(reverse("base-info"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "review_count": 0,
                "average_rating": 0,
                "business_profile_count": 0,
                "offer_count": 0,
            },
        )
