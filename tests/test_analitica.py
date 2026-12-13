import analitica as an


def test_tokens_quita_fuente_y_stopwords():
    tk = an.tokens("Capturan banda de extorsionadores en Trujillo - La República")
    assert tk == {"capturan", "banda", "extorsionadores", "trujillo"}


def test_agrupar_mismo_dia():
    items = [
        {"titulo": "Capturan banda de extorsionadores en Trujillo", "fecha_pub": "2026-12-10T08:00"},
        {"titulo": "Policía captura banda de extorsionadores en Trujillo", "fecha_pub": "2026-12-10T15:00"},
        {"titulo": "Capturan banda de extorsionadores en Trujillo", "fecha_pub": "2026-12-11"},
        {"titulo": "Corte de agua en Surco", "fecha_pub": "2026-12-10"},
        {"titulo": "", "fecha_pub": "2026-12-10"},
    ]
    assert an.agrupar(items) == [[0, 1], [2], [3], [4]]


def test_departamento():
    assert an.departamento("Trujillo") == "La Libertad"
    assert an.departamento("ÁNCASH") == "Áncash"
    assert an.departamento("Cusco") == "Cusco"
    assert an.departamento("Miraflores") == "Lima"


def test_por_departamento_cuenta_una_vez():
    items = [
        {"ubigeo": ["Trujillo", "La Libertad"], "temas": ["Extorsión"]},
        {"ubigeo": ["Surco"], "temas": []},
    ]
    df = an.por_departamento(items).set_index(["departamento", "tema"])
    assert df.loc[("La Libertad", "Extorsión"), "notas"] == 1
    assert df.loc[("Lima", "sin tema"), "notas"] == 1
    assert an.por_departamento([]).empty


def test_eco_publicaciones():
    catalogo = [
        {"tipo": "boletin", "fecha": "2026-03-01", "titulo": "Boletín"},
        {"tipo": "microdatos", "fecha": "2026-03-01", "titulo": "Base"},
        {"tipo": "publicacion", "fecha": "2025-12-01", "titulo": "Anterior"},
    ]
    menciones = [{"fecha_pub": f} for f in ("2026-03-01", "2026-03-01", "2026-03-15", "2026-03-16", "")]
    df = an.eco_publicaciones(catalogo, menciones)
    assert df.to_dict("records") == [
        {"fecha": "2026-03-01", "producto": "Boletín", "menciones": 3, "dias_con_eco": 2}
    ]
