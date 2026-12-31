from django.urls import reverse_lazy

from core.views import ModalCreateView, ModalDeleteView, ModalUpdateView, SearchListView

from .forms import LocationForm
from .models import Location


class LocationListView(SearchListView):
    model = Location
    template_name = "location/list.html"
    partial_template_name = "location/_table.html"
    search_fields = ("city", "area", "site", "address", "description")


class LocationCreateView(ModalCreateView):
    model = Location
    form_class = LocationForm
    title = "Add New Location"
    submit_label = "Save Location"
    success_url = reverse_lazy("location")


class LocationUpdateView(ModalUpdateView):
    model = Location
    form_class = LocationForm
    title = "Update Location"
    submit_label = "Update Location"
    success_url = reverse_lazy("location")


class LocationDeleteView(ModalDeleteView):
    model = Location
    success_url = reverse_lazy("location")
