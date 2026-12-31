from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.views.generic import TemplateView

from transaction.models import PettyCashTransaction

from . import services


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/index.html"

    def get_context_data(self, **kwargs):
        today = timezone.localdate()
        years = sorted(
            {today.year} | {day.year for day in PettyCashTransaction.objects.dates("date", "year")},
            reverse=True,
        )
        try:
            year = int(self.request.GET.get("year", today.year))
        except ValueError:
            year = today.year
        if year not in years:
            year = today.year
        return super().get_context_data(
            year=year,
            years=years,
            summary=services.yearly_summary(year),
            charts={
                "monthly": services.monthly_series(year),
                "by_account": services.expense_by(year, "account__name"),
                "by_site": services.expense_by(year, "location__site"),
            },
            **kwargs,
        )


class NotificationView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/notification.html"
