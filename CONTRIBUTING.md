# Cómo contribuir

> **English:** contributions are welcome. Open an issue first, then send a pull request against `main` explaining what changed and how you tested it. Only public data and no credentials. Issues and pull requests in English or Spanish are fine.

Gracias por el interés. Este proyecto reúne y monitorea la información pública de la ENAPRES (INEI, Perú) y busca convertirse en una infraestructura abierta para las encuestas del INEI. Lo mantiene una sola persona, así que cualquier ayuda es bienvenida.

## Antes de empezar

- Revisa los [issues abiertos](https://github.com/Ali-Cerna-Enciso/INEI_WEB_ENAPRES-/issues), en especial los que tienen la etiqueta `roadmap`.
- Para algo nuevo, abre primero un issue que explique qué quieres cambiar y por qué.

## Flujo de trabajo

1. Haz un fork y crea una rama desde `main` (`fix/...`, `feat/...` o `docs/...`).
2. Prueba en local:
   ```bash
   pip install -r requirements.txt -r requirements-dev.txt
   pytest
   streamlit run app.py
   python monitoreo/src/actualizar.py   # corrida de colectores
   ```
3. Abre un pull request hacia `main` que diga qué cambia, cómo lo probaste y, si toca la interfaz, una captura.
4. Todo cambio entra por pull request revisado. A `main` solo escribe directamente el bot de GitHub Actions, con los datos de cada corrida.

## Reglas del proyecto

- **Solo información pública.** No se suben microdatos, bases privadas, datos personales ni credenciales. Las claves van en `.streamlit/secrets.toml`, que está fuera de Git.
- **Colectores livianos.** En `monitoreo/src/` se usa la librería estándar de Python. Agregar una dependencia hay que justificarlo en el PR.
- **Siempre enlazar la fuente original** de cada mención, noticia o publicación.
- **Taxonomías editables:** los temas, anclas y exclusiones viven en `monitoreo/keywords/` y las consultas en `monitoreo/queries/`. Ajustar la clasificación casi nunca requiere tocar código.

## Reportar un problema

Abre un issue con lo que esperabas, lo que pasó y, si es de datos, el enlace a la fuente. Si una fuente dejó de responder o cambió su formato, usa la etiqueta `bug`.

## Licencia

Al contribuir aceptas que tu aporte se publique bajo la [licencia MIT](LICENSE).
