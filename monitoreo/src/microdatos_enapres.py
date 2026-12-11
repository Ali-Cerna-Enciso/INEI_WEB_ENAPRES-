"""Índice de microdatos ENAPRES del portal INEI: años, módulos y enlaces de descarga.

Escribe catalogo/microdatos.json (solo si cambió). Por defecto consulta el último año
guardado y los siguientes hasta el actual; --todo reconstruye desde 2010.
"""
from __future__ import annotations

import argparse
import html as htmlmod
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filtro import UA, hoy_lima, sin_proxy  # noqa: E402
from rutas import web  # noqa: E402

PORTAL = "https://proyectos.inei.gob.pe/microdatos/"
SITIO = "https://proyectos.inei.gob.pe"
ENCUESTA = "Encuesta Nacional de Programas Presupuestales - ENAPRES"
PRIMER_ANIO = 2010
PAUSA = 1
OPCION = re.compile(r'<option value="(\d+)"\s*>([^<]+)')
FILA = re.compile(r"<tr>(.*?)</tr>", re.S)
CELDA = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
DESCARGA = re.compile(r'href="(/iinei/srienaho/descarga/(SPSS|DBF|CSV)/[^"]+)"', re.I)


def destino() -> str:
    return str(web() / "catalogo" / "microdatos.json")


def _post(pagina: str, campos: dict) -> str:
    cuerpo = urllib.parse.urlencode(campos).encode("ascii")
    req = urllib.request.Request(PORTAL + pagina, data=cuerpo, headers={
        "User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"})
    with sin_proxy().open(req, timeout=40) as r:
        return r.read().decode("latin-1")


def _texto(s: str) -> str:
    return " ".join(htmlmod.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def periodos(anio: int) -> list[tuple[str, str]]:
    h = _post("CambiaAnio.asp", {"bandera": "1", "_cmbEncuesta": ENCUESTA,
                                 "_cmbAnno": str(anio), "_cmbEncuesta0": ENCUESTA})
    return [(cod, _texto(nom)) for cod, nom in OPCION.findall(h)]


def modulos(anio: int, periodo: str) -> list[dict]:
    h = _post("cambiaPeriodo.asp", {"bandera": "1", "_cmbEncuesta": ENCUESTA,
                                    "_cmbAnno": str(anio), "_cmbTrimestre": periodo})
    out = []
    for fila in FILA.findall(h):
        celdas = CELDA.findall(fila)
        enlaces = {fmt.lower(): SITIO + href for href, fmt in DESCARGA.findall(fila)}
        if len(celdas) < 7 or not enlaces:
            continue
        cod_enc, cod_mod = _texto(celdas[3]), _texto(celdas[5])
        out.append({"codigo": cod_mod, "nombre": _texto(celdas[6]),
                    "ficha": f"{PORTAL}VerificaFicha.asp?CE={cod_enc}&MO={cod_mod}",
                    **enlaces})
    return out


def bloques_de(anio: int) -> list[dict]:
    out = []
    for cod, nombre in periodos(anio):
        time.sleep(PAUSA)
        mods = modulos(anio, cod)
        if mods:
            out.append({"anio": str(anio), "periodo": nombre, "modulos": mods})
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--todo", action="store_true", help="reconstruye todos los años")
    args = p.parse_args(argv)
    ruta = destino()
    try:
        with open(ruta, encoding="utf-8") as fh:
            previo = json.load(fh)
    except (OSError, ValueError):
        previo = {"bloques": []}
    bloques = [] if args.todo else list(previo.get("bloques") or [])
    anios = [int(b["anio"]) for b in bloques]
    desde = max(anios) if anios else PRIMER_ANIO
    for anio in range(desde, hoy_lima().year + 1):
        try:
            nuevos = bloques_de(anio)
        except Exception as e:
            print(f"[AVISO] microdatos {anio}: {e}")
            continue
        if nuevos:
            bloques = [b for b in bloques if b["anio"] != str(anio)] + nuevos
        time.sleep(PAUSA)
    bloques.sort(key=lambda b: (b["anio"], b["periodo"]), reverse=True)
    nuevo = {"fuente": PORTAL, "encuesta": ENCUESTA, "bloques": bloques}
    if nuevo != previo:
        with open(ruta, "w", encoding="utf-8") as fh:
            json.dump(nuevo, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
    n = sum(len(b["modulos"]) for b in bloques)
    print(f"microdatos ENAPRES: {len({b['anio'] for b in bloques})} años, {n} módulos -> {ruta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
