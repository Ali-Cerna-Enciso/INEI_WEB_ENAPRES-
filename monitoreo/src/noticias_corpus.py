"""Corpus mensual de noticias temáticas: JSON que solo crece."""
from __future__ import annotations

import hashlib
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode
from zoneinfo import ZoneInfo

from filtro import norm, parse_fecha, url_real
from noticias_clasificar import clasificar, tipo_fuente
from rutas import datos as datos_dir

LIMA = ZoneInfo("America/Lima")
ANIO = 2026
AREAS = ("inseguridad", "servicios")
DROP_QS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
           "fbclid", "gclid", "oc", "hl", "gl", "ceid"}

DEPTOS = (
    "Amazonas", "Áncash", "Ancash", "Apurímac", "Apurimac", "Arequipa",
    "Ayacucho", "Cajamarca", "Callao", "Cusco", "Cuzco", "Huancavelica",
    "Huánuco", "Huanuco", "Ica", "Junín", "Junin", "La Libertad",
    "Lambayeque", "Lima", "Loreto", "Madre de Dios", "Moquegua", "Pasco",
    "Piura", "Puno", "San Martín", "San Martin", "Tacna", "Tumbes", "Ucayali",
)
DISTRITOS = (
    "Comas", "San Juan de Lurigancho", "Villa El Salvador", "San Martín de Porres",
    "Ate", "San Juan de Miraflores", "Villa María del Triunfo", "Los Olivos",
    "Santiago de Surco", "Chorrillos", "Puente Piedra", "Carabayllo",
    "Independencia", "Rímac", "Rimac", "La Victoria", "El Agustino",
    "San Miguel", "Miraflores", "Surquillo", "Barranco", "Breña",
    "Trujillo", "Chiclayo", "Piura", "Arequipa", "Cusco", "Iquitos",
    "Huancayo", "Pucallpa", "Chimbote", "Tacna", "Ica", "Juliaca",
)


def ahora_lima() -> datetime:
    return datetime.now(LIMA)


def raiz_noticias() -> Path:
    return datos_dir() / "noticias"


def dir_area(area: str) -> Path:
    return raiz_noticias() / area


def indice_path() -> Path:
    return raiz_noticias() / "indice.json"


def write_json(path: Path, obj, indent=2) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(
        __import__("json").dumps(obj, ensure_ascii=False, indent=indent),
        encoding="utf-8",
    )
    tmp.replace(path)


def read_json(path: Path, default=None):
    import json
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def canon_url(url: str) -> str:
    u = url_real((url or "").strip())
    if not u:
        return ""
    try:
        p = urlparse(u)
        qs = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
              if k.lower() not in DROP_QS]
        host = (p.netloc or "").lower()
        path = (p.path or "").rstrip("/") or "/"
        return urlunparse((p.scheme or "https", host, path, "", urlencode(qs), ""))
    except Exception:
        return u.rstrip("/").lower()


def item_id(url: str) -> str:
    return hashlib.sha1(canon_url(url).encode("utf-8", "replace")).hexdigest()[:16]


def titulo_clave(titulo: str, fuente: str) -> str:
    t = re.sub(r"\s*[-–|]\s*(x\.com|instagram\.com|facebook\.com|tiktok|youtube)\s*$",
               "", titulo or "", flags=re.I)
    return f"{norm(t)[:110]}|{norm(fuente)}"


def ubigeo_hint(titulo: str, snippet: str = "") -> list[str]:
    blob = norm(f"{titulo} {snippet}")
    hits = []
    for nombre in list(DISTRITOS) + list(DEPTOS):
        n = norm(nombre)
        if not n:
            continue
        if re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", blob):
            if nombre not in hits:
                hits.append(nombre)
        if len(hits) >= 3:
            break
    return hits


def load_mes(area: str, mes: str) -> dict:
    path = dir_area(area) / f"{mes}.json"
    data = read_json(path, None)
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        return data
    return {"mes": mes, "actualizado": "", "items": []}


def save_mes(area: str, data: dict) -> None:
    mes = data["mes"]
    data["n"] = len(data.get("items") or [])
    write_json(dir_area(area) / f"{mes}.json", data)


def meses_guardados(area: str) -> list[str]:
    d = dir_area(area)
    if not d.exists():
        return []
    return sorted(p.stem for p in d.glob("2026-*.json"))


def load_indice() -> dict:
    data = read_json(indice_path(), None)
    if isinstance(data, dict):
        return data
    return {
        "actualizado": "",
        "backfill_2026": False,
        "last_run": "",
        "last_modo": "",
        "areas": {},
    }


def reconstruir_indice(extra: dict | None = None) -> dict:
    areas = {}
    for area in AREAS:
        meses = {}
        n = 0
        for mes in meses_guardados(area):
            bloque = load_mes(area, mes)
            k = len(bloque.get("items") or [])
            meses[mes] = k
            n += k
        areas[area] = {"n": n, "meses": meses}
    ind = load_indice()
    ind["actualizado"] = ahora_lima().strftime("%Y-%m-%d %H:%M")
    ind["areas"] = areas
    if extra:
        ind.update(extra)
    write_json(indice_path(), ind)
    return ind


def necesita_backfill() -> bool:
    ind = load_indice()
    if ind.get("backfill_2026"):
        return False
    return not any(meses_guardados(a) for a in AREAS)


def load_area(area: str, desde: str | None = None, hasta: str | None = None) -> list[dict]:
    out = []
    for mes in meses_guardados(area):
        if desde and mes < desde[:7]:
            continue
        if hasta and mes > hasta[:7]:
            continue
        for it in load_mes(area, mes).get("items") or []:
            f = (it.get("fecha_pub") or "")[:10]
            if desde and f < desde:
                continue
            if hasta and f > hasta:
                continue
            if it.get("descartar"):
                continue
            out.append(it)
    out.sort(key=lambda r: (r.get("fecha_pub") or "", r.get("titulo") or ""), reverse=True)
    return out


def urls_area(area: str) -> set[str]:
    return {canon_url(it.get("url", "")) for it in load_area(area)} - {""}


def item_desde_fila(row: dict, area: str, colector: str) -> dict | None:
    url = (row.get("url") or "").strip()
    titulo = (row.get("titulo") or "").strip()
    if not url or not titulo:
        return None
    fecha = parse_fecha(row.get("fecha_pub"))
    if not fecha or fecha.year != ANIO:
        return None
    hoy = ahora_lima().date()
    if fecha > hoy:
        return None
    temas = row.get("temas")
    if isinstance(temas, str):
        temas = [t for t in temas.split(";") if t]
    elif not isinstance(temas, list):
        temas = []
    snip = (row.get("snippet") or "")[:280]
    try:
        score = int(row.get("score") or 1)
    except (TypeError, ValueError):
        score = 1
    return {
        "id": item_id(url),
        "url": url,
        "url_canon": canon_url(url),
        "titulo": titulo,
        "fuente": (row.get("fuente") or "").strip(),
        "tipo_fuente": tipo_fuente(row.get("fuente") or "", url),
        "colector": colector,
        "fecha_pub": fecha.isoformat(),
        "fecha_hecho": None,
        "snippet": snip,
        "temas": temas,
        "descartar": False,
        "ubigeo": ubigeo_hint(titulo, snip),
        "score": score,
        "query": row.get("query") or "",
        "area": area,
        "cluster_id": None,
    }


def _rellenar(prev: dict, it: dict) -> bool:
    """Completa los huecos de prev con it, sin pisar lo ya guardado. True si cambió."""
    antes = dict(prev)
    if not prev.get("snippet") and it.get("snippet"):
        prev["snippet"] = it["snippet"]
    if it.get("temas") and (not prev.get("temas") or prev.get("descartar")):
        prev["temas"] = it["temas"]
        prev["descartar"] = False
    if not prev.get("ubigeo") and it.get("ubigeo"):
        prev["ubigeo"] = it["ubigeo"]
    if not prev.get("tipo_fuente") and it.get("tipo_fuente"):
        prev["tipo_fuente"] = it["tipo_fuente"]
    return prev != antes


def merge_items(existentes: list[dict], nuevos: list[dict]) -> tuple[list[dict], int, int]:
    """Une por URL canónica / título+fuente. Nunca borra lo ya guardado.

    Devuelve (items, n_nuevos, n_rellenados).
    """
    best: dict[str, dict] = {}
    orden: list[str] = []

    def clave(it: dict) -> str:
        return (it.get("url_canon") or canon_url(it.get("url", ""))
                or titulo_clave(it.get("titulo", ""), it.get("fuente", ""))
                or it.get("id") or "")

    for it in existentes:
        k = clave(it)
        if not k:
            continue
        if k in best:
            _rellenar(best[k], it)
            continue
        best[k] = it
        orden.append(k)
    n_nuevo = n_relleno = 0
    ahora = ahora_lima().strftime("%Y-%m-%d %H:%M")
    for it in nuevos:
        k = clave(it)
        if not k:
            continue
        prev = best.get(k)
        if prev is None:
            it = dict(it)
            it["agregado"] = ahora
            best[k] = it
            orden.append(k)
            n_nuevo += 1
        elif _rellenar(prev, it):
            n_relleno += 1
    seen, out = set(), []
    for k in orden:
        if k in seen or k not in best:
            continue
        seen.add(k)
        out.append(best[k])
    out.sort(key=lambda r: (r.get("fecha_pub") or "", r.get("titulo") or ""), reverse=True)
    return out, n_nuevo, n_relleno


def incorporar(area: str, filas: list[dict], colector: str) -> dict:
    por_mes: dict[str, list] = {}
    n_ok = 0
    for row in filas:
        it = item_desde_fila(row, area, colector)
        if not it:
            continue
        por_mes.setdefault(it["fecha_pub"][:7], []).append(it)
        n_ok += 1
    n_nuevo = 0
    for mes, nuevos in sorted(por_mes.items()):
        bloque = load_mes(area, mes)
        previos = bloque.get("items") or []
        mezclados, added, rellenos = merge_items(previos, nuevos)
        n_nuevo += added
        if not added and not rellenos and len(mezclados) == len(previos):
            continue
        bloque["items"] = mezclados
        bloque["mes"] = mes
        bloque["actualizado"] = ahora_lima().strftime("%Y-%m-%d %H:%M")
        save_mes(area, bloque)
    return {"area": area, "colector": colector, "crudo": len(filas),
            "ok": n_ok, "nuevos": n_nuevo, "meses": sorted(por_mes)}


def reclasificar_existentes(areas: tuple[str, ...] | None = None) -> dict:
    """Reetiqueta el JSON ya guardado y une copias de la misma URL; no borra notas distintas."""
    areas = areas or AREAS
    resumen = {}
    for area in areas:
        n_ok = n_desc = n_tema = n_unidos = 0
        for mes in meses_guardados(area):
            bloque = load_mes(area, mes)
            nuevos = []
            for it in bloque.get("items") or []:
                it = dict(it)
                it["url"] = url_real(it.get("url") or "")
                it["url_canon"] = canon_url(it["url"])
                it["id"] = item_id(it["url"])
                r = clasificar(area, it.get("titulo") or "",
                               it.get("snippet") or "", it.get("url") or "")
                it["tipo_fuente"] = tipo_fuente(it.get("fuente") or "",
                                                it.get("url") or "")
                it["ubigeo"] = ubigeo_hint(it.get("titulo") or "",
                                           it.get("snippet") or "")
                if r is None:
                    it["descartar"] = True
                    n_desc += 1
                else:
                    s, cats = r
                    it["temas"] = cats
                    it["score"] = s
                    it["descartar"] = False
                    n_ok += 1
                    if cats:
                        n_tema += 1
                nuevos.append(it)
            unidos, _, _ = merge_items(nuevos, [])
            n_unidos += len(nuevos) - len(unidos)
            nuevos = unidos
            if nuevos == bloque.get("items"):
                continue
            bloque["items"] = nuevos
            bloque["actualizado"] = ahora_lima().strftime("%Y-%m-%d %H:%M")
            save_mes(area, bloque)
        resumen[area] = {"conservados": n_ok, "descartar": n_desc, "con_tema": n_tema,
                         "copias_unidas": n_unidos}
    reconstruir_indice()
    return resumen


def ventana_incremental(lookback_dias: int = 7) -> tuple[date, date]:
    """Si se saltan días, la siguiente corrida cubre el hueco (mín. 7 días)."""
    hoy = ahora_lima().date()
    ind = load_indice()
    last = None
    raw = (ind.get("last_run") or "")[:10]
    if raw:
        try:
            last = datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            last = None
    inicio = hoy - timedelta(days=lookback_dias)
    if last:
        hueco = last - timedelta(days=1)
        if hueco < inicio:
            inicio = hueco
    if inicio.year < ANIO:
        inicio = date(ANIO, 1, 1)
    return inicio, hoy
