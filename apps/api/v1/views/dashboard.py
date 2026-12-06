from decimal import ROUND_HALF_UP, Decimal

from django.db.models import Sum
from django.utils import timezone

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.utils import get_expense_projection, get_next_month_commitment
from apps.expenses.models import Expense
from apps.income.models import Income
from apps.recurring.models import RecurringExpense
from apps.reports.insights import build_monthly_insights
from apps.savings.models import MovementType, Saving, SavingMovement, SavingStatus
from apps.savings.services import deposits_in_ars, get_or_create_rollover_suggestion


@extend_schema(tags=["dashboard"], responses={(200, "application/json"): OpenApiTypes.OBJECT})
class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        today = timezone.localdate()

        try:
            month = int(request.query_params.get("month", today.month))
            year = int(request.query_params.get("year", today.year))
        except (ValueError, TypeError):
            month, year = today.month, today.year

        month = max(1, min(month, 12))
        year = max(2020, year)

        total_expenses = Expense.objects.filter(
            user=user, date__month=month, date__year=year
        ).aggregate(total=Sum("amount_ars"))["total"] or Decimal("0")

        total_income = Income.objects.filter(
            user=user, date__month=month, date__year=year
        ).aggregate(total=Sum("amount_ars"))["total"] or Decimal("0")

        savings_deposits_total = deposits_in_ars(
            SavingMovement.objects.filter(
                saving__user=user,
                type=MovementType.DEPOSIT,
                date__month=month,
                date__year=year,
            )
        )[()]

        # Igual que la web: lo depositado en metas ya no está disponible para gastar.
        balance = total_income - total_expenses - savings_deposits_total

        expenses_by_category = list(
            Expense.objects.filter(user=user, date__month=month, date__year=year)
            .values("category__id", "category__name", "category__color", "category__icon")
            .annotate(total=Sum("amount_ars"))
            .order_by("-total")
        )

        income_by_category = list(
            Income.objects.filter(user=user, date__month=month, date__year=year)
            .values("category__id", "category__name", "category__color", "category__icon")
            .annotate(total=Sum("amount_ars"))
            .order_by("-total")
        )

        savings = Saving.objects.filter(user=user, status=SavingStatus.ACTIVE).values(
            "id", "name", "target_amount", "current_amount", "currency"
        )
        savings_progress = [
            {
                **s,
                "progress_percentage": round(
                    float(s["current_amount"]) / float(s["target_amount"]) * 100, 1
                )
                if s["target_amount"] > 0
                else 0,
            }
            for s in savings
        ]

        all_recurring = list(
            RecurringExpense.objects.filter(user=user, is_active=True).select_related("category")
        )
        total_recurring = len(all_recurring)

        def _days_until_due(rec, ref_month, ref_year, ref_today):
            import calendar

            last_day = calendar.monthrange(ref_year, ref_month)[1]
            due = min(rec.due_day, last_day)
            return due - ref_today.day

        pending_recurring = sorted(
            [
                {
                    "id": rec.pk,
                    "name": rec.name,
                    "due_day": rec.due_day,
                    "status": rec.status_for(month, year),
                    "last_amount": str(rec.last_expense.amount_ars) if rec.last_expense else None,
                    "days_until_due": _days_until_due(rec, month, year, today)
                    if (year == today.year and month == today.month)
                    else None,
                }
                for rec in all_recurring
                if rec.status_for(month, year) in ("pending", "overdue")
            ],
            key=lambda r: r["days_until_due"] if r["days_until_due"] is not None else 999,
        )

        recent_expenses = list(
            Expense.objects.filter(user=user)
            .select_related("category")
            .order_by("-date", "-created_at")
            .values(
                "id",
                "date",
                "description",
                "amount_ars",
                "category__name",
                "category__color",
                "category__icon",
            )[:5]
        )
        recent_income = list(
            Income.objects.filter(user=user)
            .select_related("category")
            .order_by("-date", "-created_at")
            .values(
                "id",
                "date",
                "description",
                "amount_ars",
                "category__name",
                "category__color",
                "category__icon",
            )[:5]
        )

        projection = get_expense_projection(user, month, year)
        projected_expense = projection["projected_expense"]
        projected_balance = projection["projected_balance"]
        if projected_balance is not None:
            projected_balance = (projected_balance - savings_deposits_total).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP
            )
        is_current_period = month == today.month and year == today.year

        # Comprometido del mes siguiente (solo período actual)
        next_month_commitment_available = False
        next_month_name = None
        next_month_committed_total = None
        next_month_expected_total = None
        next_month_free_balance = None
        next_month_committed_items = []
        next_month_committed_unestimated = []

        if is_current_period:
            next_month, next_year = (1, year + 1) if month == 12 else (month + 1, year)
            commitment = get_next_month_commitment(user, next_month, next_year)
            next_month_commitment_available = commitment["next_month_commitment_available"]
            next_month_name = commitment["next_month_name"]
            next_month_committed_total = commitment["next_month_committed_total"]
            next_month_expected_total = commitment["next_month_expected_total"]
            next_month_free_balance = commitment["next_month_free_balance"]
            next_month_committed_items = [
                {"id": item["rec"].pk, "name": item["rec"].name, "amount": str(item["amount"])}
                for item in commitment["next_month_committed_items"]
            ]
            next_month_committed_unestimated = [
                {"id": rec.pk, "name": rec.name}
                for rec in commitment["next_month_committed_unestimated"]
            ]

        # Sugerencia de traslado de sobrante del período anterior (DT-067, solo período actual real)
        rollover_suggestion = None
        if is_current_period:
            start_day = getattr(user, "financial_month_start_day", 1)
            suggestion = get_or_create_rollover_suggestion(user, month, year, start_day)
            if suggestion is not None and suggestion.is_pending:
                rollover_suggestion = {
                    "id": suggestion.pk,
                    "amount": str(suggestion.amount),
                    "period_start": suggestion.period_start.isoformat(),
                    "period_end": suggestion.period_end.isoformat(),
                }

        monthly_insights = build_monthly_insights(user, month, year, today)
        insights = None
        if monthly_insights is not None:
            insights = {
                "month": monthly_insights.month,
                "year": monthly_insights.year,
                "label": monthly_insights.label,
                "items": [
                    {
                        "kind": item.kind,
                        "tone": item.tone,
                        "text": item.text,
                        "masked_text": item.masked_text,
                    }
                    for item in monthly_insights.items
                ],
            }

        return Response(
            {
                "month": month,
                "year": year,
                "total_expenses": str(total_expenses),
                "total_income": str(total_income),
                "balance": str(balance),
                "savings_deposits_total": str(savings_deposits_total),
                "expenses_by_category": [
                    {
                        "category_id": e["category__id"],
                        "category_name": e["category__name"],
                        "category_color": e["category__color"],
                        "category_icon": e["category__icon"],
                        "total": str(e["total"]),
                    }
                    for e in expenses_by_category
                ],
                "income_by_category": [
                    {
                        "category_id": e["category__id"],
                        "category_name": e["category__name"],
                        "category_color": e["category__color"],
                        "category_icon": e["category__icon"],
                        "total": str(e["total"]),
                    }
                    for e in income_by_category
                ],
                "savings_progress": savings_progress,
                "total_recurring": total_recurring,
                "pending_recurring": pending_recurring,
                "recent_transactions": {
                    "expenses": recent_expenses,
                    "income": recent_income,
                },
                "projection_available": projection["projection_available"],
                "projected_expense": str(projected_expense)
                if projected_expense is not None
                else None,
                "projected_balance": str(projected_balance)
                if projected_balance is not None
                else None,
                "next_month_commitment_available": next_month_commitment_available,
                "next_month_name": next_month_name,
                "next_month_committed_total": str(next_month_committed_total)
                if next_month_committed_total is not None
                else None,
                "next_month_expected_total": str(next_month_expected_total)
                if next_month_expected_total is not None
                else None,
                "next_month_free_balance": str(next_month_free_balance)
                if next_month_free_balance is not None
                else None,
                "next_month_committed_items": next_month_committed_items,
                "next_month_committed_unestimated": next_month_committed_unestimated,
                "rollover_suggestion": rollover_suggestion,
                "insights": insights,
            }
        )
