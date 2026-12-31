from django.urls import path

from . import views

urlpatterns = [
    path("", views.AccountListView.as_view(), name="pettycash_account"),
    path("new/", views.AccountCreateView.as_view(), name="pettycash_account_create"),
    path("<uuid:pk>/edit/", views.AccountUpdateView.as_view(), name="pettycash_account_update"),
    path("<uuid:pk>/delete/", views.AccountDeleteView.as_view(), name="pettycash_account_delete"),
]
