from django.urls import path
from .views import ProfileRetrieveUpdate

urlpatterns = [
    path("<int:pk>/", ProfileRetrieveUpdate.as_view(), name="profile"),
]
