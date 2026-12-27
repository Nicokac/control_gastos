"""Tests para los filtros de template de moneda."""

from decimal import Decimal

from apps.core.templatetags.currency_filters import (
    currency,
    sensitive_currency,
    sensitive_whole_currency,
)


class TestSensitiveCurrency:
    """Tests para el filtro sensitive_currency (DT-065 — botón de ojo del dashboard)."""

    def test_wraps_value_in_sensitive_amount_span(self):
        result = sensitive_currency(Decimal("1500.00"))
        assert result == '<span class="sensitive-amount">$ 1.500,00</span>'

    def test_matches_currency_filter_formatting(self):
        value = Decimal("2345.67")
        assert currency(value) in sensitive_currency(value)

    def test_handles_none_like_currency(self):
        assert sensitive_currency(None) == '<span class="sensitive-amount">$ 0,00</span>'

    def test_is_marked_safe(self):
        result = sensitive_currency(Decimal("100.00"))
        assert hasattr(result, "__html__")


class TestSensitiveWholeCurrency:
    def test_rounds_cents_to_whole_pesos(self):
        result = sensitive_whole_currency(Decimal("30939289.90"))
        assert result == '<span class="sensitive-amount">$ 30.939.290</span>'

    def test_rounds_half_up(self):
        assert "$ 1.001<" in sensitive_whole_currency(Decimal("1000.50"))
        assert "$ 1.000<" in sensitive_whole_currency(Decimal("1000.49"))

    def test_whole_value_has_no_cents(self):
        assert "$ 1.500<" in sensitive_whole_currency(Decimal("1500"))

    def test_handles_float_and_none(self):
        assert "$ 2.346<" in sensitive_whole_currency(2345.67)
        assert "$ 0<" in sensitive_whole_currency(None)
