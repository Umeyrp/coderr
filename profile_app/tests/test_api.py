from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from profile_app.models import Profile

User = get_user_model()


class APITestCaseHappy(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="Testpassword",
            email="test@web.de",
        )

        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)
        Profile.objects.create(user=self.user)

    def test_registration(self):
        data = {
            "username": "NewUser",
            "email": "NewUser@web.de",
            "password": "Testpasswort123!",
            "repeated_password": "Testpasswort123!",
            "type": "customer",
        }
        url = reverse("registration")
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.json()["username"], data["username"])
        self.assertEqual(response.json()["email"], data["email"])
        self.assertTrue("token", response.json())
        self.assertTrue(response.json()["token"])
        self.assertTrue("user_id", response.json())

    def test_login(self):
        data = {
            "username": "testuser",
            "password": "Testpassword",
        }
        url = reverse("login")
        response = self.client.post(url, data)
        expected_json = {
            "token": Token.objects.get(user=self.user).key,
            "username": self.user.username,
            "email": self.user.email,
            "user_id": self.user.pk,
        }
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json(), expected_json)

    def test_profile_get(self):
        url = reverse("profile", kwargs={"pk": self.user.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["user"], self.user.id)
        self.assertEqual(response.json()["email"], self.user.email)
        self.assertEqual(
            response.json()["created_at"],
            self.user.date_joined.isoformat().replace("+00:00", "Z"),
        )
        self.assertEqual(response.json()["first_name"], "")

    def test_profile_patch(self):
        url = reverse("profile", kwargs={"pk": self.user.id})
        data = {"first_name": "test"}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["user"], self.user.id)
        self.assertEqual(response.json()["email"], self.user.email)
        self.assertEqual(
            response.json()["created_at"],
            self.user.date_joined.isoformat().replace("+00:00", "Z"),
        )
        self.assertEqual(response.json()["first_name"], data["first_name"])

    def test_profile_get_not_found(self):
        response = self.client.get(reverse("profile", kwargs={"pk": 999}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_profile_patch_not_found(self):
        response = self.client.patch(reverse("profile", kwargs={"pk": 999}), {"first_name": "Test"})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_profile_patch_invalid_email(self):
        response = self.client.patch(reverse("profile", kwargs={"pk": self.user.id}), {"email": "not-an-email"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_profile_business_get(self):
        url = reverse("profile-business")

        user = User.objects.create_user(
            username="businessUser",
            password="Testpassword",
            email="businessUser@web.de",
            type="business",
        )
        token = Token.objects.create(user=user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION="Token " + token.key)
        Profile.objects.create(user=user)

        response = client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()[0]["type"], "business")

    def test_profile_customer_get(self):
        url = reverse("profile-customer")

        user = User.objects.create_user(
            username="businessCustomer",
            password="Testpassword",
            email="businessCustomer@web.de",
            type="customer",
        )
        token = Token.objects.create(user=user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION="Token " + token.key)
        Profile.objects.create(user=user)

        response = client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()[0]["type"], "customer")

    def test_profile_business_get_unauthorized(self):
        response = APIClient().get(reverse("profile-business"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class APITestCaseUnhappy(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="Testpassword", email="test@web.de", type="customer")
        Profile.objects.create(user=self.user)

    def test_registration_bad_request(self):
        data = {
            "username": "badUser",
            "email": "badUser@web.de",
            "password": "Testpasswort123!",
            "repeated_password": "wrongpassword",
            "type": "customer",
        }
        url = reverse("registration")
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_bad_request(self):
        data = {
            "username": "NoRealUser",
            "password": "FakePassword",
        }
        url = reverse("login")
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_profile_customer_get_unauthorized(self):
        url = reverse("profile-customer")

        user = User.objects.create_user(
            username="businessCustomer",
            password="Testpassword",
            email="businessCustomer@web.de",
            type="customer",
        )

        client = APIClient()
        Profile.objects.create(user=user)

        response = client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_patch_unauthorized(self):
        user = User.objects.create_user(
            username="profile-owner",
            password="Testpassword",
            email="profile-owner@web.de",
            type="customer",
        )
        user2 = User.objects.create_user(
            username="profile-other",
            password="Testpassword",
            email="profile-other@web.de",
            type="customer",
        )
        token = Token.objects.create(user=user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION="Token " + token.key)
        Profile.objects.create(user=user)
        profile_2 = Profile.objects.create(user=user2)

        url = reverse("profile", kwargs={"pk": profile_2.id})
        data = {"first_name": "test"}
        response = client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_get_unauthenticated(self):
        response = APIClient().get(reverse("profile", kwargs={"pk": self.user.id}))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_patch_unauthenticated(self):
        response = APIClient().patch(reverse("profile", kwargs={"pk": self.user.id}), {"first_name": "Test"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
