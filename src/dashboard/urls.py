from django.urls import path

from . import views

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("notification/", views.NotificationView.as_view(), name="notifications"),
]
