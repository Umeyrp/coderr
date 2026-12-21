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


class APITestCaseUnhappy(APITestCase):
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
