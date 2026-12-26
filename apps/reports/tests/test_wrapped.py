from datetime import date
from decimal import Decimal

from django.urls import reverse

import pytest

from apps.reports import views as report_views
from apps.reports.wrapped import (
    MIN_EXPENSES,
    build_year_wrapped,
    default_year,
    has_enough_data,
    season_year,
)
from apps.savings.models import SavingMovement


@pytest.fixture
def spend(user, expense_category, expense_factory):
    def _spend(day, amount, category=None, description="Gasto", **kwargs):
        return expense_factory(
            user,
            category or expense_category,
            date=day,
            amount=Decimal(amount),
            description=description,
            **kwargs,
        )

    return _spend


@pytest.fixture
def full_year(user, spend, expense_category_factory):
    super_ = expense_category_factory(user, name="Supermercado", color="#28a745", icon="bi-basket")
    nafta = expense_category_factory(user, name="Nafta", color="#fd7e14")
    spend(date(2026, 3, 2), "10000", super_)  # lunes
    spend(date(2026, 3, 3), "20000", super_)
    spend(date(2026, 3, 4), "5000", nafta)
    spend(date(2026, 7, 10), "80000", super_, description="Compra del mes")
    spend(date(2026, 11, 20), "15000", nafta)
    return {"super": super_, "nafta": nafta}


@pytest.mark.django_db
class TestBuildYearWrapped:
    def test_cuenta_gastos_dias_y_racha(self, user, full_year):
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.expense_count == 5
        assert wrapped.active_days == 5
        assert wrapped.longest_streak == 3
        assert wrapped.ready

    def test_varios_gastos_el_mismo_dia_cuentan_un_dia(self, user, spend):
        for _ in range(MIN_EXPENSES):
            spend(date(2026, 5, 1), "100")
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.expense_count == MIN_EXPENSES
        assert wrapped.active_days == 1
        assert wrapped.longest_streak == 1

    def test_ranking_de_categorias_con_porcentaje(self, user, full_year):
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.total_expense == Decimal("130000")
        assert [c.name for c in wrapped.top_categories] == ["Supermercado", "Nafta"]
        assert wrapped.top_categories[0].total == Decimal("110000")
        assert wrapped.top_categories[0].share == 85
        assert wrapped.top_categories[0].color == "#28a745"
        assert wrapped.category_count == 2

    def test_meses_dia_y_gasto_mas_grande(self, user, full_year):
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.top_month == "Julio"
        assert wrapped.top_month_total == Decimal("80000")
        assert wrapped.calm_month == "Noviembre"
        assert wrapped.busiest_weekday == "viernes"
        assert wrapped.biggest_description == "Compra del mes"
        assert wrapped.biggest_amount == Decimal("80000")
        assert wrapped.biggest_date == date(2026, 7, 10)

    def test_un_solo_mes_no_tiene_mes_tranquilo(self, user, spend):
        spend(date(2026, 5, 1), "100")
        assert build_year_wrapped(user, 2026).calm_month == ""

    def test_solo_cuenta_el_anio_pedido(self, user, spend):
        spend(date(2025, 12, 31), "999")
        spend(date(2026, 1, 1), "100")
        spend(date(2026, 12, 31), "200")
        spend(date(2027, 1, 1), "999")
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.expense_count == 2
        assert wrapped.total_expense == Decimal("300")

    def test_dolares_se_suman_en_pesos(self, user, spend):
        spend(date(2026, 5, 1), "10", currency="USD", exchange_rate=Decimal("1500"))
        assert build_year_wrapped(user, 2026).total_expense == Decimal("15000")

    def test_no_mezcla_otro_usuario(self, user, other_user, expense_factory, expense_category):
        expense_factory(other_user, expense_category, date=date(2026, 5, 1))
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.expense_count == 0
        assert not wrapped.ready

    def test_anio_vacio(self, user):
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.expense_count == 0
        assert wrapped.top_categories == []
        assert wrapped.persona.title == "En marcha"

    def test_ingresos_ahorro_y_balance(
        self,
        user,
        full_year,
        income_category,
        income_factory,
        saving,
        saving_movement_factory,
    ):
        income_factory(user, income_category, amount=Decimal("500000"), date=date(2026, 4, 1))
        # La fecha del movimiento es auto_now_add: se corrige después de crearlo.
        for amount, day in [("100000", date(2026, 6, 1)), ("50000", date(2025, 6, 1))]:
            movement = saving_movement_factory(saving, amount=Decimal(amount))
            SavingMovement.objects.filter(pk=movement.pk).update(date=day)
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.total_income == Decimal("500000")
        assert wrapped.income_count == 1
        assert wrapped.total_savings == Decimal("100000")
        assert wrapped.savings_rate == 20
        assert wrapped.balance == Decimal("270000")
        assert wrapped.persona.title == "Ahorrista"

    def test_perfil_constante_por_racha(self, user, spend):
        for day in range(1, 15):
            spend(date(2026, 8, day), "100")
        assert build_year_wrapped(user, 2026).persona.title == "Constante"

    def test_perfil_fiel_a_una_categoria(self, user, full_year):
        wrapped = build_year_wrapped(user, 2026)
        assert wrapped.persona.title == "Fiel a Supermercado"

    def test_tres_consultas(self, user, full_year, django_assert_max_num_queries):
        with django_assert_max_num_queries(3):
            build_year_wrapped(user, 2026)


class TestFechasDeTemporada:
    @pytest.mark.parametrize(
        ("today", "expected"),
        [
            (date(2026, 12, 19), None),
            (date(2026, 12, 20), 2026),
            (date(2026, 12, 31), 2026),
            (date(2027, 1, 1), 2026),
            (date(2027, 1, 31), 2026),
            (date(2027, 2, 1), None),
        ],
    )
    def test_season_year(self, today, expected):
        assert season_year(today) == expected

    @pytest.mark.parametrize(
        ("today", "expected"),
        [(date(2026, 12, 1), 2026), (date(2027, 1, 5), 2026), (date(2027, 6, 1), 2026)],
    )
    def test_default_year(self, today, expected):
        assert default_year(today) == expected


@pytest.mark.django_db
class TestWrappedView:
    def test_login_requerido(self, client):
        response = client.get(reverse("reports:wrapped", kwargs={"year": 2026}))
        assert response.status_code == 302
        assert "login" in response.url

    def test_muestra_las_historias(self, authenticated_client, full_year):
        response = authenticated_client.get(reverse("reports:wrapped", kwargs={"year": 2026}))
        html = response.content.decode()
        assert response.status_code == 200
        assert "Tu categoría del año" in html
        assert "Supermercado" in html
        assert "Compra del mes" in html
        assert 'class="sensitive-amount"' in html
        assert "wrapped.js" in html
        assert "<script>" not in html

    def test_el_texto_para_compartir_no_tiene_montos(self, authenticated_client, full_year):
        response = authenticated_client.get(reverse("reports:wrapped", kwargs={"year": 2026}))
        html = response.content.decode()
        start = html.index('data-share-text="')
        share = html[start : html.index('"', start + len('data-share-text="'))]
        assert "registré 5 gastos en 5 días" in share
        assert "$" not in share

    def test_sin_datos_muestra_aviso(self, authenticated_client):
        response = authenticated_client.get(reverse("reports:wrapped", kwargs={"year": 2026}))
        html = response.content.decode()
        assert "Todavía falta un poco" in html
        assert "Tu categoría del año" not in html

    def test_no_muestra_datos_ajenos(self, other_user_client, full_year):
        html = other_user_client.get(
            reverse("reports:wrapped", kwargs={"year": 2026})
        ).content.decode()
        assert "Compra del mes" not in html

    @pytest.mark.parametrize("year", [2019, 2999])
    def test_anio_fuera_de_rango_da_404(self, authenticated_client, year):
        response = authenticated_client.get(reverse("reports:wrapped", kwargs={"year": year}))
        assert response.status_code == 404

    def test_tu_ano_redirige_al_anio_por_defecto(self, authenticated_client, monkeypatch):
        monkeypatch.setattr(report_views.timezone, "localdate", lambda: date(2027, 1, 3))
        response = authenticated_client.get(reverse("reports:wrapped_latest"))
        assert response.url == reverse("reports:wrapped", kwargs={"year": 2026})


@pytest.mark.django_db
class TestEntradas:
    def test_tablero_ofrece_tu_anio_en_temporada(
        self, authenticated_client, full_year, monkeypatch
    ):
        monkeypatch.setattr(report_views, "season_year", lambda today: 2026)
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert reverse("reports:wrapped", kwargs={"year": 2026}) in html

    def test_tablero_no_lo_ofrece_sin_datos(self, authenticated_client, monkeypatch):
        monkeypatch.setattr(report_views, "season_year", lambda today: 2026)
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert "wrapped-banner" not in html

    def test_tablero_no_lo_ofrece_fuera_de_temporada(
        self, authenticated_client, full_year, monkeypatch
    ):
        monkeypatch.setattr(report_views, "season_year", lambda today: None)
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert "wrapped-banner" not in html

    def test_reporte_anual_enlaza_tu_anio(self, authenticated_client, full_year):
        html = authenticated_client.get(reverse("reports:annual"), {"year": 2026}).content.decode()
        assert reverse("reports:wrapped", kwargs={"year": 2026}) in html

    def test_has_enough_data(self, user, spend):
        for _ in range(MIN_EXPENSES - 1):
            spend(date(2026, 5, 1), "100")
        assert not has_enough_data(user, 2026)
        spend(date(2026, 5, 2), "100")
        assert has_enough_data(user, 2026)
