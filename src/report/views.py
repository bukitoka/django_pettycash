from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.utils import timezone
from django.views.generic import TemplateView

from .forms import ReportFilterForm
from .services import PERIODS, build_report, render_pdf


def filters(form: ReportFilterForm):
    day = form.cleaned_data.get("date") or timezone.localdate()
    return day, form.cleaned_data.get("account")


class ReportView(LoginRequiredMixin, TemplateView):
    template_name = "report/index.html"

    def get_template_names(self):
        if self.request.headers.get("HX-Target") == "results":
            return ["report/_results.html"]
        return [self.template_name]

    def get_context_data(self, **kwargs):
        form = ReportFilterForm(self.request.GET or None, initial={"date": timezone.localdate()})
        day, account = filters(form) if form.is_valid() else (timezone.localdate(), None)
        reports = [build_report(period, day, account) for period in PERIODS]
        return super().get_context_data(form=form, reports=reports, **kwargs)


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
