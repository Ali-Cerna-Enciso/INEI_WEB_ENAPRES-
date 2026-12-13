# Changelog

Los cambios relevantes del proyecto. El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y las versiones siguen [SemVer](https://semver.org/lang/es/).

## [Sin publicar]

### Añadido
- Pruebas con pytest (`tests/`) y workflow de CI (`tests.yml`).

Lo planificado está en los [issues con la etiqueta `roadmap`](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues?q=label%3Aroadmap): indicadores de la encuesta, indicadores a partir de noticias y soporte para otras encuestas del INEI.

## [1.0.0] - 2026-12-13

Primera versión estable. En producción desde septiembre de 2026 en [webenaprescatalogo.streamlit.app](https://webenaprescatalogo.streamlit.app/).

### Incluye
- **Catálogo oficial** de productos ENAPRES (boletines, publicaciones anuales, microdatos y documentos metodológicos), con fechas verificadas en `gob.pe`.
- **Índice de microdatos 2010–2025**, con enlaces directos a SPSS, CSV, DBF y ficha técnica. Se actualiza solo cuando aparece un año nuevo.
- **Vigilante de nuevas ediciones:** avisa cuando el INEI publica algo que aún no está en el catálogo.
- **Monitoreo de menciones** en 9 fuentes: `gob.pe`, medios peruanos, RSS, Google News, Bing News, YouTube, GDELT y OpenAlex.
- **Eco mediático** de cada publicación: menciones en los 14 días posteriores a cada lanzamiento.
- **Monitoreo temático de noticias** de inseguridad y de servicios básicos (agua, saneamiento, electricidad y residuos), con:
  - taxonomía basada en los indicadores ENAPRES;
  - agrupación de las notas que cubren un mismo hecho;
  - ubicación por departamento.
- **Automatización:** GitHub Actions corre 4 veces al día (07:17, 10:17, 16:17 y 23:50, hora de Lima), con caché e historial comprimido.
- **Documentación:** visión y hoja de ruta en el README, licencia MIT y guía de contribución.

[Sin publicar]: https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/releases/tag/v1.0.0
