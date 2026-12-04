# BD IMSS — del E-R a PostgreSQL

Diseño y construcción de una base de datos sobre el IMSS: E-R → modelo relacional → scripts PostgreSQL → carga de datos.

> **Proyecto escolar.** No es un sistema oficial ni está afiliado al IMSS. Todas las personas, citas y
> expedientes cargados son **ficticios**.

---

## Cómo va (4 de diciembre de 2026)

La base sigue el relacional **v15** (`IMSS_relacional_v15.drawio`) y carga el zip de catálogos v15
(`Catalogos_BD_IMSS_v15-*.zip`). Todo se construye y comprueba con un comando: `python3 construir.py --temporal`
(carga masiva, un millón de derechohabientes) o `python3 construir.py --temporal --carga basica` (5,000, en segundos).
Guía completa en [`EJECUCION.md`](EJECUCION.md).

| Entregable | Fecha planeada | Estado | Nota |
|---|---|---|---|
| Alcance, descripción y diagramas E-R | 18–23 nov | ✅ | E-R v15 incluido en el `.drawio` |
| Investigación de campo | 23 nov | 🟡 | formatos transcritos |
| Modelo relacional | 26 nov | ✅ | v15; arquitectura en [`ARQUITECTURA_v15.md`](ARQUITECTURA_v15.md) |
| Diccionario de datos | 26 nov | 🟡 | falta el documento |
| Script | 29 nov | ✅ | `sql/`, igual al diagrama salvo 2 desviaciones declaradas |
| Carga de datos | 29 nov | ✅ | dos cargas: básica (5,000 derechohabientes, en git) y masiva (1,000,000, 46.3 millones de filas); ninguna confirma datos que violen llaves, cardinalidades o reglas; 83 comprobaciones en 0 |
| Prueba en DBeaver | — | ⏳ | la base se construye con `construir.py` y DBeaver se conecta a ella; scripts en `sql/dbeaver/` |
| Interfaz y conexión desde un lenguaje anfitrión | 30 nov | ❌ | sin empezar |
| CRUD | 1 dic | ❌ | sin empezar |
| Integración, pruebas y ensayo | 9 dic | ⏳ | |
| **Entrega final** | **10 dic** | ⏳ | |

---

## Uso

### Requisitos

- Python 3, solo biblioteca estándar.
- PostgreSQL 15 o posterior con `btree_gist` (paquete *contrib*). Probado en 18.
- Para la carga masiva y el análisis de campo: el zip `Catalogos_BD_IMSS_v15-*.zip` en la raíz. No se versiona;
  pídelo al equipo. La carga básica no lo necesita.

### Construir y comprobar (desde la carpeta raíz)

| Quiero… | Comando | Tiempo |
|---|---|---|
| Probar todo con 5,000 derechohabientes, sin tocar mi servidor | `python3 construir.py --temporal --carga basica` | 15 s |
| Probar todo con 1,000,000, sin tocar mi servidor | `python3 construir.py --temporal` | 10 min |
| Crear la base `imss` en mi servidor (básica o masiva) | `python3 construir.py --carga basica` · `python3 construir.py` | |
| Rehacerla si ya existe | agrega `--recrear` | |
| Otro volumen | agrega `--derechohabientes 50000` | |
| Usar los CSV que ya tengo | agrega `--sin-regenerar` | |
| Solo generar CSV y scripts de DBeaver | `python3 construir.py --solo-archivos` | |

La conexión se toma de `PGHOST`, `PGPORT`, `PGUSER` y `PGPASSWORD`. Cada paso se detiene al primer error y deja el
detalle en `construccion.log`. Con `--temporal`, el servidor se crea en una carpeta `servidor_temporal_*` y se
borra al terminar. La masiva necesita unos 4 GB para CSV y 8 GB para la base.

`construir.py` hace, en orden:

1. genera los CSV;
2. crea la estructura;
3. la compara con el `.drawio`;
4. carga los datos y exige las reglas;
5. verifica: `sql/30`, 83 comprobaciones en 0;
6. prueba que se rechacen datos inválidos: `sql/31`, 39 casos;
7. corre las consultas de ejemplo y regenera el diagrama.

### Sin `construir.py`

- Solo con `psql`, con la carga básica:

  ```
  createdb imss && psql -v ON_ERROR_STOP=1 -d imss -f sql/instalar_todo.sql
  ```

- Paso a paso, desde la raíz:
  1. `sql/instalar_esquema.sql`;
  2. `sql/20_carga_datos_zip.sql`;
  3. `sql/21_carga_basica.sql` **o** `sql/22_carga_masiva.sql`, no las dos;
  4. `sql/30_verificacion.sql`;
  5. `sql/31_pruebas_reglas.sql`.
- En DBeaver: los archivos de `sql/dbeaver/`, en el orden de [`EJECUCION.md`](EJECUCION.md#en-dbeaver).

### Consultar

Conéctate a la base `imss` desde `psql` o DBeaver y abre [`sql/32_consultas.sql`](sql/32_consultas.sql): 22
consultas entre módulos que funcionan con las dos cargas.

Para revisar las reglas en cualquier momento:

```sql
SELECT * FROM public.fn_revisar_cardinalidad() WHERE violaciones > 0;   -- llaves y cardinalidades del E-R
SELECT * FROM public.fn_revisar_coherencia()   WHERE violaciones > 0;   -- reglas de negocio entre módulos
SELECT * FROM public.fn_revisar_reglas()       WHERE violaciones > 0;   -- reglas de los disparadores
SELECT public.fn_exigir_reglas();                                       -- error si algo no da 0
```

### Problemas comunes

| Mensaje o síntoma | Qué hacer |
|---|---|
| `La base «imss» ya existe` | agrega `--recrear`, o usa `--base otro_nombre` |
| `No hay datos de la carga masiva` | falta el zip: consíguelo o usa `--carga basica` |
| `extension "btree_gist" is not available` | instala los paquetes *contrib* de PostgreSQL |
| `Los datos violan reglas del modelo: …` | la carga no guardó nada; el mensaje dice qué regla y cuántas filas |
| Después del 31 de julio de 2027 falla «Estatus del derechohabiente distinto de su derecho calculado» | regenera con otra fecha de corte (`HOY` en `datos/generar_datos_inventados.py`) |

Más detalle, qué hace cada paso y dónde cambiar cada cosa: [`EJECUCION.md`](EJECUCION.md). Auditoría y pruebas
de las cargas: [`REPORTE_CARGAS_v15.md`](REPORTE_CARGAS_v15.md).

---

## El modelo

| Módulo (esquema) | Tablas |
|---|---|
| `organizacion` | 12 |
| `laboratorio` | 9 |
| `derechohabiencia` | 7 |
| `expediente` | 7 |
| `afiliacion` | 5 |
| `farmacia` | 5 |
| `hospitalizacion` | 5 |
| `incapacidad` | 4 |
| `consulta` | 3 |
| `personal` | 3 |
| **Total** | **60** (333 columnas, 81 llaves foráneas) |

![Tablas puente](relacional/png/01_tablas_puente.png)

Diagrama completo: [`relacional/png/00_completo.png`](relacional/png/00_completo.png) ·
en texto: [`relacional/ESQUEMA_RELACIONAL.md`](relacional/ESQUEMA_RELACIONAL.md)

---

## Los datos

| Origen | Qué trae | Filas |
|---|---|---|
| Zip de catálogos v15 | 21 catálogos: unidades, áreas por unidad, estudios, patrones, registros patronales, medicamentos… | 33,269 |
| Datos ficticios, carga básica | 5,000 derechohabientes con sus afiliaciones, citas, notas, recetas, estudios, hospitalizaciones e incapacidades de 2000 a 2026 | 301,517 |
| Datos ficticios, carga masiva | lo mismo para 1,000,000 de derechohabientes | 46,341,247 |

El análisis de campo del zip (qué cambió, qué alteró Excel, perfil de cada columna) está en
[`ANALISIS_CATALOGOS_v15.md`](ANALISIS_CATALOGOS_v15.md) y en `ARQUITECTURA_v15.md` §4.

Lo inventado se reconoce a simple vista: CURP con entidad `XX`, NSS de la subdelegación `00`, folios `FIC-`,
teléfonos `000`. La carga masiva tiene **1,000,000 de derechohabientes de 1 a 99 años** repartidos en los 32 estados, con
**5.3 millones de citas** (de unas 116,000 en 2000 a 263,000 en 2025), 5.7 millones de notas médicas,
2.4 millones de recetas y 800,000 solicitudes de estudios. Los valores salen de una plantilla amplia
([`datos/plantilla.py`](datos/plantilla.py): nombres por generación, 435 apellidos, 120 puestos, 24 padecimientos
crónicos, frases clínicas) y de los catálogos de apoyo del zip, así que casi no se repiten: hay 941,000 nombres
completos distintos y 1.3 millones de textos de síntomas distintos. Los datos son consistentes entre módulos:

- cada paciente se atiende en su estado y solo mientras tiene derecho;
- el diagnóstico va con el sexo y la edad, y de él salen el motivo, la especialidad, la receta y los estudios;
- los padecimientos crónicos del expediente generan sus consultas de control;
- el personal cambia con los años, y cada médico tiene una edad acorde a su CURP;
- las incapacidades forman series;
- las defunciones cierran afiliaciones y adscripciones.

### Dos cargas

| | Básica | Masiva |
|---|---|---|
| Derechohabientes | 5,000 | 1,000,000 |
| CSV | `datos/csv_basica/`, 20 MB, en git | `datos/csv_masiva/`, 4 GB, se genera con el zip |
| Cómo inserta | fila por fila con todo activo: llaves, `UNIQUE`, `CHECK`, llaves foráneas y disparadores | como `pg_restore`: sin llaves foráneas ni índices secundarios mientras copia; llaves primarias y `UNIQUE` siguen activos, y al final repone y revisa todo |
| `construir.py --temporal` | 15 segundos | 10 minutos |

Las dos exigen, antes de confirmar, 80 reglas en bloque (`sql/13_revision.sql`):

- las 27 de los disparadores;
- 22 de llaves y cardinalidades del E-R;
- 31 de coherencia entre módulos.

Por ejemplo: un expediente por derechohabiente, y ninguno sin él; toda receta con medicamentos; toda estancia
cubierta por camas del ingreso al egreso, sin huecos; quien está dado de baja no tiene nada abierto. Si un dato
falla, no se guarda nada. Los IDs de cada tabla van de 1 al total, sin huecos. Detalle en
`ARQUITECTURA_v15.md` §5.5; las reglas con que se generan los datos, en §5.4.

En [`sql/32_consultas.sql`](sql/32_consultas.sql) hay 22 consultas de ejemplo que cruzan módulos: del expediente a
los estudios del paciente, estudios en un estado y año, quién tenía derecho en una fecha de 2007, defunciones por
año, médicos de un consultorio a lo largo del tiempo… Fecha de corte: 2 de diciembre de 2026.

---

## Qué hay en el repositorio

| Ruta | Contenido |
|---|---|
| `construir.py`, `EJECUCION.md` | construcción automática y guía |
| `REPORTE_CARGAS_v15.md` | pruebas y auditoría de las dos cargas (llaves, cardinalidad, reglas) |
| `IMSS_relacional_v15.drawio` | **modelo vigente** |
| `ARQUITECTURA_v15.md` | arquitectura, contraste con v13, zip de catálogos, desviaciones y pendientes |
| `ANALISIS_CATALOGOS_v15.md` | análisis de campo del zip de catálogos (generado) |
| `sql/` | estructura (`00–12`), revisión de reglas (`13`), funciones de carga masiva (`14`), cargas (`20` zip, `21` básica, `22` masiva), verificación (`30`, `31`), consultas de ejemplo (`32`) y `dbeaver/` (generado) |
| `datos/` | generadores y su plantilla (`plantilla.py`), comprobación contra el diagrama, análisis de campo, CSV del zip, `ajustes_zip.csv` y la carga básica (`csv_basica/`); la masiva (≈4 GB) se genera y no se versiona |
| `relacional/` | diagrama generado leyendo la base |
| `01_PLAN_Y_ROADMAP.md` | plan |
| `Legacy/` | versiones y documentos anteriores: `v13/` (E-R y contexto), `zip_anterior/` (zip, cobertura y CLUES) |

## Qué no se publica

| Se queda fuera | Motivo |
|---|---|
| Formatos originales llenados | datos personales y médicos |
| Zips de catálogos | traen un número de registro patronal que parece real (en la base se sustituye) |
| Documento de planeación | nombres completos de personas |
| Transcripción de la revisión en clase | conversación de terceros |

Además, el número de un registro patronal se sustituyó por uno ficticio. Los catálogos sí incluyen nombres y
teléfonos institucionales (por ejemplo, de titulares de las OOAD).

## Supuestos tomados (por confirmar)

Ver la sección 5 de [`ARQUITECTURA_v15.md`](ARQUITECTURA_v15.md).
