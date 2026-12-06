import datetime
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

import pytest

from apps.core.constants import Currency
from apps.savings.models import Saving, SavingMovement

TODAY = datetime.date(2026, 5, 10)


@pytest.fixture
def frozen_today(monkeypatch):
    monkeypatch.setattr(timezone, "localdate", lambda: TODAY)
    return TODAY


@pytest.fixture
def usd_rate(monkeypatch):
    monkeypatch.setattr("apps.savings.services.get_official_usd_rate", lambda: Decimal("1000"))


@pytest.fixture
def goals(user):
    pesos = Saving.objects.create(user=user, name="Viaje", target_amount=Decimal("100000"))
    dolares = Saving.objects.create(
        user=user, name="Notebook", target_amount=Decimal("1000"), currency=Currency.USD
    )
    pesos.add_deposit(Decimal("40000"))
    dolares.add_deposit(Decimal("100"))
    # La fecha del movimiento es auto_now_add: se lleva al día congelado del test.
    SavingMovement.objects.filter(saving__user=user).update(date=TODAY)
    return pesos, dolares


def _dashboard(client, **params):
    return client.get(reverse("reports:dashboard"), params)


@pytest.mark.django_db
class TestTarjetaDeAhorroSeparaMonedas:
    def test_no_suma_dolares_como_pesos(self, authenticated_client, frozen_today, goals):
        response = _dashboard(authenticated_client)
        ctx = response.context
        assert ctx["savings_total_current"] == Decimal("40000")
        assert ctx["savings_total_target"] == Decimal("100000")
        assert ctx["savings_usd_current"] == Decimal("100")
        assert '+ <span class="sensitive-amount">US$ 100,00</span>' in response.content.decode()


@pytest.mark.django_db
class TestBalanceYProyeccionCoinciden:
    @pytest.fixture
    def month_data(self, user, expense_category, income_category, expense_factory, income_factory):
        income_factory(user, income_category, amount=Decimal("500000"), date=TODAY)
        expense_factory(
            user, expense_category, amount=Decimal("30000"), date=datetime.date(2026, 5, 2)
        )

    def test_el_balance_convierte_el_deposito_en_dolares(
        self, authenticated_client, frozen_today, usd_rate, goals, month_data
    ):
        ctx = _dashboard(authenticated_client).context
        # 40.000 en pesos + US$ 100 a 1.000
        assert ctx["savings_deposits_total"] == Decimal("140000")
        assert ctx["balance"] == Decimal("500000") - Decimal("30000") - Decimal("140000")

    def test_la_proyeccion_tambien_descuenta_lo_ahorrado(
        self, authenticated_client, frozen_today, usd_rate, goals, month_data
    ):
        ctx = _dashboard(authenticated_client).context
        assert ctx["projection_available"]
        expected = (Decimal("500000") - ctx["projected_expense"] - Decimal("140000")).quantize(
            Decimal("1")
        )
        assert ctx["projected_balance"] == expected

    def test_aclara_que_el_balance_descuenta_lo_guardado(
        self, authenticated_client, frozen_today, usd_rate, goals, month_data
    ):
        html = _dashboard(authenticated_client).content.decode()
        assert "que guardaste en tus metas este mes" in html

    def test_la_proyeccion_se_muestra_sin_centavos(
        self, authenticated_client, frozen_today, month_data
    ):
        response = _dashboard(authenticated_client)
        projected = response.context["projected_balance"]
        html = response.content.decode()
        whole = f"{projected:,.0f}".replace(",", ".")
        assert f'<span class="sensitive-amount">$ {whole}</span>' in html

    def test_balance_negativo_en_rojo_legible(
        self, authenticated_client, user, expense_category, expense_factory, frozen_today
    ):
        expense_factory(user, expense_category, amount=Decimal("1000"), date=TODAY)
        html = _dashboard(authenticated_client).content.decode()
        assert "text-danger mb-0 fw-bold" in html
        assert "text-warning mb-0 fw-bold" not in html


@pytest.mark.django_db
class TestComparacionContraElMesAnterior:
    @pytest.fixture
    def gastos(self, user, expense_category, expense_factory):
        for day, amount in [(5, "1000"), (25, "9000")]:
            expense_factory(
                user, expense_category, amount=Decimal(amount), date=datetime.date(2026, 4, day)
            )
        expense_factory(
            user, expense_category, amount=Decimal("2000"), date=datetime.date(2026, 5, 3)
        )

    def test_mes_en_curso_compara_contra_los_mismos_dias(
        self, authenticated_client, frozen_today, gastos
    ):
        response = _dashboard(authenticated_client)
        # Abril hasta el día 10: solo los 1.000 del día 5.
        assert response.context["expense_variation"] == Decimal("100.0")
        assert response.context["comparison_partial"] is True
        assert "mismos días de Abril" in response.content.decode()

    def test_el_ultimo_dia_del_periodo_entra_en_la_comparacion(
        self, authenticated_client, monkeypatch, gastos
    ):
        monkeypatch.setattr(timezone, "localdate", lambda: datetime.date(2026, 5, 5))
        # Del 1 al 5 de abril: el gasto del día 5 cuenta.
        assert _dashboard(authenticated_client).context["expense_variation"] == Decimal("100.0")

    def test_mes_cerrado_compara_contra_el_mes_completo(
        self, authenticated_client, frozen_today, user, expense_category, expense_factory
    ):
        for day, amount in [(5, "1000"), (25, "9000")]:
            expense_factory(
                user, expense_category, amount=Decimal(amount), date=datetime.date(2026, 3, day)
            )
        expense_factory(
            user, expense_category, amount=Decimal("5000"), date=datetime.date(2026, 4, 3)
        )
        response = _dashboard(authenticated_client, month=4, year=2026)
        assert response.context["comparison_partial"] is False
        assert response.context["expense_variation"] == Decimal("-50.0")
