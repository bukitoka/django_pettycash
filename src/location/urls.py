from django.urls import path

from . import views

urlpatterns = [
    path("", views.LocationListView.as_view(), name="location"),
    path("new/", views.LocationCreateView.as_view(), name="location_create"),
    path("<uuid:pk>/edit/", views.LocationUpdateView.as_view(), name="location_update"),
    path("<uuid:pk>/delete/", views.LocationDeleteView.as_view(), name="location_delete"),
]
