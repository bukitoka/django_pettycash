import calendar

from django.db.models import Sum

from pettycash_account.models import PettyCashAccount
from transaction.models import PettyCashTransaction

INCOME = PettyCashTransaction.Type.INCOME
EXPENSE = PettyCashTransaction.Type.EXPENSE


def total_balance() -> int:
    return PettyCashAccount.objects.aggregate(total=Sum("balance"))["total"] or 0


def yearly_summary(year: int) -> dict:
    totals = dict(
        PettyCashTransaction.objects.filter(date__year=year)
        .values_list("type")
        .annotate(total=Sum("amount"))
        .order_by()
    )
    income = totals.get(INCOME, 0)
    expense = totals.get(EXPENSE, 0)
    closing = total_balance()
    return {
        "total_income": income,
        "total_expense": expense,
        "opening_balance": closing - income + expense,
        "closing_balance": closing,
    }


def monthly_series(year: int) -> dict:
    rows = (
        PettyCashTransaction.objects.filter(date__year=year)
        .values_list("date__month", "type")
        .annotate(total=Sum("amount"))
        .order_by()
    )
    totals = {(month, kind): total for month, kind, total in rows}
    return {
        "labels": [calendar.month_abbr[month] for month in range(1, 13)],
        "income": [totals.get((month, INCOME), 0) for month in range(1, 13)],
        "expense": [totals.get((month, EXPENSE), 0) for month in range(1, 13)],
    }


def expense_by(year: int, field: str) -> dict:
    rows = (
        PettyCashTransaction.objects.filter(date__year=year, type=EXPENSE)
        .values_list(field)
        .annotate(total=Sum("amount"))
        .order_by(field)
    )
    return {"labels": [label for label, _ in rows], "data": [total for _, total in rows]}
