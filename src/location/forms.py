from django import forms

from core.forms import BootstrapFormMixin

from .models import Location


class LocationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Location
        fields = ("city", "area", "site", "address", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 2})}
