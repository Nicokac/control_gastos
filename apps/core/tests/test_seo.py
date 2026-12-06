import pytest


@pytest.mark.django_db
class TestSeoUsaElDominioPropio:
    def test_robots_apunta_al_sitemap_del_dominio_propio(self, client):
        response = client.get("/robots.txt")
        assert "Sitemap: https://controldegastos.ar/sitemap.xml" in response.content.decode()

    def test_robots_permite_leer_el_sitemap(self, client):
        lines = client.get("/robots.txt").content.decode().splitlines()
        assert lines.index("Allow: /sitemap.xml") < lines.index("Disallow: /")

    def test_sitemap_lista_urls_del_dominio_propio(self, client):
        content = client.get("/sitemap.xml").content.decode()
        assert "<loc>https://controldegastos.ar/</loc>" in content
        assert "onrender.com" not in content

    def test_landing_declara_el_dominio_propio_como_canonico(self, client):
        content = client.get("/").content.decode()
        assert '<link rel="canonical" href="https://controldegastos.ar">' in content
        assert "onrender.com" not in content


@pytest.mark.django_db
class TestLandingLinkAGooglePlay:
    play_url = (
        "https://play.google.com/store/apps/details?id=app.controlgastos"
        "&amp;utm_source=landing&amp;utm_campaign=web"
    )

    def test_la_landing_lleva_a_la_ficha_con_parametros_de_seguimiento(self, client):
        content = client.get("/").content.decode()
        assert content.count(f'href="{self.play_url}"') == 3

    def test_el_badge_tiene_texto_alternativo(self, client):
        content = client.get("/").content.decode()
        assert content.count('alt="Descargar en Google Play"') == 2
        assert "img/landing/google-play-badge" in content

    def test_ya_no_dice_que_no_hace_falta_instalar_nada(self, client):
        assert "sin instalar nada" not in client.get("/").content.decode()


@pytest.mark.django_db
class TestLandingSinDesbordeEnMobile:
    def test_las_filas_de_capturas_no_usan_gutter_g5_en_pantallas_chicas(self, client):
        # g-5 en mobile suma márgenes negativos de 1,5rem contra 0,75rem de relleno del
        # contenedor: la fila sobresale 12 px y aparece scroll horizontal.
        content = client.get("/").content.decode()
        assert 'class="row align-items-center g-5' not in content
        assert content.count("g-4 g-lg-5") == 4
