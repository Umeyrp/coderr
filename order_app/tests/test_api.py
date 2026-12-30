from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from offer_app.models import Offer, OfferDetail
from order_app.models import Order

User = get_user_model()


class APITestCaseHappy(APITestCase):
    def setUp(self):
        self.business_user = User.objects.create_user(
            username="businessuser",
            password="Testpassword",
            email="business@web.de",
            type="business",
        )
        self.customer_user = User.objects.create_user(
            username="customeruser",
            password="Testpassword",
            email="customer@web.de",
            type="customer",
        )
        self.offer = Offer.objects.create(
            user=self.business_user,
            title="Grafikdesign-Paket",
            description="Ein umfassendes Grafikdesign-Paket.",
        )
        self.offer_detail = OfferDetail.objects.create(
            offer=self.offer,
            title="Basic Design",
            revisions=2,
            delivery_time_in_days=5,
            price=100,
            features=["Logo Design"],
            offer_type="basic",
        )
        self.order = Order.objects.create(
            business_user=self.business_user,
            customer_user=self.customer_user,
            offer_detail=self.offer_detail,
        )

    def authenticate(self, user):
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token.key)

    def test_order_list(self):
        self.authenticate(self.customer_user)

        response = self.client.get(reverse("order-list-create"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_order_create(self):
        self.authenticate(self.customer_user)
        data = {"offer_detail_id": self.offer_detail.id}

        response = self.client.post(reverse("order-list-create"), data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["customer_user"], self.customer_user.id)

    def test_order_status_update(self):
        self.authenticate(self.business_user)
        url = reverse("order-update", kwargs={"pk": self.order.id})

        response = self.client.patch(url, {"status": "completed"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "completed")

    def test_business_order_count(self):
        Order.objects.create(
            business_user=self.business_user,
            customer_user=self.customer_user,
            offer_detail=self.offer_detail,
            status="completed",
        )
        self.authenticate(self.business_user)
        url = reverse(
            "order-completed-count-business",
            kwargs={"business_user_id": self.business_user.id},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"completed_order_count": 1})


class APITestCaseUnhappy(APITestCase):
    def setUp(self):
        self.business_user = User.objects.create_user(
            username="businessuser",
            password="Testpassword",
            email="business@web.de",
            type="business",
        )
        self.customer_user = User.objects.create_user(
            username="customeruser",
            password="Testpassword",
            email="customer@web.de",
            type="customer",
        )
        self.offer_detail = OfferDetail.objects.create(
            offer=Offer.objects.create(
                user=self.business_user,
                title="Grafikdesign-Paket",
                description="Ein umfassendes Grafikdesign-Paket.",
            ),
            title="Basic Design",
            revisions=2,
            delivery_time_in_days=5,
            price=100,
            features=["Logo Design"],
            offer_type="basic",
        )
        self.order = Order.objects.create(
            business_user=self.business_user,
            customer_user=self.customer_user,
            offer_detail=self.offer_detail,
        )

    def authenticate(self, user):
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token.key)

    def test_order_create_unauthenticated(self):
        response = self.client.post(
            reverse("order-list-create"),
            {"offer_detail_id": self.offer_detail.id},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_order_create_invalid_offer_detail(self):
        self.authenticate(self.customer_user)

        response = self.client.post(
            reverse("order-list-create"),
            {"offer_detail_id": 999},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_create_missing_offer_detail(self):
        self.authenticate(self.customer_user)
        response = self.client.post(reverse("order-list-create"), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_create_forbidden_for_business_user(self):
        self.authenticate(self.business_user)
        response = self.client.post(
            reverse("order-list-create"),
            {"offer_detail_id": self.offer_detail.id},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_order_list_unauthenticated(self):
        response = self.client.get(reverse("order-list-create"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_order_update_unauthenticated(self):
        url = reverse("order-update", kwargs={"pk": self.order.id})

        response = self.client.patch(url, {"status": "completed"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_order_update_not_found(self):
        self.authenticate(self.business_user)
        url = reverse("order-update", kwargs={"pk": 999})

        response = self.client.patch(url, {"status": "completed"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_order_update_forbidden_for_customer(self):
        self.authenticate(self.customer_user)
        url = reverse("order-update", kwargs={"pk": self.order.id})

        response = self.client.patch(url, {"status": "completed"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_order_update_invalid_status(self):
        self.authenticate(self.business_user)
        response = self.client.patch(
            reverse("order-update", kwargs={"pk": self.order.id}),
            {"status": "unknown"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_update_forbidden_field(self):
        self.authenticate(self.business_user)
        response = self.client.patch(
            reverse("order-update", kwargs={"pk": self.order.id}),
            {"customer_user": 999},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_business_order_count_unauthenticated(self):
        url = reverse(
            "order-completed-count-business",
            kwargs={"business_user_id": self.business_user.id},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_order_count_not_found(self):
        self.authenticate(self.business_user)
        response = self.client.get(
            reverse(
                "order-in-progress-count-business", kwargs={"business_user_id": 999}
            )
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_completed_order_count_not_found(self):
        self.authenticate(self.business_user)
        response = self.client.get(
            reverse("order-completed-count-business", kwargs={"business_user_id": 999})
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_order_count_success(self):
        self.authenticate(self.business_user)
        response = self.client.get(
            reverse(
                "order-in-progress-count-business",
                kwargs={"business_user_id": self.business_user.id},
            )
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"order_count": 1})
