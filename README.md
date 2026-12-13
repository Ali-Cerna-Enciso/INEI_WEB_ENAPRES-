# ENAPRES Catalog & Monitor · Catálogo y Monitoreo Automatizado

**[Live demo → webenaprescatalogo.streamlit.app](https://webenaprescatalogo.streamlit.app/)** · [Roadmap](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues?q=label%3Aroadmap) · [Changelog](CHANGELOG.md) · MIT

[![tests](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/actions/workflows/tests.yml/badge.svg)](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/actions/workflows/tests.yml)

## Overview

**What it is.** An open, fully automated data pipeline and web app that tracks everything public about **ENAPRES**, Peru's national household survey on budget programs, run by the National Institute of Statistics (INEI). It covers:

- **Official outputs:** the catalog of official publications, an index of the 2010–2025 microdata modules, and alerts when INEI releases something new.
- **Mentions of the survey** across 9 public sources: gob.pe, Peruvian media, RSS, Google News, Bing News, YouTube, GDELT and OpenAlex.
- **Daily news on crime and basic services** (water, sanitation, electricity and waste). News items are classified with a taxonomy derived from the survey's own indicators, grouped by event and placed by department.

**How it runs.** The collectors use only the Python standard library. GitHub Actions runs them four times a day and Streamlit Community Cloud serves the app. There are no paid APIs and hosting costs nothing. It has been live since September 2026.

**Why it matters.** Official statistics are a public good, but survey outputs are scattered across portals and their public use is hard to follow. This project puts them in one place, keeps them current and always links to the original source.

**Roadmap.**
1. Publish the survey's headline indicators ([#1](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/1)).
2. Turn the news monitoring into early-warning indicators on crime and basic services, checked against official figures ([#2](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/2), [#3](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/3)).
3. Move the ENAPRES-specific parts into configuration so that other INEI household surveys can be tracked ([#4](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/4)).
4. Grow into an open hub for the public outputs of INEI's surveys, built from parts that other statistics offices in Latin America can reuse ([#5](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/5)).

**Maintenance priorities** (the public repo as it stands today):
- **Tests and CI.** A first pytest suite covers date parsing, deduplication, news classification and the analytics, and runs in CI on every pull request. Coverage of the network collectors is still missing.
- **Breakage triage.** Collectors break when a source changes its HTML or its feed, and each one has to be found and fixed quickly.
- **Hardening.**
  - Review the scheduled workflow, which has `contents: write`.
  - Make HTML escaping consistent wherever scraped titles are rendered with `unsafe_allow_html`.
  - Pin and audit the dependencies.
- **Repository size.** The data history committed to git (about 180 MB) should move out of the main history.
- **LLM classification at scale.** The new news-based indicators will need it, validated against hand-labelled samples.

**Maintainer.** Ali Cerna, B.A. in Economics (PUCP), data and automation analyst on the ENAPRES team at INEI. I build and maintain this repository on my own as an independent project; it is not an official INEI product and uses only public information.

---

## Resumen

Plataforma web y flujo de datos automatizado que centraliza las publicaciones oficiales de la **Encuesta Nacional de Programas Presupuestales (ENAPRES)** del INEI (Perú). También monitorea las menciones de la encuesta en prensa, el Estado, redes sociales y literatura académica, y sigue a diario las noticias de seguridad ciudadana y de servicios básicos.

Funciona **100 % automatizada y sin APIs de pago**: colectores en Python estándar, 4 corridas diarias en GitHub Actions y despliegue continuo en Streamlit Community Cloud.

### Hacia dónde va

1. **Ahora: todo lo público de ENAPRES en un solo lugar.** Publicaciones, microdatos, menciones y noticias, siempre al día.
2. **Siguiente: indicadores.**
   - Publicar los indicadores de la encuesta ([#1](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/1)).
   - Convertir el monitoreo de noticias de **inseguridad** y de **servicios básicos** en indicadores propios por región y tema. Contrastados con los oficiales, sirven de señal temprana entre una publicación y la siguiente ([#2](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/2), [#3](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/3)).
3. **Después: otras encuestas.** Lo específico de ENAPRES (consultas, taxonomías y fuentes) pasa a configuración, para que el mismo motor sirva a otras encuestas de hogares ([#4](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/4)).
4. **Largo plazo: un hub abierto** de la información pública de las encuestas del INEI, hecho de componentes reutilizables por otras oficinas de estadística de la región ([#5](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/5)).

### Contexto

Trabajo como analista de datos y automatización en el equipo de la ENAPRES. Este repositorio es un proyecto personal e independiente: no es un producto oficial del INEI, usa solo información pública y no contiene microdatos ni datos personales. En [Enapres_Delitos_Clasificador_Validador_2026](https://github.com/Ali-Cerna-Enciso/Enapres_Delitos_Clasificador_Validador_2026) hay una versión pública temprana, hoy desactualizada, de un validador de texto libre con LLM.

---

## Qué incluye la aplicación

- **Catálogo oficial de productos:** boletines periódicos, publicaciones anuales, microdatos y documentos metodológicos del INEI agrupados por serie, con fechas verificadas en `gob.pe` y enlaces directos de descarga.
- **Índice de microdatos 2010–2025:** selector por año con todos los módulos de la ENAPRES y enlaces directos a SPSS, CSV, DBF y ficha técnica del portal de microdatos del INEI, actualizado automáticamente cuando aparece un año nuevo.
- **Vigilante automático de nuevas ediciones:** en cada corrida revisa las colecciones oficiales del INEI en `gob.pe` y alerta en la interfaz cuando se publica un boletín o informe que aún no figura en el catálogo.
- **Monitoreo multicanal de menciones (9 fuentes):** recolecta y clasifica menciones a la ENAPRES en `gob.pe`, medios peruanos, feeds RSS, Google News, Bing News, YouTube (búsqueda y feeds de canales), GDELT y trabajos académicos peruanos indexados en **OpenAlex**.
- **Eco mediático de publicaciones:** cruza las fechas de publicación del catálogo INEI contra la serie semanal de menciones en prensa y redes para medir la repercusión en los 14 días posteriores a cada lanzamiento.
- **Monitoreo temático de noticias (Inseguridad y Servicios básicos):**
  - Clasificación por taxonomía basada en indicadores ENAPRES (delitos consumados del módulo de seguridad ciudadana y cobertura/incidencias de agua, saneamiento, electricidad y residuos sólidos).
  - **Agrupación por hecho:** colapsa en una tarjeta las notas del mismo día con titulares equivalentes (similitud de Jaccard) indicando cuántas notas cubrieron el suceso.
  - **Distribución territorial:** inferencia de departamento a partir del titular/resumen y visualización comparativa por región y tema.

---

## Arquitectura

```
  Fuentes públicas (9 colectores en Python stdlib)
  gob.pe · RSS medios · Google News · Bing News · YouTube · GDELT · OpenAlex
                              │
                              ▼
             GitHub Actions (4 corridas/día, hora Lima)
             ├── monitoreo/src/actualizar.py
             │     ├── Menciones ──▶ datos/live/<YYYY-MM-DD>/  (últimos 31 días)
             │     │                 datos/archivo/<dia>.jsonl.gz (histórico)
             │     │                 datos_publicos/menciones.json (respaldo)
             │     └── Noticias  ──▶ datos/noticias/<área>/<YYYY-MM>.json
             ├── monitoreo/src/catalogo_vigilar.py
             │     └── Pendientes ──▶ datos/catalogo_pendientes.json
             └── monitoreo/src/microdatos_enapres.py
                   └── Módulos   ──▶ catalogo/microdatos.json
                              │
                              ▼
             Streamlit Community Cloud (app.py + analitica.py)
```

### Decisiones técnicas destacadas

- **Cero dependencias externas en recolección:** todos los colectores (`monitoreo/src/`) usan únicamente la librería estándar de Python (`urllib`, `xml.etree`, `gzip`, `json`, `re`), manteniendo el pipeline liviano y fácil de mantener.
- **Deduplicación y limpieza de enlaces:** normalización de URLs canónicas (incluyendo el desempaquetado de enlaces de seguimiento de Bing News) y fusión incremental que conserva los registros previos y completa metadatos faltantes sin duplicar filas.
- **Escritura incremental y control de peso en Git:** los archivos mensuales de noticias solo se reescriben cuando hay cambios reales; las cachés de resolución (`monitoreo/salidas/_*.json`) se preservan entre ejecuciones con `actions/cache`; el histórico de menciones mayores a 31 días se comprime en `jsonl.gz`.
- **Consistencia temporal:** normalización de fechas ISO/RSS y ventanas de corte fijadas explícitamente en zona horaria `America/Lima` para evitar desfases con los runners UTC de GitHub Actions.
- **Analítica desacoplada:** las vistas de eco mediático, clustering de eventos y ranking departamental viven en un módulo dedicado (`analitica.py`, Altair + Pandas) con caché en memoria en Streamlit.

---

## Estructura del repositorio

```
├── app.py                              # Aplicación Streamlit
├── analitica.py                        # Eco mediático, agrupación por hecho y ranking territorial
├── catalogo/
│   ├── index.html                      # Vista embebida del catálogo
│   ├── data.json                       # Catálogo compilado (generado desde datos/catalogo.json)
│   ├── libros.json                     # Reglas de agrupación por serie/libro
│   ├── microdatos.json                 # Índice de módulos ENAPRES por año (portal INEI)
│   └── img/                            # Portadas optimizadas
├── datos/
│   ├── catalogo.json                   # Fuente de verdad del catálogo INEI
│   ├── catalogo_pendientes.json        # Nuevas publicaciones detectadas en gob.pe
│   ├── live/<YYYY-MM-DD>/              # Menciones recientes (31 días)
│   ├── archivo/<YYYY-MM-DD>.jsonl.gz   # Histórico comprimido de menciones
│   ├── noticias/<área>/<YYYY-MM>.json  # Noticias mensuales por área temática
│   └── indice.json                     # Índice de corridas y colectores
├── datos_publicos/
│   └── menciones.json                  # Instantánea de respaldo de menciones
├── monitoreo/
│   ├── src/                            # Colectores, corpus, filtros y vigilante del catálogo
│   ├── keywords/                       # Taxonomías de clasificación (anclas, temas, exclusiones)
│   ├── queries/                        # Consultas de búsqueda por área
│   └── fuentes/                        # Feeds RSS, medios y fuentes oficiales
├── .github/workflows/monitoreo.yml     # Automatización programada y manual en Actions
├── .github/workflows/tests.yml         # Pruebas (pytest) en cada pull request
├── .streamlit/                         # Configuración y plantilla de secretos
├── tests/                              # Pruebas de filtro, clasificación y analítica
├── pytest.ini
├── requirements-dev.txt                # Dependencias de desarrollo (pytest)
└── requirements.txt
```

---

## Ejecución local

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py

# Pruebas
pip install -r requirements-dev.txt
pytest
```

### Variables de despliegue (opcional)

Para habilitar el alta de productos desde la interfaz o disparar el workflow de GitHub Actions desde la app desplegada, configura `.streamlit/secrets.toml` tomando como base `.streamlit/secrets.toml.example` (`ADMIN_TOKEN`, `GH_TOKEN`, `GH_REPO`, `GH_WORKFLOW`). El archivo real queda excluido de Git.

---

## Fuentes y alcance

Este proyecto consume exclusivamente información de acceso público proveniente del INEI, `gob.pe`, medios periodísticos peruanos y OpenAlex, enlazando siempre a su fuente original. No almacena bases privadas ni credenciales; es una herramienta independiente de catalogación y seguimiento de información pública.

---

## Contribuir y licencia

Cómo contribuir: [CONTRIBUTING.md](CONTRIBUTING.md). Historial de versiones: [CHANGELOG.md](CHANGELOG.md). Licencia MIT, ver [LICENSE](LICENSE).
