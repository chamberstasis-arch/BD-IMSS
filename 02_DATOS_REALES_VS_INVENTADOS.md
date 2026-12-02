# Datos reales vs. datos inventados

> Documento generado por `datos/calcular_cobertura.py` a partir de la base instalada y del zip
> `csv-20261201T222837Z-1-001.zip`. Ningún porcentaje está estimado a mano.

## 1. Respuesta corta

| ¿Qué tan útil es el zip frente a lo que pide el modelo? | Resultado |
|---|---|
| **Columnas de negocio que el zip llena** (real + sintético) | **30.4 %** de 273 |
| Columnas de negocio con **dato real** (verificado, declarado o derivado) | **24.2 %** |
| Columnas que el zip trae pero **no son reales** | 6.2 % |
| Columnas que **hubo que inventar o quedan vacías** | **69.6 %** |
| Tablas que reciben datos del zip | 24 de 62 (**38.7 %**) |
| Tablas con al menos un dato real | 21 de 62 (33.9 %) |
| Tablas de **catálogo / infraestructura** cubiertas | 24 de 30 (**80.0 %**) |
| Tablas de **operación diaria** cubiertas | 0 de 32 (**0.0 %**) |
| Relaciones (columnas FK) que el zip ya trae | 21.1 % |
| Hojas de cálculo del zip que aportan datos a la base | 19 de 30 (63.3 %) |
| Hojas de cálculo aprovechadas de algún modo (incluye insumos auxiliares) | 23 de 30 (76.7 %) |

**En una frase:** el zip resuelve bien los **catálogos** (estructura del IMSS, unidades, laboratorio, medicamentos, modalidades) y **no trae nada de la operación** (personas, citas, notas, recetas, resultados, hospitalización, incapacidades). Eso último se inventó completo.

## 2. Cómo se midió

- Universo: **273 columnas de negocio** en 62 tablas. Se excluyen los identificadores artificiales y los atributos derivados (IMC, fecha fin, edad…), porque no se capturan.
- *Columnas*: cada columna vale 1 y se reparte según el origen de sus valores no nulos. Es la medida de **cuánto de lo que hay que conseguir** resuelve el zip.
- *Valores*: cuenta de celdas cargadas. Depende del volumen que se decidió generar, así que solo sirve de referencia.

|  | Origen | Significado | Columnas | % columnas | Valores cargados | % valores |
|---|---|---|---|---|---|---|
| 🟢 | Real verificado | coincide con el catálogo oficial CLUES (cotejado aquí) | 13.9 | 5.1 % | 20,797 | 3.7 % |
| 🟩 | Real según el zip | el zip lo declara de fuente oficial; no se cotejó aquí | 46.2 | 16.9 % | 3,874 | 0.7 % |
| 🔵 | Derivado | se obtiene de un dato real con una regla | 6.0 | 2.2 % | 1,838 | 0.3 % |
| 🟡 | Sintético del zip | viene en el zip, pero fue generado o no es verificable | 16.9 | 6.2 % | 65,457 | 11.7 % |
| 🟠 | Ficticio con valores del zip | asignación inventada usando textos o domicilios de catálogos del zip | 15.0 | 5.5 % | 46,637 | 8.3 % |
| 🔴 | Inventado | creado por nuestro generador; el zip no trae nada | 173.0 | 63.4 % | 420,532 | 75.2 % |
| ⚪ | Sin dato | la columna quedó vacía | 2.0 | 0.7 % | 0 | — |

| Grupo | Tablas | Columnas | 🟢🟩🔵 real | 🟡 sintético zip | 🟠🔴⚪ inventar / vacío |
|---|---|---|---|---|---|
| Catálogo / infraestructura | 30 | 108 | 61.2 % | 15.7 % | 23.1 % |
| Operación diaria | 32 | 165 | 0.0 % | 0.0 % | 100.0 % |

## 3. Por módulo

| Módulo | Tablas con datos del zip | Columnas | Real | Sintético zip | Inventar / vacío |
|---|---|---|---|---|---|
| Organización y unidades | 11/12 | 48 | 81.2 % | 6.2 % | 12.5 % |
| Laboratorio y gabinete | 5/10 | 40 | 37.5 % | 0.0 % | 62.5 % |
| Afiliación | 4/5 | 29 | 14.1 % | 48.0 % | 37.9 % |
| Farmacia | 1/5 | 22 | 13.6 % | 0.0 % | 86.4 % |
| Incapacidades | 1/4 | 18 | 11.1 % | 0.0 % | 88.9 % |
| Personal | 1/3 | 14 | 7.1 % | 0.0 % | 92.9 % |
| Derechohabiencia | 1/6 | 30 | 6.7 % | 0.0 % | 93.3 % |
| Consulta y urgencias | 0/3 | 26 | 0.0 % | 0.0 % | 100.0 % |
| Expediente clínico | 0/8 | 27 | 0.0 % | 0.0 % | 100.0 % |
| Hospitalización | 0/6 | 19 | 0.0 % | 0.0 % | 100.0 % |

## 4. Qué datos puedes sacar (reales)

Tablas cargadas desde el zip. La columna «Detalle» dice qué columnas **no** son reales.

| Tabla | Filas | % columnas reales | Detalle |
|---|---|---|---|
| `organizacion.area_medica` | 50 | 66.7 % | 🔴 admite_camas |
| `organizacion.area_unidad` | 19,308 | 0.0 % | 🟡 unidad_medica_id, area_medica_id, estatus; 🔴 piso_ala |
| `organizacion.ooad` | 35 | 100.0 % | todo real |
| `organizacion.ooad_telefono` | 41 | 100.0 % | todo real |
| `organizacion.organo_desconcentrado` | 60 | 100.0 % | todo real |
| `organizacion.subdelegacion` | 134 | 100.0 % | todo real |
| `organizacion.subdelegacion_telefono` | 214 | 100.0 % | todo real |
| `organizacion.tipo_unidad_medica` | 36 | 100.0 % | todo real |
| `organizacion.umae` | 25 | 90.0 % | ⚪ director |
| `organizacion.unidad_medica` | 1,487 | 100.0 % | todo real |
| `organizacion.unidad_medica_telefono` | 1,557 | 100.0 % | todo real |
| `laboratorio.bloque` | 44 | 100.0 % | todo real |
| `laboratorio.detalle_estudio` | 194 | 100.0 % | todo real |
| `laboratorio.estudio` | 55 | 100.0 % | todo real |
| `laboratorio.estudio_indicacion` | 153 | 100.0 % | todo real |
| `laboratorio.parametro` | 146 | 100.0 % | todo real |
| `afiliacion.modalidad` | 12 | 100.0 % | todo real |
| `afiliacion.patron` | 500 | 0.9 % | 🟡 rfc, razon_social, calle, numero, colonia, codigo_postal, ciudad, municipio, estado |
| `afiliacion.patron_contacto` | 500 | 0.0 % | 🟡 patron_id, contacto |
| `afiliacion.registro_patronal` | 703 | 0.0 % | 🟡 patron_id, subdelegacion_id, numero_registro; 🔴 numero_registro, fraccion, clase, prima, estado |
| `derechohabiencia.parentesco` | 13 | 100.0 % | todo real |
| `farmacia.medicamento` | 185 | 100.0 % | todo real |
| `personal.especialidad` | 75 | 100.0 % | todo real |
| `incapacidad.ramo_seguro` | 3 | 66.7 % | 🔴 descripcion |

### 4.1 Cotejo de las unidades médicas contra CLUES

1,487 de 1,487 unidades se emparejaron con su registro CLUES (código postal como llave de búsqueda; nombre, número, calle y teléfono como puntaje). Coincidencia por columna:

| Columna | Coincide | No coincide (queda como «según el zip») | % verificado |
|---|---|---|---|
| `unidad_medica.calle` | 1,487 | 0 | 100.0 % |
| `unidad_medica.ciudad` | 1,401 | 86 | 94.2 % |
| `unidad_medica.codigo_postal` | 1,487 | 0 | 100.0 % |
| `unidad_medica.colonia` | 1,487 | 0 | 100.0 % |
| `unidad_medica.estado` | 1,487 | 0 | 100.0 % |
| `unidad_medica.hora_apertura` | 1,487 | 0 | 100.0 % |
| `unidad_medica.hora_cierre` | 1,487 | 0 | 100.0 % |
| `unidad_medica.municipio` | 1,487 | 0 | 100.0 % |
| `unidad_medica.nombre` | 1,486 | 1 | 99.9 % |
| `unidad_medica.numero` | 1,487 | 0 | 100.0 % |
| `unidad_medica.numero_unidad` | 1,435 | 2 | 99.9 % |
| `unidad_medica.tipo_unidad_medica_id` | 1,477 | 10 | 99.3 % |
| `unidad_medica_telefono.telefono` | 1,551 | 6 | 99.6 % |
| `unidad_medica_telefono.unidad_medica_id` | 1,551 | 6 | 99.6 % |

La comparación de texto ignora acentos, mayúsculas y signos; una diferencia no implica error, solo que no se pudo confirmar automáticamente. Las horas se **cargan desde CLUES**: las del archivo de unidades eran una regla fija.

## 5. Qué datos hay que inventar

Ya están generados (ficticios, semilla fija) en `sql/21_carga_datos_inventados.sql`. La última columna dice qué haría falta para sustituirlos por reales.

| Grupo | Tablas (filas generadas) | Cómo volverlo real |
|---|---|---|
| Consultorios, camas, farmacias y existencias | `consultorio` (663), `cama` (138), `farmacia` (343), `farmacia_medicamento` (38,460) | Levantamiento en una unidad concreta; no son datos personales, **sí se podrían capturar reales**. |
| Catálogos chicos faltantes | `tipo_incapacidad` (3), `tipo_nota` (9) | Capturar a mano desde el formato oficial en blanco (pocas filas). **Prioridad alta, costo mínimo.** |
| Personas | `empleado` (1,126), `empleado_telefono` (694), `derechohabiente` (3,122), `derechohabiente_telefono` (2,184), `asegurado` (1,407), `beneficiario` (1,822), `registro_beneficiario` (1,822), `afiliacion` (1,595) | Datos personales: **deben seguir siendo ficticios**. |
| Atención médica | `cita` (6,191), `urgencia` (1,111), `triage` (1,213), `receta` (2,970), `detalle_receta` (5,133) | Datos clínicos de personas: ficticios. |
| Laboratorio (operación) | `solicitud_estudio` (1,064), `detalle_solicitud` (1,792), `detalle_laboratorio` (1,646), `detalle_gabinete` (146), `resultado` (5,757) | Ficticios; los estudios y rangos de referencia sí vienen del zip. |
| Expediente | `expediente` (3,122), `expediente_alergia` (731), `expediente_padecimiento` (683), `nota_medica` (6,310), `nota_consulta` (4,029), `nota_urgencia` (1,452), `nota_hospitalizacion` (829) | Ficticios. Un catálogo CIE-10 oficial mejoraría los diagnósticos. |
| Hospitalización e incapacidades | `hospitalizacion` (246), `asignacion_cama` (268), `hospitalizacion_empleado` (478), `egreso` (242), `egreso_indicacion` (478), `incapacidad` (320), `incapacidad_afiliacion` (339) | Ficticios. |

### 5.1 Huecos dentro de tablas que sí vienen del zip

| Columna | Nota |
|---|---|
| `afiliacion.registro_patronal.clase` | Inventada. |
| `afiliacion.registro_patronal.estado` | Inventado. |
| `afiliacion.registro_patronal.fraccion` | Inventada. |
| `afiliacion.registro_patronal.numero_registro` | Un valor (fila 1) sustituido por uno ficticio para no publicarlo. |
| `afiliacion.registro_patronal.prima` | Valor de referencia por clase; asignación inventada. |
| `incapacidad.ramo_seguro.descripcion` | Redactada por nosotros. |
| `organizacion.area_medica.admite_camas` | Supuesto nuestro: qué áreas pueden tener camas. **Revisar.** |
| `organizacion.area_unidad.piso_ala` | Solo en las unidades con actividad simulada. |

Columnas totalmente vacías en la base: `laboratorio.solicitud_estudio.complemento_diagnostico`, `organizacion.umae.director`.

Además: **141** unidades siguen sin teléfono (en CLUES solo aparece relleno, no un número) y **50** sin número de unidad (su nombre oficial no trae uno).

## 6. Utilidad del zip, archivo por archivo

El zip trae **30 hojas de cálculo** y 14 documentos.

| Uso | Archivos | % |
|---|---|---|
| Carga directa | 17 | 56.7 % |
| Completa datos reales | 2 | 6.7 % |
| Insumo auxiliar | 4 | 13.3 % |
| Redundante | 6 | 20.0 % |
| No aplica | 1 | 3.3 % |

| Archivo | Filas | Uso | Columnas aprovechadas | Destino / motivo |
|---|---|---|---|---|
| 500 patrones.xlsx | 500 | Carga directa | 11/11 (100.0 %) | patron, patron_contacto (460 sintéticos) |
| 703 registros_patronales.xlsx | 703 | Carga directa | 4/4 (100.0 %) | registro_patronal (sintético) |
| detalle_estudio.xlsx | 194 | Carga directa | 3/3 (100.0 %) | detalle_estudio |
| especialidad.xlsx | 75 | Carga directa | 2/2 (100.0 %) | especialidad |
| estudio.xlsx | 55 | Carga directa | 4/4 (100.0 %) | estudio, estudio_indicacion |
| medicamentos.xlsx | 185 | Carga directa | 4/4 (100.0 %) | medicamento |
| modalidad.xlsx | 12 | Carga directa | 5/5 (100.0 %) | modalidad |
| ooad.xlsx | 35 | Carga directa | 5/5 (100.0 %) | organo_desconcentrado, ooad, ooad_telefono |
| parametro.xlsx | 146 | Carga directa | 7/7 (100.0 %) | parametro, bloque |
| ramo_seguro.xlsx | 3 | Carga directa | 2/2 (100.0 %) | ramo_seguro |
| servicio.xlsx | 50 | Carga directa | 3/3 (100.0 %) | area_medica |
| servicio_unidad.xlsx | 19,308 | Carga directa | 4/4 (100.0 %) | area_unidad (sintético) |
| subdelegacion.xlsx | 134 | Carga directa | 5/5 (100.0 %) | subdelegacion, subdelegacion_telefono |
| tipo_derechohabiente.xlsx | 13 | Carga directa | 3/3 (100.0 %) | parentesco |
| tipo_unidad_medica.xlsx | 36 | Carga directa | 4/4 (100.0 %) | tipo_unidad_medica |
| umae.xlsx | 25 | Carga directa | 12/12 (100.0 %) | organo_desconcentrado, umae (director viene vacío) |
| unidad_medica_niveles_completos.xlsx | 1,487 | Carga directa | 14/16 (87.5 %) | unidad_medica, unidad_medica_telefono (horarios reemplazados por CLUES) |
| CLUES_IMSS_Filtrado (Habilitar edición).xlsx | 1,487 | Completa datos reales | 12/55 (21.8 %) | verifica unidades y completa números de unidad |
| ESTABLECIMIENTO_SALUD_202610.xlsx | 68,026 (horarios) | Completa datos reales | hoja de horarios (1 de 3 hojas) | horarios reales de las 1,487 unidades (hoja HORARIOS_202610) |
| 1,000 diagnosticos.xlsx | 1,000 | Insumo auxiliar | 2/4 (50.0 %) | texto de diagnósticos (catálogo sintético; v13 no tiene tabla) |
| 1,000 sintomas.xlsx | 1,000 | Insumo auxiliar | 2/4 (50.0 %) | texto de síntomas y motivos (sintético; v13 no tiene tabla) |
| 38,333 direcciones.xlsx | 38,333 | Insumo auxiliar | 8/9 (88.9 %) | domicilios para derechohabientes ficticios |
| triage_niveles.xlsx | 5 | Insumo auxiliar | 1/6 (16.7 %) | solo el dominio de colores del triage |
| 10mil direcciones.xlsx | 10,000 | Redundante | 0/9 (0.0 %) | contenido casi por completo en el de 38,333 |
| matriz_servicios_por_tipo_unidad.xlsx (236) | 236 | Redundante | 0/3 (0.0 %) | versión anterior de la matriz; ya no reproduce nada |
| matriz_servicios_por_tipo_unidad.xlsx (576) | 576 | Redundante | 0/3 (0.0 %) | regla con la que se generó servicio_unidad |
| unidad_medica_nivel_1.xlsx | 1,189 | Redundante | 0/16 (0.0 %) | partición de niveles_completos |
| unidad_medica_nivel_2.xlsx | 268 | Redundante | 0/16 (0.0 %) | partición de niveles_completos |
| unidad_medica_nivel_3.xlsx | 30 | Redundante | 0/16 (0.0 %) | partición de niveles_completos |
| Catálogo de procedimientos quirúrgicos CIE-9-MC.xlsx | 2,948 | No aplica | 0/10 (0.0 %) | el E-R v13 ya no tiene cirugía |

Comprobaciones de redundancia:

- `unidad_medica_nivel_1/2/3`: 1,487 de 1,487 filas son idénticas a las de `niveles_completos` (1,487).
- `10mil direcciones`: 9,370 de 10,000 (93.7 %) ya están en el de 38,333 (misma calle, números, colonia y CP).
- Matriz de 576 reglas: genera 19,308 asignaciones, de las que 19,308 coinciden con las 19,308 de `servicio_unidad` (100.0 %). Por eso `area_unidad` se marca **sintética**.
- Matriz de 236 reglas: genera 11,746 asignaciones, de las que 11,114 coinciden con las 19,308 de `servicio_unidad` (57.6 %).

Documentos (14): son notas de armado y respaldo de fuentes, no datos para cargar: `Estructura de Columnas y Métricas de Validación.docx`, `Estructura de Columnas y Métricas de Validación.pdf`, `Qué Incluye Cada Archivo.docx`, `Qué Incluye Cada Archivo.pdf`, `Resumen de Covertura y Validaciones (10mil direcciones).docx`, `Resumen de Covertura y Validaciones (10mil direcciones).pdf`, `Resumen de Estructura y Validaciones.docx`, `Resumen de Estructura y Validaciones.pdf`, `Resumen y Validaciones de los Catálogos.docx`, `Resumen y Validaciones de los Catálogos.pdf`, `Resumen.docx`, `Resumen.pdf`, `Sobre matriz_servicios_por_tipo_uni.docx`, `instalaciones_IMSS.pdf`.

El zip se armó contra el **E-R v7**; `datos/preparar_datos_zip.py` lo adapta a v13 (órgano desconcentrado, áreas médicas, bloques, parentesco).

## 7. Advertencias antes de presentar los datos como reales

1. `area_unidad` (qué servicios tiene cada unidad) **no es un dato del IMSS**: es una regla por tipo de unidad.
2. De los 500 patrones, 460 son empresas inventadas; RFC, teléfonos, domicilios y los registros patronales no son verificables, tampoco para las 40 instituciones educativas.
3. Nombres de directores, teléfonos de OOAD y subdelegación, medicamentos, estudios y rangos de referencia son «reales según el zip»: conviene cotejar una muestra antes de la entrega.
4. Síntomas y diagnósticos salen de catálogos que el propio zip clasifica como sintéticos.
5. Todo lo personal es ficticio y está marcado para reconocerlo: CURP con entidad `XX`, NSS que inicia en `00`, matrículas `F…`, folios `FIC-…`, teléfonos `000…`, cédulas `00…`.
6. E-R v13 ya no liga la unidad médica con su subdelegación; ese dato del zip solo se usó para saber su OOAD.

## Anexo. Origen columna por columna

### Organización y unidades

| Columna | Valores | Origen |
|---|---|---|
| `area_medica.nombre` | 50 | 🟩 Real según el zip |
| `area_medica.descripcion` | 50 | 🟩 Real según el zip |
| `area_medica.admite_camas` | 50 | 🔴 Inventado |
| `area_unidad.unidad_medica_id` | 19,308 | 🟡 Sintético del zip |
| `area_unidad.area_medica_id` | 19,308 | 🟡 Sintético del zip |
| `area_unidad.piso_ala` | 1,473 | 🔴 Inventado |
| `area_unidad.estatus` | 19,308 | 🟡 Sintético del zip |
| `consultorio.unidad_medica_id` | 663 | 🔴 Inventado |
| `consultorio.area_unidad_id` | 663 | 🔴 Inventado |
| `consultorio.numero` | 663 | 🔴 Inventado |
| `ooad.estado_ubicacion` | 35 | 🟩 Real según el zip |
| `ooad.nombre_director` | 35 | 🟩 Real según el zip |
| `ooad_telefono.ooad_id` | 41 | 🟩 Real según el zip |
| `ooad_telefono.telefono` | 41 | 🟩 Real según el zip |
| `organo_desconcentrado.nombre` | 60 | 🟩 Real según el zip |
| `subdelegacion.ooad_id` | 134 | 🟩 Real según el zip |
| `subdelegacion.nombre` | 134 | 🟩 Real según el zip |
| `subdelegacion.municipio` | 134 | 🟩 Real según el zip |
| `subdelegacion_telefono.subdelegacion_id` | 214 | 🟩 Real según el zip |
| `subdelegacion_telefono.telefono` | 214 | 🟩 Real según el zip |
| `tipo_unidad_medica.clave` | 36 | 🟩 Real según el zip |
| `tipo_unidad_medica.nombre` | 36 | 🟩 Real según el zip |
| `tipo_unidad_medica.nivel_atencion` | 36 | 🟩 Real según el zip |
| `umae.especialidad_principal` | 25 | 🟩 Real según el zip |
| `umae.director` | 0 | ⚪ Sin dato |
| `umae.telefono` | 25 | 🟩 Real según el zip |
| `umae.calle` | 25 | 🟩 Real según el zip |
| `umae.numero` | 25 | 🟩 Real según el zip |
| `umae.colonia` | 25 | 🟩 Real según el zip |
| `umae.codigo_postal` | 25 | 🟩 Real según el zip |
| `umae.ciudad` | 25 | 🟩 Real según el zip |
| `umae.municipio` | 25 | 🟩 Real según el zip |
| `umae.estado` | 25 | 🟩 Real según el zip |
| `unidad_medica.tipo_unidad_medica_id` | 1,487 | 🟢 Real verificado 99.3 % + 🟩 Real según el zip 0.7 % |
| `unidad_medica.organo_id` | 1,487 | 🔵 Derivado |
| `unidad_medica.numero_unidad` | 1,437 | 🟢 Real verificado 99.9 % + 🟩 Real según el zip 0.1 % |
| `unidad_medica.nombre` | 1,487 | 🟢 Real verificado 99.9 % + 🟩 Real según el zip 0.1 % |
| `unidad_medica.hora_apertura` | 1,487 | 🟢 Real verificado |
| `unidad_medica.hora_cierre` | 1,487 | 🟢 Real verificado |
| `unidad_medica.calle` | 1,487 | 🟢 Real verificado |
| `unidad_medica.numero` | 1,487 | 🟢 Real verificado |
| `unidad_medica.colonia` | 1,487 | 🟢 Real verificado |
| `unidad_medica.codigo_postal` | 1,487 | 🟢 Real verificado |
| `unidad_medica.ciudad` | 1,487 | 🟢 Real verificado 94.2 % + 🟩 Real según el zip 5.8 % |
| `unidad_medica.municipio` | 1,487 | 🟢 Real verificado |
| `unidad_medica.estado` | 1,487 | 🟢 Real verificado |
| `unidad_medica_telefono.unidad_medica_id` | 1,557 | 🟢 Real verificado 99.6 % + 🟩 Real según el zip 0.4 % |
| `unidad_medica_telefono.telefono` | 1,557 | 🟢 Real verificado 99.6 % + 🟩 Real según el zip 0.4 % |

### Laboratorio y gabinete

| Columna | Valores | Origen |
|---|---|---|
| `bloque.nombre` | 44 | 🔵 Derivado |
| `detalle_estudio.estudio_id` | 194 | 🟩 Real según el zip |
| `detalle_estudio.parametro_id` | 194 | 🟩 Real según el zip |
| `detalle_estudio.bloque_id` | 194 | 🔵 Derivado |
| `detalle_gabinete.interpretacion` | 138 | 🔴 Inventado |
| `detalle_gabinete.archivo` | 138 | 🔴 Inventado |
| `detalle_laboratorio.detalle_solicitud_id` | 1,646 | 🔴 Inventado |
| `detalle_solicitud.solicitud_estudio_id` | 1,792 | 🔴 Inventado |
| `detalle_solicitud.estudio_id` | 1,792 | 🔴 Inventado |
| `detalle_solicitud.area_unidad_id` | 1,792 | 🔴 Inventado |
| `detalle_solicitud.empleado_libera_id` | 1,693 | 🔴 Inventado |
| `detalle_solicitud.metodo` | 1,792 | 🔴 Inventado |
| `detalle_solicitud.fecha_hora_resultado` | 1,693 | 🔴 Inventado |
| `estudio.area_medica_id` | 55 | 🔵 Derivado |
| `estudio.nombre` | 55 | 🟩 Real según el zip |
| `estudio.tipo` | 55 | 🔵 Derivado |
| `estudio_indicacion.estudio_id` | 153 | 🟩 Real según el zip |
| `estudio_indicacion.indicacion` | 153 | 🟩 Real según el zip |
| `parametro.nombre` | 146 | 🟩 Real según el zip |
| `parametro.seccion` | 146 | 🟩 Real según el zip |
| `parametro.unidad_medida` | 146 | 🟩 Real según el zip |
| `parametro.valor_ref_min` | 104 | 🟩 Real según el zip |
| `parametro.valor_ref_max` | 104 | 🟩 Real según el zip |
| `parametro.valor_ref_texto` | 146 | 🟩 Real según el zip |
| `resultado.detalle_solicitud_id` | 5,757 | 🔴 Inventado |
| `resultado.detalle_estudio_id` | 5,757 | 🔴 Inventado |
| `resultado.valor` | 5,757 | 🔴 Inventado |
| `solicitud_estudio.cita_id` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.area_unidad_id` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.empleado_captura_id` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.folio_solicitud` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.folio_cita` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.tipo_solicitud` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.estado` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.diagnostico_presuntivo` | 1,064 | 🟠 Ficticio con valores del zip |
| `solicitud_estudio.complemento_diagnostico` | 0 | ⚪ Sin dato |
| `solicitud_estudio.fecha_orden` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.fecha_hora_cita` | 1,064 | 🔴 Inventado |
| `solicitud_estudio.fecha_hora_admision` | 1,009 | 🔴 Inventado |
| `solicitud_estudio.fecha_hora_entrega` | 1,006 | 🔴 Inventado |

### Afiliación

| Columna | Valores | Origen |
|---|---|---|
| `afiliacion.asegurado_id` | 1,595 | 🔴 Inventado |
| `afiliacion.registro_patronal_id` | 1,595 | 🔴 Inventado |
| `afiliacion.modalidad_id` | 1,595 | 🔴 Inventado |
| `afiliacion.puesto_trabajo` | 1,345 | 🔴 Inventado |
| `afiliacion.fecha_inicio_vigencia` | 1,595 | 🔴 Inventado |
| `afiliacion.fecha_fin_vigencia` | 109 | 🔴 Inventado |
| `afiliacion.fecha_baja` | 170 | 🔴 Inventado |
| `modalidad.clave` | 12 | 🟩 Real según el zip |
| `modalidad.descripcion` | 12 | 🟩 Real según el zip |
| `modalidad.regimen` | 12 | 🟩 Real según el zip |
| `modalidad.permite_beneficiarios` | 12 | 🟩 Real según el zip |
| `patron.rfc` | 500 | 🟡 Sintético del zip |
| `patron.razon_social` | 500 | 🟡 Sintético del zip 92.0 % + 🟩 Real según el zip 8.0 % |
| `patron.calle` | 500 | 🟡 Sintético del zip |
| `patron.numero` | 500 | 🟡 Sintético del zip |
| `patron.colonia` | 500 | 🟡 Sintético del zip |
| `patron.codigo_postal` | 500 | 🟡 Sintético del zip |
| `patron.ciudad` | 500 | 🟡 Sintético del zip |
| `patron.municipio` | 500 | 🟡 Sintético del zip |
| `patron.estado` | 500 | 🟡 Sintético del zip |
| `patron_contacto.patron_id` | 500 | 🟡 Sintético del zip |
| `patron_contacto.contacto` | 500 | 🟡 Sintético del zip |
| `registro_patronal.patron_id` | 668 | 🟡 Sintético del zip |
| `registro_patronal.subdelegacion_id` | 703 | 🟡 Sintético del zip |
| `registro_patronal.numero_registro` | 703 | 🟡 Sintético del zip 99.9 % + 🔴 Inventado 0.1 % |
| `registro_patronal.fraccion` | 703 | 🔴 Inventado |
| `registro_patronal.clase` | 703 | 🔴 Inventado |
| `registro_patronal.prima` | 703 | 🔴 Inventado |
| `registro_patronal.estado` | 703 | 🔴 Inventado |

### Derechohabiencia

| Columna | Valores | Origen |
|---|---|---|
| `asegurado.parentesco_id` | 1,407 | 🔴 Inventado |
| `asegurado.nss` | 1,407 | 🔴 Inventado |
| `beneficiario.derechohabiente_id` | 1,822 | 🔴 Inventado |
| `derechohabiente.consultorio_id` | 3,122 | 🔴 Inventado |
| `derechohabiente.turno` | 3,122 | 🔴 Inventado |
| `derechohabiente.curp` | 3,122 | 🔴 Inventado |
| `derechohabiente.nombres` | 3,122 | 🔴 Inventado |
| `derechohabiente.primer_apellido` | 3,122 | 🔴 Inventado |
| `derechohabiente.segundo_apellido` | 3,122 | 🔴 Inventado |
| `derechohabiente.sexo` | 3,122 | 🔴 Inventado |
| `derechohabiente.fecha_nacimiento` | 3,122 | 🔴 Inventado |
| `derechohabiente.lugar_nacimiento` | 3,122 | 🟠 Ficticio con valores del zip |
| `derechohabiente.estatus` | 3,122 | 🔴 Inventado |
| `derechohabiente.calle` | 3,122 | 🟠 Ficticio con valores del zip |
| `derechohabiente.numero_exterior` | 3,122 | 🟠 Ficticio con valores del zip |
| `derechohabiente.numero_interior` | 327 | 🟠 Ficticio con valores del zip |
| `derechohabiente.colonia` | 3,122 | 🟠 Ficticio con valores del zip |
| `derechohabiente.codigo_postal` | 3,122 | 🟠 Ficticio con valores del zip |
| `derechohabiente.ciudad` | 3,122 | 🟠 Ficticio con valores del zip |
| `derechohabiente.municipio` | 3,122 | 🟠 Ficticio con valores del zip |
| `derechohabiente.estado` | 3,122 | 🟠 Ficticio con valores del zip |
| `derechohabiente_telefono.derechohabiente_id` | 2,184 | 🔴 Inventado |
| `derechohabiente_telefono.telefono` | 2,184 | 🔴 Inventado |
| `parentesco.clave` | 13 | 🟩 Real según el zip |
| `parentesco.parentesco` | 13 | 🟩 Real según el zip |
| `registro_beneficiario.asegurado_id` | 1,822 | 🔴 Inventado |
| `registro_beneficiario.beneficiario_id` | 1,822 | 🔴 Inventado |
| `registro_beneficiario.parentesco_id` | 1,822 | 🔴 Inventado |
| `registro_beneficiario.fecha_alta` | 1,822 | 🔴 Inventado |
| `registro_beneficiario.fecha_fin_vigencia` | 1,095 | 🔴 Inventado |

### Consulta y urgencias

| Columna | Valores | Origen |
|---|---|---|
| `cita.derechohabiente_id` | 6,191 | 🔴 Inventado |
| `cita.area_unidad_id` | 6,191 | 🔴 Inventado |
| `cita.consultorio_id` | 5,871 | 🔴 Inventado |
| `cita.empleado_id` | 6,191 | 🔴 Inventado |
| `cita.fecha_hora` | 6,191 | 🔴 Inventado |
| `cita.tipo` | 6,191 | 🔴 Inventado |
| `cita.motivo` | 6,191 | 🟠 Ficticio con valores del zip |
| `cita.estado` | 6,191 | 🔴 Inventado |
| `triage.cita_id` | 1,213 | 🔴 Inventado |
| `triage.triage_id` | 1,213 | 🔴 Inventado |
| `triage.color` | 1,213 | 🔴 Inventado |
| `triage.motivo_atencion` | 1,213 | 🟠 Ficticio con valores del zip |
| `triage.fecha_hora_inicio` | 1,213 | 🔴 Inventado |
| `triage.fecha_hora_fin` | 1,213 | 🔴 Inventado |
| `triage.talla` | 1,213 | 🔴 Inventado |
| `triage.peso` | 1,213 | 🔴 Inventado |
| `triage.temperatura` | 1,213 | 🔴 Inventado |
| `triage.presion_arterial` | 1,213 | 🔴 Inventado |
| `triage.frecuencia_cardiaca` | 1,213 | 🔴 Inventado |
| `triage.glucosa` | 1,213 | 🔴 Inventado |
| `triage.saturacion_oxigeno` | 1,213 | 🔴 Inventado |
| `triage.apertura_ocular` | 1,213 | 🔴 Inventado |
| `triage.respuesta_verbal` | 1,213 | 🔴 Inventado |
| `triage.respuesta_motora` | 1,213 | 🔴 Inventado |
| `urgencia.fecha_hora_egreso` | 1,111 | 🔴 Inventado |
| `urgencia.destino` | 1,111 | 🔴 Inventado |

### Farmacia

| Columna | Valores | Origen |
|---|---|---|
| `detalle_receta.receta_id` | 5,133 | 🔴 Inventado |
| `detalle_receta.medicamento_id` | 5,133 | 🔴 Inventado |
| `detalle_receta.dosis` | 5,133 | 🔴 Inventado |
| `detalle_receta.frecuencia` | 5,133 | 🔴 Inventado |
| `detalle_receta.duracion_dias` | 5,133 | 🔴 Inventado |
| `detalle_receta.cantidad` | 5,133 | 🔴 Inventado |
| `detalle_receta.cantidad_surtida` | 5,133 | 🔴 Inventado |
| `farmacia.unidad_medica_id` | 343 | 🔴 Inventado |
| `farmacia.nombre` | 343 | 🔴 Inventado |
| `farmacia.horario` | 343 | 🔴 Inventado |
| `farmacia_medicamento.farmacia_id` | 38,460 | 🔴 Inventado |
| `farmacia_medicamento.medicamento_id` | 38,460 | 🔴 Inventado |
| `medicamento.nombre` | 185 | 🟩 Real según el zip |
| `medicamento.presentacion` | 185 | 🟩 Real según el zip |
| `medicamento.via_administracion` | 185 | 🟩 Real según el zip |
| `receta.cita_id` | 2,970 | 🔴 Inventado |
| `receta.farmacia_id` | 2,527 | 🔴 Inventado |
| `receta.fecha_surtido` | 2,527 | 🔴 Inventado |
| `receta.folio` | 2,970 | 🔴 Inventado |
| `receta.fecha_expedicion` | 2,970 | 🔴 Inventado |
| `receta.horas_limite` | 2,970 | 🔴 Inventado |
| `receta.fecha_hora_limite` | 2,970 | 🔴 Inventado |

### Personal

| Columna | Valores | Origen |
|---|---|---|
| `empleado.area_unidad_id` | 1,123 | 🔴 Inventado |
| `empleado.especialidad_id` | 829 | 🔴 Inventado |
| `empleado.matricula` | 1,126 | 🔴 Inventado |
| `empleado.curp` | 1,126 | 🔴 Inventado |
| `empleado.nombres` | 1,126 | 🔴 Inventado |
| `empleado.primer_apellido` | 1,126 | 🔴 Inventado |
| `empleado.segundo_apellido` | 1,126 | 🔴 Inventado |
| `empleado.puesto` | 1,126 | 🔴 Inventado |
| `empleado.tipo_contrato` | 1,126 | 🔴 Inventado |
| `empleado.cedula_profesional` | 966 | 🔴 Inventado |
| `empleado.cedula_especialidad` | 675 | 🔴 Inventado |
| `empleado_telefono.empleado_id` | 694 | 🔴 Inventado |
| `empleado_telefono.telefono` | 694 | 🔴 Inventado |
| `especialidad.nombre` | 75 | 🟩 Real según el zip |

### Expediente clínico

| Columna | Valores | Origen |
|---|---|---|
| `expediente.derechohabiente_id` | 3,122 | 🔴 Inventado |
| `expediente.fecha_apertura` | 3,122 | 🔴 Inventado |
| `expediente.tipo_sangre` | 3,122 | 🔴 Inventado |
| `expediente_alergia.expediente_id` | 731 | 🔴 Inventado |
| `expediente_alergia.alergia` | 731 | 🔴 Inventado |
| `expediente_padecimiento.expediente_id` | 683 | 🔴 Inventado |
| `expediente_padecimiento.padecimiento` | 683 | 🔴 Inventado |
| `nota_consulta.cita_id` | 4,029 | 🔴 Inventado |
| `nota_hospitalizacion.hospitalizacion_id` | 829 | 🔴 Inventado |
| `nota_medica.expediente_id` | 6,310 | 🔴 Inventado |
| `nota_medica.tipo_nota_id` | 6,310 | 🔴 Inventado |
| `nota_medica.empleado_id` | 6,310 | 🔴 Inventado |
| `nota_medica.fecha_hora` | 6,310 | 🔴 Inventado |
| `nota_medica.sintomas` | 6,310 | 🟠 Ficticio con valores del zip |
| `nota_medica.diagnostico` | 6,310 | 🟠 Ficticio con valores del zip |
| `nota_medica.recomendaciones` | 6,310 | 🔴 Inventado |
| `nota_medica.pronostico` | 6,310 | 🔴 Inventado |
| `nota_medica.peso` | 6,310 | 🔴 Inventado |
| `nota_medica.talla` | 6,310 | 🔴 Inventado |
| `nota_medica.presion_arterial` | 6,310 | 🔴 Inventado |
| `nota_medica.temperatura` | 6,310 | 🔴 Inventado |
| `nota_medica.frecuencia_cardiaca` | 6,310 | 🔴 Inventado |
| `nota_medica.glucosa` | 6,310 | 🔴 Inventado |
| `nota_medica.saturacion_oxigeno` | 6,310 | 🔴 Inventado |
| `nota_urgencia.cita_id` | 1,452 | 🔴 Inventado |
| `tipo_nota.nombre` | 9 | 🔴 Inventado |
| `tipo_nota.contexto` | 9 | 🔴 Inventado |

### Hospitalización

| Columna | Valores | Origen |
|---|---|---|
| `asignacion_cama.hospitalizacion_id` | 268 | 🔴 Inventado |
| `asignacion_cama.cama_id` | 268 | 🔴 Inventado |
| `asignacion_cama.fecha_hora_inicio` | 268 | 🔴 Inventado |
| `asignacion_cama.fecha_hora_fin` | 264 | 🔴 Inventado |
| `cama.area_unidad_id` | 138 | 🔴 Inventado |
| `cama.numero` | 138 | 🔴 Inventado |
| `cama.ubicacion` | 138 | 🔴 Inventado |
| `cama.estado_operativo` | 138 | 🔴 Inventado |
| `egreso.hospitalizacion_id` | 242 | 🔴 Inventado |
| `egreso.fecha_hora` | 242 | 🔴 Inventado |
| `egreso.tipo_egreso` | 242 | 🔴 Inventado |
| `egreso.persona_recibe` | 242 | 🔴 Inventado |
| `egreso_indicacion.egreso_id` | 478 | 🔴 Inventado |
| `egreso_indicacion.indicacion` | 478 | 🔴 Inventado |
| `hospitalizacion.cita_id` | 246 | 🔴 Inventado |
| `hospitalizacion.fecha_hora_ingreso` | 246 | 🔴 Inventado |
| `hospitalizacion.motivo_ingreso` | 246 | 🟠 Ficticio con valores del zip |
| `hospitalizacion_empleado.hospitalizacion_id` | 478 | 🔴 Inventado |
| `hospitalizacion_empleado.empleado_id` | 478 | 🔴 Inventado |

### Incapacidades

| Columna | Valores | Origen |
|---|---|---|
| `incapacidad.cita_id` | 320 | 🔴 Inventado |
| `incapacidad.ramo_seguro_id` | 320 | 🔴 Inventado |
| `incapacidad.tipo_incapacidad_id` | 320 | 🔴 Inventado |
| `incapacidad.empleado_autoriza_id` | 185 | 🔴 Inventado |
| `incapacidad.serie_folio` | 320 | 🔴 Inventado |
| `incapacidad.fecha_expedicion` | 320 | 🔴 Inventado |
| `incapacidad.fecha_inicio` | 320 | 🔴 Inventado |
| `incapacidad.dias_autorizados` | 320 | 🔴 Inventado |
| `incapacidad.documento_identificacion` | 320 | 🔴 Inventado |
| `incapacidad.numero_identificacion` | 320 | 🔴 Inventado |
| `incapacidad_afiliacion.incapacidad_id` | 339 | 🔴 Inventado |
| `incapacidad_afiliacion.afiliacion_id` | 339 | 🔴 Inventado |
| `ramo_seguro.clave` | 3 | 🔵 Derivado |
| `ramo_seguro.nombre` | 3 | 🟩 Real según el zip |
| `ramo_seguro.descripcion` | 3 | 🔴 Inventado |
| `tipo_incapacidad.clave` | 3 | 🔴 Inventado |
| `tipo_incapacidad.nombre` | 3 | 🔴 Inventado |
| `tipo_incapacidad.descripcion` | 3 | 🔴 Inventado |
