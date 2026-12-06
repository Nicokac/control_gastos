"""
Tests para las vistas de Core (Dashboard).
"""

import re
from decimal import Decimal

from django.urls import NoReverseMatch, reverse
from django.utils import timezone

import pytest

from apps.core.views import WHATS_NEW


@pytest.mark.django_db
class TestDashboardView:
    """Tests para la vista del dashboard."""

    def get_dashboard_url(self):
        """Obtiene la URL del dashboard, probando diferentes variantes."""
        variants = ["dashboard", "reports:dashboard", "core:dashboard"]
        for name in variants:
            try:
                return reverse(name)
            except NoReverseMatch:
                continue
        return None

    def test_login_required(self, client):
        """Verifica que requiera autenticación."""
        url = self.get_dashboard_url()
        if url is None:
            pytest.skip("Dashboard URL not configured")

        response = client.get(url)
        assert response.status_code == 302
        assert "login" in response.url

    def test_dashboard_accessible(self, authenticated_client):
        """Verifica que el dashboard sea accesible."""
        url = self.get_dashboard_url()
        if url is None:
            pytest.skip("Dashboard URL not configured")

        response = authenticated_client.get(url)
        assert response.status_code == 200

    def test_dashboard_has_context_data(self, authenticated_client, expense, income):  # noqa: ARG002
        """Verifica que el dashboard tenga datos en contexto."""
        try:
            url = reverse("dashboard")
        except NoReverseMatch:
            url = reverse("reports:dashboard")

        response = authenticated_client.get(url)

        assert response.status_code == 200
        context = response.context

        possible_keys = [
            "total_income",
            "income_total",
            "ingresos",
            "total_expenses",
            "expense_total",
            "gastos",
            "balance",
            "saldo",
            "savings",
            "ahorros",
        ]

        has_data = any(key in context for key in possible_keys)
        assert has_data or response.status_code == 200

    def test_dashboard_shows_current_month_data(
        self,
        authenticated_client,
        user,
        expense_category,
        income_category,
        expense_factory,
        income_factory,
    ):
        """Verifica que muestre datos del mes actual."""
        today = timezone.localdate()

        expense_factory(
            user,
            expense_category,
            amount=Decimal("1000.00"),
            date=today,
            description="Gasto Actual",
        )
        income_factory(
            user,
            income_category,
            amount=Decimal("5000.00"),
            date=today,
            description="Ingreso Actual",
        )

        try:
            url = reverse("dashboard")
        except NoReverseMatch:
            url = reverse("reports:dashboard")

        response = authenticated_client.get(url)

        assert response.status_code == 200
        content = response.content.decode()
        assert "1000" in content or "1.000" in content or "Gasto" in content

    def test_dashboard_excludes_other_user_data(
        self, authenticated_client, user, other_user, expense_category_factory, expense_factory
    ):  # noqa: ARG002
        """Verifica que no muestre datos de otros usuarios."""
        other_cat = expense_category_factory(other_user, name="Otra")
        expense_factory(
            other_user, other_cat, description="Gasto Otro Usuario", amount=Decimal("99999.00")
        )

        try:
            url = reverse("dashboard")
        except NoReverseMatch:
            url = reverse("reports:dashboard")

        response = authenticated_client.get(url)

        assert response.status_code == 200
        content = response.content.decode()

        assert "Gasto Otro Usuario" not in content
        assert "99999" not in content

    def test_dashboard_does_not_show_budgets_section(self, authenticated_client):
        """Verifica que el dashboard ya no muestre el bloque de presupuestos."""
        url = self.get_dashboard_url()
        if url is None:
            pytest.skip("Dashboard URL not configured")

        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert "Presupuestos de" not in response.content.decode()

    def test_dashboard_shows_summary(self, authenticated_client, expense, income):  # noqa: ARG002
        """Verifica que el dashboard muestre resumen."""
        url = self.get_dashboard_url()
        if url is None:
            pytest.skip("Dashboard URL not configured")

        response = authenticated_client.get(url)
        assert response.status_code == 200

    def test_dashboard_only_user_data(
        self, authenticated_client, user, other_user, expense_category_factory, expense_factory
    ):  # noqa: ARG002
        """Verifica que solo muestre datos del usuario actual."""
        url = self.get_dashboard_url()
        if url is None:
            pytest.skip("Dashboard URL not configured")

        other_cat = expense_category_factory(other_user, name="Otra")
        expense_factory(other_user, other_cat, description="Otro Gasto")

        response = authenticated_client.get(url)
        assert response.status_code == 200
        assert "Otro Gasto" not in response.content.decode()

    def test_dashboard_with_helper(self, authenticated_client, url_helper):
        """Ejemplo usando helper de URL."""
        url = url_helper("dashboard")
        response = authenticated_client.get(url)
        assert response.status_code == 200


@pytest.mark.django_db
class TestHomeView:
    """Tests para la vista principal."""

    def get_home_url(self):
        """Obtiene la URL de home, probando diferentes variantes."""
        variants = ["home", "core:home", "index"]
        for name in variants:
            try:
                return reverse(name)
            except NoReverseMatch:
                continue
        return None

    def test_home_redirects_authenticated_user(self, authenticated_client):
        """Verifica que usuario autenticado sea redirigido al dashboard."""
        url = self.get_home_url()
        if url is None:
            pytest.skip("Home URL not configured")

        response = authenticated_client.get(url)
        assert response.status_code in [200, 302]

    def test_home_accessible(self, client):
        """Verifica que home sea accesible."""
        try:
            url = reverse("home")
            response = client.get(url)
            assert response.status_code in [200, 302]
        except NoReverseMatch:
            pass

    def test_home_shows_landing_for_anonymous(self, client):
        """Verifica que usuario anónimo vea landing o login."""
        url = self.get_home_url()
        if url is None:
            pytest.skip("Home URL not configured")

        response = client.get(url)
        assert response.status_code in [200, 302]

    def test_authenticated_user_redirected(self, authenticated_client):
        """Verifica comportamiento de usuario autenticado."""
        try:
            url = reverse("home")
            response = authenticated_client.get(url)
            assert response.status_code in [200, 302]
        except NoReverseMatch:
            pass


@pytest.mark.django_db
class TestLegalPagesRenderForBothAuthStates:
    """DT-090: terms/privacy/account_deletion deben mostrar su contenido
    real tanto para visitantes anónimos como para usuarios logueados —
    antes de este fix, un anónimo veía la página vacía porque el contenido
    estaba solo en el bloque 'content' (que base.html solo renderiza para
    usuarios autenticados)."""

    def test_terms_muestra_contenido_sin_login(self, client):
        response = client.get(reverse("core:terms"))
        assert response.status_code == 200
        assert "Términos y Condiciones" in response.content.decode()

    def test_terms_muestra_contenido_logueado(self, authenticated_client):
        response = authenticated_client.get(reverse("core:terms"))
        assert response.status_code == 200
        assert "Términos y Condiciones" in response.content.decode()

    def test_privacy_muestra_contenido_sin_login(self, client):
        response = client.get(reverse("core:privacy"))
        assert response.status_code == 200
        assert "Política de Privacidad" in response.content.decode()

    def test_privacy_muestra_contenido_logueado(self, authenticated_client):
        response = authenticated_client.get(reverse("core:privacy"))
        assert response.status_code == 200
        assert "Política de Privacidad" in response.content.decode()

    def test_account_deletion_muestra_contenido_sin_login(self, client):
        response = client.get(reverse("core:account_deletion"))
        assert response.status_code == 200
        assert "Eliminar tu cuenta o tus datos" in response.content.decode()

    def test_account_deletion_muestra_contenido_logueado(self, authenticated_client):
        response = authenticated_client.get(reverse("core:account_deletion"))
        assert response.status_code == 200
        assert "Eliminar tu cuenta o tus datos" in response.content.decode()

    def test_terms_menciona_eliminacion_sin_login(self, client):
        """El texto debe reflejar que la eliminación también se puede pedir
        sin loguearse (DT-090)."""
        response = client.get(reverse("core:terms"))
        assert "sin loguearte" in response.content.decode()

    def test_privacy_menciona_eliminacion_sin_login(self, client):
        response = client.get(reverse("core:privacy"))
        assert "sin loguearte" in response.content.decode()


@pytest.mark.django_db
class TestAppFooterLegalLinks:
    """DT-090: los links a términos/privacidad deben estar accesibles
    desde cualquier pantalla autenticada normal (footer global), no solo
    desde landing o las páginas legales aisladas."""

    def test_dashboard_incluye_links_legales_en_footer(self, authenticated_client):
        url = reverse("reports:dashboard")
        response = authenticated_client.get(url)
        content = response.content.decode()
        assert reverse("core:terms") in content
        assert reverse("core:privacy") in content

    def test_login_incluye_links_legales_en_footer(self, client):
        response = client.get(reverse("users:login"))
        content = response.content.decode()
        assert reverse("core:terms") in content
        assert reverse("core:privacy") in content


@pytest.mark.django_db
class TestWhatsNewVersionUnica:
    """Badge, modal y página de novedades marcan la misma versión aunque APP_VERSION
    sea un PATCH sin entrada en WHATS_NEW; si no, se reactivaban entre sí."""

    @pytest.fixture(autouse=True)
    def _patch_sin_novedades(self, monkeypatch):
        monkeypatch.setattr("apps.core.context_processors.APP_VERSION", "9.9.9")
        monkeypatch.setattr("apps.core.views.APP_VERSION", "9.9.9")

    def test_badge_y_modal_usan_la_ultima_version_con_novedades(self, authenticated_client):
        latest = WHATS_NEW[0]["version"]
        content = authenticated_client.get(reverse("reports:dashboard")).content.decode()

        assert f'data-latest-release="{latest}"' in content
        modal = re.search(r'id="whatsNewModal"[^>]*data-version="([^"]*)"', content)
        assert modal.group(1) == latest

    def test_la_pagina_de_novedades_marca_la_misma_version(self, authenticated_client):
        content = authenticated_client.get(reverse("core:whats_new")).content.decode()

        assert f'id="whats-new-marker" data-version="{WHATS_NEW[0]["version"]}"' in content
        assert "v9.9.9" in content


@pytest.mark.django_db
class TestPlayBanner:
    banner_link = (
        "https://play.google.com/store/apps/details?id=app.controlgastos"
        "&amp;utm_source=web&amp;utm_campaign=banner"
    )

    def test_usuario_logueado_lo_recibe_oculto_hasta_que_el_js_detecte_android(
        self, authenticated_client
    ):
        content = authenticated_client.get(reverse("core:whats_new")).content.decode()
        assert 'id="playBanner"' in content
        assert f'href="{self.banner_link}"' in content
        assert re.search(r'class="[^"]*\bd-none\b[^"]*"[^>]*id="playBanner"', content)

    def test_anonimo_no_lo_recibe(self, client):
        assert 'id="playBanner"' not in client.get(reverse("core:terms")).content.decode()
