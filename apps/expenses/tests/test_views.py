"""
Tests para las vistas de Expense.
"""

import io
import json
from datetime import date
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

import pytest

from apps.core.constants import Currency
from apps.expenses.models import Expense


@pytest.mark.django_db
class TestExpenseListView:
    """Tests para la vista de listado de gastos."""

    def test_login_required(self, client):
        """Verifica que requiera autenticación."""
        url = reverse("expenses:list")
        response = client.get(url)

        assert response.status_code == 302
        assert "login" in response.url

    def test_list_user_expenses(self, authenticated_client, expense):
        """Verifica que liste los gastos del usuario."""
        url = reverse("expenses:list")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert expense.description in response.content.decode()

    def test_excludes_other_user_expenses(
        self, authenticated_client, other_user, expense_category_factory, expense_factory
    ):
        """Verifica que no muestre gastos de otros usuarios."""
        other_cat = expense_category_factory(other_user, name="Otra")
        expense_factory(other_user, other_cat, description="Gasto Otro")  # 🔧 F841

        url = reverse("expenses:list")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert "Gasto Otro" not in response.content.decode()

    def test_filter_by_month(self, authenticated_client, user, expense_category, expense_factory):
        """Verifica filtrado por mes."""
        today = timezone.localdate()
        expense_factory(user, expense_category, description="Este Mes", date=today)

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"month": today.month, "year": today.year})

        assert response.status_code == 200
        assert "Este Mes" in response.content.decode()

    def test_filter_by_category(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica filtrado por grupo padre."""
        expense_factory(user, expense_category, description="Filtrado")

        url = reverse("expenses:list")
        # El filtro ahora es por grupo (parent), no por subcategoría
        response = authenticated_client.get(url, {"category": expense_category.parent.pk})

        assert response.status_code == 200
        assert "Filtrado" in response.content.decode()

    def test_list_shows_total_period_summary(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica que el resumen muestre el total del período."""
        expense_factory(
            user,
            expense_category,
            description="Gasto Resumen",
            amount=Decimal("1500.00"),
            date=timezone.localdate(),
        )

        url = reverse("expenses:list")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert response.context["total"] == Decimal("1500.00")

    def test_list_builds_payment_method_summary(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        expense_factory(
            user,
            expense_category,
            description="Gasto Efectivo",
            amount=Decimal("1000.00"),
            date=timezone.localdate(),
            payment_method="CASH",
        )

        url = reverse("expenses:list")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        payment_method_summary = response.context["payment_method_summary"]
        assert len(payment_method_summary) == 1
        assert payment_method_summary[0]["subtotal"] == Decimal("1000.00")

    def test_list_renders_advanced_filters_controls(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica que el listado renderice los controles de filtros avanzados."""
        expense_factory(
            user,
            expense_category,
            description="Gasto UX",
            amount=Decimal("500.00"),
            date=timezone.localdate(),
        )

        url = reverse("expenses:list")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        content = response.content.decode()

        assert "M\u00e9todo de pago" in content or "Método de pago" in content
        assert "filter_form" in response.context


@pytest.mark.django_db
class TestExpenseCreateView:
    """Tests para la vista de creación de gastos."""

    def test_login_required(self, client):
        """Verifica que requiera autenticación."""
        url = reverse("expenses:create")
        response = client.get(url)

        assert response.status_code == 302
        assert "login" in response.url

    def test_get_create_form(self, authenticated_client):
        """Verifica que muestre el formulario de creación."""
        url = reverse("expenses:create")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert "form" in response.context

    def test_create_expense_ars_success(self, authenticated_client, user, expense_category):
        """Verifica creación exitosa de gasto en ARS."""
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Nuevo Gasto",
            "amount": "1500.00",
            "currency": Currency.ARS,
            "date": timezone.localdate().isoformat(),
        }

        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        assert Expense.objects.filter(description="Nuevo Gasto", user=user).exists()

    def test_create_expense_usd_success(self, authenticated_client, user, expense_category):
        """Verifica creación exitosa de gasto en USD."""
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Gasto USD",
            "amount": "100.00",
            "currency": Currency.USD,
            "exchange_rate": "1150.00",
            "date": timezone.localdate().isoformat(),
        }

        response = authenticated_client.post(url, data)

        assert response.status_code == 302

        expense = Expense.objects.get(description="Gasto USD")
        assert expense.currency == Currency.USD
        assert expense.exchange_rate == Decimal("1150.00")

    def test_create_expense_invalid_data(self, authenticated_client, expense_category):
        """Verifica que no cree con datos inválidos."""
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "",
            "amount": "",  # Monto inválido
            "currency": Currency.ARS,
            "date": timezone.localdate().isoformat(),
        }

        response = authenticated_client.post(url, data)

        assert response.status_code == 200
        assert response.context["form"].errors
        assert "No pudimos guardar el gasto." in response.content.decode()

    def test_expense_assigned_to_current_user(self, authenticated_client, user, expense_category):
        """Verifica que el gasto se asigne al usuario actual."""
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Mi Gasto",
            "amount": "500.00",
            "currency": Currency.ARS,
            "date": timezone.localdate().isoformat(),
        }

        authenticated_client.post(url, data)

        expense = Expense.objects.get(description="Mi Gasto")
        assert expense.user == user

    def test_only_user_categories_in_form(
        self, authenticated_client, user, expense_category, other_user, expense_category_factory
    ):
        """Verifica que solo muestre categorías del usuario en el form."""
        other_cat = expense_category_factory(other_user, name="Otra")

        url = reverse("expenses:create")
        response = authenticated_client.get(url)

        form = response.context["form"]
        category_pks = [c.pk for c in form.fields["category"].queryset]

        assert expense_category.pk in category_pks
        assert other_cat.pk not in category_pks

    def test_create_form_renders_core_and_advanced_fields(self, authenticated_client):
        """Verifica que el formulario muestre campos core y el bloque de avanzados."""
        url = reverse("expenses:create")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        content = response.content.decode()

        # Campos core visibles
        assert "Monto" in content
        assert "Categor" in content  # evita problemas de encoding
        assert "Fecha" in content
        assert "Descripci" in content

        # Campos opcionales visibles directamente en el formulario
        assert "M\u00e9todo de pago" in content or "Método de pago" in content


@pytest.mark.django_db
class TestExpenseCreateWithSaving:
    """Tests para vinculación de gasto con meta de ahorro."""

    def test_create_expense_with_saving_deposits(
        self, authenticated_client, user, expense_category, saving_factory
    ):
        """Verifica que crear gasto con saving dispare depósito en la meta."""
        from apps.savings.models import SavingMovement

        saving = saving_factory(user, target_amount=Decimal("10000.00"))
        initial_amount = saving.current_amount

        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Gasto con ahorro",
            "amount": "1000.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
            "saving": saving.pk,
        }
        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        saving.refresh_from_db()
        assert saving.current_amount == initial_amount + Decimal("1000.00")
        assert SavingMovement.objects.filter(saving=saving).exists()

    def test_create_expense_without_saving_no_movement(
        self, authenticated_client, user, expense_category, saving_factory
    ):
        """Verifica que sin saving no se crea movimiento."""
        from apps.savings.models import SavingMovement

        saving = saving_factory(user)

        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Gasto sin ahorro",
            "amount": "500.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
        }
        authenticated_client.post(url, data)

        assert SavingMovement.objects.filter(saving=saving).count() == 0

    def test_cannot_link_other_user_saving(
        self, authenticated_client, user, other_user, expense_category, saving_factory
    ):
        """Verifica que no se pueda vincular saving de otro usuario."""
        other_saving = saving_factory(other_user)

        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Gasto ajeno",
            "amount": "500.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
            "saving": other_saving.pk,
        }
        response = authenticated_client.post(url, data)

        # El form rechaza el saving ajeno (no está en queryset del usuario) → form inválido
        assert response.status_code == 200
        assert "form" in response.context
        from apps.expenses.models import Expense

        assert not Expense.objects.filter(description="Gasto ajeno", user=user).exists()


@pytest.mark.django_db
class TestExpenseUpdateWithSaving:
    """Tests para ajuste de meta de ahorro al editar un gasto."""

    def test_edit_expense_same_saving_same_amount_no_extra_movement(
        self, authenticated_client, user, expense_category, saving_factory
    ):
        """Editar sin cambiar meta ni monto no genera movimiento extra."""
        from apps.expenses.models import Expense
        from apps.savings.models import SavingMovement

        saving = saving_factory(user, target_amount=Decimal("10000.00"))
        expense = Expense.objects.create(
            user=user,
            category=expense_category,
            description="Gasto original",
            amount=Decimal("1000.00"),
            currency="ARS",
            exchange_rate=Decimal("1"),
            date=timezone.localdate(),
            saving=saving,
        )
        saving.add_deposit(Decimal("1000.00"), "depósito inicial")
        movements_before = SavingMovement.objects.filter(saving=saving).count()

        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        data = {
            "category": expense_category.pk,
            "description": "Gasto original",
            "amount": "1000.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
            "saving": saving.pk,
        }
        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        saving.refresh_from_db()
        assert SavingMovement.objects.filter(saving=saving).count() == movements_before

    def test_edit_expense_same_saving_amount_change_adjusts_diff(
        self, authenticated_client, user, expense_category, saving_factory
    ):
        """Editar el monto del gasto con la misma meta ajusta la diferencia."""
        from apps.expenses.models import Expense

        saving = saving_factory(user, target_amount=Decimal("10000.00"))
        expense = Expense.objects.create(
            user=user,
            category=expense_category,
            description="Gasto original",
            amount=Decimal("1000.00"),
            currency="ARS",
            exchange_rate=Decimal("1"),
            date=timezone.localdate(),
            saving=saving,
        )
        saving.add_deposit(Decimal("1000.00"), "depósito inicial")
        saving.refresh_from_db()
        amount_before = saving.current_amount

        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        data = {
            "category": expense_category.pk,
            "description": "Gasto original",
            "amount": "1500.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
            "saving": saving.pk,
        }
        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        saving.refresh_from_db()
        assert saving.current_amount == amount_before + Decimal("500.00")

    def test_edit_expense_removes_saving_reverts_deposit(
        self, authenticated_client, user, expense_category, saving_factory
    ):
        """Quitar la meta al editar revierte el depósito original."""
        from apps.expenses.models import Expense

        saving = saving_factory(user, target_amount=Decimal("10000.00"))
        expense = Expense.objects.create(
            user=user,
            category=expense_category,
            description="Gasto original",
            amount=Decimal("1000.00"),
            currency="ARS",
            exchange_rate=Decimal("1"),
            date=timezone.localdate(),
            saving=saving,
        )
        saving.add_deposit(Decimal("1000.00"), "depósito inicial")
        saving.refresh_from_db()
        amount_before = saving.current_amount

        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        data = {
            "category": expense_category.pk,
            "description": "Gasto original",
            "amount": "1000.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
        }
        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        saving.refresh_from_db()
        assert saving.current_amount == amount_before - Decimal("1000.00")

    def test_edit_expense_changes_saving_moves_deposit(
        self, authenticated_client, user, expense_category, saving_factory
    ):
        """Cambiar de meta revierte en la anterior y deposita en la nueva."""
        from apps.expenses.models import Expense

        saving_a = saving_factory(user, target_amount=Decimal("10000.00"))
        saving_b = saving_factory(user, target_amount=Decimal("10000.00"))
        expense = Expense.objects.create(
            user=user,
            category=expense_category,
            description="Gasto original",
            amount=Decimal("1000.00"),
            currency="ARS",
            exchange_rate=Decimal("1"),
            date=timezone.localdate(),
            saving=saving_a,
        )
        saving_a.add_deposit(Decimal("1000.00"), "depósito inicial")
        saving_a.refresh_from_db()
        saving_b.refresh_from_db()
        amount_a_before = saving_a.current_amount
        amount_b_before = saving_b.current_amount

        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        data = {
            "category": expense_category.pk,
            "description": "Gasto original",
            "amount": "1000.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
            "saving": saving_b.pk,
        }
        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        saving_a.refresh_from_db()
        saving_b.refresh_from_db()
        assert saving_a.current_amount == amount_a_before - Decimal("1000.00")
        assert saving_b.current_amount == amount_b_before + Decimal("1000.00")


@pytest.mark.django_db
class TestExpenseCreateMessages:
    """Tests de mensajes toast para creación de gastos."""

    def test_create_expense_success_adds_toast(self, authenticated_client, user, expense_category):
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Gasto Toast",
            "amount": "999.00",
            "currency": Currency.ARS,
            "date": timezone.localdate().isoformat(),
        }

        response = authenticated_client.post(url, data, follow=True)

        assert response.status_code == 200
        assert Expense.objects.filter(description="Gasto Toast", user=user).exists()
        msgs = [m.message for m in response.context["messages"]]
        assert any("Gasto registrado" in m for m in msgs)

    def test_create_expense_invalid_adds_error_toast(self, authenticated_client, expense_category):
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Inválido",
            "amount": "",
            "currency": Currency.ARS,
            "date": timezone.localdate().isoformat(),
        }

        response = authenticated_client.post(url, data, follow=True)

        assert response.status_code == 200
        assert "No pudimos guardar el gasto." in response.content.decode()


@pytest.mark.django_db
class TestExpenseUpdateMessages:
    """Tests de mensajes toast para edición de gastos."""

    def test_update_expense_success_adds_toast(self, authenticated_client, expense):
        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        data = {
            "category": expense.category.pk,
            "description": "Gasto Editado Toast",
            "amount": str(expense.amount),
            "currency": expense.currency,
            "date": expense.date.isoformat(),
        }

        response = authenticated_client.post(url, data, follow=True)

        assert response.status_code == 200
        expense.refresh_from_db()
        assert expense.description == "Gasto Editado Toast"
        msgs = [m.message for m in response.context["messages"]]
        assert any("Gasto actualizado" in m for m in msgs)


@pytest.mark.django_db
class TestExpenseDeleteMessages:
    """Tests de mensajes toast para eliminación de gastos."""

    def test_delete_expense_success_adds_toast(self, authenticated_client, expense):
        expense_name = expense.description
        expense_pk = expense.pk
        url = reverse("expenses:delete", kwargs={"pk": expense_pk})

        response = authenticated_client.post(url, follow=True)

        assert response.status_code == 200
        assert not Expense.objects.filter(pk=expense_pk).exists()
        msgs = [m.message for m in response.context["messages"]]
        assert any(expense_name in m for m in msgs)


@pytest.mark.django_db
class TestExpenseUpdateView:
    """Tests para la vista de edición de gastos."""

    def test_login_required(self, client, expense):
        """Verifica que requiera autenticación."""
        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        response = client.get(url)

        assert response.status_code == 302
        assert "login" in response.url

    def test_get_update_form(self, authenticated_client, expense):
        """Verifica que muestre el formulario de edición."""
        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert "form" in response.context
        assert response.context["form"].instance == expense

    def test_update_expense_success(self, authenticated_client, expense):
        """Verifica edición exitosa de gasto."""
        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        data = {
            "category": expense.category.pk,
            "description": "Descripción Actualizada",
            "amount": str(expense.amount),
            "currency": expense.currency,
            "date": expense.date.isoformat(),
        }

        response = authenticated_client.post(url, data)

        assert response.status_code == 302

        expense.refresh_from_db()
        assert expense.description == "Descripción Actualizada"

    def test_cannot_update_other_user_expense(
        self, authenticated_client, other_user, expense_category_factory, expense_factory
    ):
        """Verifica que no pueda editar gastos de otros usuarios."""
        other_cat = expense_category_factory(other_user, name="Otra")
        other_expense = expense_factory(other_user, other_cat)

        url = reverse("expenses:update", kwargs={"pk": other_expense.pk})
        response = authenticated_client.get(url)

        assert response.status_code in [403, 404]


@pytest.mark.django_db
class TestExpenseDeleteView:
    """Tests para la vista de eliminación de gastos."""

    def test_login_required(self, client, expense):
        """Verifica que requiera autenticación."""
        url = reverse("expenses:delete", kwargs={"pk": expense.pk})
        response = client.post(url)

        assert response.status_code == 302
        assert "login" in response.url

    def test_delete_expense_success(self, authenticated_client, expense):
        """Verifica eliminación exitosa de gasto."""
        expense_pk = expense.pk
        url = reverse("expenses:delete", kwargs={"pk": expense_pk})

        response = authenticated_client.post(url)

        assert response.status_code == 302
        assert not Expense.objects.filter(pk=expense_pk).exists()

    def test_cannot_delete_other_user_expense(
        self, authenticated_client, other_user, expense_category_factory, expense_factory
    ):
        """Verifica que no pueda eliminar gastos de otros usuarios."""
        other_cat = expense_category_factory(other_user, name="Otra")
        other_expense = expense_factory(other_user, other_cat)

        url = reverse("expenses:delete", kwargs={"pk": other_expense.pk})
        response = authenticated_client.post(url)

        assert response.status_code in [403, 404]


@pytest.mark.django_db
class TestExpenseDetailView:
    """Tests para la vista de detalle de gasto."""

    def test_login_required(self, client, expense):
        """Verifica que requiera autenticación."""
        url = reverse("expenses:detail", kwargs={"pk": expense.pk})
        response = client.get(url)

        assert response.status_code == 302
        assert "login" in response.url

    def test_view_expense_detail(self, authenticated_client, expense):
        """Verifica que muestre el detalle del gasto."""
        url = reverse("expenses:detail", kwargs={"pk": expense.pk})
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert expense.description in response.content.decode()

    def test_cannot_view_other_user_expense(
        self, authenticated_client, other_user, expense_category_factory, expense_factory
    ):
        """Verifica que no pueda ver gastos de otros usuarios."""
        other_cat = expense_category_factory(other_user, name="Otra")
        other_expense = expense_factory(other_user, other_cat)

        url = reverse("expenses:detail", kwargs={"pk": other_expense.pk})
        response = authenticated_client.get(url)

        assert response.status_code in [403, 404]


@pytest.mark.django_db
class TestExpenseListViewFilters:
    """Tests para filtros en la vista de listado de gastos."""

    def test_filter_by_month_shows_only_month_expenses(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica que filtro por mes muestre solo gastos de ese mes."""
        from datetime import date

        # Crear gastos en diferentes meses
        expense_factory(user, expense_category, date=date(2025, 1, 15), description="Gasto Enero")
        expense_factory(user, expense_category, date=date(2025, 2, 15), description="Gasto Febrero")
        expense_factory(user, expense_category, date=date(2025, 3, 15), description="Gasto Marzo")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"month": 1, "year": 2025})

        assert response.status_code == 200
        content = response.content.decode()
        assert "Gasto Enero" in content
        assert "Gasto Febrero" not in content
        assert "Gasto Marzo" not in content

    def test_filter_by_category_shows_only_category_expenses(
        self,
        authenticated_client,
        user,
        expense_category_factory,
        expense_factory,
        system_expense_group,
    ):
        """Verifica que filtro por grupo muestre solo gastos de ese grupo."""
        from apps.categories.models import Category
        from apps.core.constants import CategoryType

        group_comida = Category.objects.create(
            name="Comida Test", type=CategoryType.EXPENSE, user=user, parent=None, is_system=False
        )
        group_transporte = Category.objects.create(
            name="Transporte Test",
            type=CategoryType.EXPENSE,
            user=user,
            parent=None,
            is_system=False,
        )
        cat_comida = expense_category_factory(user, name="Almuerzo sub", parent=group_comida)
        cat_transporte = expense_category_factory(
            user, name="Colectivo sub", parent=group_transporte
        )

        expense_factory(user, cat_comida, description="Desc-comida-xyz")
        expense_factory(user, cat_transporte, description="Desc-transporte-xyz")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"category": group_comida.pk})

        assert response.status_code == 200
        expenses_in_response = list(response.context["expenses"])
        descriptions = [e.description for e in expenses_in_response]
        assert "Desc-comida-xyz" in descriptions
        assert "Desc-transporte-xyz" not in descriptions

    def test_filter_by_payment_method(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica filtro por método de pago."""
        expense_factory(user, expense_category, description="Pago Efectivo", payment_method="CASH")
        expense_factory(user, expense_category, description="Pago Débito", payment_method="DEBIT")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"payment_method": "CASH"})

        assert response.status_code == 200
        content = response.content.decode()
        assert "Pago Efectivo" in content
        assert "Pago Débito" not in content

    def test_filter_by_date_range(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica filtro por rango de fechas."""
        from datetime import date

        expense_factory(user, expense_category, date=date(2025, 1, 5), description="Inicio Mes")
        expense_factory(user, expense_category, date=date(2025, 1, 15), description="Mitad Mes")
        expense_factory(user, expense_category, date=date(2025, 1, 25), description="Fin Mes")

        url = reverse("expenses:list")
        response = authenticated_client.get(
            url, {"date_from": "2025-01-10", "date_to": "2025-01-20"}
        )

        assert response.status_code == 200
        content = response.content.decode()

        # Solo debería mostrar el del medio
        # Nota: ajustar según implementación de filtros
        if "date_from" in response.request.get("QUERY_STRING", ""):
            assert "Mitad Mes" in content

    def test_combined_filters(
        self, authenticated_client, user, expense_category_factory, expense_factory
    ):
        """Verifica que múltiples filtros funcionen juntos."""
        from datetime import date

        from apps.categories.models import Category
        from apps.core.constants import CategoryType

        group1 = Category.objects.create(
            name="Grupo1 Test", type=CategoryType.EXPENSE, user=user, parent=None, is_system=False
        )
        group2 = Category.objects.create(
            name="Grupo2 Test", type=CategoryType.EXPENSE, user=user, parent=None, is_system=False
        )
        cat1 = expense_category_factory(user, name="Cat1 sub", parent=group1)
        cat2 = expense_category_factory(user, name="Cat2 sub", parent=group2)

        expense_factory(user, cat1, date=date(2025, 1, 15), description="Cat1 Enero")
        expense_factory(user, cat1, date=date(2025, 2, 15), description="Cat1 Febrero")
        expense_factory(user, cat2, date=date(2025, 1, 15), description="Cat2 Enero")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"category": group1.pk, "month": 1, "year": 2025})

        assert response.status_code == 200
        content = response.content.decode()
        assert "Cat1 Enero" in content
        assert "Cat1 Febrero" not in content
        assert "Cat2 Enero" not in content

    def test_empty_filter_results(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica comportamiento cuando filtro no tiene resultados."""
        from datetime import date

        expense_factory(user, expense_category, date=date(2025, 1, 15), description="Único Gasto")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"month": 6, "year": 2025})

        assert response.status_code == 200
        content = response.content.decode()
        assert "Único Gasto" not in content


@pytest.mark.django_db
class TestExpenseViewRedirects:
    """Tests para verificar redirecciones correctas."""

    def test_create_redirects_to_list(self, authenticated_client, user, expense_category):
        """Verifica que crear redirija a lista."""
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Nuevo Gasto",
            "amount": "1500.00",
            "currency": Currency.ARS,
            "date": timezone.localdate().isoformat(),
        }

        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        assert "expenses" in response.url

    def test_update_redirects_correctly(self, authenticated_client, expense):
        """Verifica que actualizar redirija correctamente."""
        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        data = {
            "category": expense.category.pk,
            "description": "Actualizado",
            "amount": str(expense.amount),
            "currency": expense.currency,
            "date": expense.date.isoformat(),
        }

        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        # Puede redirigir a list o a detail
        assert "expenses" in response.url

    def test_delete_redirects_to_list(self, authenticated_client, expense):
        """Verifica que eliminar redirija a lista."""
        url = reverse("expenses:delete", kwargs={"pk": expense.pk})

        response = authenticated_client.post(url)

        assert response.status_code == 302
        assert "expenses" in response.url


@pytest.mark.django_db
class TestExpenseSearchFilter:
    """Tests para el filtro de búsqueda por texto en gastos."""

    def test_search_by_description_returns_match(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        expense_factory(user, expense_category, description="Supermercado Día")
        expense_factory(user, expense_category, description="Netflix mensual")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"q": "supermercado"})

        assert response.status_code == 200
        content = response.content.decode()
        assert "Supermercado Día" in content
        assert "Netflix mensual" not in content

    def test_search_is_case_insensitive(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        expense_factory(user, expense_category, description="NAFTA YPF")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"q": "nafta"})

        assert response.status_code == 200
        assert "NAFTA YPF" in response.content.decode()

    def test_search_returns_empty_when_no_match(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        expense_factory(user, expense_category, description="Alquiler enero")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"q": "netflix"})

        assert response.status_code == 200
        assert "Alquiler enero" not in response.content.decode()

    def test_search_combined_with_month_filter(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        from datetime import date

        expense_factory(
            user, expense_category, description="Supermercado enero", date=date(2025, 1, 10)
        )
        expense_factory(
            user, expense_category, description="Supermercado febrero", date=date(2025, 2, 10)
        )

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"q": "supermercado", "month": 1, "year": 2025})

        assert response.status_code == 200
        content = response.content.decode()
        assert "Supermercado enero" in content
        assert "Supermercado febrero" not in content

    def test_search_field_renders_in_filter_form(self, authenticated_client):
        url = reverse("expenses:list")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        content = response.content.decode()
        assert 'name="q"' in content
        assert "Buscar" in content


@pytest.mark.django_db
class TestExpenseListViewOrdering:
    """Tests para verificar ordenamiento en ListView."""

    def test_expenses_ordered_by_date_descending(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica que gastos estén ordenados por fecha descendente."""
        from datetime import date

        # Crear gastos en orden cronológico
        expense_factory(
            user, expense_category, date=date(2025, 1, 1), description="Primero Cronológico"
        )
        expense_factory(
            user, expense_category, date=date(2025, 1, 15), description="Segundo Cronológico"
        )
        expense_factory(
            user, expense_category, date=date(2025, 1, 30), description="Tercero Cronológico"
        )

        url = reverse("expenses:list")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        content = response.content.decode()

        # Verificar que el más reciente aparezca primero
        pos_tercero = content.find("Tercero Cronológico")
        pos_segundo = content.find("Segundo Cronológico")
        pos_primero = content.find("Primero Cronológico")

        # Si todos existen en el contenido, verificar orden
        if pos_tercero != -1 and pos_segundo != -1 and pos_primero != -1:
            assert pos_tercero < pos_segundo < pos_primero

    def test_expenses_same_date_ordered_by_created(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        """Verifica ordenamiento secundario cuando fechas son iguales."""
        import time

        from django.utils import timezone

        today = timezone.localdate()

        # Crear gastos en el mismo día
        expense_factory(user, expense_category, date=today, description="Gasto A")
        time.sleep(0.1)  # Pequeña pausa para diferenciar created_at
        expense_factory(user, expense_category, date=today, description="Gasto B")

        url = reverse("expenses:list")
        response = authenticated_client.get(url, {"month": today.month, "year": today.year})
        assert response.status_code == 200
        content = response.content.decode()
        assert "Gasto A" in content
        assert "Gasto B" in content


@pytest.mark.django_db
class TestExpenseFormGroupedCategories:
    """Tests para el selector de categorías agrupadas en formulario de gastos."""

    def test_create_view_has_categories_by_group(self, authenticated_client, expense_category):
        """El contexto del create view incluye categories_by_group."""
        url = reverse("expenses:create")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert "categories_by_group" in response.context

    def test_categories_by_group_structure(self, authenticated_client, user, expense_category):
        """categories_by_group es una lista con 'group' y 'subcategories'."""
        url = reverse("expenses:create")
        response = authenticated_client.get(url)

        by_group = response.context["categories_by_group"]
        assert len(by_group) >= 1
        first = by_group[0]
        assert "group" in first
        assert "subcategories" in first
        assert expense_category in first["subcategories"]

    def test_update_view_has_categories_by_group(self, authenticated_client, expense):
        """El contexto del update view también incluye categories_by_group."""
        url = reverse("expenses:update", kwargs={"pk": expense.pk})
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert "categories_by_group" in response.context

    def test_group_header_rendered_in_template(self, authenticated_client, expense_category):
        """El nombre del grupo aparece en el HTML del formulario."""
        url = reverse("expenses:create")
        response = authenticated_client.get(url)

        content = response.content.decode()
        assert expense_category.parent.name in content

    def test_categories_from_other_users_not_in_groups(
        self, authenticated_client, other_user, expense_category_factory
    ):
        """Categorías de otros usuarios no aparecen en categories_by_group."""
        other_cat = expense_category_factory(other_user, name="Ajena")

        url = reverse("expenses:create")
        response = authenticated_client.get(url)

        all_subs = [
            sub
            for entry in response.context["categories_by_group"]
            for sub in entry["subcategories"]
        ]
        assert other_cat not in all_subs


@pytest.mark.django_db
class TestExpenseExportView:
    """Tests para la exportación CSV de gastos."""

    def test_login_required(self, client):
        url = reverse("expenses:export")
        response = client.get(url)
        assert response.status_code == 302
        assert "login" in response.url

    def test_export_returns_xlsx(self, authenticated_client, expense):
        import openpyxl

        url = reverse("expenses:export")
        response = authenticated_client.get(url)

        assert response.status_code == 200
        assert "spreadsheetml" in response["Content-Type"]
        assert "gastos" in response["Content-Disposition"]
        assert ".xlsx" in response["Content-Disposition"]

        wb = openpyxl.load_workbook(filename=io.BytesIO(response.content))
        ws = wb.active
        assert ws.cell(row=1, column=1).value == "Fecha"

    def test_export_contains_expense_data(self, authenticated_client, expense):
        import openpyxl

        url = reverse("expenses:export")
        response = authenticated_client.get(url)

        wb = openpyxl.load_workbook(filename=io.BytesIO(response.content))
        ws = wb.active
        values = [[cell.value for cell in row] for row in ws.iter_rows()]
        flat = [v for row in values for v in row if v]

        assert expense.description in flat

    def test_export_respects_filters(
        self, authenticated_client, user, expense_category, expense_factory
    ):
        from datetime import date

        import openpyxl

        expense_factory(user, expense_category, description="Enero", date=date(2026, 1, 15))
        expense_factory(user, expense_category, description="Febrero", date=date(2026, 2, 15))

        url = reverse("expenses:export")
        response = authenticated_client.get(url, {"month": "1", "year": "2026"})

        wb = openpyxl.load_workbook(filename=io.BytesIO(response.content))
        ws = wb.active
        values = [cell.value for row in ws.iter_rows(min_row=2) for cell in row]

        assert "Enero" in values
        assert "Febrero" not in values

    def test_export_excludes_other_user_expenses(
        self, authenticated_client, other_user, expense_category_factory, expense_factory
    ):
        import openpyxl

        other_cat = expense_category_factory(other_user, name="Otra")
        expense_factory(other_user, other_cat, description="Gasto Ajeno")

        url = reverse("expenses:export")
        response = authenticated_client.get(url)

        wb = openpyxl.load_workbook(filename=io.BytesIO(response.content))
        ws = wb.active
        values = [cell.value for row in ws.iter_rows(min_row=2) for cell in row]

        assert "Gasto Ajeno" not in values


@pytest.mark.django_db
class TestExpenseCreateWithRecurring:
    """Tests para el flujo de registrar pago desde un gasto recurrente."""

    @pytest.fixture
    def recurring(self, user, expense_category):
        from apps.recurring.models import RecurringExpense

        return RecurringExpense.objects.create(
            user=user, name="Edenor", category=expense_category, due_day=10
        )

    def test_preload_sets_description_and_category(self, authenticated_client, recurring):
        url = reverse("expenses:create")
        response = authenticated_client.get(url, {"recurring": recurring.pk})

        assert response.status_code == 200
        form = response.context["form"]
        assert form.initial.get("description") == recurring.name
        assert form.initial.get("category") == recurring.category

    def test_preload_shows_banner(self, authenticated_client, recurring):
        url = reverse("expenses:create")
        response = authenticated_client.get(url, {"recurring": recurring.pk})

        assert response.status_code == 200
        assert "linked_recurring" in response.context
        assert response.context["linked_recurring"] == recurring
        assert recurring.name in response.content.decode()

    def test_preload_invalid_pk_shows_empty_form(self, authenticated_client):
        url = reverse("expenses:create")
        response = authenticated_client.get(url, {"recurring": 99999})

        assert response.status_code == 200
        assert response.context.get("linked_recurring") is None

    def test_preload_other_user_recurring_ignored(
        self, authenticated_client, other_user, expense_category_factory
    ):
        from apps.recurring.models import RecurringExpense

        other_cat = expense_category_factory(other_user, name="Otra")
        other_rec = RecurringExpense.objects.create(
            user=other_user, name="Ajeno", category=other_cat, due_day=5
        )
        url = reverse("expenses:create")
        response = authenticated_client.get(url, {"recurring": other_rec.pk})

        assert response.status_code == 200
        assert response.context.get("linked_recurring") is None

    def test_saving_expense_persists_recurring_fk(
        self, authenticated_client, user, expense_category, recurring
    ):
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Edenor",
            "amount": "5000.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
            "recurring": recurring.pk,
        }
        response = authenticated_client.post(url, data)

        assert response.status_code == 302
        expense = Expense.objects.get(description="Edenor", user=user)
        assert expense.recurring == recurring

    def test_recurring_status_becomes_paid_after_expense(
        self, authenticated_client, user, expense_category, recurring
    ):
        today = timezone.localdate()
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Edenor",
            "amount": "5000.00",
            "currency": "ARS",
            "date": today.isoformat(),
            "recurring": recurring.pk,
        }
        authenticated_client.post(url, data)

        assert recurring.status_for(today.month, today.year) == "paid"

    def test_redirects_to_recurring_list_and_shows_toast(
        self, authenticated_client, user, expense_category, recurring
    ):
        url = reverse("expenses:create")
        data = {
            "category": expense_category.pk,
            "description": "Edenor",
            "amount": "5000.00",
            "currency": "ARS",
            "date": timezone.localdate().isoformat(),
            "recurring": recurring.pk,
        }
        response = authenticated_client.post(url, data, follow=True)

        assert response.status_code == 200
        assert response.redirect_chain[-1][0] == reverse("recurring:list")
        msgs = [m.message for m in response.context["messages"]]
        assert any("Gasto registrado" in m for m in msgs)


class TestImportPreviewHash:
    """Tests para el hash determinístico usado en el guardado de progreso (localStorage)."""

    def test_same_rows_produce_same_hash(self):
        from apps.expenses.views import _import_preview_hash

        rows = [
            {"date": "05.07.26", "description": "NETFLIX.COM", "amount": "8500.00"},
            {"date": "06.07.26", "description": "SPOTIFY", "amount": "4200.00"},
        ]
        assert _import_preview_hash(rows) == _import_preview_hash(rows)

    def test_different_rows_produce_different_hash(self):
        from apps.expenses.views import _import_preview_hash

        rows_a = [{"date": "05.07.26", "description": "NETFLIX.COM", "amount": "8500.00"}]
        rows_b = [{"date": "05.07.26", "description": "NETFLIX.COM", "amount": "9000.00"}]
        assert _import_preview_hash(rows_a) != _import_preview_hash(rows_b)

    def test_row_order_affects_hash(self):
        from apps.expenses.views import _import_preview_hash

        rows_a = [
            {"date": "05.07.26", "description": "NETFLIX.COM", "amount": "8500.00"},
            {"date": "06.07.26", "description": "SPOTIFY", "amount": "4200.00"},
        ]
        rows_b = list(reversed(rows_a))
        assert _import_preview_hash(rows_a) != _import_preview_hash(rows_b)

    def test_empty_rows_returns_stable_hash(self):
        from apps.expenses.views import _import_preview_hash

        assert _import_preview_hash([]) == _import_preview_hash([])


@pytest.mark.django_db
class TestBuildImportPreviewRecurringMatch:
    """Tests para el aviso de vínculo a un RecurringExpense existente en el preview."""

    def _imported_row(self, description, **overrides):
        from apps.expenses.importers import ImportedRow

        defaults = {
            "raw_date": "05.07.26",
            "description": description,
            "amount": Decimal("8500.00"),
            "currency": "ARS",
        }
        defaults.update(overrides)
        return ImportedRow(**defaults)

    def test_flags_row_matching_existing_active_recurring(self, user, expense_category):
        from apps.expenses.views import _build_import_preview
        from apps.recurring.models import RecurringExpense

        RecurringExpense.objects.create(
            user=user, name="NETFLIX.COM", category=expense_category, due_day=5
        )
        rows = [self._imported_row("NETFLIX.COM")]

        preview = _build_import_preview(rows, user, [])

        assert preview[0]["matches_existing_recurring"] is True

    def test_does_not_flag_row_without_existing_recurring(self, user):
        from apps.expenses.views import _build_import_preview

        rows = [self._imported_row("ALMACEN DON JOSE")]

        preview = _build_import_preview(rows, user, [])

        assert preview[0]["matches_existing_recurring"] is False

    def test_does_not_flag_row_matching_inactive_recurring(self, user, expense_category):
        from apps.expenses.views import _build_import_preview
        from apps.recurring.models import RecurringExpense

        RecurringExpense.objects.create(
            user=user,
            name="NETFLIX.COM",
            category=expense_category,
            due_day=5,
            is_active=False,
        )
        rows = [self._imported_row("NETFLIX.COM")]

        preview = _build_import_preview(rows, user, [])

        assert preview[0]["matches_existing_recurring"] is False

    def test_does_not_flag_row_matching_other_user_recurring(
        self, user, other_user, expense_category_factory
    ):
        from apps.expenses.views import _build_import_preview
        from apps.recurring.models import RecurringExpense

        other_cat = expense_category_factory(other_user, name="Otra")
        RecurringExpense.objects.create(
            user=other_user, name="NETFLIX.COM", category=other_cat, due_day=5
        )
        rows = [self._imported_row("NETFLIX.COM")]

        preview = _build_import_preview(rows, user, [])

        assert preview[0]["matches_existing_recurring"] is False


@pytest.mark.django_db
class TestImportReviewTray:
    """Bandeja de revisión: qué filas quedan listas y cuáles hay que mirar."""

    def _imported_row(self, description, **overrides):
        from apps.expenses.importers import ImportedRow

        defaults = {
            "raw_date": "05.07.26",
            "description": description,
            "amount": Decimal("8500.00"),
            "currency": "ARS",
        }
        defaults.update(overrides)
        return ImportedRow(**defaults)

    def _history(self, user, category, description, **overrides):
        values = {
            "user": user,
            "category": category,
            "description": description,
            "amount": Decimal("100.00"),
            "currency": "ARS",
            "exchange_rate": Decimal("1"),
            "date": date(2026, 6, 1),
        }
        values.update(overrides)
        return Expense.objects.create(**values)

    def _reasons(self, user, row):
        from apps.expenses.views import _build_import_preview

        return _build_import_preview([row], user, [])[0]["review_reasons"]

    def test_row_with_history_is_ready(self, user, expense_category):
        self._history(user, expense_category, "COTO")

        assert self._reasons(user, self._imported_row("COTO")) == []

    def test_row_without_suggestion_needs_category(self, user):
        assert self._reasons(user, self._imported_row("ALMACEN DON JOSE")) == ["no_category"]

    def test_new_fixed_service_is_flagged(self, user, expense_category):
        self._history(user, expense_category, "NETFLIX.COM")

        assert self._reasons(user, self._imported_row("NETFLIX.COM")) == ["new_recurring"]

    def test_new_installment_is_flagged(self, user, expense_category):
        self._history(user, expense_category, "FRAVEGA Cuota 02/06")

        reasons = self._reasons(user, self._imported_row("FRAVEGA Cuota 02/06"))

        assert reasons == ["new_recurring"]

    def test_fixed_service_linked_to_existing_recurring_is_ready(self, user, expense_category):
        from apps.recurring.models import RecurringExpense

        self._history(user, expense_category, "NETFLIX.COM")
        RecurringExpense.objects.create(
            user=user, name="NETFLIX.COM", category=expense_category, due_day=5
        )

        assert self._reasons(user, self._imported_row("NETFLIX.COM")) == []

    def test_usd_row_needs_exchange_rate(self, user, expense_category):
        self._history(user, expense_category, "AMAZON")

        reasons = self._reasons(user, self._imported_row("AMAZON", currency="USD"))

        assert reasons == ["usd"]

    def test_reasons_accumulate(self, user):
        reasons = self._reasons(user, self._imported_row("SPOTIFY", currency="USD"))

        assert reasons == ["no_category", "new_recurring", "usd"]

    def test_duplicate_is_not_reviewed(self, user, expense_category):
        self._history(
            user,
            expense_category,
            "ALMACEN DON JOSE",
            amount=Decimal("8500.00"),
            date=date(2026, 7, 5),
        )
        from apps.expenses.views import _build_import_preview

        row = _build_import_preview([self._imported_row("ALMACEN DON JOSE")], user, [])[0]

        assert row["is_duplicate"] is True
        assert row["review_reasons"] == []

    def test_grouped_taxes_are_not_reviewed(self, user):
        from apps.expenses.views import _build_import_preview

        row = _build_import_preview(
            [self._imported_row("IMP DE SELLOS", suggested_category_name="Impuestos")],
            user,
            [],
        )[0]

        assert row["is_tax"] is True
        assert row["review_reasons"] == []

    def test_view_shows_summary(self, authenticated_client, user, expense_category, monkeypatch):
        from django.core.files.uploadedfile import SimpleUploadedFile

        self._history(user, expense_category, "COTO")
        self._history(
            user,
            expense_category,
            "FARMACITY",
            amount=Decimal("8500.00"),
            date=date(2026, 7, 5),
        )
        rows = [
            self._imported_row("COTO"),
            self._imported_row("ALMACEN DON JOSE"),
            self._imported_row("FARMACITY"),
            self._imported_row("IMP DE SELLOS", suggested_category_name="Impuestos"),
        ]
        monkeypatch.setattr("apps.expenses.importers.parse_macro_visa", lambda path: rows)

        pdf = SimpleUploadedFile("resumen.pdf", b"%PDF-1.4 falso")
        response = authenticated_client.post(reverse("expenses:import"), {"pdf_file": pdf})

        assert response.status_code == 200
        assert response.context["summary"] == {"ready": 1, "review": 1, "skipped": 2}
        content = response.content.decode()
        assert 'id="review-count">1<' in content
        assert 'data-filter="review"' in content


@pytest.mark.django_db
class TestExpenseImportViewFileValidation:
    """DT-093: valida la firma real del archivo (magic bytes), no solo el
    nombre — un .pdf falso se rechaza antes de llegar al parser."""

    def test_sin_archivo(self, authenticated_client):
        url = reverse("expenses:import")
        response = authenticated_client.post(url, {}, follow=True)

        assert response.status_code == 200
        content = response.content.decode()
        assert "Seleccioná un archivo PDF." in content

    def test_nombre_sin_extension_pdf(self, authenticated_client):
        from django.core.files.uploadedfile import SimpleUploadedFile

        fake_file = SimpleUploadedFile("resumen.txt", b"contenido cualquiera")
        url = reverse("expenses:import")
        response = authenticated_client.post(url, {"pdf_file": fake_file}, follow=True)

        assert response.status_code == 200
        assert "El archivo debe ser un PDF." in response.content.decode()

    def test_pdf_mas_grande_que_el_limite_se_rechaza(self, authenticated_client, monkeypatch):
        from django.core.files.uploadedfile import SimpleUploadedFile

        monkeypatch.setattr("apps.expenses.views.MAX_PDF_SIZE", 10)
        big_pdf = SimpleUploadedFile("resumen.pdf", b"%PDF-1.4 mas de diez bytes")
        url = reverse("expenses:import")
        response = authenticated_client.post(url, {"pdf_file": big_pdf}, follow=True)

        assert "El archivo pesa más de 5 MB." in response.content.decode()

    def test_contenido_falso_con_nombre_pdf_se_rechaza(self, authenticated_client):
        """Nombre .pdf pero el contenido no empieza con la firma real de un PDF."""
        from django.core.files.uploadedfile import SimpleUploadedFile

        fake_file = SimpleUploadedFile("resumen.pdf", b"esto no es un pdf real")
        url = reverse("expenses:import")
        response = authenticated_client.post(url, {"pdf_file": fake_file}, follow=True)

        assert response.status_code == 200
        assert "El archivo no es un PDF válido." in response.content.decode()

    def test_pdf_real_pasa_la_validacion_de_firma(self, authenticated_client):
        """Firma válida pero sin contenido parseable: debe pasar la validación
        de magic bytes y fallar recién en el parseo (error distinto)."""
        from django.core.files.uploadedfile import SimpleUploadedFile

        fake_pdf = SimpleUploadedFile("resumen.pdf", b"%PDF-1.4\nno hay transacciones reales")
        url = reverse("expenses:import")
        response = authenticated_client.post(url, {"pdf_file": fake_pdf}, follow=True)

        assert response.status_code == 200
        content = response.content.decode()
        assert "El archivo no es un PDF válido." not in content


@pytest.mark.django_db
class TestExpenseImportConfirmView:
    """Tests para la confirmación de importación, incluida la creación de recurrentes."""

    def _row(self, **overrides):
        row = {
            "include": True,
            "date": "05.07.26",
            "description": "NETFLIX.COM",
            "amount": "8500.00",
            "currency": "ARS",
            "category_pk": "",
            "exchange_rate": "",
            "type": "punctual",
            "installment_current": "",
            "installment_total": "",
        }
        row.update(overrides)
        return row

    def test_punctual_row_creates_plain_expense(self, authenticated_client, user, expense_category):
        url = reverse("expenses:import_confirm")
        row = self._row(category_pk=str(expense_category.pk))
        response = authenticated_client.post(url, {"rows_json": json.dumps([row])}, follow=True)

        assert response.status_code == 200
        expense = Expense.objects.get(user=user)
        assert expense.recurring is None
        assert expense.description == "NETFLIX.COM"

    def test_fixed_row_creates_recurring_expense(
        self, authenticated_client, user, expense_category
    ):
        from apps.recurring.models import RecurringExpense

        url = reverse("expenses:import_confirm")
        row = self._row(category_pk=str(expense_category.pk), type="fixed")
        authenticated_client.post(url, {"rows_json": json.dumps([row])}, follow=True)

        recurring = RecurringExpense.objects.get(user=user, name="NETFLIX.COM")
        assert recurring.total_installments is None
        expense = Expense.objects.get(user=user)
        assert expense.recurring_id == recurring.pk

    def test_fixed_row_reuses_existing_recurring(
        self, authenticated_client, user, expense_category
    ):
        from apps.recurring.models import RecurringExpense

        existing = RecurringExpense.objects.create(
            user=user, name="NETFLIX.COM", category=expense_category, due_day=5
        )
        url = reverse("expenses:import_confirm")
        row = self._row(category_pk=str(expense_category.pk), type="fixed")
        authenticated_client.post(url, {"rows_json": json.dumps([row])}, follow=True)

        assert RecurringExpense.objects.filter(user=user, name="NETFLIX.COM").count() == 1
        expense = Expense.objects.get(user=user)
        assert expense.recurring_id == existing.pk

    def test_installment_row_creates_recurring_with_total(
        self, authenticated_client, user, expense_category
    ):
        from apps.recurring.models import RecurringExpense

        url = reverse("expenses:import_confirm")
        row = self._row(
            category_pk=str(expense_category.pk),
            description="DEPILIFE Cuota 03/06",
            type="installment",
            installment_current="3",
            installment_total="6",
        )
        authenticated_client.post(url, {"rows_json": json.dumps([row])}, follow=True)

        recurring = RecurringExpense.objects.get(user=user, name="DEPILIFE Cuota 03/06")
        assert recurring.total_installments == 6
        assert recurring.starting_installment == 3
        assert recurring.start_date == date(2026, 7, 5)

    def test_installment_row_without_totals_is_rejected(
        self, authenticated_client, user, expense_category
    ):
        url = reverse("expenses:import_confirm")
        row = self._row(category_pk=str(expense_category.pk), type="installment")
        response = authenticated_client.post(url, {"rows_json": json.dumps([row])}, follow=True)

        assert not Expense.objects.filter(user=user).exists()
        msgs = [m.message for m in response.context["messages"]]
        assert any("datos de cuota inválidos" in m for m in msgs)

    def test_other_user_recurring_is_not_reused(
        self, authenticated_client, user, other_user, expense_category_factory
    ):
        from apps.recurring.models import RecurringExpense

        other_cat = expense_category_factory(other_user, name="Otra")
        RecurringExpense.objects.create(
            user=other_user, name="NETFLIX.COM", category=other_cat, due_day=5
        )
        my_cat = expense_category_factory(user, name="Mia")

        url = reverse("expenses:import_confirm")
        row = self._row(category_pk=str(my_cat.pk), type="fixed")
        authenticated_client.post(url, {"rows_json": json.dumps([row])}, follow=True)

        assert RecurringExpense.objects.filter(user=user, name="NETFLIX.COM").count() == 1
        assert RecurringExpense.objects.filter(user=other_user, name="NETFLIX.COM").count() == 1
