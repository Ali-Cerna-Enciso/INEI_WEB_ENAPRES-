"""OpenAlex: tesis, artículos e informes que citan la ENAPRES (API pública, sin clave)."""
import json
import os
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filtro import alerta_titulo, guardar_csv, hoy_lima, load_taxonomy, norm, request, score

API = "https://api.openalex.org/works"
QUERIES = ["ENAPRES", '"Encuesta Nacional de Programas Presupuestales"']
CAMPOS = ("id,doi,display_name,publication_date,primary_location,"
          "abstract_inverted_index,authorships")


def fetch(query):
    params = {
        "search": query,
        "filter": f"from_publication_date:{hoy_lima().year}-01-01",
        "sort": "publication_date:desc",
        "per-page": "100",
        "select": CAMPOS,
    }
    url = API + "?" + urllib.parse.urlencode(params)
    return json.loads(request(url, timeout=40).decode("utf-8", "replace")).get("results") or []


def resumen(inv):
    if not isinstance(inv, dict):
        return ""
    pos = sorted((i, w) for w, idx in inv.items() for i in idx)
    return " ".join(w for _, w in pos)


def es_peruano(work, texto_norm):
    """Autor con institución en Perú, o Perú/INEI en título, resumen o revista."""
    for a in work.get("authorships") or []:
        if "PE" in (a.get("countries") or []):
            return True
        if any(i.get("country_code") == "PE" for i in a.get("institutions") or []):
            return True
    return any(w in texto_norm for w in ("peru", "inei"))


def recolectar():
    ancla, temas, excl = load_taxonomy()
    seen, rows = set(), []
    for i, q in enumerate(QUERIES):
        if i:
            time.sleep(1)
        try:
            works = fetch(q)
        except Exception as e:
            print(f"[AVISO] openalex falló ({q}): {e}")
            continue
        for w in works:
            if w.get("id") in seen:
                continue
            seen.add(w.get("id"))
            titulo = (w.get("display_name") or "").strip()
            abstract = resumen(w.get("abstract_inverted_index"))
            loc = w.get("primary_location") or {}
            fuente = ((loc.get("source") or {}).get("display_name") or "OpenAlex").strip()
            url = w.get("doi") or loc.get("landing_page_url") or w.get("id")
            nt, nd = norm(titulo), norm(abstract)
            # La búsqueda de texto completo de OpenAlex trae falsos positivos (textos
            # catalanes, latín medieval); solo se confía en ella si el trabajo es peruano.
            if not es_peruano(w, f"{nt} {nd} {norm(fuente)}"):
                continue
            # El ancla está en el texto completo, que no viene en la respuesta; se
            # agrega para que score() aplique solo temas y vetos.
            r = score(nt, nd + " " + norm(q.strip('"')), ancla, temas, excl)
            if r is None or not titulo or not url:
                continue
            s, cats, veto = r
            alert = ";".join(x for x in (veto, alerta_titulo(nt)) if x)
            rows.append({"fecha_pub": w.get("publication_date") or "",
                         "fuente": "OpenAlex/" + fuente, "titulo": titulo,
                         "snippet": abstract[:220], "url": url, "query": f"openalex:{q}",
                         "score": s, "temas": ";".join(cats), "alerta_ruido": alert})
    rows.sort(key=lambda r: -r["score"])
    return rows


def main():
    rows = recolectar()
    out = guardar_csv("openalex", rows)
    print(f"OK {len(rows)} trabajos académicos -> {out}")
    for r in rows[:12]:
        print(f"  [{r['score']}] {r['fecha_pub']} {r['fuente'][:40]} | {r['titulo'][:80]}")


if __name__ == "__main__":
    main()
