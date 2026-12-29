"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from order_app.api.views import OrderCompletedCount, OrderInProgressCount
from offer_app.api.views import OfferDetailRetrieveView
from .views import BaseInfoView
from profile_app.api.views import ProfileBusinessList, ProfileCustomerList
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Authentication and user profiles.
    path("admin/", admin.site.urls),
    path("api/", include("auth_app.api.urls")),
    path("api/profile/", include("profile_app.api.urls")),
    path(
        "api/profiles/business/", ProfileBusinessList.as_view(), name="profile-business"
    ),
    path(
        "api/profiles/customer/", ProfileCustomerList.as_view(), name="profile-customer"
    ),
    # Marketplace resources and order statistics.
    path("api/offers/", include("offer_app.api.urls")),
    path("api/orders/", include("order_app.api.urls")),
    path(
        "api/offerdetails/<int:pk>/",
        OfferDetailRetrieveView.as_view(),
        name="offerdetail-retrieve",
    ),
    path(
        "api/completed-order-count/<int:business_user_id>/",
        OrderCompletedCount.as_view(),
        name="order-completed-count-business",
    ),
    path(
        "api/order-count/<int:business_user_id>/",
        OrderInProgressCount.as_view(),
        name="order-in-progress-count-business",
    ),
    path("api/reviews/", include("review_app.api.urls")),
    path("api/base-info/", BaseInfoView.as_view(), name="base-info"),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
