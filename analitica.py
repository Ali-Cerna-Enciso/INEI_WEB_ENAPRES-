"""Vistas analíticas: eco mediático de publicaciones, agrupación por hecho y ranking territorial."""
from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date, timedelta

import altair as alt
import pandas as pd
import streamlit as st

UMBRAL_JACCARD = 0.5
DIAS_ECO = 14
STOP = set("""
para como pero sobre entre desde hasta tras ante bajo segun durante mediante
este esta estos estas ese esa esos esas aquel cual cuales quien quienes donde cuando
porque aunque tambien solo mas menos muy todo toda todos todas otro otra otros otras
peru lima hoy ayer video fotos noticia noticias ultimo ultima minuto
""".split())
# Ciudades y distritos que noticias_corpus.ubigeo_hint reconoce -> departamento.
DEPTO_DE = {
    "trujillo": "La Libertad", "chiclayo": "Lambayeque", "iquitos": "Loreto",
    "huancayo": "Junín", "pucallpa": "Ucayali", "chimbote": "Áncash", "juliaca": "Puno",
    "ancash": "Áncash", "apurimac": "Apurímac", "cuzco": "Cusco", "huanuco": "Huánuco",
    "junin": "Junín", "san martin": "San Martín", "rimac": "Lima",
}
DEPTOS = {
    "amazonas": "Amazonas", "arequipa": "Arequipa", "ayacucho": "Ayacucho",
    "cajamarca": "Cajamarca", "callao": "Callao", "cusco": "Cusco",
    "huancavelica": "Huancavelica", "ica": "Ica", "la libertad": "La Libertad",
    "lambayeque": "Lambayeque", "lima": "Lima", "loreto": "Loreto",
    "madre de dios": "Madre de Dios", "moquegua": "Moquegua", "pasco": "Pasco",
    "piura": "Piura", "puno": "Puno", "tacna": "Tacna", "tumbes": "Tumbes",
    "ucayali": "Ucayali",
}


def _norm(s: str) -> str:
    s = (s or "").lower()
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def tokens(titulo: str) -> frozenset:
    t = re.sub(r"\s+[-–|]\s+[^-–|]{2,40}$", "", titulo or "")
    return frozenset(w for w in re.findall(r"[a-z0-9]+", _norm(t))
                     if len(w) > 3 and w not in STOP)


def agrupar(items: list[dict]) -> list[list[int]]:
    """Grupos de índices: notas del mismo día con títulos parecidos (Jaccard)."""
    por_dia: dict[str, list[tuple[frozenset, list[int]]]] = defaultdict(list)
    grupos: list[list[int]] = []
    for i, it in enumerate(items):
        tk = tokens(it.get("titulo") or "")
        reps = por_dia[(it.get("fecha_pub") or "")[:10]]
        destino = None
        if tk:
            for rep, grupo in reps:
                if len(tk & rep) / len(tk | rep) >= UMBRAL_JACCARD:
                    destino = grupo
                    break
        if destino is None:
            destino = [i]
            grupos.append(destino)
            if tk:
                reps.append((tk, destino))
        else:
            destino.append(i)
    return grupos


def departamento(nombre: str) -> str:
    """Lo que no es departamento ni ciudad mapeada es un distrito de Lima."""
    n = _norm(nombre)
    return DEPTO_DE.get(n) or DEPTOS.get(n) or "Lima"


def por_departamento(items: list[dict]) -> pd.DataFrame:
    """Una fila por (departamento, tema); una nota cuenta una vez por departamento."""
    filas = []
    for it in items:
        deptos = {departamento(u) for u in (it.get("ubigeo") or [])}
        for d in deptos:
            for t in (it.get("temas") or ["sin tema"]):
                filas.append((d, t))
    if not filas:
        return pd.DataFrame(columns=["departamento", "tema", "notas"])
    c = Counter(filas)
    return pd.DataFrame([(d, t, n) for (d, t), n in c.items()],
                        columns=["departamento", "tema", "notas"])


def eco_publicaciones(catalogo: list[dict], menciones: list[dict],
                      desde: str = "2026-01-01") -> pd.DataFrame:
    """Menciones en los DIAS_ECO días siguientes a cada boletín o publicación."""
    fechas = Counter((m.get("fecha_pub") or "")[:10] for m in menciones if m.get("fecha_pub"))
    filas = []
    for p in catalogo:
        f = p.get("fecha") or ""
        if p.get("tipo") not in ("boletin", "publicacion") or len(f) != 10 or f < desde:
            continue
        ini = date.fromisoformat(f)
        dias = [(ini + timedelta(days=k)).isoformat() for k in range(DIAS_ECO + 1)]
        filas.append({"fecha": f, "producto": p.get("titulo") or "",
                      "menciones": sum(fechas[d] for d in dias),
                      "dias_con_eco": sum(1 for d in dias if fechas[d])})
    return pd.DataFrame(filas, columns=["fecha", "producto", "menciones", "dias_con_eco"])


def vista_eco(catalogo: list[dict], menciones: list[dict]) -> None:
    serie = Counter((m.get("fecha_pub") or "")[:10] for m in menciones
                    if (m.get("fecha_pub") or "") >= "2026-01-01")
    if not serie:
        st.caption("Sin menciones 2026 para cruzar con las publicaciones.")
        return
    desde = min(serie)
    eco = eco_publicaciones(catalogo, menciones, desde=desde)
    df = pd.DataFrame(sorted(serie.items()), columns=["fecha", "menciones"])
    df["fecha"] = pd.to_datetime(df["fecha"])
    barras = alt.Chart(df).mark_bar(color="#145da0").encode(
        x=alt.X("yearweek(fecha):T", title="Semana"),
        y=alt.Y("sum(menciones):Q", title="Menciones"),
        tooltip=[alt.Tooltip("yearweek(fecha):T", title="Semana"),
                 alt.Tooltip("sum(menciones):Q", title="Menciones")])
    capas = [barras]
    if not eco.empty:
        pub = eco.assign(fecha=pd.to_datetime(eco["fecha"]))
        capas.append(alt.Chart(pub).mark_rule(color="#b45309", strokeDash=[4, 3]).encode(
            x="fecha:T", tooltip=["producto", alt.Tooltip("fecha:T", title="Publicado"),
                                  "menciones"]))
    st.altair_chart(alt.layer(*capas).properties(height=260), width="stretch")
    st.caption(f"Barras: menciones de prensa y redes por semana (sin trabajos académicos). "
               f"Líneas: publicaciones INEI del catálogo. Tabla: menciones en los {DIAS_ECO} "
               f"días siguientes a cada publicación. Hay menciones guardadas desde {desde}; "
               f"las publicaciones anteriores no se muestran porque su eco no es medible.")
    if not eco.empty:
        st.dataframe(eco.sort_values("menciones", ascending=False), hide_index=True,
                     width="stretch")


def vista_departamentos(items: list[dict]) -> None:
    df = por_departamento(items)
    if df.empty:
        st.caption("Ninguna nota de esta vista nombra un departamento o distrito reconocible.")
        return
    orden = df.groupby("departamento")["notas"].sum().sort_values(ascending=False).index.tolist()
    graf = alt.Chart(df).mark_bar().encode(
        y=alt.Y("departamento:N", sort=orden, title=None),
        x=alt.X("sum(notas):Q", title="Notas"),
        color=alt.Color("tema:N", title="Tema"),
        tooltip=["departamento", "tema", "notas"])
    st.altair_chart(graf.properties(height=max(220, 22 * len(orden))), width="stretch")
    st.caption("Departamento sugerido por el título o resumen (distritos de Lima cuentan como Lima). "
               "Una nota puede sumar en más de un departamento.")
