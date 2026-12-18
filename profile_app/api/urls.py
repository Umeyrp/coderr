from django.urls import path
from .views import ProfileRetrieveUpdate, ProfileBusinessList, ProfileCustomerList

urlpatterns = [
    path("<int:pk>/", ProfileRetrieveUpdate.as_view(), name="profile"),
    path("business/", ProfileBusinessList.as_view(), name="profile-business"),
    path("customer/", ProfileCustomerList.as_view(), name="profile-customer"),
]
