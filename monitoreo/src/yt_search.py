"""YouTube: página de resultados + feeds RSS de canales (INEI y noticieros)."""
import os
import re
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filtro import alerta_titulo, cache, guardar_csv, load_taxonomy, norm, request, score

QUERIES = ["ENAPRES", "ENAPRES INEI encuesta", "Encuesta Nacional de Programas Presupuestales"]
# Feed Atom público (últimos 15 videos por canal), sin clave ni scraping.
CANALES = {
    "UCsmxlN29uHG6agteCa-jFig": "INEI",
    "UC5j8-2FT0ZMMBkmK72R4aeA": "RPP Noticias",
    "UCkZCoc42IipR1ucqJmIehsA": "TVPerú Noticias",
    "UCpSJ5fGhmAME9Kx2D3ZvN3Q": "Latina Noticias",
    "UCE3Y1udzjkdo40Fa9Q_5K6A": "Exitosa",
}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}
FECHA = re.compile(r'"publishDate":"([^"]+)"|itemprop="datePublished" content="([^"]+)"')


def u(s):
    try:
        s2 = s.encode().decode("unicode_escape")
    except Exception:
        return s
    try:
        return s2.encode("latin1").decode("utf-8")
    except Exception:
        return s2


def search(query):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query)
    return request(url).decode("utf-8", "replace")


def parse(html):
    out = []
    for chunk in html.split('"videoRenderer":')[1:]:
        m = re.search(r'"videoId":"([A-Za-z0-9_-]{11})"', chunk)
        t = re.search(r'"title":\{"runs":\[\{"text":"(.*?)"', chunk)
        c = re.search(r'"longBylineText":\{"runs":\[\{"text":"(.*?)"', chunk)
        if m and t:
            title = u(t.group(1))
            chan = u(c.group(1)) if c else ""
            out.append({"id": m.group(1), "titulo": title, "canal": chan})
    return out


def fecha_video(vid):
    """Fecha de publicación desde la página del video; la búsqueda solo da 'hace N días'."""
    fechas = cache("_yt.json")
    if fechas.get(vid):
        return fechas[vid]
    try:
        h = request("https://www.youtube.com/watch?v=" + vid).decode("utf-8", "replace")
    except Exception:
        return ""
    time.sleep(1)
    m = FECHA.search(h)
    if not m:
        return ""
    fechas[vid] = m.group(1) or m.group(2)
    return fechas[vid]


def feed_canal(channel_id):
    xml = request("https://www.youtube.com/feeds/videos.xml?channel_id=" + channel_id)
    out = []
    for e in ET.fromstring(xml).findall("a:entry", NS):
        out.append({
            "id": e.findtext("yt:videoId", "", NS),
            "titulo": e.findtext("a:title", "", NS),
            "desc": e.findtext("media:group/media:description", "", NS),
            "fecha": e.findtext("a:published", "", NS),
        })
    return out


def _fila(v, canal, desc, fecha, query, ancla, temas, excl):
    res = score(norm(v["titulo"] + " " + canal), norm(desc), ancla, temas, excl)
    if res is None:
        return None
    s, cats, veto = res
    alert = ";".join(x for x in (veto, alerta_titulo(norm(v["titulo"]))) if x)
    return {"fecha_pub": fecha, "fuente": "YouTube/" + (canal or "?"),
            "titulo": v["titulo"], "snippet": (desc or canal)[:220],
            "url": "https://www.youtube.com/watch?v=" + v["id"],
            "query": query, "score": s, "temas": ";".join(cats), "alerta_ruido": alert}


def recolectar():
    ancla, temas, excl = load_taxonomy()
    seen, rows = set(), []
    for i, q in enumerate(QUERIES):
        if i:
            time.sleep(2)
        try:
            videos = parse(search(q))
        except Exception as e:
            print(f"[AVISO] youtube falló ({q}): {e}")
            continue
        for v in videos:
            if v["id"] in seen:
                continue
            seen.add(v["id"])
            fila = _fila(v, v["canal"], "", "", f"yt:{q}", ancla, temas, excl)
            if fila:
                fila["fecha_pub"] = fecha_video(v["id"])
                rows.append(fila)
    for cid, nombre in CANALES.items():
        try:
            videos = feed_canal(cid)
        except Exception as e:
            print(f"[AVISO] feed YouTube falló ({nombre}): {e}")
            continue
        for v in videos:
            if v["id"] in seen:
                continue
            seen.add(v["id"])
            fila = _fila(v, nombre, v["desc"], v["fecha"], f"yt-canal:{nombre}",
                         ancla, temas, excl)
            if fila:
                rows.append(fila)
    rows.sort(key=lambda r: -r["score"])
    return rows


def main():
    rows = recolectar()
    out = guardar_csv("yt", rows)
    print(f"OK {len(rows)} menciones en YouTube -> {out}")
    for r in rows[:12]:
        print(f"  [{r['score']}] {r['fecha_pub'][:10]} {r['fuente']} | {r['titulo'][:85]} | {r['temas']}")


if __name__ == "__main__":
    main()
