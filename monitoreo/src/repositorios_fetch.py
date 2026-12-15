"""Repositorios académicos abiertos: LA Referencia (ALICIA Perú) y OpenAIRE."""
import json
import os
import re
import sys
import time
import urllib.parse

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


def recolectar():
    ancla, temas, excl = load_taxonomy()
    anio = hoy_lima().year
    rows = _recolectar_openaire(anio, ancla, temas, excl)
    rows.extend(_recolectar_lareferencia(anio, ancla, temas, excl))
    rows.sort(key=lambda r: (r["fecha_pub"], r["score"]), reverse=True)
    return rows


def main():
    rows = recolectar()
    out = guardar_csv("repositorios", rows)
    print(f"OK {len(rows)} trabajos en repositorios (OpenAIRE + LA Referencia) -> {out}")
    for r in rows[:12]:
        tipo = f"[{r['doc_tipo']}] " if r.get("doc_tipo") else ""
        print(f"  [{r['score']}] {r['fecha_pub']} {r['fuente'][:35]} | {tipo}{r['titulo'][:75]}")


if __name__ == "__main__":
    main()
