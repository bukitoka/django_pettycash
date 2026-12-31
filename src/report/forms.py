from django import forms

from core.forms import BootstrapFormMixin
from pettycash_account.models import PettyCashAccount


class ReportFilterForm(BootstrapFormMixin, forms.Form):
    account = forms.ModelChoiceField(
        PettyCashAccount.objects.all(), required=False, empty_label="All accounts"
    )
    date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
