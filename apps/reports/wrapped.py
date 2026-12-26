"""Tu año: resumen anual con formato de historias, al estilo de los "wrapped" de fin de año."""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Count, Sum

from apps.core.utils import get_month_name
from apps.expenses.models import Expense
from apps.income.models import Income
from apps.savings.models import MovementType, SavingMovement
from apps.savings.services import deposits_in_ars

# Con menos gastos el resumen queda vacío; no se ofrece ni se envía.
MIN_EXPENSES = 5
TOP_CATEGORIES = 5
WEEKDAYS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


@dataclass
class CategoryStat:
    name: str
    group: str
    color: str
    icon: str
    total: Decimal
    share: int


@dataclass
class Persona:
    title: str
    text: str
    icon: str


@dataclass
class YearWrapped:
    year: int
    expense_count: int = 0
    income_count: int = 0
    active_days: int = 0
    longest_streak: int = 0
    category_count: int = 0
    total_expense: Decimal = Decimal("0")
    total_income: Decimal = Decimal("0")
    total_savings: Decimal = Decimal("0")
    top_categories: list[CategoryStat] = field(default_factory=list)
    busiest_weekday: str = ""
    top_month: str = ""
    top_month_total: Decimal = Decimal("0")
    calm_month: str = ""
    calm_month_total: Decimal = Decimal("0")
    biggest_description: str = ""
    biggest_amount: Decimal = Decimal("0")
    biggest_date: date | None = None
    persona: Persona | None = None

    @property
    def ready(self) -> bool:
        return self.expense_count >= MIN_EXPENSES

    @property
    def balance(self) -> Decimal:
        return self.total_income - self.total_expense - self.total_savings

    @property
    def balance_abs(self) -> Decimal:
        return abs(self.balance)

    @property
    def savings_rate(self) -> int:
        if self.total_income <= 0:
            return 0
        return round(self.total_savings * 100 / self.total_income)


def _longest_streak(days: list[date]) -> int:
    best = current = 0
    previous = None
    for day in days:
        current = current + 1 if previous and day - previous == timedelta(days=1) else 1
        best = max(best, current)
        previous = day
    return best


def _persona(wrapped: YearWrapped) -> Persona:
    if wrapped.savings_rate >= 15:
        return Persona(
            "Ahorrista",
            f"Guardaste el {wrapped.savings_rate}% de lo que ingresó en el año.",
            "bi-piggy-bank",
        )
    if wrapped.longest_streak >= 14 or wrapped.active_days >= 150:
        return Persona(
            "Constante",
            f"Cargaste gastos {wrapped.active_days} días y llegaste a "
            f"{wrapped.longest_streak} días seguidos.",
            "bi-calendar-check",
        )
    if wrapped.category_count >= 12:
        return Persona(
            "Explorador",
            f"Repartiste tus gastos en {wrapped.category_count} categorías distintas.",
            "bi-compass",
        )
    top = wrapped.top_categories[0] if wrapped.top_categories else None
    if top and top.share >= 40:
        return Persona(
            f"Fiel a {top.name}",
            f"El {top.share}% de lo que gastaste fue en {top.name}.",
            "bi-heart",
        )
    return Persona(
        "En marcha",
        "Empezaste a ordenar tus cuentas, y eso es lo más difícil.",
        "bi-rocket-takeoff",
    )


def build_year_wrapped(user, year: int) -> YearWrapped:
    wrapped = YearWrapped(year=year)
    rows = list(
        Expense.objects.filter(user=user, date__year=year).values_list(
            "date",
            "amount_ars",
            "description",
            "category__name",
            "category__color",
            "category__icon",
            "category__parent__name",
        )
    )
    if rows:
        by_category: dict[str, dict] = {}
        by_month: dict[int, Decimal] = defaultdict(Decimal)
        by_weekday: dict[int, Decimal] = defaultdict(Decimal)
        biggest = None
        for day, amount, description, name, color, icon, group in rows:
            wrapped.total_expense += amount
            by_month[day.month] += amount
            by_weekday[day.weekday()] += amount
            stat = by_category.setdefault(
                name,
                {"group": group or "", "color": color, "icon": icon, "total": Decimal("0")},
            )
            stat["total"] += amount
            if (
                biggest is None
                or amount > biggest[1]
                or (amount == biggest[1] and day < biggest[0])
            ):
                biggest = (day, amount, description)

        days = sorted({row[0] for row in rows})
        wrapped.expense_count = len(rows)
        wrapped.active_days = len(days)
        wrapped.longest_streak = _longest_streak(days)
        wrapped.category_count = len(by_category)

        ranked = sorted(by_category.items(), key=lambda item: (-item[1]["total"], item[0]))
        wrapped.top_categories = [
            CategoryStat(
                name=name,
                group=stat["group"],
                color=stat["color"] or "#6c757d",
                icon=stat["icon"] or "bi-tag",
                total=stat["total"],
                share=round(stat["total"] * 100 / wrapped.total_expense)
                if wrapped.total_expense
                else 0,
            )
            for name, stat in ranked[:TOP_CATEGORIES]
        ]

        weekday = max(by_weekday, key=lambda d: (by_weekday[d], -d))
        wrapped.busiest_weekday = WEEKDAYS[weekday]
        top_month = max(by_month, key=lambda m: (by_month[m], -m))
        wrapped.top_month = get_month_name(top_month)
        wrapped.top_month_total = by_month[top_month]
        if len(by_month) >= 2:
            calm_month = min(by_month, key=lambda m: (by_month[m], m))
            wrapped.calm_month = get_month_name(calm_month)
            wrapped.calm_month_total = by_month[calm_month]
        wrapped.biggest_date, wrapped.biggest_amount, wrapped.biggest_description = biggest

    income = Income.objects.filter(user=user, date__year=year).aggregate(
        total=Sum("amount_ars"), count=Count("id")
    )
    wrapped.total_income = income["total"] or Decimal("0")
    wrapped.income_count = income["count"]
    wrapped.total_savings = sum(
        deposits_in_ars(
            SavingMovement.objects.filter(
                saving__user=user, type=MovementType.DEPOSIT, date__year=year
            )
        ).values(),
        Decimal("0"),
    )
    wrapped.persona = _persona(wrapped)
    return wrapped


def default_year(today: date) -> int:
    """En diciembre se muestra el año en curso; el resto del año, el último cerrado."""
    return today.year if today.month == 12 else today.year - 1


def season_year(today: date) -> int | None:
    """Año que se promociona en el tablero: del 20/12 al 31/1."""
    if today.month == 12 and today.day >= 20:
        return today.year
    if today.month == 1:
        return today.year - 1
    return None


def has_enough_data(user, year: int) -> bool:
    return Expense.objects.filter(user=user, date__year=year).count() >= MIN_EXPENSES
