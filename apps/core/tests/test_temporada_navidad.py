import re
from datetime import UTC, date, datetime

from django.urls import reverse
from django.utils import timezone

import pytest

from apps.core.context_processors import is_christmas_season


class TestTemporadaNavidad:
    @pytest.mark.parametrize(
        "day",
        [
            date(2026, 12, 15),
            date(2026, 12, 24),
            date(2026, 12, 31),
            date(2027, 1, 1),
            date(2027, 1, 6),
        ],
    )
    def test_dentro_de_la_temporada(self, day):
        assert is_christmas_season(day)

    @pytest.mark.parametrize(
        "day",
        [
            date(2026, 12, 14),
            date(2027, 1, 7),
            date(2026, 11, 30),
            date(2026, 6, 15),
            date(2026, 2, 1),
        ],
    )
    def test_fuera_de_la_temporada(self, day):
        assert not is_christmas_season(day)


@pytest.mark.django_db
class TestFaviconNavideno:
    def _get_landing(self, client, monkeypatch, utc_now):
        monkeypatch.setattr(timezone, "now", lambda: utc_now)
        return client.get(reverse("core:landing")).content.decode()

    def test_en_temporada_usa_los_favicons_navidenos(self, client, monkeypatch):
        html = self._get_landing(client, monkeypatch, datetime(2026, 12, 20, 15, tzinfo=UTC))
        assert "img/icon/favicon-32-navidad.png" in html
        assert "img/icon/favicon-192-navidad.png" in html
        assert "img/icon/favicon-32.png" not in html

    def test_fuera_de_temporada_usa_los_favicons_de_siempre(self, client, monkeypatch):
        html = self._get_landing(client, monkeypatch, datetime(2027, 1, 10, 15, tzinfo=UTC))
        assert "img/icon/favicon-32.png" in html
        assert "img/icon/favicon-192.png" in html
        assert "navidad" not in html

    def test_la_fecha_se_toma_en_hora_argentina(self, client, monkeypatch):
        # 15/12 01:00 UTC todavía es 14/12 22:00 en Buenos Aires
        html = self._get_landing(client, monkeypatch, datetime(2026, 12, 15, 1, tzinfo=UTC))
        assert "navidad" not in html

    def test_termina_al_final_del_6_de_enero_en_hora_argentina(self, client, monkeypatch):
        # 7/1 02:00 UTC todavía es 6/1 23:00 en Buenos Aires
        html = self._get_landing(client, monkeypatch, datetime(2027, 1, 7, 2, tzinfo=UTC))
        assert "img/icon/favicon-32-navidad.png" in html


@pytest.mark.django_db
class TestNieveNavidena:
    @pytest.fixture
    def en_temporada(self, monkeypatch):
        monkeypatch.setattr(timezone, "now", lambda: datetime(2026, 12, 20, 15, tzinfo=UTC))

    def test_en_la_landing_cae_sin_parar(self, client, en_temporada):
        html = client.get(reverse("core:landing")).content.decode()
        assert "css/navidad.css" in html
        assert re.search(r'js/navidad\.js[^"]*" data-continuous="1"', html)

    def test_dentro_de_la_app_cae_una_sola_vez(self, authenticated_client, en_temporada):
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert re.search(r'js/navidad\.js[^"]*" data-continuous="0"', html)

    def test_fuera_de_temporada_no_se_carga(self, authenticated_client, monkeypatch):
        monkeypatch.setattr(timezone, "now", lambda: datetime(2027, 2, 1, 15, tzinfo=UTC))
        html = authenticated_client.get(reverse("reports:dashboard")).content.decode()
        assert "navidad.js" not in html
        assert "navidad.css" not in html
