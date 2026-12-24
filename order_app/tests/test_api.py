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
    pass


class APITestCaseUnhappy(APITestCase):
    pass
