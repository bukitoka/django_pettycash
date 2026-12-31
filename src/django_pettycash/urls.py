from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path

urlpatterns = [
    path("healthz", lambda request: HttpResponse("ok"), name="healthz"),
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("location/", include("location.urls")),
    path("account/", include("pettycash_account.urls")),
    path("transaction/", include("transaction.urls")),
    path("report/", include("report.urls")),
    path("user/", include("user.urls")),
    path("", include("dashboard.urls")),
]
