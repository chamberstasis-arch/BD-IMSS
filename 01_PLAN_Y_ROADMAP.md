# Plan y roadmap — entrega del 2 de diciembre de 2026

## Fases

| Fase | Entregable | Criterio de terminado | Estado |
|---|---|---|---|
| 0. Contexto | `00_CONTEXTO_E-R.md` | módulos, entidades, relaciones, tablas puente y decisiones | ✅ |
| 1. Esquema físico | `sql/00…10_*.sql` | un archivo por módulo, 62 tablas, 84 llaves foráneas | ✅ |
| 2. Reglas y derivados | `sql/11_reglas.sql`, `sql/12_vistas.sql` | 18 disparadores y 7 vistas | ✅ |
| 3. Diagrama relacional | `relacional/` | generado leyendo la base, para que no difiera de los scripts | ✅ |
| 4. Datos del zip | `sql/20_carga_datos_zip.sql`, `datos/csv_zip/` | 24 tablas, 25,530 filas | ✅ |
| 5. Datos inventados | `sql/21_carga_datos_inventados.sql`, `datos/csv_inventados/` | 38 tablas, 99,938 filas, marcadas como ficticias | ✅ |
| 6. Cobertura | `02_DATOS_REALES_VS_INVENTADOS.md` | porcentajes calculados por columna, tabla, módulo y archivo | ✅ |
| 7. Verificación | `sql/30_verificacion.sql`, `sql/31_pruebas_reglas.sql` | instalación desde cero sin errores; 62/62 tablas con filas; 20/20 reglas rechazan el dato inválido | ✅ |
| 8. Revisión | sección «Para la revisión» | puntos abiertos listados | ⏳ **pendiente de ustedes** |

```
0 Contexto ─► 1 Esquema ─► 2 Reglas ─► 3 Diagrama
                              └──────► 4 Zip ─► 5 Inventados ─► 6 Cobertura ─► 7 Verificación ─► 8 Revisión
```

## Cómo instalar

Requisitos: PostgreSQL con la extensión `btree_gist` (viene en los paquetes *contrib*; probado en 18.7).
Todo se ejecuta **desde la carpeta raíz del proyecto**.

```bash
createdb imss
psql -v ON_ERROR_STOP=1 -d imss -f sql/instalar_todo.sql      # estructura + datos + verificación + pruebas
```

Solo estructura y datos del zip (sin nada de operación):

```bash
createdb imss
psql -v ON_ERROR_STOP=1 -d imss -f sql/instalar_esquema.sql
psql -v ON_ERROR_STOP=1 -d imss -f sql/20_carga_datos_zip.sql
```

Regenerar lo derivado (solo Python estándar; `rsvg-convert` opcional para las imágenes):

| Para regenerar | Comando |
|---|---|
| CSV y carga del zip | `python3 datos/preparar_datos_zip.py` |
| CSV y carga inventada | `python3 datos/generar_datos_inventados.py` |
| Diagrama relacional | `PGDATABASE=imss python3 relacional/generar_diagrama.py` |
| Documento de cobertura | `PGDATABASE=imss python3 datos/calcular_cobertura.py` |

## Mapa de la carpeta

| Ruta | Contenido |
|---|---|
| `relacional/IMSS_relacional.drawio` | hoja completa, hoja **«Tablas puente»** y una hoja por módulo |
| `relacional/png/` | las mismas hojas como imagen |
| `relacional/ESQUEMA_RELACIONAL.md` | el relacional en notación de texto |
| `sql/` | estructura (`00–12`), cargas (`20`, `21`), verificación (`30`, `31`) e instaladores |
| `datos/` | transformación del zip, generador y cálculo de cobertura |

## Para la revisión

### A. Modelo (decidir y, si procede, corregir el E-R)

| # | Pregunta | Lo que hacen hoy los scripts | Ref. |
|---|---|---|---|
| 1 | ¿`Trata` es N:M? En el dibujo está 1:1 | tabla puente `hospitalizacion_empleado` | H1 |
| 2 | ¿Están invertidas las flechas de `Mide` (con Parametro) y `Agrupa` (con Bloque)? | un parámetro y un bloque se usan en muchos renglones | H2, H3 |
| 3 | ¿Se recupera la relación Subdelegacion — Unidad_medica? Sin ella se pierde la subdelegación de 1,460 unidades | se respeta v13 | H4 |
| 4 | ¿Cuál es el formato exacto del agregado médico? | la vista `v_agregado_medico` usa un formato **supuesto** | §5 |
| 5 | ¿Qué áreas médicas admiten camas? | lista de 27 áreas **elegida por nosotros** (`datos/preparar_datos_zip.py`) | — |
| 6 | ¿Hospitalización queda como está? Las notas v13 la dejan pendiente de investigar | 6 tablas en su propio esquema | H15 |
| 7 | ¿`Almacena` necesita existencia o caducidad? | puente sin atributos | H11 |
| 8 | ¿`Parentesco` debe separar calidad de asegurado y parentesco? | no se restringe | H10 |
| 9 | ¿La constancia de vigencia quedó fuera a propósito? ¿Un empleado tiene solo una especialidad? | sin tabla de constancia; una especialidad | H12, H13 |
| 10 | ¿Quitar `Parametro.seccion` y el ciclo `Dispone`/`Ubica`? | se conservan, con llave compuesta | H7, H8 |
| 11 | El zip trae niveles de triage (tiempo máximo) y catálogos de síntomas y diagnósticos; v13 no tiene tabla para ellos. ¿Se agregan? | solo se usan como texto o dominio | — |

### B. Datos

| # | Pendiente | Esfuerzo |
|---|---|---|
| 1 | Revisar contra el formato en blanco `tipo_incapacidad` y `tipo_nota` (hoy redactados por nosotros) | bajo |
| 2 | Cotejar una muestra de lo «real según el zip»: directores, teléfonos de OOAD y subdelegación, medicamentos, rangos de referencia | medio |
| 3 | Decir claramente en la entrega que `area_unidad`, patrones y registros patronales son **sintéticos** | bajo |
| 4 | Si se quiere más dato real: consultorios, camas, farmacia y existencias de una unidad concreta | alto |
| 5 | Huecos sin fuente: director de las 25 UMAE, teléfono de 141 unidades, número de 50 unidades | medio |

### C. Qué no se publica

- `Legacy/Formatos/` no se comparte ni se versiona. El zip original, la planeación y la transcripción de la
  revisión tampoco van al repositorio (ver `README.md`).
- El número del registro patronal 1 se sustituye por uno ficticio al transformar el zip.
- Todo lo personal generado es ficticio. Los catálogos del zip sí traen nombres y teléfonos institucionales.

## Decisiones de arquitectura

- **Un esquema de PostgreSQL por módulo**, igual que los recuadros del E-R.
- **Los identificadores del zip se conservan**, para que las relaciones ya capturadas sigan siendo válidas.
- **Lo del zip y lo inventado se cargan en archivos separados.**
- Lo inventado se reconoce a simple vista (CURP con entidad `XX`, NSS que empieza en `00`, folios `FIC-`).
- Los datos inventados usan semilla fija: regenerarlos da el mismo resultado.

## Riesgos que siguen abiertos

| Riesgo | Efecto | Mitigación |
|---|---|---|
| El zip se armó contra v7 y el E-R va en v13 | columnas que ya no existen o faltan | transformación explícita en `datos/preparar_datos_zip.py` |
| La revisión cambia el E-R | cambian tablas y datos | editar el `.sql` del módulo, reinstalar y regenerar diagrama y cobertura |
| Presentar como real lo sintético | observación en la revisión | usar la tabla de origen por columna (anexo del documento 02) |
