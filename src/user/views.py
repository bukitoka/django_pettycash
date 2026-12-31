import calendar
from datetime import date

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.utils import timezone
from django.views.generic import TemplateView

from transaction.models import PettyCashTransaction


class ProfileView(LoginRequiredMixin, TemplateView):
    """Account details and a month calendar of the user's own transactions."""

    template_name = "user/profile.html"

    def get_template_names(self):
        if self.request.headers.get("HX-Target") == "calendar":
            return ["user/_calendar.html"]
        return [self.template_name]

    def get_month(self) -> date:
        try:
            year, month = self.request.GET["month"].split("-")
            if 1900 <= int(year) <= 2200:
                return date(int(year), int(month), 1)
        except KeyError, ValueError:
            pass
        return timezone.localdate().replace(day=1)

    def get_context_data(self, **kwargs):
        month = self.get_month()
        counts = dict(
            PettyCashTransaction.objects.filter(
                user=self.request.user, date__year=month.year, date__month=month.month
            )
            .values_list("date__day")
            .annotate(total=Count("id"))
            .order_by()
        )
        weeks = [
            [(day, counts.get(day, 0)) for day in week]
            for week in calendar.monthcalendar(month.year, month.month)
        ]
        previous = date(month.year - (month.month == 1), (month.month - 2) % 12 + 1, 1)
        following = date(month.year + (month.month == 12), month.month % 12 + 1, 1)
        return super().get_context_data(
            month=month,
            weeks=weeks,
            previous_month=previous,
            next_month=following,
            today=timezone.localdate(),
            **kwargs,
        )
