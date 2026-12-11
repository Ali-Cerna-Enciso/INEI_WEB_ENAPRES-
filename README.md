# ENAPRES — Catálogo y Monitoreo Automatizado

**[Demo en vivo → webenaprescatalogo.streamlit.app](https://webenaprescatalogo.streamlit.app/)**

Plataforma web y pipeline de datos automatizado para centralizar las publicaciones oficiales de la **Encuesta Nacional de Programas Presupuestales (ENAPRES)** del INEI (Perú), monitorear sus menciones en prensa, Estado, redes sociales y literatura académica, y dar seguimiento diario a noticias de seguridad ciudadana y servicios básicos.

Opera de forma **100 % automatizada y sin APIs de pago** mediante colectores en Python estándar, ejecución programada en GitHub Actions (4 corridas diarias) y despliegue continuo en Streamlit Community Cloud.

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
