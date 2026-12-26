from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

import pytest

from apps.core.constants import CategoryType
from apps.shared_expenses.forms import SharedExpenseForm
from apps.users.models import User


@pytest.mark.django_db
class TestUnSoloMenuEnElCelular:
    def test_logueado_no_tiene_el_desplegable_de_bootstrap(self, authenticated_client):
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert 'aria-label="Abrir menú"' in html
        assert "navbar-toggler" not in html
        assert 'aria-label="Tu cuenta"' in html

    def test_visitante_conserva_su_menu(self, client):
        html = client.get(reverse("users:login")).content.decode()
        assert "navbar-toggler" in html


@pytest.mark.django_db
class TestNovedadesEnElPrimerIngreso:
    def test_cuenta_nueva_las_marca_sin_mostrarlas(self, authenticated_client):
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert 'data-new-account="1"' in html

    def test_cuenta_que_ya_vio_el_tour_las_ve(self, authenticated_client, user):
        user.has_seen_tour = True
        user.save(update_fields=["has_seen_tour"])
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert 'data-new-account="0"' in html

    def test_novedad_solo_de_android_queda_marcada(self, authenticated_client, monkeypatch):
        from apps.core import context_processors

        release = {"version": "9.9.9", "title": "App", "items": ["x"], "android_only": True}
        monkeypatch.setattr(context_processors, "WHATS_NEW", [release])
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert 'data-android-only="1"' in html


@pytest.mark.django_db
class TestSaludoAlIniciarSesion:
    def _login(self, client):
        return client.post(
            reverse("users:login"),
            {"username": "lucas", "password": "ClaveSegura2026!"},  # pragma: allowlist secret
            follow=True,
        )

    @pytest.fixture
    def lucas(self, db):
        user = User.objects.create_user(
            username="lucas",
            email="lucas@example.com",
            password="ClaveSegura2026!",  # pragma: allowlist secret
        )
        user.first_name = "Lucas"
        user.save()
        return user

    def test_primer_ingreso_no_dice_de_vuelta(self, client, lucas):
        textos = [str(m) for m in self._login(client).context["messages"]]
        assert "¡Bienvenido, Lucas!" in textos

    def test_siguiente_ingreso_dice_de_vuelta(self, client, lucas):
        self._login(client)
        client.logout()
        textos = [str(m) for m in self._login(client).context["messages"]]
        assert "¡Bienvenido de vuelta, Lucas!" in textos


@pytest.mark.django_db
class TestCrearCategoriaDesdeElGasto:
    def _data(self):
        return {
            "name": "Supermercado",
            "type": CategoryType.EXPENSE,
            "icon": "bi-basket",
            "color": "#28a745",
        }

    def test_el_formulario_de_gasto_ofrece_crearla(self, authenticated_client, expense_category):
        html = authenticated_client.get(reverse("expenses:create")).content.decode()
        assert f"{reverse('categories:create')}?next={reverse('expenses:create')}" in html
        assert 'id="category-search-empty"' in html

    def test_vuelve_al_gasto_despues_de_crearla(self, authenticated_client):
        url = f"{reverse('categories:create')}?next={reverse('expenses:create')}"
        response = authenticated_client.post(url, self._data())
        assert response.status_code == 302
        assert response.url == reverse("expenses:create")

    def test_ignora_un_next_a_otro_sitio(self, authenticated_client):
        url = f"{reverse('categories:create')}?next=https://malicioso.example.com/"
        response = authenticated_client.post(url, self._data())
        assert response.url == reverse("categories:list")


@pytest.mark.django_db
class TestFormularioCompartidoComoElDeGastos:
    def test_moneda_con_codigo(self, user):
        form = SharedExpenseForm(user=user)
        assert [label for _, label in form.fields["currency"].choices] == ["ARS", "USD"]

    def test_categoria_con_las_mismas_tarjetas(self, authenticated_client, expense_category):
        html = authenticated_client.get(reverse("shared_expenses:create")).content.decode()
        assert 'class="category-btn"' in html
        assert 'id="category-search"' in html
        assert f'value="{expense_category.pk}"' in html
        assert "(Gasto)" not in html
        assert f"{reverse('categories:create')}?next={reverse('shared_expenses:create')}" in html


@pytest.mark.django_db
class TestFiltrosDeListasEnElCelular:
    def test_sin_filtros_arrancan_plegados(self, authenticated_client):
        html = authenticated_client.get(reverse("expenses:list")).content.decode()
        assert 'class="collapse d-md-block" id="expenseFilters"' in html

    def test_con_filtros_aplicados_quedan_abiertos(self, authenticated_client):
        html = authenticated_client.get(reverse("expenses:list"), {"q": "coto"}).content.decode()
        assert 'class="collapse d-md-block show" id="expenseFilters"' in html

    def test_ingresos_tambien(self, authenticated_client):
        html = authenticated_client.get(reverse("income:list")).content.decode()
        assert 'id="incomeFilters"' in html


@pytest.mark.django_db
class TestListasMuestranElMontoEnElCelular:
    def test_fecha_y_categoria_bajan_debajo_de_la_descripcion(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        expense_factory(user, expense_category, amount=Decimal("38900"), description="Día")
        html = authenticated_client.get(reverse("expenses:list")).content.decode()
        assert 'class="text-muted d-block d-lg-none"' in html
        assert 'class="d-none d-lg-table-cell"' in html


@pytest.mark.django_db
class TestLandingParaIphone:
    def test_dice_que_funciona_desde_el_navegador(self, client):
        html = client.get(reverse("core:landing")).content.decode()
        assert "también en iPhone" in html


@pytest.mark.django_db
class TestCompartidosEnElCelular:
    def test_una_columna_con_el_monto_y_quien_pago(
        self, authenticated_client, user, expense_category
    ):
        from apps.shared_expenses.models import HouseholdMember, SharedExpense

        martin = HouseholdMember.objects.create(user=user, name="Martín")
        SharedExpense.objects.create(
            user=user,
            date=timezone.localdate(),
            description="Cena",
            category=expense_category,
            amount=Decimal("30000"),
            currency="ARS",
            exchange_rate=Decimal("1"),
            paid_by=martin,
        )
        html = authenticated_client.get(reverse("shared_expenses:list")).content.decode()
        assert '<th class="text-end d-lg-none">Monto</th>' in html
        assert '<small class="text-muted d-block">Martín</small>' in html
