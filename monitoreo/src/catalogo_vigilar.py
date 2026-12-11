"""Vigila colecciones INEI en gob.pe y lista productos de las series del catálogo que faltan.

Escribe datos/catalogo_pendientes.json (solo si cambió) e imprime un resumen en Markdown.
"""
from __future__ import annotations

import html as htmlmod
import json
import os
import re
import sys
import time
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filtro import hoy_lima, parse_fecha, request  # noqa: E402
from rutas import datos  # noqa: E402

GOB = "https://www.gob.pe"
VENTANA_DIAS = 365
# (colección gob.pe, tema del catálogo, tipo, patrón del título que define la serie)
SERIES = (
    ("6094", "Seguridad ciudadana", "boletin", r"semestre m[oó]vil"),
    ("98311", "Servicios básicos", "boletin", r"a[ñn]o m[oó]vil"),
    ("21831", "Seguridad ciudadana", "publicacion", r"^Victimizaci[oó]n en el Per[uú]"),
    ("21831", "Servicios básicos", "publicacion",
     r"^Acceso a los servicios b[aá]sicos en el Per[uú],? \d{4}$"),
    ("21867", "General", "publicacion",
     r"Encuesta Nacional de Programas Presupuestales"
     r"|Evoluci[oó]n de los Indicadores de Programas Presupuestales"),
)
TARJETA = re.compile(
    r'(?:<div class="border-b[^"]*">\s*([^<]*?)\s*</div>\s*)?'
    r'<a class="leading-6 font-bold" href="(/institucion/inei/informes-publicaciones/(\d+)-[^"]+)">'
    r'([^<]+)</a>')
PDF = re.compile(r'https://cdn\.www\.gob\.pe/uploads/document/file/[^"\s]+?\.pdf[^"\s]*')


def tarjetas(coleccion: str) -> list[dict]:
    url = f"{GOB}/institucion/inei/colecciones/{coleccion}?sheet=1&sort_by=recent"
    h = request(url, timeout=40).decode("utf-8", "replace")
    out = []
    for fecha, href, gid, titulo in TARJETA.findall(h):
        f = parse_fecha(fecha)
        out.append({"id": gid, "titulo": " ".join(htmlmod.unescape(titulo).split()),
                    "fecha": f.isoformat() if f else "", "pagina": GOB + href})
    return out


def ids_catalogo(items: list[dict]) -> set[str]:
    ids = set()
    for x in items:
        ids.update(re.findall(r"/(\d{6,8})-", x.get("url") or ""))
    return ids


def pdf_de(pagina: str) -> str:
    try:
        h = request(pagina, timeout=30).decode("utf-8", "replace")
    except Exception:
        return ""
    m = PDF.search(h)
    return htmlmod.unescape(m.group(0)) if m else ""


def pendientes(items: list[dict]) -> list[dict]:
    en_catalogo = ids_catalogo(items)
    corte = (hoy_lima() - timedelta(days=VENTANA_DIAS)).isoformat()
    cache_col: dict[str, list[dict]] = {}
    out, vistos = [], set()
    for coleccion, tema, tipo, patron in SERIES:
        if coleccion not in cache_col:
            try:
                cache_col[coleccion] = tarjetas(coleccion)
            except Exception as e:
                print(f"[AVISO] colección {coleccion}: {e}")
                cache_col[coleccion] = []
            else:
                if not cache_col[coleccion]:
                    print(f"[AVISO] colección {coleccion}: 0 tarjetas leídas; "
                          "¿cambió el HTML de gob.pe? El resultado no es confiable.")
            time.sleep(1)
        for t in cache_col[coleccion]:
            if t["id"] in en_catalogo or t["id"] in vistos:
                continue
            if not re.search(patron, t["titulo"], re.I):
                continue
            if not t["fecha"] or t["fecha"] < corte:
                continue
            vistos.add(t["id"])
            out.append({**t, "coleccion": coleccion, "tema": tema, "tipo": tipo,
                        "pdf": pdf_de(t["pagina"])})
    out.sort(key=lambda r: r["fecha"], reverse=True)
    return out


def main() -> int:
    ruta_cat = datos() / "catalogo.json"
    items = json.loads(ruta_cat.read_text(encoding="utf-8"))
    pend = pendientes(items)
    dest = datos() / "catalogo_pendientes.json"
    nuevo = {"pendientes": pend}
    try:
        previo = json.loads(dest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        previo = None
    if previo != nuevo:
        dest.write_text(json.dumps(nuevo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"### Catálogo: {len(pend)} producto(s) INEI sin cargar ({hoy_lima()})")
    for p in pend:
        print(f"- {p['fecha']} · [{p['titulo']}]({p['pagina']}) · {p['tema']} / {p['tipo']}"
              + (f" · [PDF]({p['pdf']})" if p["pdf"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
