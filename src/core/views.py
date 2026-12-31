"""Shared list and modal create/update/delete views, driven by htmx."""

import json

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse
from django.utils.cache import patch_vary_headers
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from django.views.generic.edit import FormMixin


def saved_response(message: str) -> HttpResponse:
    """Tell the page to close the modal, show a toast and reload the table."""
    response = HttpResponse(status=204)
    response["HX-Trigger"] = json.dumps({"crud:saved": {"message": message}})
    return response


class SearchListView(LoginRequiredMixin, ListView):
    """Paginated list; htmx requests for `#results` get only the table."""

    paginate_by = 10
    search_fields: tuple[str, ...] = ()
    partial_template_name = ""

    def get_queryset(self):
        queryset = super().get_queryset()
        if term := self.request.GET.get("q", "").strip():
            query = Q()
            for field in self.search_fields:
                query |= Q(**{f"{field}__icontains": term})
            queryset = queryset.filter(query)
        return queryset

    def paginate_queryset(self, queryset, page_size):
        # get_page() clamps, so deleting the last row of the last page does not 404.
        paginator = self.get_paginator(queryset, page_size)
        page = paginator.get_page(self.request.GET.get("page"))
        return paginator, page, page.object_list, page.has_other_pages()

    def render_to_response(self, context, **response_kwargs):
        response = super().render_to_response(context, **response_kwargs)
        patch_vary_headers(response, ["HX-Target"])
        return response

    def get_template_names(self):
        if self.request.headers.get("HX-Target") == "results":
            return [self.partial_template_name]
        return super().get_template_names()


class ModalFormMixin(LoginRequiredMixin, FormMixin):
    template_name = "core/modal_form.html"
    title = ""
    submit_label = "Save"
    success_message = ""

    def get_context_data(self, **kwargs):
        return super().get_context_data(title=self.title, submit_label=self.submit_label, **kwargs)

    def form_valid(self, form):
        form.save()
        return saved_response(self.success_message)


class ModalCreateView(ModalFormMixin, CreateView):
    success_message = "Data berhasil ditambahkan"


class ModalUpdateView(ModalFormMixin, UpdateView):
    success_message = "Data berhasil diedit"


class ModalDeleteView(LoginRequiredMixin, DeleteView):
    http_method_names = ["post"]  # the confirmation is asked in the browser

    def form_valid(self, form):
        self.object.delete()
        return saved_response("Data berhasil dihapus")
