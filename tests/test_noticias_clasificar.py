import pytest

import noticias_clasificar as nc


@pytest.mark.parametrize("titulo, etiqueta", [
    ("Detienen a banda dedicada a la extorsión de transportistas en Trujillo", "Extorsión"),
    ("Reportan secuestro de empresario en Piura", "Secuestro"),
    ("Sicarios asesinan a chofer de combi", "Homicidio / sicariato"),
    ("Robo de celular a estudiante", "Robo de dinero, cartera, celular"),
])
def test_inseguridad_hechos(titulo, etiqueta):
    score, etiquetas = nc.clasificar("inseguridad", titulo)
    assert etiqueta in etiquetas
    assert score > 1


@pytest.mark.parametrize("titulo", [
    "Denuncian intento de secuestro de empresario en Piura",
    "Encuesta revela alta percepción de inseguridad en Lima",
    "Percepción de inseguridad tras asalto a mano armada",
    "Sedapal anuncia corte de agua en San Juan de Lurigancho",
])
def test_inseguridad_descarta(titulo):
    assert nc.clasificar("inseguridad", titulo) is None


def test_percepcion_con_delito_concreto_se_conserva():
    _, etiquetas = nc.clasificar("inseguridad", "Percepción de inseguridad y extorsión a transportistas")
    assert etiquetas == ["Extorsión"]


@pytest.mark.parametrize("titulo, etiqueta", [
    ("Sedapal anuncia corte de agua en San Juan de Lurigancho", "Agua por red pública"),
    ("Apagón deja sin luz a vecinos de Arequipa", "Energía eléctrica"),
    ("Recojo de residuos sólidos se suspende en Chiclayo", "Residuos sólidos"),
    ("Obras de alcantarillado en Piura", "Alcantarillado"),
])
def test_servicios(titulo, etiqueta):
    _, etiquetas = nc.clasificar("servicios", titulo)
    assert etiqueta in etiquetas


def test_sin_texto_o_area_desconocida():
    assert nc.clasificar("inseguridad", "") is None
    assert nc.clasificar("otra", "extorsión") is None
    assert nc.clasificar("servicios", "Real Madrid gana la final") is None


def test_etiquetas_dentro_del_catalogo():
    casos = {
        "inseguridad": ["Reportan secuestro de empresario en Piura", "Robo de celular a estudiante"],
        "servicios": ["Apagón deja sin luz a vecinos de Arequipa", "Obras de alcantarillado en Piura"],
    }
    for area, titulos in casos.items():
        catalogo = set(nc.temas_catalogo(area))
        for t in titulos:
            assert set(nc.clasificar(area, t)[1]) <= catalogo
    assert nc.temas_catalogo("otra") == []


def test_tipo_fuente():
    assert nc.tipo_fuente("Infobae", "https://www.infobae.com/peru/x") == nc.TIPO_NOTICIAS
    assert nc.tipo_fuente("", "https://www.facebook.com/x") == nc.TIPO_REDES
