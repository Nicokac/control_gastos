from datetime import datetime, timedelta
from io import StringIO

from django.core.management import CommandError, call_command
from django.utils import timezone

import pytest

from apps.notifications.models import DeviceToken
from apps.shared_expenses.models import SharedExpense
from apps.users.models import User


def _report(*args):
    """Devuelve {etiqueta: (total, antes, desde)} y la salida completa."""
    out = StringIO()
    call_command("usage_report", *args, stdout=out)
    rows = {}
    for line in out.getvalue().splitlines():
        parts = line.rsplit(maxsplit=3)
        if len(parts) == 4 and all(p.isdigit() for p in parts[1:]):
            rows[parts[0].strip()] = tuple(int(p) for p in parts[1:])
    return rows, out.getvalue()


def _local(year, month, day, hour=12):
    return timezone.make_aware(datetime(year, month, day, hour))


def _join(user, moment):
    User.objects.filter(pk=user.pk).update(date_joined=moment)


def _age(obj, **delta):
    type(obj).objects.filter(pk=obj.pk).update(created_at=timezone.now() - timedelta(**delta))


@pytest.mark.django_db
class TestUsageReport:
    def test_sin_usuarios_muestra_ceros(self):
        rows, _ = _report()

        assert len(rows) == 7
        assert set(rows.values()) == {(0, 0, 0)}

    def test_separa_altas_por_fecha_de_lanzamiento_en_hora_argentina(self, user, other_user):
        # 23 h del día anterior en Argentina ya es el día del lanzamiento en UTC.
        _join(user, _local(2026, 11, 12, hour=23))
        _join(other_user, _local(2026, 11, 13, hour=0))

        rows, _ = _report()

        assert rows["Cuentas registradas"] == (2, 1, 1)

    def test_launch_cambia_el_corte(self, user):
        _join(user, _local(2026, 10, 18))

        rows, _ = _report("--launch", "2026-10-18")

        assert rows["Cuentas registradas"] == (1, 0, 1)

    def test_excluye_cuentas_internas(
        self, user, admin_user, expense_factory, system_expense_category
    ):
        for email in ("qa@mailinator.com", "Revision@ControlDeGastos.ar"):
            internal = User.objects.create_user(username=email, email=email, password="x")
            expense_factory(internal, system_expense_category)

        rows, output = _report()

        assert rows["Cuentas registradas"][0] == 1
        assert rows["Cargaron algo alguna vez"][0] == 0
        assert "Cuentas internas excluidas: 3." in output

    def test_actividad_segun_la_ventana(self, user, expense, other_user, saving_factory):
        _age(expense, days=10)

        rows, _ = _report()
        assert rows["Cargaron algo alguna vez"][0] == 1
        assert rows["Activas en los últimos 30 días"][0] == 1
        assert rows["Activas en los últimos 7 días"][0] == 0

        rows, _ = _report("--days", "5")
        assert rows["Activas en los últimos 5 días"][0] == 0

    def test_usa_la_actividad_mas_reciente(self, user, expense, income):
        _age(expense, days=60)
        _age(income, days=1)

        rows, _ = _report()

        assert rows["Activas en los últimos 7 días"][0] == 1

    def test_cuenta_compartidos_y_ahorros(
        self, user, other_user, system_expense_category, saving_factory, saving_movement_factory
    ):
        SharedExpense.objects.create(
            user=user,
            date=timezone.localdate(),
            description="Super",
            category=system_expense_category,
            amount=100,
        )
        saving_movement_factory(saving_factory(other_user))

        rows, _ = _report()

        assert rows["Activas en los últimos 7 días"][0] == 2

    def test_tres_dias_distintos(self, user, other_user, system_expense_category, expense_factory):
        for days in (1, 2, 3):
            _age(expense_factory(user, system_expense_category), days=days)
            expense_factory(other_user, system_expense_category)

        rows, _ = _report()

        assert rows["Cargaron en 3 días distintos o más"][0] == 1

    def test_varios_celulares_cuentan_una_persona(self, user):
        for token in ("a", "b"):
            DeviceToken.objects.create(user=user, token=token)

        rows, _ = _report()

        assert rows["Registraron un celular con la app"][0] == 1

    def test_no_muestra_datos_personales(self, user, expense):
        _, output = _report()

        assert user.email not in output
        assert user.username not in output

    def test_avisa_si_la_base_es_local(self):
        assert "no son datos de producción" in _report()[1]

    def test_rechaza_dias_invalidos(self):
        with pytest.raises(CommandError, match="--days"):
            _report("--days", "0")

    def test_consultas_constantes(self, user, expense, income, django_assert_max_num_queries):
        with django_assert_max_num_queries(7):
            _report()
