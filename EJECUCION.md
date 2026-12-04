# Cómo construir y probar la base

## Requisitos

- Python 3 (solo biblioteca estándar).
- PostgreSQL 15 o posterior con la extensión `btree_gist` (paquetes *contrib*). Probado en 18.
- Opcional: el zip de catálogos `Catalogos_BD_IMSS_v15-*.zip` en la raíz (para regenerar los CSV y el análisis de
  campo) y `rsvg-convert` (para las imágenes).

## Un solo comando (desde la carpeta raíz)

| Para | Comando |
|---|---|
| Probar todo sin tocar tu servidor | `python3 construir.py --temporal` |
| Crear la base `imss` en tu servidor | `python3 construir.py` |
| Borrarla y crearla de nuevo | `python3 construir.py --recrear` |
| Otro nombre de base | `python3 construir.py --base imss_pruebas` |
| Solo regenerar CSV y scripts de DBeaver | `python3 construir.py --solo-archivos` |
| No regenerar los CSV | agrega `--sin-regenerar` |
| **Carga básica** (5,000 derechohabientes, sin zip) | agrega `--carga basica` |
| **Carga masiva** (1,000,000; es la de por omisión) | agrega `--carga masiva` o nada |
| Otro volumen para la carga elegida | agrega `--derechohabientes 30000` |

### Las dos cargas

Las dos salen del mismo generador, con la misma plantilla y las mismas reglas; cambian el volumen y la forma de
insertar. Se usa una u otra en cada base (las dos juntas chocarían en los IDs).

| | Carga básica | Carga masiva |
|---|---|---|
| Derechohabientes | 5,000 | 1,000,000 |
| Filas ficticias | 301,517 | 46,341,247 |
| CSV | `datos/csv_basica/` (20 MB, **en git**) | `datos/csv_masiva/` (4 GB, se genera; necesita el zip) |
| Script | `sql/21_carga_basica.sql` | `sql/22_carga_masiva.sql` |
| Cómo inserta | `\copy` con todo activo: cada fila pasa por llaves primarias, UNIQUE, CHECK, llaves foráneas y disparadores (los de participación total, al COMMIT) | como `pg_restore`: `\copy` sin llaves foráneas, índices secundarios ni disparadores; las llaves primarias, UNIQUE y CHECK siguen activos. Al final repone índices y llaves foráneas, y PostgreSQL revisa cada llave contra todas las filas |
| Antes del COMMIT | `fn_exigir_reglas()`: reglas de disparadores, cardinalidades del E-R y coherencia entre módulos | lo mismo, dentro de `fn_carga_masiva_fin()` |
| `construir.py --temporal` | 15 segundos | 10 minutos |
| En DBeaver | `INSERT` en el editor (`3_carga_basica_*.sql`) | `3_carga_masiva_psql.sql`, con el cliente `psql` |

En ninguna de las dos se confirma algo que viole una regla: si un dato rompe una llave, un UNIQUE, una cardinalidad
o una regla de negocio, la transacción entera se deshace. Los IDs de cada tabla ficticia van de 1 al total, sin
huecos, y las secuencias quedan listas para el siguiente `INSERT` (`sql/30`, sección 1, lo muestra tabla por tabla).

Con la masiva se necesitan unos 4 GB de disco para los CSV y 8 GB para la base. En una computadora de 8 núcleos
`--temporal` tarda unos 10 minutos: generar, 1.2; cargar y exigir las reglas, 4; verificar, 2; probar, 1.2. El servidor desechable guarda sus datos en una carpeta `servidor_temporal_*` dentro del proyecto y
la borra al terminar.

La conexión se configura con `PGHOST`, `PGPORT`, `PGUSER` y `PGPASSWORD`. Si un paso falla, se detiene y
deja el detalle en `construccion.log`.

## Qué hace, en orden

| # | Paso | Script | Falla si… |
|---|---|---|---|
| 1 | Catálogos del zip → CSV | `datos/preparar_datos_zip.py` | falta una hoja del zip o un valor no se puede restaurar |
| 2 | Datos ficticios (2000–2026) → CSV, un proceso por estado: siempre la básica y, con `--carga masiva`, la masiva | `datos/generar_datos_inventados.py` y su plantilla `datos/plantilla.py` | una fila no tiene las columnas esperadas |
| 3 | Scripts para DBeaver | `datos/exportar_dbeaver.py` | un CSV no coincide con su carga |
| 4 | Estructura, reglas, vistas, revisión de reglas y funciones de carga masiva | `sql/00` a `sql/14` | error de SQL |
| 5 | Comparación con el diagrama | `datos/verificar_modelo.py` | la base difiere de `IMSS_relacional_v15.drawio` |
| 6 | Cargas | `sql/20` (zip) y `sql/21` (básica) o `sql/22` (masiva); ambas llaman a `fn_exigir_reglas()` antes del COMMIT | un dato rompe una llave, una cardinalidad o una regla |
| 7 | Verificación | `sql/30_verificacion.sql` | alguna de las 83 comprobaciones no da 0 (27 de disparadores, 22 de llaves y cardinalidad, 31 de coherencia entre módulos y 3 más) |
| 8 | Pruebas de reglas | `sql/31_pruebas_reglas.sql` | un dato inválido es aceptado, la revisión no detecta un hueco, o la carga masiva deja pasar un dato inválido (39 casos) |
| 9 | Consultas de ejemplo | `sql/32_consultas.sql` | error de SQL |
| 10 | Diagrama | `relacional/generar_diagrama.py` | el acomodo o la clasificación quedaron desactualizados |
| 11 | Análisis de campo del zip | `datos/analizar_catalogos.py` → `ANALISIS_CATALOGOS_v15.md` | no se puede leer el zip |

## En DBeaver

Lo práctico es construir la base con `construir.py` y conectarse a ella desde DBeaver:

1. Con tu servidor PostgreSQL encendido (y `PGUSER`/`PGPASSWORD` si hacen falta): `python3 construir.py`
   (masiva) o `python3 construir.py --carga basica`; `--recrear` si la base `imss` ya existe.
2. En DBeaver, crea una conexión a la base `imss` y abre `sql/32_consultas.sql` (o `sql/dbeaver/6_consultas.sql`);
   ejecuta cada consulta con Ctrl+Enter.

Para cargar todo desde DBeaver, sin `construir.py`, genera los scripts (`python3 construir.py --solo-archivos`).
Después crea una base vacía (UTF8) y ejecuta los archivos de `sql/dbeaver/` con **Ejecutar script** (Alt+X):

| Orden | Archivo | Qué esperar |
|---|---|---|
| 1 | `1_estructura.sql` | 10 esquemas, 60 tablas, reglas, vistas, funciones de revisión y de carga masiva |
| 2 | `2_datos_zip.sql` | catálogos |
| 3 | **Una** de las dos cargas: | |
| | `3_carga_basica_01.sql` … `_04.sql`, **en orden** | carga básica con `INSERT`: corre en el editor. Cada archivo es una transacción; el último ajusta las secuencias y exige todas las reglas |
| | `3_carga_masiva_psql.sql` (solo si ya generaste la masiva) | usa `\copy`, así que **no** corre en el editor: en DBeaver, clic derecho en la base → *Herramientas* → *Ejecutar script* (usa el cliente `psql`), o en una terminal `psql -d imss -f sql/dbeaver/3_carga_masiva_psql.sql`. Sus rutas son absolutas: solo sirve en la computadora donde se generó |
| 4 | `4_verificacion.sql` | filas por tabla con su rango de IDs (sin huecos) y las 83 comprobaciones en 0 (con la masiva tarda un minuto) |
| 5 | `5_pruebas_reglas.sql` | 39 de 39 correctas; no deja cambios |
| 6 | `6_consultas.sql` | 22 consultas que cruzan módulos; aquí conviene Ctrl+Enter sobre cada una |

Cada archivo es una transacción. Si algo falla, corrige y ejecuta `ROLLBACK` antes de reintentar; para empezar
de cero, borra la base y créala otra vez. Los archivos de `sql/dbeaver/` se generan: no se editan a mano.

Estos archivos se probaron ejecutándolos con `psql` en una base vacía; **dentro de DBeaver aún no se han
probado**.

## Dónde cambiar cada cosa

| Cambio | Archivo |
|---|---|
| Una tabla o columna | primero el `.drawio`, luego `sql/01`–`10` |
| Una regla | `CHECK` en `sql/01`–`10`, o disparador en `sql/11` (y su caso en `sql/31`) |
| Cómo se adapta un dato del zip | `datos/preparar_datos_zip.py` |
| Usar otra versión del zip | dejarla en la raíz: se toma el `Catalogos_BD_IMSS_v15*.zip` más reciente |
| Cantidad, años o forma de los datos ficticios | `datos/generar_datos_inventados.py` (constantes al inicio: `CARGAS`, `ESCALA_CITAS`, `PERSONAS_POR_UMF`, `INICIO`, `HOY`, `NAC_MIN`, `NAC_MAX`) |
| Una regla de cardinalidad o de coherencia que las cargas exigen | `sql/13_revision.sql` (y su caso en `sql/31`) |
| Nombres, apellidos, puestos, padecimientos, textos clínicos y reglas por sexo y edad | `datos/plantilla.py` |

Después de cualquier cambio: `python3 construir.py --temporal`.

No edites `sql/20`, `sql/21`, `sql/22` ni los CSV: los generadores los sobrescriben.

## Fecha de corte de los datos

Los datos ficticios van del **1 de enero de 2000 al 2 de diciembre de 2026**: hasta ese día hay citas atendidas,
y después solo citas programadas (hasta mayo de 2027). Las vistas calculan la vigencia con la fecha actual
(`CURRENT_DATE`). Ninguna vigencia de los datos vence entre el corte y el 31 de julio de 2027, así que hasta
entonces el estatus guardado coincide con el derecho calculado. Después, la comprobación «Estatus del derechohabiente distinto de su derecho calculado» puede
dejar de dar 0. Se corrige regenerando los datos con otra fecha de corte (`HOY` en
`datos/generar_datos_inventados.py`).
