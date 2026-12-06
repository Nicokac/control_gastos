"""
Funciones de utilidad para todo el proyecto
"""

import json
import logging
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.utils import timezone

import requests

logger = logging.getLogger(__name__)

# Render Free corre un solo proceso: esperar a Brevo dentro del request frena a todos (DT-013).
# Los hilos no son daemon, así que al reiniciar el proceso Python espera los envíos en curso.
_background_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="email")


def send_in_background(func, *args):
    """Ejecuta func(*args) fuera del request; inline si EMAILS_IN_BACKGROUND es False."""
    if not settings.EMAILS_IN_BACKGROUND:
        _run_logged(func, *args)
        return
    _background_executor.submit(_run_logged, func, *args)


def _run_logged(func, *args):
    # El Future de un submit se traga la excepción: sin este log, un fallo no llega a Sentry.
    try:
        func(*args)
    except Exception:
        logger.exception("Error en envío en segundo plano (%s)", getattr(func, "__name__", func))


def send_brevo_email(to_email: str, subject: str, body: str) -> bool:
    """Envía un email via Brevo API HTTP. Retorna True si tuvo éxito."""
    brevo_api_key = getattr(settings, "BREVO_API_KEY", "")
    if not brevo_api_key:
        return False
    try:
        requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={"api-key": brevo_api_key, "Content-Type": "application/json"},
            json={
                "sender": {"name": "Control de Gastos", "email": settings.BREVO_SENDER_EMAIL},
                "replyTo": {"email": settings.CONTACT_EMAIL},
                "to": [{"email": to_email}],
                "subject": subject,
                "textContent": body,
            },
            timeout=10,
        ).raise_for_status()
        return True
    except Exception as exc:
        logger.exception("Error al enviar email via Brevo a %s%s", to_email, _brevo_detail(exc))
        return False


def _brevo_detail(exc: Exception) -> str:
    """Código y motivo que devuelve Brevo (p. ej. "401: Key not found"), si hubo respuesta."""
    response = getattr(exc, "response", None)
    if response is None:
        return ""
    return f" ({response.status_code}: {response.text[:200]})"


def check_brevo_account() -> bool:
    """Consulta la cuenta de Brevo para detectar una API key inválida o desactivada (DT-108)."""
    brevo_api_key = getattr(settings, "BREVO_API_KEY", "")
    if not brevo_api_key:
        logger.error("BREVO_API_KEY no configurada: no se pueden enviar emails")
        return False
    try:
        requests.get(
            "https://api.brevo.com/v3/account",
            headers={"api-key": brevo_api_key},
            timeout=10,
        ).raise_for_status()
        return True
    except Exception as exc:
        logger.error("La API key de Brevo no funciona%s", _brevo_detail(exc))
        return False


def send_feedback_email(subject: str, body: str, log_context: str) -> bool:
    """Envía un reporte de feedback con fallback Brevo -> Resend -> SMTP.
    Usado por el formulario web y el endpoint de API de mobile (DT-084)."""
    recipient = getattr(settings, "FEEDBACK_EMAIL", "kachuknm@gmail.com")
    from_email = getattr(
        settings, "DEFAULT_FROM_EMAIL", "Control Gastos <noreply@controlmisfinanzas.com>"
    )
    sent = send_brevo_email(recipient, subject, body)
    if sent:
        return True

    resend_api_key = getattr(settings, "RESEND_API_KEY", "")
    try:
        if resend_api_key:
            import resend

            resend.api_key = resend_api_key
            resend.Emails.send(
                {"from": from_email, "to": [recipient], "subject": subject, "text": body}
            )
        else:
            send_mail(
                subject=subject,
                message=body,
                from_email=from_email,
                recipient_list=[recipient],
                fail_silently=False,
            )
        return True
    except Exception:
        logger.exception("Error al enviar feedback (%s)", log_context)
        return False


def get_current_month_year():
    """Retorna el mes y año actuales como tupla (month, year)."""
    today = timezone.localdate()
    return today.month, today.year


def calculate_percentage(partial: Decimal, total: Decimal) -> Decimal:
    """Calcula el porcentaje de un valor parcial sobre un total

    Args:
        partial (Decimal): Valor parcial
        total (Decimal): Valor total

    Returns:
        Porcentaje como Decimal (0-100)
    """
    if total == 0:
        return Decimal("0")
    return (partial / total) * 100


def format_currency(amount: Decimal, currency: str = "ARS") -> str:
    """Formatea un monto con el símbolo de moneda correspondiente.

    Args:
        amount (Decimal): Monto a formatear
        currency (str, optional): Código de moneda ('ARS' o 'USD'). Defaults to 'ARS'.

    Returns:
        String formateado (ej: "$ 1.234,56" o "US$ 100.00")
    """
    symbol = "$" if currency == "ARS" else "US$"
    formatted = f"{abs(amount):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    sign = "-" if amount < 0 else ""
    return f"{sign}{symbol} {formatted}"


def get_month_name(month: int) -> str:
    """Retorna el nombre del mes en español.

    Args:
        month (int): Número del mes (1-12)

    Returns:
        String: Nombre del mes
    """
    months = {
        1: "Enero",
        2: "Febrero",
        3: "Marzo",
        4: "Abril",
        5: "Mayo",
        6: "Junio",
        7: "Julio",
        8: "Agosto",
        9: "Septiembre",
        10: "Octubre",
        11: "Noviembre",
        12: "Diciembre",
    }
    return months.get(month, "")


def get_years_choices(start_year: int = 2020):
    """Genera una lista de años para usar en formularios.

    Args:
        start_year (int, optional): Año inicial. Defaults to 2020.

    Returns:
        Lista de tuplas (year, year) para choices
    """
    current_year = timezone.localdate().year
    return [(year, str(year)) for year in range(start_year, current_year + 2)]


def get_months_choices():
    """Genera una lista de meses para usar en formularios.

    Returns:
        Lista de tuplas (month_number, month_name) para choices
    """
    return [(i, get_month_name(i)) for i in range(1, 13)]


def get_month_date_range_exclusive(month: int, year: int):
    """Retorna (inicio, fin_exclusivo) para queries: [inicio, fin_exclusivo)."""
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)
    return start_date, end_date


def get_financial_period(month: int, year: int, start_day: int = 1):
    """
    Retorna (inicio, fin_exclusivo) del período financiero del usuario.

    Si start_day == 1, equivale a get_month_date_range_exclusive (mes calendario).
    Si start_day > 1, el período va del día start_day del mes seleccionado
    al día start_day del mes siguiente.

    Ejemplo: month=5, year=2026, start_day=10
    → inicio: 2026-05-10, fin: 2026-06-10

    El navegador selecciona el mes "Mayo" y el período real es 10/05 al 09/06.
    """
    import calendar as cal_module

    if start_day <= 1:
        return get_month_date_range_exclusive(month, year)

    # Inicio: día start_day del mes seleccionado (clamp al último día del mes)
    last_day = cal_module.monthrange(year, month)[1]
    actual_start_day = min(start_day, last_day)
    start_date = date(year, month, actual_start_day)

    # Fin: día start_day del mes siguiente
    if month == 12:
        next_month, next_year = 1, year + 1
    else:
        next_month, next_year = month + 1, year
    last_day_next = cal_module.monthrange(next_year, next_month)[1]
    actual_end_day = min(start_day, last_day_next)
    end_date = date(next_year, next_month, actual_end_day)

    return start_date, end_date


DOLAR_API_URL = "https://dolarapi.com/v1/dolares/oficial"
DOLAR_CACHE_KEY = "dolar_oficial_venta"
DOLAR_CACHE_TTL = 900  # 15 minutos


def fetch_official_usd_quote() -> dict | None:
    """Cotización oficial de venta (dolarapi.com), cacheada 15 minutos; None si no responde."""
    cached = cache.get(DOLAR_CACHE_KEY)
    if cached:
        return cached
    try:
        req = urllib.request.Request(DOLAR_API_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
        payload = {"venta": str(data["venta"]), "updated_at": data.get("fechaActualizacion", "")}
    except Exception:
        logger.warning("No se pudo obtener la cotización del dólar", exc_info=True)
        return None
    cache.set(DOLAR_CACHE_KEY, payload, timeout=DOLAR_CACHE_TTL)
    return payload


def get_official_usd_rate() -> Decimal | None:
    quote = fetch_official_usd_quote()
    if not quote:
        return None
    try:
        return Decimal(quote["venta"])
    except (InvalidOperation, KeyError):
        return None


ONE_OFF_EXPENSE_SHARE = Decimal("0.2")
DONUT_MIN_PCT = 3
DONUT_MAX_SEGMENTS = 7
DONUT_OTHERS_COLOR = "#adb5bd"


def split_donut_segments(items: list, amount) -> tuple[list, list]:
    """Separa los segmentos del donut de los que van a "Otros"; items ordenados de mayor a menor (DT-114)."""
    total = sum(amount(i) for i in items)
    main = [i for i in items if total > 0 and amount(i) * 100 / total >= DONUT_MIN_PCT]
    main = main[:DONUT_MAX_SEGMENTS]
    return main, items[len(main) :]


def get_expense_projection(user, month: int, year: int) -> dict:
    """Proyección de gastos y balance al cierre del período financiero actual (DT-111)."""
    from django.db.models import Exists, OuterRef, Q, Subquery, Sum

    from apps.expenses.models import Expense
    from apps.income.models import Income
    from apps.recurring.models import RecurringExpense

    unavailable = {
        "projection_available": False,
        "projected_expense": None,
        "projected_balance": None,
    }
    today = timezone.localdate()
    if (month, year) != (today.month, today.year):
        return unavailable

    start_day = getattr(user, "financial_month_start_day", 1)
    fin_start, fin_end = get_financial_period(month, year, start_day)
    total_days = (fin_end - fin_start).days
    elapsed_days = (today - fin_start).days + 1 if fin_start <= today < fin_end else total_days
    if elapsed_days < 3:
        return unavailable

    period_expenses = Expense.objects.filter(user=user, date__gte=fin_start, date__lt=fin_end)
    totals = period_expenses.aggregate(
        spent=Sum("amount_ars"),
        fixed=Sum("amount_ars", filter=Q(recurring__isnull=False)),
    )
    spent = totals["spent"] or Decimal("0")
    if spent <= 0:
        return unavailable

    # Fixed expenses and large one-off payments (a credit card bill, an investment) are
    # counted once instead of being extrapolated as a daily rate (DT-111, DT-115).
    variable = spent - (totals["fixed"] or Decimal("0"))
    one_off = Decimal("0")
    if variable > 0:
        one_off = period_expenses.filter(
            recurring__isnull=True, amount_ars__gte=variable * ONE_OFF_EXPENSE_SHARE
        ).aggregate(total=Sum("amount_ars"))["total"] or Decimal("0")
    projected_variable = (variable - one_off) / elapsed_days * (total_days - elapsed_days)

    last_payment = (
        Expense.objects.filter(recurring=OuterRef("pk")).order_by("-date").values("amount_ars")[:1]
    )
    pending_recurrents = (
        RecurringExpense.objects.filter(user=user, is_active=True)
        .exclude(start_date__gte=fin_end)
        .exclude(Exists(period_expenses.filter(recurring=OuterRef("pk"))))
        .annotate(last_amount=Subquery(last_payment))
        .values_list("last_amount", "estimated_amount")
    )
    pending_fixed = sum(
        (last if last is not None else estimated or Decimal("0"))
        for last, estimated in pending_recurrents
    )

    income = Income.objects.filter(user=user, date__gte=fin_start, date__lt=fin_end).aggregate(
        total=Sum("amount_ars")
    )["total"] or Decimal("0")

    # Es una estimación: los centavos que deja dividir por días no aportan.
    projected_expense = (spent + projected_variable + pending_fixed).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )
    return {
        "projection_available": True,
        "projected_expense": projected_expense,
        "projected_balance": (income - projected_expense).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        ),
    }


def get_next_month_commitment(user, next_month: int, next_year: int) -> dict:
    """
    Estima cuánto del mes siguiente ya está comprometido: gastos fijos
    activos (incluye cuotas en curso) vs. ingresos fijos esperados.

    El monto de cada recurrente se infiere de su último pago/cobro
    registrado. Los que nunca se pagaron no tienen monto estimable y
    se listan aparte para no subestimar el total con $0.
    """
    from apps.recurring.models import RecurringExpense
    from apps.recurring_income.models import RecurringIncome

    expense_recurrents = RecurringExpense.objects.filter(
        user=user, is_active=True
    ).prefetch_related("expenses")
    income_recurrents = RecurringIncome.objects.filter(user=user, is_active=True).prefetch_related(
        "incomes"
    )

    committed_items = []
    committed_total = Decimal("0")
    committed_unestimated = []
    for r in expense_recurrents:
        last = r.last_expense
        if last is None:
            committed_unestimated.append(r)
            continue
        committed_items.append({"rec": r, "amount": last.amount_ars})
        committed_total += last.amount_ars

    expected_items = []
    expected_total = Decimal("0")
    expected_unestimated = []
    for r in income_recurrents:
        last = r.last_income
        if last is None:
            expected_unestimated.append(r)
            continue
        expected_items.append({"rec": r, "amount": last.amount_ars})
        expected_total += last.amount_ars

    return {
        "next_month_name": get_month_name(next_month),
        "next_month_committed_total": committed_total,
        "next_month_committed_items": committed_items,
        "next_month_committed_unestimated": committed_unestimated,
        "next_month_expected_total": expected_total,
        "next_month_expected_items": expected_items,
        "next_month_expected_unestimated": expected_unestimated,
        "next_month_free_balance": expected_total - committed_total,
        "next_month_commitment_available": bool(committed_items or expected_items),
    }
