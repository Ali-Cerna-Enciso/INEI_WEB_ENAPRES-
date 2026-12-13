# ENAPRES — Catálogo y Monitoreo Automatizado

**[Demo en vivo → webenaprescatalogo.streamlit.app](https://webenaprescatalogo.streamlit.app/)**

Plataforma web y pipeline de datos automatizado para centralizar las publicaciones oficiales de la **Encuesta Nacional de Programas Presupuestales (ENAPRES)** del INEI (Perú), monitorear sus menciones en prensa, Estado, redes sociales y literatura académica, y dar seguimiento diario a noticias de seguridad ciudadana y servicios básicos.

Opera de forma **100 % automatizada y sin APIs de pago** mediante colectores en Python estándar, ejecución programada en GitHub Actions (4 corridas diarias) y despliegue continuo en Streamlit Community Cloud.

---

## Visión: infraestructura abierta de IA para las encuestas del INEI

> **English summary.** This repository is the public front door of a set of AI and automation tools that I build and maintain alone while working as a data & automation analyst on **ENAPRES**, the national household survey on budget programs run by Peru's National Institute of Statistics (INEI). Today it puts everything public about ENAPRES in one place and refreshes it automatically four times a day. Next it will publish survey indicators and turn its daily news monitoring (crime and basic services) into new early-warning indicators. In the long run the goal is a single open hub for the public outputs of INEI's surveys, built from reusable parts (field-audio transcription, LLM validation of free-text answers, automated monitoring) that any statistics office in Latin America can deploy at zero cost. Behind it there is real production work: an AI-assisted field-supervision app used by survey staff across Peru, and an internal LLM validator that cut manual review by 70%.

Este repositorio es la cara pública de un trabajo más grande. Soy analista de datos y automatización en la **ENAPRES (INEI, Perú)** y, desde dentro de la operación de la encuesta, construyo y mantengo solo las herramientas con IA que la hacen más rápida y confiable. Aquí empieza a juntarse todo lo que es público.

### Lo que ya funciona

**Público**

| Pieza | Qué hace |
|---|---|
| **Este repo** · [demo](https://webenaprescatalogo.streamlit.app/) | Catálogo oficial de ENAPRES, índice de microdatos 2010–2025, vigilante de nuevas publicaciones y monitoreo de menciones y noticias con 9 colectores. Corre solo 4 veces al día en GitHub Actions, sin APIs de pago. |
| **Supervisión presencial con IA** · [Space en Hugging Face](https://huggingface.co/spaces/Aliyury/supervision-presencial) | El supervisor dicta el audio de la visita y Whisper (`large-v3-turbo`) lo transcribe. El informe oficial en Word se arma en el navegador y el encuestador lo firma desde su celular, conforme o con descargo. El informe llega solo al Drive de la encuesta. Lo usan supervisores y encuestadores de campo; aguantó 30 de 30 usuarios a la vez en pruebas de carga reales. Costo de operación: S/ 0. |
| **Validador de delitos con LLM** · [repo](https://github.com/Ali-Cerna-Enciso/Enapres_Delitos_Clasificador_Validador_2026) | Primera versión pública, hoy desfasada. La versión interna que opera en la encuesta está bastante más avanzada (ver abajo). |

**Interno** (en la operación de la encuesta; no se publica porque trabaja con datos protegidos por secreto estadístico)

- **Validador semántico de delitos con LLM:** revisa a nivel nacional los relatos en texto libre contra la categoría marcada, con **90 % de precisión** sobre 1 761 casos reales. Redujo la revisión manual en **70 %**.
- **Reportes de consistencia** desde los `.sav` de la encuesta: lo que tomaba días ahora sale en **18 minutos**.
- **Boletín de Seguridad Ciudadana** automatizado en R (nacional, 28 ciudades y Lima Metropolitana): **50 % menos** tiempo de espera.
- **Alertas tempranas** sobre indicadores de seguridad ciudadana por semestre móvil.
- **Tabla interactiva de cruces** para el equipo de consistencia, con filtros geográficos (estilo REDATAM).
- **Modelos de propensión** de victimización y de falta de agua, validados fuera de muestra.
- **Bots y flujos automáticos:** subida de reportes desde el navegador, sincronización con Google Sheets, infografías y entregables generados solos.

### Hacia dónde va

1. **Ahora: todo lo público de ENAPRES, junto.** Publicaciones, microdatos, menciones y noticias en un solo lugar, siempre al día.
2. **Siguiente: indicadores.** Publicar en la web los indicadores de la encuesta. Además, convertir el monitoreo diario de noticias de **inseguridad** y **servicios básicos** (agua, saneamiento, electricidad y residuos) en indicadores propios por región y por tema. Al contrastarlos con los oficiales, sirven de señal temprana entre una publicación y la siguiente. ([#1](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/1), [#2](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/2), [#3](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/3))
3. **Después: otras encuestas.** Lo específico de ENAPRES (glosarios, plantillas y reglas de negocio) pasa a configuración. Así, el mismo motor de transcripción de campo, validación con LLM, consolidación y monitoreo sirve para otras encuestas de hogares. ([#4](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/4))
4. **Largo plazo: un hub abierto de lo público del INEI**, hecho de componentes documentados y reutilizables que cualquier oficina de estadística de la región pueda desplegar sin presupuesto. El objetivo es que haya mejores datos públicos, que salgan antes y que se pueda rastrear de dónde vienen. ([#5](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues/5))

### Por qué Codex

Mantengo todo esto solo y en paralelo: un sistema en producción que usa personal de campo, pipelines que se rompen cuando cambia una fuente y la construcción de lo que sigue. Codex me permitiría:

- revisar cada cambio antes de desplegarlo a producción;
- escribir y mantener las pruebas;
- auditar la seguridad de un sistema que toca información sensible;
- y, sobre todo, convertir código escrito para una encuesta en componentes reutilizables para muchas.

Los créditos de API servirían para clasificar con LLM las noticias que alimentarán los nuevos indicadores.

> Proyecto personal e independiente. No es un producto oficial del INEI. Usa solo información pública y no publica microdatos ni datos personales.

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
├── .streamlit/                         # Configuración y plantilla de secretos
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
```

### Variables de despliegue (opcional)

Para habilitar el alta de productos desde la interfaz o disparar el workflow de GitHub Actions desde la app desplegada, configura `.streamlit/secrets.toml` tomando como base `.streamlit/secrets.toml.example` (`ADMIN_TOKEN`, `GH_TOKEN`, `GH_REPO`, `GH_WORKFLOW`). El archivo real queda excluido de Git.

---

## Fuentes y alcance

Este proyecto consume exclusivamente información de acceso público proveniente del INEI, `gob.pe`, medios periodísticos peruanos y OpenAlex, enlazando siempre a su fuente original. No almacena bases privadas ni credenciales; es una herramienta independiente de catalogación y seguimiento de información pública.

---

## Contribuir y licencia

Cómo contribuir: [CONTRIBUTING.md](CONTRIBUTING.md). Historial de versiones: [CHANGELOG.md](CHANGELOG.md). Licencia MIT, ver [LICENSE](LICENSE).
