from datetime import date

import pytest

import filtro


def test_norm():
    assert filtro.norm("Perú ÁNCASH") == "peru ancash"
    assert filtro.norm(None) == ""


def test_clean_html():
    assert filtro.clean_html("<p>Hola&nbsp;<b>mundo</b></p>\n ") == "Hola mundo"


@pytest.mark.parametrize("raw, esperado", [
    ("Sun, 13 Dec 2026 03:00:00 GMT", date(2026, 12, 12)),
    ("2026-12-13T10:00:00Z", date(2026, 12, 13)),
    ("2026-12-13", date(2026, 12, 13)),
    ("20261213T101010Z", date(2026, 12, 13)),
    ("5 de setiembre de 2026", date(2026, 9, 5)),
    ("31 de febrero de 2026", None),
    ("", None),
    ("sin fecha", None),
])
def test_parse_fecha(raw, esperado):
    assert filtro.parse_fecha(raw) == esperado


def test_es_fresco(monkeypatch):
    monkeypatch.setattr(filtro, "hoy_lima", lambda: date(2026, 12, 13))
    assert filtro.es_fresco("2026-12-10", horizonte=7)
    assert not filtro.es_fresco("2026-11-01", horizonte=7)
    assert not filtro.es_fresco("2026-12-20", horizonte=7)
    assert filtro.es_fresco("2026-01-02", horizonte=None)
    assert not filtro.es_fresco("2025-12-31", horizonte=None)
    assert not filtro.es_fresco("", horizonte=None)


def test_url_real_bing():
    url = "https://www.bing.com/news/apiclick.aspx?ref=x&url=https%3A%2F%2Fexample.pe%2Fnota&tid=1"
    assert filtro.url_real(url) == "https://example.pe/nota"
    assert filtro.url_real("https://example.pe/otra") == "https://example.pe/otra"


def test_clave_dedup():
    assert filtro.clave_dedup("Título X - x.com", "Fuente") == filtro.clave_dedup("Título X", "Fuente")
    assert filtro.clave_dedup("", "", "https://A.com/Á") == "https://a.com/a"


def test_gnews_rss_url():
    url = filtro.gnews_rss_url("enapres", "1d")
    assert "q=enapres+when%3A1d" in url
    assert url.endswith("gl=PE&ceid=PE:es-419")
    assert filtro.gnews_rss_url("enapres when:7d", "1d").count("when") == 1


def test_parse_gnews_items():
    xml = b"""<rss><channel>
      <item>
        <title>ENAPRES 2026 - Medio</title>
        <link>https://www.bing.com/news/apiclick.aspx?url=https%3A%2F%2Fmedio.pe%2Fa</link>
        <pubDate>Sat, 12 Dec 2026 15:00:00 GMT</pubDate>
        <description>&lt;b&gt;texto&lt;/b&gt;</description>
        <source url="https://medio.pe">Medio</source>
      </item>
    </channel></rss>"""
    (it,) = filtro.parse_gnews_items(xml)
    assert it["url"] == "https://medio.pe/a"
    assert it["desc"] == "texto"
    assert it["fuente"] == "Medio"
