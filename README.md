# BD IMSS — del E-R a PostgreSQL

Diseño y construcción de una base de datos sobre el IMSS: E-R → modelo relacional → scripts PostgreSQL → carga de datos.

> **Proyecto escolar.** No es un sistema oficial ni está afiliado al IMSS. Todas las personas, citas y
> expedientes cargados son **ficticios**.

---

## Cómo va (2 de diciembre de 2026)

### El proyecto completo, según la planeación

| Entregable | Fecha planeada | Estado | Nota |
|---|---|---|---|
| Alcance | 18 nov | ✅ | |
| Descripción del E-R | 19 nov | ✅ | |
| Investigación de campo | 23 nov | 🟡 | formatos transcritos; falta investigar hospitalización |
| Diagramas E-R | 23 nov | ✅ | `IMSSv13.drawio`, con correcciones por decidir |
| Revisión con el profesor (1) | 24 nov | ✅ | |
| Modelo relacional | 26 nov | ✅ | `relacional/`, falta revisarlo en equipo |
| Diccionario de datos | 26 nov | 🟡 | hay materia prima, falta el documento |
| Revisión con el profesor (2) | 27 nov | ⏳ | |
| Script | 29 nov | ✅ | `sql/` |
| Carga masiva de datos | 29 nov | ✅ | 125,468 filas |
| Interfaz y conexión desde un lenguaje anfitrión | 30 nov | ❌ | sin empezar |
| CRUD | 1 dic | ❌ | sin empezar |
| Integración, pruebas y ensayo | 9 dic | ⏳ | |
| **Entrega final** | **10 dic** | ⏳ | |

De los 12 entregables previos a la integración: **7 hechos, 2 a medias y 3 pendientes**. Diccionario,
interfaz y CRUD ya pasaron su fecha planeada. El estado se dedujo de lo que hay en la carpeta del proyecto.

### La etapa que se acaba de cerrar

| Fase | Resultado | Estado |
|---|---|---|
| Contexto antes del relacional | [`00_CONTEXTO_E-R.md`](00_CONTEXTO_E-R.md) | ✅ |
| Esquema físico | 62 tablas, 84 llaves foráneas, un esquema por módulo | ✅ |
| Reglas y atributos derivados | 18 disparadores, 7 vistas | ✅ |
| Diagrama relacional | generado leyendo la base | ✅ |
| Datos del zip | 24 tablas, 25,530 filas | ✅ |
| Datos inventados | 38 tablas, 99,938 filas | ✅ |
| Cobertura real vs. inventado | [`02_DATOS_REALES_VS_INVENTADOS.md`](02_DATOS_REALES_VS_INVENTADOS.md) | ✅ |
| Verificación | instalación desde cero; 20/20 datos inválidos rechazados; 0 violaciones en 8 comprobaciones | ✅ |
| Revisión | puntos abiertos en [`01_PLAN_Y_ROADMAP.md`](01_PLAN_Y_ROADMAP.md) | ⏳ |

---

## Qué falta, paso a paso

### Paso 1 — Cerrar el E-R ← **aquí vamos**
- [ ] `Trata` está dibujada 1:1; en la base quedó N:M
- [ ] Las flechas de `Mide` (con Parámetro) y `Agrupa` (con Bloque) parecen invertidas
- [ ] Decidir si vuelve la relación Subdelegación — Unidad médica (hoy se pierde en 1,460 unidades)
- [ ] Investigar el módulo de Hospitalización
- [ ] Confirmar el formato del agregado médico y qué áreas admiten camas
- [ ] Decidir: existencias en `Almacena`, separar calidad y parentesco, constancia de vigencia,
      una o varias especialidades por empleado, `Parametro.seccion` vs. `Bloque`, `Dispone` vs. `Ubica`
- [ ] Decidir si se agregan catálogos de triage, síntomas y CIE-10

### Paso 2 — Revisar el relacional
- [ ] Abrir `relacional/IMSS_relacional.drawio` en draw.io y ajustar el acomodo de líneas
      (hasta ahora solo se revisaron las imágenes generadas por script)
- [ ] Revisarlo en equipo contra el E-R

### Paso 3 — Diccionario de datos
- [ ] Una ficha por tabla: cada columna con tipo, descripción, restricciones y origen del dato

### Paso 4 — Mejorar los datos
- [ ] Revisar `tipo_incapacidad` y `tipo_nota` contra el formato en blanco
- [ ] Cotejar una muestra de lo «real según el zip» (directores, teléfonos, medicamentos, rangos)
- [ ] Huecos: 25 directores de UMAE, 141 unidades sin teléfono, 50 sin número de unidad

### Paso 5 — Interfaz y conexión
- [ ] Elegir el lenguaje anfitrión y conectar con la base

### Paso 6 — CRUD
- [ ] Definir qué entidades cubre y construirlo

### Paso 7 — Cierre
- [ ] Integración, pruebas y ensayo (9 dic) · entrega (10 dic)

---

## El modelo

| Módulo (esquema) | Tablas |
|---|---|
| `organizacion` | 12 |
| `laboratorio` | 10 |
| `expediente` | 8 |
| `derechohabiencia` | 6 |
| `hospitalizacion` | 6 |
| `afiliacion` | 5 |
| `farmacia` | 5 |
| `incapacidad` | 4 |
| `consulta` | 3 |
| `personal` | 3 |
| **Total** | **62** |

### Tablas puente (join tables)

- **4 nuevas**, una por cada rombo N:M: `farmacia_medicamento`, `asignacion_cama`,
  `hospitalizacion_empleado`, `incapacidad_afiliacion`.
- **7 entidades del E-R que ya hacen de puente:** `area_unidad`, `detalle_estudio`, `registro_beneficiario`,
  `afiliacion`, `detalle_receta`, `detalle_solicitud`, `resultado`.

![Tablas puente](relacional/png/01_tablas_puente.png)

Diagrama completo: [`relacional/png/00_completo.png`](relacional/png/00_completo.png) ·
en texto: [`relacional/ESQUEMA_RELACIONAL.md`](relacional/ESQUEMA_RELACIONAL.md)

---

## Los datos

Qué tanto resuelve el zip de catálogos frente a las 273 columnas de negocio del modelo:

| Medida | Resultado |
|---|---|
| Columnas que el zip llena | **30.4 %** |
| — con dato real (cotejado, derivado o declarado por el zip) | 24.2 % |
| — con dato sintético | 6.2 % |
| Columnas inventadas o vacías | **69.6 %** |
| Tablas de catálogo cubiertas | 24 de 30 (80 %) |
| Tablas de operación diaria cubiertas | 0 de 32 (0 %) |
| Hojas de cálculo del zip que aportan datos | 19 de 30 |

| Módulo | Columnas con dato real |
|---|---|
| Organización y unidades | 81.2 % |
| Laboratorio y gabinete | 37.5 % |
| Afiliación | 14.1 % |
| Farmacia | 13.6 % |
| Incapacidades | 11.1 % |
| Personal | 7.1 % |
| Derechohabiencia | 6.7 % |
| Consulta, Expediente, Hospitalización | 0 % |

⚠️ **No presentar como real:** los servicios por unidad (`area_unidad`), los registros patronales ni 460 de
los 500 patrones. Del dato «real», solo una parte (5.1 puntos de las columnas) se cotejó contra el catálogo
oficial CLUES; el resto es derivado o lo declara el propio zip.

Lo inventado se reconoce a simple vista: CURP con entidad `XX`, NSS que empieza en `00`, folios `FIC-`,
teléfonos `000`.

---

## Cómo instalar

Requisitos: PostgreSQL con la extensión `btree_gist` (paquetes *contrib*; probado en 18.7).
Desde la carpeta raíz:

```bash
createdb imss
psql -v ON_ERROR_STOP=1 -d imss -f sql/instalar_todo.sql     # estructura + datos + verificación + pruebas
```

Los CSV ya vienen en el repositorio. Regenerarlos requiere el zip original en la raíz; los comandos están en
[`01_PLAN_Y_ROADMAP.md`](01_PLAN_Y_ROADMAP.md).

---

## Qué hay en el repositorio

| Ruta | Contenido |
|---|---|
| `IMSSv13.drawio` | E-R vigente |
| `00_…`, `01_…`, `02_…` | contexto, plan y revisión, datos reales vs. inventados |
| `relacional/` | diagrama relacional (draw.io, imágenes y texto) y su generador |
| `sql/` | estructura (`00–12`), cargas (`20`, `21`), verificación (`30`, `31`) e instaladores |
| `datos/` | transformación del zip, generador de datos ficticios, cálculo de cobertura y CSV |
| `Legacy/` | versiones anteriores, normas consultadas y formatos **tachados** con su transcripción |

## Qué no se publica

| Se queda fuera | Motivo |
|---|---|
| Formatos originales llenados | datos personales y médicos |
| Zip de catálogos | sus notas citan identificadores que parecen de documentos reales |
| Documento de planeación | nombres completos de personas |
| Transcripción de la revisión en clase | conversación de terceros |

Además, el número de un registro patronal se sustituyó por uno ficticio. Los catálogos sí incluyen nombres y
teléfonos institucionales (por ejemplo, de titulares de las OOAD).

## Supuestos tomados (por confirmar)

- `Trata` es N:M y las flechas de `Mide` y `Agrupa` van al revés de como están dibujadas.
- El formato de la vista del agregado médico y la lista de áreas que admiten camas son propuesta nuestra.
- Las áreas de laboratorio y gabinete se deducen de la relación `Corresponde`.
