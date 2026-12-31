from django import forms

from core.forms import BootstrapFormMixin, RupiahField

from .models import PettyCashAccount


class AccountForm(BootstrapFormMixin, forms.ModelForm):
    balance = RupiahField()

    class Meta:
        model = PettyCashAccount
        fields = ("name", "balance", "description", "group")
        widgets = {"description": forms.Textarea(attrs={"rows": 2})}
