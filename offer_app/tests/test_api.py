from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from profile_app.models import Profile
from offer_app.models import Offer, OfferDetail

User = get_user_model()


class APITestCaseHappy(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="Testpassword",
            email="test@web.de",
            type="business",
        )

        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)
        Profile.objects.create(user=self.user)
        self.offer = Offer.objects.create(
            user=self.user,
            title="Grafikdesign-Paket",
            description="Ein umfassendes Grafikdesign-Paket für Unternehmen.",
        )

        OfferDetail.objects.create(
            offer=self.offer,
            title="Basic Design",
            revisions=2,
            delivery_time_in_days=5,
            price=100,
            features=["Logo Design", "Visitenkarte"],
            offer_type="basic",
        )

    def test_offer_list(self):
        url = reverse("offer-list-create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_offer_create(self):
        url = reverse("offer-list-create")
        data = {
            "title": "Grafikdesign-Paket",
            "description": "Ein umfassendes Grafikdesign-Paket für Unternehmen.",
            "details": [
                {
                    "title": "Basic Design",
                    "revisions": 2,
                    "delivery_time_in_days": 5,
                    "price": 100,
                    "features": ["Logo Design", "Visitenkarte"],
                    "offer_type": "basic",
                },
                {
                    "title": "Standard Design",
                    "revisions": 5,
                    "delivery_time_in_days": 7,
                    "price": 200,
                    "features": ["Logo Design", "Visitenkarte", "Briefpapier"],
                    "offer_type": "standard",
                },
                {
                    "title": "Premium Design",
                    "revisions": 10,
                    "delivery_time_in_days": 10,
                    "price": 500,
                    "features": ["Logo Design", "Visitenkarte", "Briefpapier", "Flyer"],
                    "offer_type": "premium",
                },
            ],
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_offer_retrieve(self):
        url = reverse("offer-retrieve-update-delete", kwargs={"pk": self.offer.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_offer_patch(self):
        url = reverse("offer-retrieve-update-delete", kwargs={"pk": self.offer.id})
        data = {
            "title": "Updated Grafikdesign-Paket",
            "details": [
                {
                    "title": "Basic Design Updated",
                    "revisions": 3,
                    "delivery_time_in_days": 6,
                    "price": 120,
                    "features": ["Logo Design", "Flyer"],
                    "offer_type": "basic",
                }
            ],
        }
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.offer.refresh_from_db()
        detail = self.offer.details.get(offer_type="basic")

        self.assertEqual(self.offer.title, "Updated Grafikdesign-Paket")
        self.assertEqual(detail.title, "Basic Design Updated")
        self.assertEqual(detail.price, 120)

    def test_offerdetail_retrieve(self):
        detail = self.offer.details.first()

        url = reverse("offerdetail-retrieve", kwargs={"pk": detail.id})

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], detail.id)
        self.assertEqual(response.data["title"], "Basic Design")


class APITestCaseUnhappy(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="Testpassword",
            email="test@web.de",
            type="business",
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="Testpassword",
            email="other@web.de",
            type="business",
        )

        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)

        Profile.objects.create(user=self.user)

        self.offer = Offer.objects.create(
            user=self.user,
            title="Grafikdesign-Paket",
            description="Ein umfassendes Grafikdesign-Paket.",
        )

        OfferDetail.objects.create(
            offer=self.offer,
            title="Basic Design",
            revisions=2,
            delivery_time_in_days=5,
            price=100,
            features=["Logo Design"],
            offer_type="basic",
        )

    def test_offer_list_is_public(self):
        self.client.credentials()

        url = reverse("offer-list-create")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_offer_create_unauthenticated(self):
        self.client.credentials()

        url = reverse("offer-list-create")
        response = self.client.post(url, {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_offer_create_forbidden_for_customer(self):
        customer = User.objects.create_user(username="customer", email="customer@test.de", password="pass", type="customer")
        self.client.credentials(HTTP_AUTHORIZATION="Token " + Token.objects.create(user=customer).key)
        response = self.client.post(reverse("offer-list-create"), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_offer_create_invalid_data(self):
        response = self.client.post(reverse("offer-list-create"), {"title": ""}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_offer_retrieve_not_found(self):
        url = reverse("offer-retrieve-update-delete", kwargs={"pk": 999})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_offer_patch_unauthenticated(self):
        self.client.credentials()

        url = reverse("offer-retrieve-update-delete", kwargs={"pk": self.offer.id})
        response = self.client.patch(url, {"title": "Updated"})

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_offer_patch_not_owner(self):
        other_token = Token.objects.create(user=self.other_user)

        self.client.credentials(HTTP_AUTHORIZATION="Token " + other_token.key)

        url = reverse("offer-retrieve-update-delete", kwargs={"pk": self.offer.id})
        response = self.client.patch(url, {"title": "Updated"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_offer_patch_not_found(self):
        url = reverse("offer-retrieve-update-delete", kwargs={"pk": 999})
        response = self.client.patch(url, {"title": "Updated"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_offer_patch_invalid_data(self):
        url = reverse("offer-retrieve-update-delete", kwargs={"pk": self.offer.id})
        response = self.client.patch(url, {"title": ""}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_offer_delete(self):
        response = self.client.delete(reverse("offer-retrieve-update-delete", kwargs={"pk": self.offer.id}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Offer.objects.filter(pk=self.offer.pk).exists())

    def test_offer_delete_unauthenticated(self):
        self.client.credentials()
        response = self.client.delete(reverse("offer-retrieve-update-delete", kwargs={"pk": self.offer.id}))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_offer_delete_forbidden_for_non_owner(self):
        self.client.credentials(HTTP_AUTHORIZATION="Token " + Token.objects.create(user=self.other_user).key)
        response = self.client.delete(reverse("offer-retrieve-update-delete", kwargs={"pk": self.offer.id}))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_offer_delete_not_found(self):
        response = self.client.delete(reverse("offer-retrieve-update-delete", kwargs={"pk": 999}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_offerdetail_retrieve_unauthenticated(self):
        self.client.credentials()

        detail = self.offer.details.first()

        url = reverse("offerdetail-retrieve", kwargs={"pk": detail.id})

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_offerdetail_retrieve_not_found(self):
        url = reverse("offerdetail-retrieve", kwargs={"pk": 999})

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
