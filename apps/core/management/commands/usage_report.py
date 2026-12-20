"""
Muestra cuántas personas usan la app, sin datos personales. Solo lectura.
Uso: python manage.py usage_report [--days 30] [--launch 2026-11-13]
Contra producción: ver docs/OPERACION.md, "Tareas de administración sin Shell".
"""

from collections import defaultdict
from datetime import date, timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from django.db.models import Q
from django.utils import timezone

from apps.expenses.models import Expense
from apps.income.models import Income
from apps.notifications.models import DeviceToken
from apps.savings.models import SavingMovement
from apps.shared_expenses.models import SharedExpense
from apps.users.models import User

# Primera versión pública en Google Play. Las altas anteriores son casi todas de testers contratados.
PUBLIC_LAUNCH = date(2026, 11, 13)

INTERNAL_ACCOUNTS = (
    Q(is_staff=True)
    | Q(is_superuser=True)
    | Q(email__iendswith="@mailinator.com")
    | Q(email__iendswith="@controldegastos.ar")
)

ACTIVITY_SOURCES = [
    (Expense, "user_id"),
    (Income, "user_id"),
    (SharedExpense, "user_id"),
    (SavingMovement, "saving__user_id"),
]


class Command(BaseCommand):
    help = "Muestra cuántas personas usan la app, sin datos personales (solo lectura)"

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=30, help="Ventana de actividad en días")
        parser.add_argument(
            "--launch",
            type=date.fromisoformat,
            default=PUBLIC_LAUNCH,
            help="Fecha que separa la prueba cerrada del público (AAAA-MM-DD)",
        )

    def handle(self, *args, **options):
        days, launch = options["days"], options["launch"]
        if days < 1:
            raise CommandError("--days tiene que ser 1 o más")

        now = timezone.now()
        since, last_week = now - timedelta(days=days), now - timedelta(days=7)

        users = list(User.objects.exclude(INTERNAL_ACCOUNTS).values_list("id", "date_joined"))
        with_app = set(DeviceToken.objects.values_list("user_id", flat=True))

        last_activity, active_days = {}, defaultdict(set)
        for model, user_field in ACTIVITY_SOURCES:
            for user_id, created_at in model.objects.order_by().values_list(
                user_field, "created_at"
            ):
                last_activity[user_id] = max(created_at, last_activity.get(user_id, created_at))
                active_days[user_id].add(timezone.localdate(created_at))

        def active_since(user_id, limit):
            return user_id in last_activity and last_activity[user_id] >= limit

        rows = [
            ("Cuentas registradas", lambda pk, joined: True),
            ("Registraron un celular con la app", lambda pk, joined: pk in with_app),
            ("Cargaron algo alguna vez", lambda pk, joined: pk in last_activity),
            ("Cargaron en 3 días distintos o más", lambda pk, joined: len(active_days[pk]) >= 3),
            (f"Activas en los últimos {days} días", lambda pk, joined: active_since(pk, since)),
            ("Activas en los últimos 7 días", lambda pk, joined: active_since(pk, last_week)),
            (f"Altas en los últimos {days} días", lambda pk, joined: joined >= since),
        ]

        self.stdout.write(f"Uso de Control de Gastos al {timezone.localdate(now):%d/%m/%Y}")
        if connection.vendor == "sqlite":
            self.stdout.write("ATENCIÓN: base local (SQLite), no son datos de producción")
        self.stdout.write(f"\n{'':<38}{'Total':>8}{'Antes':>8}{'Desde':>8}")
        for label, matches in rows:
            counted = [joined for pk, joined in users if matches(pk, joined)]
            public = sum(timezone.localdate(joined) >= launch for joined in counted)
            self.stdout.write(f"{label:<38}{len(counted):>8}{len(counted) - public:>8}{public:>8}")

        excluded = User.objects.filter(INTERNAL_ACCOUNTS).count()
        self.stdout.write(
            f"\nAntes / Desde: altas antes o desde el lanzamiento público ({launch:%d/%m/%Y})."
            "\nAntes incluye a los testers de la prueba cerrada."
            "\nActiva: cargó un gasto, ingreso, gasto compartido o movimiento de ahorro."
            f"\nCuentas internas excluidas: {excluded}."
        )
