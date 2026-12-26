from datetime import date
from decimal import Decimal

from django.urls import reverse

import pytest

from apps.expenses.models import Expense
from apps.notifications import summaries
from apps.notifications.models import (
    DeviceToken,
    Notification,
    NotificationType,
    SummaryKind,
    SummaryLog,
)
from apps.notifications.summaries import send_annual_summaries
from apps.reports.wrapped import MIN_EXPENSES

NEW_YEAR = date(2027, 1, 1)


@pytest.fixture
def channels(monkeypatch):
    state = {"pushes": [], "emails": [], "push": 1, "email": True}

    def _push(user, title, body, data=None, channel_id=None):
        state["pushes"].append({"user": user, "title": title, "body": body, "data": data})
        return state["push"]

    def _email(to_email, subject, body):
        state["emails"].append({"to": to_email, "subject": subject, "body": body})
        return state["email"]

    monkeypatch.setattr(summaries, "send_push_to_user", _push)
    monkeypatch.setattr(summaries, "send_brevo_email", _email)
    return state


@pytest.fixture
def year_of_expenses(expense_category):
    def _create(user, count=MIN_EXPENSES, year=2026):
        for day in range(1, count + 1):
            Expense.objects.create(
                user=user,
                category=expense_category,
                date=date(year, 3, day),
                description=f"Gasto {day}",
                amount=Decimal("1000"),
                currency="ARS",
                exchange_rate=Decimal("1"),
            )

    return _create


@pytest.fixture
def verified(user):
    user.email_verified = True
    user.save(update_fields=["email_verified"])
    return user


@pytest.mark.django_db
class TestSendAnnualSummaries:
    def test_envia_email_y_push_el_1_de_enero(self, verified, year_of_expenses, channels):
        DeviceToken.objects.create(user=verified, token="fid-usuario")
        year_of_expenses(verified)

        assert send_annual_summaries(NEW_YEAR) == {"sent": 1, "remaining": 0}

        email = channels["emails"][0]
        assert email["subject"].startswith("Tu 2026 en Control de Gastos")
        assert reverse("reports:wrapped", kwargs={"year": 2026}) in email["body"]
        assert "Cargaste 5 gastos en 5 días" in email["body"]
        push = channels["pushes"][0]
        assert push["data"] == {"type": NotificationType.ANNUAL_SUMMARY, "year": "2026"}
        assert "$" not in push["body"]
        assert "por email" in push["body"]
        log = SummaryLog.objects.get(user=verified, kind=SummaryKind.ANNUAL)
        assert log.period_start == date(2026, 1, 1)
        assert log.emailed and log.pushed
        assert Notification.objects.filter(
            user=verified, type=NotificationType.ANNUAL_SUMMARY
        ).exists()

    def test_sin_email_el_push_manda_a_la_web(self, user, year_of_expenses, channels):
        DeviceToken.objects.create(user=user, token="fid-usuario")
        year_of_expenses(user)
        send_annual_summaries(NEW_YEAR)
        assert channels["emails"] == []
        assert "entrando a la web" in channels["pushes"][0]["body"]

    @pytest.mark.parametrize("today", [date(2026, 12, 31), date(2027, 1, 8), date(2027, 6, 1)])
    def test_solo_la_primera_semana_de_enero(self, verified, year_of_expenses, channels, today):
        year_of_expenses(verified)
        assert send_annual_summaries(today) == {"sent": 0, "remaining": 0}
        assert channels["emails"] == []

    def test_el_7_de_enero_todavia_envia(self, verified, year_of_expenses, channels):
        year_of_expenses(verified)
        assert send_annual_summaries(date(2027, 1, 7))["sent"] == 1

    def test_no_envia_con_pocos_gastos(self, verified, year_of_expenses, channels):
        year_of_expenses(verified, count=MIN_EXPENSES - 1)
        assert send_annual_summaries(NEW_YEAR)["sent"] == 0

    def test_cuenta_solo_gastos_del_anio_que_termino(self, verified, year_of_expenses, channels):
        year_of_expenses(verified, year=2025)
        assert send_annual_summaries(NEW_YEAR)["sent"] == 0

    def test_respeta_la_preferencia_de_resumenes(self, verified, year_of_expenses, channels):
        verified.summaries_enabled = False
        verified.save(update_fields=["summaries_enabled"])
        year_of_expenses(verified)
        assert send_annual_summaries(NEW_YEAR)["sent"] == 0

    def test_sin_ningun_canal_no_envia(self, user, year_of_expenses, channels):
        year_of_expenses(user)
        assert send_annual_summaries(NEW_YEAR) == {"sent": 0, "remaining": 0}

    def test_no_repite_el_resumen(self, verified, year_of_expenses, channels):
        year_of_expenses(verified)
        send_annual_summaries(NEW_YEAR)
        assert send_annual_summaries(date(2027, 1, 2)) == {"sent": 0, "remaining": 0}
        assert len(channels["emails"]) == 1

    def test_si_no_se_entrego_se_reintenta(self, verified, year_of_expenses, channels):
        year_of_expenses(verified)
        channels["push"] = 0
        channels["email"] = False
        assert send_annual_summaries(NEW_YEAR) == {"sent": 0, "remaining": 1}
        channels["email"] = True
        assert send_annual_summaries(date(2027, 1, 2))["sent"] == 1

    def test_respeta_el_tope_diario_de_emails(
        self, verified, year_of_expenses, channels, monkeypatch
    ):
        monkeypatch.setattr(summaries, "EMAIL_DAILY_LIMIT", 0)
        channels["push"] = 0
        year_of_expenses(verified)
        assert send_annual_summaries(NEW_YEAR)["sent"] == 0
        assert channels["emails"] == []

    def test_cada_usuario_recibe_su_resumen(self, verified, other_user, year_of_expenses, channels):
        other_user.email_verified = True
        other_user.save(update_fields=["email_verified"])
        year_of_expenses(verified)
        year_of_expenses(other_user, count=MIN_EXPENSES + 2)
        assert send_annual_summaries(NEW_YEAR)["sent"] == 2
        bodies = {e["to"]: e["body"] for e in channels["emails"]}
        assert "Cargaste 5 gastos" in bodies[verified.email]
        assert "Cargaste 7 gastos" in bodies[other_user.email]


@pytest.mark.django_db
class TestCronIncluyeElResumenAnual:
    url = "/api/v1/notifications/cron/summaries/"
    secret = "cron-secret-de-prueba"  # pragma: allowlist secret

    def test_suma_semanal_y_anual(self, client, settings, monkeypatch):
        settings.CRON_SECRET = self.secret
        from apps.api.v1.views import notifications as views

        monkeypatch.setattr(views, "send_weekly_summaries", lambda: {"sent": 2, "remaining": 1})
        monkeypatch.setattr(views, "send_annual_summaries", lambda: {"sent": 3, "remaining": 4})
        response = client.post(self.url, HTTP_X_CRON_SECRET=self.secret)
        assert response.json() == {"sent": 5, "remaining": 5}
