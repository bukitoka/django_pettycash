from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.utils import timezone
from django.utils.cache import patch_vary_headers
from django.views.generic import TemplateView

from pettycash_account.models import PettyCashAccount

from .forms import ReportFilterForm
from .services import PERIODS, build_report, render_pdf


def filters(form: ReportFilterForm):
    day = form.cleaned_data.get("date") or timezone.localdate()
    return day, form.cleaned_data.get("account")


class ReportView(LoginRequiredMixin, TemplateView):
    """Weekly and monthly cards. Each one re-renders itself when its account filter changes."""

    template_name = "report/index.html"

    def get_periods(self) -> tuple[str, ...]:
        target = self.request.headers.get("HX-Target", "")
        period = target.removeprefix("report-")
        return (period,) if period in PERIODS else PERIODS

    def get_template_names(self):
        return ["report/_card.html"] if len(self.get_periods()) == 1 else [self.template_name]

    def get_context_data(self, **kwargs):
        form = ReportFilterForm(self.request.GET)
        day, account = filters(form) if form.is_valid() else (timezone.localdate(), None)
        reports = [build_report(period, day, account) for period in self.get_periods()]
        return super().get_context_data(
            report=reports[0],
            reports=reports,
            accounts=PettyCashAccount.objects.all(),
            **kwargs,
        )

    def render_to_response(self, context, **response_kwargs):
        response = super().render_to_response(context, **response_kwargs)
        patch_vary_headers(response, ["HX-Target"])
        return response


@login_required
def pdf(request, period):
    if period not in PERIODS:
        raise Http404("Unknown report period")
    form = ReportFilterForm(request.GET)
    if not form.is_valid():
        return HttpResponseBadRequest("Invalid filter")
    day, account = filters(form)
    report = build_report(period, day, account)
    response = HttpResponse(render_pdf(report), content_type="application/pdf")
    filename = f"pettycash-{period}-{report.start:%Y%m%d}-{report.end:%Y%m%d}.pdf"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response
