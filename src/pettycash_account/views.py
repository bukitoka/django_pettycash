from django.urls import reverse_lazy

from core.views import ModalCreateView, ModalDeleteView, ModalUpdateView, SearchListView

from .forms import AccountForm
from .models import PettyCashAccount


class AccountListView(SearchListView):
    queryset = PettyCashAccount.objects.select_related("group")
    template_name = "pettycash_account/list.html"
    partial_template_name = "pettycash_account/_table.html"
    search_fields = ("name", "description", "group__name")


class AccountCreateView(ModalCreateView):
    model = PettyCashAccount
    form_class = AccountForm
    title = "Add New Account"
    submit_label = "Save Account"
    success_url = reverse_lazy("pettycash_account")


class AccountUpdateView(ModalUpdateView):
    model = PettyCashAccount
    form_class = AccountForm
    title = "Update Account"
    submit_label = "Update Account"
    success_url = reverse_lazy("pettycash_account")


class AccountDeleteView(ModalDeleteView):
    model = PettyCashAccount
    success_url = reverse_lazy("pettycash_account")
