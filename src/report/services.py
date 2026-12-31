import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from io import BytesIO
from xml.sax.saxutils import escape

from django.db.models import Sum
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from core.templatetags.pettycash import rupiah
from pettycash_account.models import PettyCashAccount
from transaction.models import PettyCashTransaction

PERIODS = ("weekly", "monthly")


@dataclass
class Report:
    period: str
    start: date
    end: date
    account: PettyCashAccount | None
    transactions: list[PettyCashTransaction]
    income_total: int
    expense_total: int
    opening_balance: int

    @property
    def closing_balance(self) -> int:
        return self.opening_balance + self.income_total - self.expense_total

    @property
    def account_name(self) -> str:
        return self.account.name if self.account else "All accounts"

    @property
    def period_label(self) -> str:
        return f"{self.start:%d %b %Y} - {self.end:%d %b %Y}"


def period_bounds(period: str, day: date) -> tuple[date, date]:
    if period == "weekly":
        start = day - timedelta(days=day.weekday())
        return start, start + timedelta(days=6)
    return day.replace(day=1), day.replace(day=calendar.monthrange(day.year, day.month)[1])


def build_report(period: str, day: date, account: PettyCashAccount | None) -> Report:
    start, end = period_bounds(period, day)
    queryset = (
        PettyCashTransaction.objects.filter(date__range=(start, end))
        .select_related("account", "category", "user", "location")
        .order_by("date", "id")
    )
    if account:
        queryset = queryset.filter(account=account)
        opening = account.balance
    else:
        opening = PettyCashAccount.objects.aggregate(total=Sum("balance"))["total"] or 0

    transactions = list(queryset)
    totals = {kind: 0 for kind in PettyCashTransaction.Type.values}
    for item in transactions:
        totals[item.type] += item.amount
    return Report(
        period=period,
        start=start,
        end=end,
        account=account,
        transactions=transactions,
        income_total=totals["income"],
        expense_total=totals["expense"],
        opening_balance=opening,
    )


def render_pdf(report: Report) -> bytes:
    styles = getSampleStyleSheet()
    cell = styles["BodyText"]
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=landscape(A4), title="PettyCash Report")

    rows = [["Date", "Amount", "Description", "Type", "Account", "Category", "User", "Location"]]
    for item in report.transactions:
        rows.append(
            [
                f"{item.date:%Y-%m-%d}",
                rupiah(item.amount),
                Paragraph(escape(item.description), cell),
                item.get_type_display(),
                Paragraph(escape(item.account.name), cell),
                Paragraph(escape(item.category.name), cell),
                Paragraph(escape(item.user.username), cell),
                Paragraph(escape(item.location.site), cell),
            ]
        )
    summary = [
        ["Total transactions", str(len(report.transactions))],
        ["Total income", rupiah(report.income_total)],
        ["Total expense", rupiah(report.expense_total)],
        ["Opening balance", rupiah(report.opening_balance)],
        ["Closing balance", rupiah(report.closing_balance)],
    ]
    grid = TableStyle(
        [
            ("GRID", (0, 0), (-1, -1), 0.25, colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]
    )
    document.build(
        [
            Paragraph("PettyCash Report", styles["Title"]),
            Paragraph(f"Account: {escape(report.account_name)}", cell),
            Paragraph(f"Period: {report.period_label}", cell),
            Spacer(1, 12),
            Table(rows, colWidths=[65, 80, 160, 55, 95, 95, 75, 75], repeatRows=1, style=grid),
            Spacer(1, 12),
            Table(summary, colWidths=[120, 100], style=grid, hAlign="LEFT"),
        ]
    )
    return buffer.getvalue()
