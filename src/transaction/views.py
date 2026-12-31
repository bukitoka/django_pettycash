import mimetypes

from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic.edit import FormMixin

from core.views import ModalCreateView, ModalDeleteView, ModalUpdateView, SearchListView

from .forms import TransactionForm
from .models import PettyCashTransaction


class TransactionListView(SearchListView):
    queryset = PettyCashTransaction.objects.select_related(
        "account", "category", "user", "location"
    )
    template_name = "transaction/list.html"
    partial_template_name = "transaction/_table.html"
    search_fields = (
        "description",
        "type",
        "account__name",
        "category__name",
        "user__username",
        "location__site",
    )


class TransactionFormKwargs(FormMixin):
    request: HttpRequest

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "user": self.request.user}


class TransactionCreateView(TransactionFormKwargs, ModalCreateView):
    model = PettyCashTransaction
    form_class = TransactionForm
    title = "Add New Transaction"
    submit_label = "Save Transaction"
    success_url = reverse_lazy("transaction")


class TransactionUpdateView(TransactionFormKwargs, ModalUpdateView):
    model = PettyCashTransaction
    form_class = TransactionForm
    title = "Update Transaction"
    submit_label = "Update Transaction"
    success_url = reverse_lazy("transaction")


class TransactionDeleteView(ModalDeleteView):
    model = PettyCashTransaction
    success_url = reverse_lazy("transaction")


@login_required
def receipt(request, pk):
    """Serve a receipt through Django so the storage bucket can stay private."""
    transaction = get_object_or_404(PettyCashTransaction, pk=pk)
    if not transaction.receipt:
        raise Http404("No receipt")
    try:
        with transaction.receipt.open("rb") as file:
            content = file.read()
    except FileNotFoundError as error:
        raise Http404("Receipt file is missing") from error
    content_type = mimetypes.guess_type(transaction.receipt.name)[0]
    return HttpResponse(content, content_type=content_type or "application/octet-stream")
