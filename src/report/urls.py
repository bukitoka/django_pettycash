from django.urls import path

from . import views

urlpatterns = [
    path("", views.ReportView.as_view(), name="report"),
    path("<str:period>/pdf/", views.pdf, name="report_pdf"),
]
