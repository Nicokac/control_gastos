from decimal import Decimal

from django.urls import reverse

import pytest

from apps.core.constants import Currency
from apps.savings.models import MovementType, Saving, SavingMovement
from apps.savings.services import deposits_in_ars


@pytest.fixture
def usd_rate(monkeypatch):
    def _set(rate):
        monkeypatch.setattr("apps.savings.services.get_official_usd_rate", lambda: rate)

    return _set


@pytest.fixture
def goals(user):
    pesos = Saving.objects.create(user=user, name="Viaje", target_amount=Decimal("100000"))
    dolares = Saving.objects.create(
        user=user, name="Notebook", target_amount=Decimal("1000"), currency=Currency.USD
    )
    pesos.add_deposit(Decimal("40000"))
    dolares.add_deposit(Decimal("100"))
    return pesos, dolares


def _deposits(user):
    return SavingMovement.objects.filter(saving__user=user, type=MovementType.DEPOSIT)


@pytest.mark.django_db
class TestDepositosEnPesos:
    def test_los_dolares_se_pasan_a_la_cotizacion_oficial(self, user, goals, usd_rate):
        usd_rate(Decimal("1200"))
        assert deposits_in_ars(_deposits(user))[()] == Decimal("160000")

    def test_sin_cotizacion_los_dolares_quedan_afuera(self, user, goals, usd_rate):
        usd_rate(None)
        assert deposits_in_ars(_deposits(user))[()] == Decimal("40000")

    def test_solo_pesos_no_consulta_la_cotizacion(self, user, monkeypatch):
        def falla():
            raise AssertionError("no debería pedir la cotización")

        monkeypatch.setattr("apps.savings.services.get_official_usd_rate", falla)
        meta = Saving.objects.create(user=user, name="Viaje", target_amount=Decimal("1000"))
        meta.add_deposit(Decimal("300"))
        assert deposits_in_ars(_deposits(user))[()] == Decimal("300")

    def test_sin_depositos_da_cero(self, user):
        assert deposits_in_ars(_deposits(user))[()] == Decimal("0")


@pytest.mark.django_db
class TestResumenDeAhorroSeparaMonedas:
    def test_lista_de_metas_no_suma_dolares_como_pesos(self, authenticated_client, goals):
        response = authenticated_client.get(reverse("savings:list"))
        summary = response.context["summary"]
        assert summary["total_current"] == Decimal("40000")
        assert summary["total_target"] == Decimal("100000")
        assert summary["usd_current"] == Decimal("100")
        assert summary["usd_target"] == Decimal("1000")
        assert "US$ 100,00" in response.content.decode()

    def test_solo_metas_en_dolares_muestra_su_progreso(self, authenticated_client, user):
        meta = Saving.objects.create(
            user=user, name="Notebook", target_amount=Decimal("1000"), currency=Currency.USD
        )
        meta.add_deposit(Decimal("250"))
        response = authenticated_client.get(reverse("savings:list"))
        assert response.context["summary"]["overall_progress"] == Decimal("25.0")


@pytest.mark.django_db
class TestAvisoDeMovimientoEnDolares:
    def test_el_deposito_en_una_meta_en_dolares_dice_us(self, authenticated_client, user):
        meta = Saving.objects.create(
            user=user, name="Notebook", target_amount=Decimal("1000"), currency=Currency.USD
        )
        response = authenticated_client.post(
            reverse("savings:add_movement", args=[meta.pk]),
            {"type": MovementType.DEPOSIT, "amount": "50"},
            follow=True,
        )
        textos = [str(m) for m in response.context["messages"]]
        assert any("US$ 50,00" in t for t in textos), textos
