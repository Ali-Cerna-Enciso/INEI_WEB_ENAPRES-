"""Repositorios académicos abiertos: LA Referencia (ALICIA Perú), OpenAIRE y
repositorios universitarios peruanos DSpace 7 (búsqueda en texto completo)."""
import json
import os
import re
import sys
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filtro import (alerta_titulo, clean_html, guardar_csv, hoy_lima,
                    load_taxonomy, norm, parse_fecha, request, score)

LAREF_API = "https://www.lareferencia.info/vufind/api/v1/search"
OPENAIRE_API = "https://api.openaire.eu/search/publications"
QUERIES = ["ENAPRES", '"Encuesta Nacional de Programas Presupuestales"']

FORMATOS_LAREF = {
    "article": "Artículo",
    "masterthesis": "Tesis",
    "doctoralthesis": "Tesis",
    "bachelorthesis": "Tesis",
    "thesis": "Tesis",
    "report": "Informe",
    "book": "Libro",
    "bookpart": "Capítulo",
    "conferenceobject": "Ponencia",
}

# DSpace 7 indexa el texto completo de los PDF; LA Referencia solo cosecha metadatos
# (2026-12-15: 4 resultados ENAPRES en LA Referencia vs 167 en estos repositorios).
DSPACE_PE = {
    "UPC": "repositorioacademico.upc.edu.pe",
    "UPCH": "repositorio.upch.edu.pe",
    "USIL": "repositorio.usil.edu.pe",
    "UNFV": "repositorio.unfv.edu.pe",
    "UNCP": "repositorio.uncp.edu.pe",
    "UNSAAC": "repositorio.unsaac.edu.pe",
    "UNSA": "repositorio.unsa.edu.pe",
    "UPeU": "repositorio.upeu.edu.pe",
    "UNC": "repositorio.unc.edu.pe",
    "UNI": "repositorio.uni.edu.pe",
    "PUCP": "repositorio.pucp.edu.pe",
    "UCSM": "repositorio.ucsm.edu.pe",
    "UARM": "repositorio.uarm.edu.pe",
    "ESAN": "repositorio.esan.edu.pe",
    "UNJBG": "repositorio.unjbg.edu.pe",
    "UNAP": "repositorio.unap.edu.pe",
    "UNAS": "repositorio.unas.edu.pe",
}

# El WAF de UPC responde 403 a un UA de navegador sin JS; uno de bot honesto pasa.
HEADERS_DSPACE = {"Accept": "application/json", "User-Agent": "Mozilla/5.0 monitoreo-enapres"}

TIPOS_DSPACE = {
    "c_7a1f": "Tesis", "c_bdcc": "Tesis", "c_db06": "Tesis", "c_46ec": "Tesis",
    "thesis": "Tesis", "c_6501": "Artículo", "article": "Artículo",
    "c_93fc": "Informe", "report": "Informe", "c_2f33": "Libro", "book": "Libro",
}

PISTAS_PE = ("peru", "inei", "lima", "arequipa", "cusco", "piura", "trujillo",
             "mininter", "minsa", "midis", "concytec", "alicia")


def _texto_oaf(val):
    """Extrae texto de un campo OpenAIRE (puede ser dict {'$': ...}, lista o str)."""
    if isinstance(val, list):
        val = val[0] if val else ""
    if isinstance(val, dict):
        return clean_html(val.get("$") or "")
    return clean_html(str(val or ""))


def _url_oaf(oaf):
    """Devuelve (url_principal, pdf_url) desde children.instance o pid."""
    insts = (oaf.get("children") or {}).get("instance") or []
    if isinstance(insts, dict):
        insts = [insts]
    urls, pdfs = [], []
    for inst in insts:
        wr = inst.get("webresource") or []
        if isinstance(wr, dict):
            wr = [wr]
        for w in wr:
            u = _texto_oaf(w.get("url")) if isinstance(w, dict) else ""
            if not u.startswith("http"):
                continue
            if u.lower().endswith(".pdf") or "/download/" in u.lower():
                pdfs.append(u)
            else:
                urls.append(u)
    pids = oaf.get("pid") or []
    if isinstance(pids, dict):
        pids = [pids]
    for p in pids:
        if not isinstance(p, dict):
            continue
        cls = (p.get("@classid") or "").lower()
        val = (p.get("$") or "").strip()
        if cls == "doi" and val:
            urls.insert(0, val if val.startswith("http") else f"https://doi.org/{val}")
        elif cls == "handle" and val:
            urls.append(val if val.startswith("http") else f"https://hdl.handle.net/{val}")
    principal = urls[0] if urls else (pdfs[0] if pdfs else "")
    pdf = pdfs[0] if pdfs and pdfs[0] != principal else ""
    return principal, pdf


def _tipo_oaf(oaf):
    rt = oaf.get("resourcetype") or {}
    if isinstance(rt, list):
        rt = rt[0] if rt else {}
    cls = ((rt.get("@classname") or rt.get("@classid") or "") if isinstance(rt, dict) else "").lower()
    if "thesis" in cls or "dissertation" in cls:
        return "Tesis"
    if "report" in cls:
        return "Informe"
    if "preprint" in cls:
        return "Preprint"
    if "article" in cls:
        return "Artículo"
    return ""


def _es_peruano_texto(texto_norm, url="", rec_id=""):
    if (rec_id or "").upper().startswith("PE_"):
        return True
    if ".pe/" in (url or "").lower() or (url or "").lower().endswith(".pe"):
        return True
    return any(p in texto_norm for p in PISTAS_PE)


def _recolectar_openaire(anio, ancla, temas, excl):
    seen, rows = set(), []
    for i, q in enumerate(QUERIES):
        if i:
            time.sleep(1)
        params = {
            "keywords": q,
            "fromDateAccepted": f"{anio}-01-01",
            "format": "json",
            "size": "50",
            "sortBy": "dateofcollection,descending",
        }
        url_api = OPENAIRE_API + "?" + urllib.parse.urlencode(params)
        try:
            data = json.loads(request(url_api, timeout=35).decode("utf-8", "replace"))
        except Exception as e:
            print(f"[AVISO] openaire falló ({q}): {e}")
            continue
        res = ((data.get("response") or {}).get("results") or {}).get("result") or []
        if isinstance(res, dict):
            res = [res]
        for item in res:
            oaf = ((item.get("metadata") or {}).get("oaf:entity") or {}).get("oaf:result") or {}
            titulo = _texto_oaf(oaf.get("title"))
            desc = _texto_oaf(oaf.get("description"))
            pub = _texto_oaf(oaf.get("publisher")) or "OpenAIRE"
            fecha_raw = _texto_oaf(oaf.get("dateofacceptance"))
            fecha = parse_fecha(fecha_raw)
            if not fecha or fecha.year < anio:
                continue
            url, pdf = _url_oaf(oaf)
            if not titulo or not url or url in seen:
                continue
            seen.add(url)
            nt, nd = norm(titulo), norm(desc)
            if not _es_peruano_texto(f"{nt} {nd} {norm(pub)}", url=url):
                continue
            ancla_visible = any(a in nt or a in nd for a in ancla)
            r = score(nt, nd + " " + norm(q.strip('"')), ancla, temas, excl)
            if r is None:
                continue
            s, cats, veto = r
            alert = ";".join(x for x in (veto, alerta_titulo(nt)) if x)
            row = {
                "fecha_pub": fecha.isoformat(),
                "fuente": f"OpenAIRE/{pub[:45]}",
                "titulo": titulo,
                "snippet": desc[:220],
                "url": url,
                "query": f"openaire:{q}",
                "score": s,
                "temas": ";".join(cats),
                "alerta_ruido": alert,
            }
            doc_tipo = _tipo_oaf(oaf)
            if doc_tipo:
                row["doc_tipo"] = doc_tipo
            if pdf:
                row["pdf_url"] = pdf
            if not ancla_visible:
                row["match_fulltext"] = True
            rows.append(row)
    return rows


def _fecha_laref(pub_dates, anio):
    for d in pub_dates or []:
        s = str(d or "").strip()
        f = parse_fecha(s)
        if f:
            return f.isoformat() if f.year >= anio else ""
        m = re.match(r"^(\d{4})$", s)
        if m and int(m.group(1)) >= anio:
            # Fecha determinística cuando el repositorio solo expone el año.
            return f"{m.group(1)}-01-01"
    return ""


def _recolectar_lareferencia(anio, ancla, temas, excl):
    seen, rows = set(), []
    fields = ["id", "title", "publicationDates", "urls", "formats", "summary", "authors"]
    for i, q in enumerate(QUERIES):
        if i:
            time.sleep(1)
        params = [("lookfor", q), ("type", "AllFields"), ("limit", "30")]
        params += [("field[]", f) for f in fields]
        url_api = LAREF_API + "?" + urllib.parse.urlencode(params)
        try:
            data = json.loads(request(url_api, timeout=30).decode("utf-8", "replace"))
        except Exception as e:
            print(f"[AVISO] lareferencia falló ({q}): {e}")
            continue
        for rec in data.get("records") or []:
            rec_id = rec.get("id") or ""
            if rec_id in seen:
                continue
            seen.add(rec_id)
            fecha_iso = _fecha_laref(rec.get("publicationDates"), anio)
            if not fecha_iso:
                continue
            titulo = clean_html(rec.get("title") or "")
            summary = " ".join(clean_html(x) for x in (rec.get("summary") or []) if x)
            urls = [u.get("url") for u in (rec.get("urls") or [])
                    if isinstance(u, dict) and (u.get("url") or "").startswith("http")]
            if not titulo or not urls:
                continue
            url = urls[0]
            pdf = next((u for u in urls if u.lower().endswith(".pdf") and u != url), "")
            nt, nd = norm(titulo), norm(summary)
            if not _es_peruano_texto(f"{nt} {nd}", url=url, rec_id=rec_id):
                continue
            ancla_visible = any(a in nt or a in nd for a in ancla)
            r = score(nt, nd + " " + norm(q.strip('"')), ancla, temas, excl)
            if r is None:
                continue
            s, cats, veto = r
            alert = ";".join(x for x in (veto, alerta_titulo(nt)) if x)
            fmts = rec.get("formats") or []
            doc_tipo = FORMATOS_LAREF.get((fmts[0] if fmts else "").lower(), "")
            row = {
                "fecha_pub": fecha_iso,
                "fuente": "LA Referencia/ALICIA" if rec_id.startswith("PE_") else "LA Referencia",
                "titulo": titulo,
                "snippet": summary[:220],
                "url": url,
                "query": f"lareferencia:{q}",
                "score": s,
                "temas": ";".join(cats),
                "alerta_ruido": alert,
            }
            if doc_tipo:
                row["doc_tipo"] = doc_tipo
            if pdf:
                row["pdf_url"] = pdf
            if not ancla_visible:
                row["match_fulltext"] = True
            rows.append(row)
    return rows


def _md(md, campo):
    return [clean_html(v.get("value") or "") for v in md.get(campo) or []]


def _tipo_dspace(md):
    for t in _md(md, "dc.type"):
        clave = t.rstrip("/").rsplit("/", 1)[-1].lower()
        for k, v in TIPOS_DSPACE.items():
            if k in clave:
                return v
    return ""


def _buscar_dspace(sigla, host):
    url_api = (f"https://{host}/server/api/discover/search/objects?"
               + urllib.parse.urlencode({"query": "ENAPRES", "size": "40",
                                         "sort": "dc.date.accessioned,DESC"}))
    try:
        data = json.loads(request(url_api, timeout=30, headers=HEADERS_DSPACE)
                          .decode("utf-8", "replace"))
    except Exception as e:
        print(f"[AVISO] dspace {sigla} falló: {e}")
        return sigla, host, []
    so = (data.get("_embedded") or {}).get("searchResult") or {}
    objs = (so.get("_embedded") or {}).get("objects") or []
    return sigla, host, [((o.get("_embedded") or {}).get("indexableObject") or {}) for o in objs]


def _recolectar_dspace(anio, ancla, temas, excl):
    """Fecha = ingreso al repositorio (cuándo aparece la mención), siempre que el
    trabajo sea del año o del anterior: evita contar digitalizaciones de tesis antiguas."""
    with ThreadPoolExecutor(8) as ex:
        resultados = list(ex.map(lambda kv: _buscar_dspace(*kv), DSPACE_PE.items()))
    rows = []
    for sigla, host, items in resultados:
        for it in items:
            md = it.get("metadata") or {}
            ingreso = parse_fecha((_md(md, "dc.date.accessioned") or [""])[0][:10])
            emitido = (_md(md, "dc.date.issued") or [""])[0][:4]
            if not ingreso or ingreso.year != anio:
                continue
            if not emitido.isdigit() or int(emitido) < anio - 1:
                continue
            titulo = (_md(md, "dc.title") or [it.get("name") or ""])[0]
            resumen = " ".join(_md(md, "dc.description.abstract"))
            materias = " ".join(_md(md, "dc.subject"))
            url = next((u for u in _md(md, "dc.identifier.uri") if u.startswith("http")),
                       f"https://{host}/items/{it.get('uuid', '')}")
            if not titulo or not it.get("uuid"):
                continue
            nt, nd = norm(titulo), norm(f"{resumen} {materias}")
            ancla_visible = any(a in nt or a in nd for a in ancla)
            r = score(nt, nd + " enapres", ancla, temas, excl)
            if r is None:
                continue
            s, cats, veto = r
            row = {
                "fecha_pub": ingreso.isoformat(),
                "fuente": f"Repositorio {sigla}",
                "titulo": titulo,
                "snippet": resumen[:220],
                "url": url,
                "query": f"dspace:{sigla}:ENAPRES",
                "score": s,
                "temas": ";".join(cats),
                "alerta_ruido": ";".join(x for x in (veto, alerta_titulo(nt)) if x),
            }
            doc_tipo = _tipo_dspace(md)
            if doc_tipo:
                row["doc_tipo"] = doc_tipo
            if not ancla_visible:
                row["match_fulltext"] = True
            rows.append(row)
    return rows


def recolectar():
    ancla, temas, excl = load_taxonomy()
    anio = hoy_lima().year
    rows = _recolectar_openaire(anio, ancla, temas, excl)
    rows.extend(_recolectar_lareferencia(anio, ancla, temas, excl))
    rows.extend(_recolectar_dspace(anio, ancla, temas, excl))
    rows.sort(key=lambda r: (r["fecha_pub"], r["score"]), reverse=True)
    return rows


def main():
    rows = recolectar()
    out = guardar_csv("repositorios", rows)
    print(f"OK {len(rows)} trabajos en repositorios (OpenAIRE + LA Referencia + DSpace) -> {out}")
    for r in rows[:40]:
        tipo = f"[{r['doc_tipo']}] " if r.get("doc_tipo") else ""
        print(f"  [{r['score']}] {r['fecha_pub']} {r['fuente'][:35]} | {tipo}{r['titulo'][:75]}")


if __name__ == "__main__":
    main()
