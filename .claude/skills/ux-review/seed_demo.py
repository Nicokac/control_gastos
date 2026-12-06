# Datos de ejemplo para revisiones de UX. Correr sobre una base recién migrada con ux_settings.
# Crea dos cuentas: "demo" (dos meses de uso) y "nuevo" (cuenta recién creada, sin datos).
from datetime import date, datetime, time, timedelta
from decimal import Decimal as D
from zoneinfo import ZoneInfo

from django.core.management import call_command
from django.utils import timezone

from apps.categories.models import Category, CategoryRule
from apps.expenses.models import Expense
from apps.income.models import Income
from apps.notifications.models import Notification
from apps.recurring.models import RecurringExpense
from apps.recurring_income.models import RecurringIncome
from apps.savings.models import RolloverSuggestion, Saving
from apps.shared_expenses.models import HouseholdMember, SharedExpense
from apps.users.models import User

PASSWORD = "DemoUx2026!"  # pragma: allowlist secret  (solo base local de UX)
AR = ZoneInfo("America/Argentina/Buenos_Aires")

if User.objects.filter(username__in=["demo", "nuevo"]).exists():
    raise SystemExit("La base ya tiene datos de ejemplo: borrala y migrá de nuevo (Paso 2).")

call_command("seed_categories", verbosity=0)

nuevo = User.objects.create_user(username="nuevo", email="nuevo@example.com", password=PASSWORD)
nuevo.first_name = "Lucas"
nuevo.email_verified = True
nuevo.save()

u = User.objects.create_user(username="demo", email="demo@example.com", password=PASSWORD)
u.first_name = "Sofía"
u.email_verified = True
u.has_seen_tour = True
u.daily_reminder_enabled = True
u.save()


def group(name, t="EXPENSE"):
    return Category.objects.get(is_system=True, parent=None, type=t, name=name)


def sub(parent, name, icon, color, limit=None):
    return Category.objects.create(
        user=u,
        parent=parent,
        type=parent.type,
        name=name,
        icon=icon,
        color=color,
        monthly_alert_threshold=limit,
    )


ali, tra, viv, ser, sal, ent = (
    group(n)
    for n in ["Alimentación", "Transporte", "Vivienda", "Servicios", "Salud", "Entretenimiento"]
)
c = {
    "super": sub(ali, "Supermercado", "bi-basket", "#28a745", D("250000")),
    "resto": sub(ali, "Café / Restó", "bi-cup-hot", "#fd7e14", D("60000")),
    "nafta": sub(tra, "Combustible", "bi-fuel-pump", "#0dcaf0", D("90000")),
    "sube": sub(tra, "Transporte público", "bi-bus-front", "#0d6efd"),
    "alq": sub(viv, "Alquiler", "bi-house", "#6c757d"),
    "luz": sub(ser, "Luz y gas", "bi-lightning", "#ffc107"),
    "inet": sub(ser, "Internet y celular", "bi-wifi", "#20c997"),
    "farm": sub(sal, "Farmacia", "bi-capsule", "#dc3545"),
    "gym": sub(sal, "Gimnasio", "bi-heart-pulse", "#d63384"),
    "stream": sub(ent, "Streaming", "bi-play-btn", "#6610f2", D("30000")),
}
sueldo = sub(group("Sueldo", "INCOME"), "Sueldo", "bi-briefcase", "#28a745")
free = sub(group("Freelance", "INCOME"), "Proyectos", "bi-laptop", "#0d6efd")

for pattern, key in [
    ("verduleria", "super"),
    ("coto", "super"),
    ("super", "super"),
    ("ypf", "nafta"),
    ("nafta", "nafta"),
    ("farmacia", "farm"),
    ("cafe", "resto"),
]:
    CategoryRule.objects.create(user=u, pattern=pattern, category=c[key])

rec = {
    "alq": RecurringExpense.objects.create(
        user=u, name="Alquiler", category=c["alq"], due_day=10, estimated_amount=D("420000")
    ),
    "gym": RecurringExpense.objects.create(
        user=u, name="Gimnasio", category=c["gym"], due_day=5, estimated_amount=D("38000")
    ),
    "inet": RecurringExpense.objects.create(
        user=u,
        name="Internet",
        category=c["inet"],
        due_day=15,
        estimated_amount=D("32000"),
        is_auto_debit=True,
    ),
    "stream": RecurringExpense.objects.create(
        user=u,
        name="Netflix",
        category=c["stream"],
        due_day=18,
        estimated_amount=D("14000"),
        is_auto_debit=True,
    ),
    "luz": RecurringExpense.objects.create(
        user=u, name="Luz", category=c["luz"], due_day=20, estimated_amount=D("45000")
    ),
}
rec_sueldo = RecurringIncome.objects.create(user=u, name="Sueldo", category=sueldo, expected_day=1)


def exp(d, cat, desc, amount, recurring=None):
    return Expense.objects.create(
        user=u,
        date=d,
        category=c[cat],
        description=desc,
        amount=D(amount),
        currency="ARS",
        exchange_rate=D("1"),
        recurring=rec.get(recurring) if recurring else None,
    )


def inc(d, cat, desc, amount, currency="ARS", rate="1", recurring=None):
    return Income.objects.create(
        user=u,
        date=d,
        category=cat,
        description=desc,
        amount=D(amount),
        currency=currency,
        exchange_rate=D(rate),
        recurring=recurring,
    )


today = timezone.localdate()
m0 = today.replace(day=1)
m1 = (m0 - timedelta(days=1)).replace(day=1)

inc(m1, sueldo, "Sueldo", "1450000", recurring=rec_sueldo)
inc(m1 + timedelta(days=17), free, "Diseño web", "280000")
for r in [
    (2, "super", "Coto", "86450"),
    (3, "resto", "Café con amigos", "14800"),
    (5, "gym", "Cuota gimnasio", "38000", "gym"),
    (7, "nafta", "YPF", "62000"),
    (9, "super", "Día", "41200"),
    (10, "alq", "Alquiler", "420000", "alq"),
    (12, "farm", "Farmacity", "23900"),
    (14, "resto", "Cena aniversario", "58600"),
    (15, "inet", "Internet", "32000", "inet"),
    (16, "super", "Carrefour", "112300"),
    (18, "stream", "Netflix", "14000", "stream"),
    (20, "luz", "Edenor", "47800", "luz"),
    (21, "sube", "Carga SUBE", "15000"),
    (23, "nafta", "Shell", "58000"),
    (25, "super", "Verdulería", "18700"),
    (27, "resto", "Almuerzo", "16500"),
    (28, "super", "Coto", "73400"),
]:
    exp(m1 + timedelta(days=r[0] - 1), r[1], r[2], r[3], r[4] if len(r) > 4 else None)

inc(m0, sueldo, "Sueldo", "1520000", recurring=rec_sueldo)
if today.day >= 3:
    inc(m0 + timedelta(days=2), free, "Proyecto landing", "150", currency="USD", rate="1180")
for r in [
    (1, "super", "Coto", "94300"),
    (2, "resto", "Café", "6800"),
    (2, "sube", "Carga SUBE", "15000"),
    (3, "nafta", "YPF", "64500"),
    (3, "farm", "Farmacity", "18400"),
    (4, "super", "Verdulería", "21600"),
    (5, "gym", "Cuota gimnasio", "38000", "gym"),
    (5, "resto", "Pizza con amigos", "27300"),
    (6, "super", "Día", "38900"),
]:
    if r[0] <= today.day:
        exp(m0 + timedelta(days=r[0] - 1), r[1], r[2], r[3], r[4] if len(r) > 4 else None)

vac = Saving.objects.create(
    user=u,
    name="Vacaciones en Bariloche",
    target_amount=D("1200000"),
    target_date=date(today.year + 1, 7, 15),
    icon="bi-airplane",
    color="#0d6efd",
)
for amount, desc in [
    ("250000", "Ahorro de octubre"),
    ("200000", "Ahorro de noviembre"),
    ("120000", "Aguinaldo"),
]:
    vac.add_deposit(D(amount), desc)
fondo = Saving.objects.create(
    user=u,
    name="Fondo de emergencia",
    target_amount=D("2000000"),
    icon="bi-shield-check",
    color="#28a745",
)
for amount in ["400000", "300000", "250000"]:
    fondo.add_deposit(D(amount))
notebook = Saving.objects.create(
    user=u,
    name="Notebook nueva",
    target_amount=D("1800"),
    currency="USD",
    icon="bi-laptop",
    color="#6610f2",
)
notebook.add_deposit(D("650"))

martin = HouseholdMember.objects.create(user=u, name="Martín")
HouseholdMember.objects.create(user=u, name="Caro")
for d, desc, cat, amount, who in [
    (1, "Compra grande del mes", "super", "126400", None),
    (2, "Expensas", "alq", "98000", martin),
    (3, "Delivery viernes", "resto", "24600", martin),
    (4, "Limpieza", "super", "18900", None),
    (5, "Luz y gas", "luz", "52300", martin),
]:
    if d <= today.day:
        SharedExpense.objects.create(
            user=u,
            date=m0 + timedelta(days=d - 1),
            description=desc,
            category=c[cat],
            amount=D(amount),
            currency="ARS",
            exchange_rate=D("1"),
            paid_by=who,
        )

now = timezone.now()
for created_at, kind, title, body in [
    (
        datetime.combine(today, time(22, 0), tzinfo=AR),
        "daily_reminder",
        "¿Cargaste tus gastos de hoy?",
        "Todavía no registraste ningún gasto hoy. Cargalo en un toque antes de que se te olvide.",
    ),
    (
        now - timedelta(hours=20),
        "recurring_reminder",
        "Vence Alquiler en 4 días",
        "Alquiler vence el 10. Monto estimado: $ 420.000.",
    ),
    (
        now - timedelta(hours=26),
        "category_threshold",
        "Café / Restó llegó al 80% del límite",
        "Llevás $ 48.000 de $ 60.000 este mes.",
    ),
    (
        now - timedelta(days=2),
        "weekly_summary",
        "Tu semana en números",
        "Gastaste $ 182.400 en 9 movimientos. Lo que más pesó: Supermercado.",
    ),
    (
        now - timedelta(days=6),
        "period_start",
        "Empezó tu nuevo período",
        "En el mes anterior ahorraste $ 280.000. ¡Buen mes!",
    ),
]:
    n = Notification.objects.create(user=u, type=kind, title=title, body=body)
    Notification.objects.filter(pk=n.pk).update(created_at=created_at)

# La sugerencia de sobrante se genera al abrir el inicio; si existe, se descarta para no tapar el resto.
for suggestion in RolloverSuggestion.objects.filter(user=u):
    suggestion.mark_dismissed()

print(f"ok: demo con {Expense.objects.filter(user=u).count()} gastos; nuevo sin datos")
