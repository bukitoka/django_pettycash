from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from core.forms import BootstrapFormMixin, RupiahField
from location.models import Location

from .models import RECEIPT_EXTENSIONS, PettyCashTransaction

MAX_RECEIPT_BYTES = 5 * 1024 * 1024


class SiteChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.site


class TransactionForm(BootstrapFormMixin, forms.ModelForm):
    amount = RupiahField(min_value=1)
    user = forms.ModelChoiceField(get_user_model().objects.order_by("username"))
    location = SiteChoiceField(Location.objects.all())

    class Meta:
        model = PettyCashTransaction
        fields = (
            "date",
            "amount",
            "type",
            "account",
            "category",
            "user",
            "location",
            "description",
            "receipt",
        )
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "description": forms.Textarea(attrs={"rows": 2}),
            # A plain input keeps the existing receipt when no new file is chosen.
            "receipt": forms.FileInput(
                attrs={"accept": ",".join(f".{e}" for e in RECEIPT_EXTENSIONS)}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance._state.adding:
            self.fields["date"].initial = timezone.localdate
            self.fields["user"].initial = user

    def clean_receipt(self):
        receipt = self.cleaned_data.get("receipt")
        if receipt and "receipt" in self.changed_data and receipt.size > MAX_RECEIPT_BYTES:
            raise forms.ValidationError("The receipt must be 5 MB or smaller.")
        return receipt
