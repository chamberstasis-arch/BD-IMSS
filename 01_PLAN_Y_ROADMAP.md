# Plan y roadmap — modelo v15 (4 de diciembre de 2026)

| Fase | Resultado | Estado |
|---|---|---|
| Arquitectura y contraste | `ARQUITECTURA_v15.md` | ✅ |
| Scripts v15 | `sql/00–14`, cargas, verificación y pruebas | ✅ |
| Generadores de CSV | adaptados a v15 | ✅ |
| Zip de catálogos v15 | carga directa y análisis de campo (`ANALISIS_CATALOGOS_v15.md`) | ✅ |
| Datos ficticios 2000–2026 | consistentes entre módulos; 22 consultas de ejemplo (`sql/32`) | ✅ |
| Datos a escala | 1,000,000 de derechohabientes de 1 a 99 años, 46 millones de filas, coherencia clínica, plantilla `datos/plantilla.py` | ✅ |
| Dos cargas | básica (5,000, versionada, fila por fila con todo activo, `sql/21`) y masiva (1,000,000, `sql/22` + `sql/14`); ambas exigen las 80 reglas de disparadores, cardinalidad y coherencia (`sql/13_revision.sql`) antes del COMMIT | ✅ |
| Automatización | `construir.py` | ✅ |
| Revisión | `ARQUITECTURA_v15.md` §5 | ⏳ |
| Prueba en DBeaver | `sql/dbeaver/`, pasos en `EJECUCION.md` | ⏳ |
| Diccionario de datos | | pendiente |
| Interfaz y conexión | | pendiente |
| CRUD | | pendiente |
| Integración, ensayo (9 dic) y entrega (10 dic) | | pendiente |

El plan de la etapa v13 está en el historial de git.
