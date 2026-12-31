from django.urls import path

from . import views

urlpatterns = [
    path("", views.TransactionListView.as_view(), name="transaction"),
    path("new/", views.TransactionCreateView.as_view(), name="transaction_create"),
    path("<uuid:pk>/edit/", views.TransactionUpdateView.as_view(), name="transaction_update"),
    path("<uuid:pk>/delete/", views.TransactionDeleteView.as_view(), name="transaction_delete"),
    path("<uuid:pk>/receipt/", views.receipt, name="transaction_receipt"),
]
