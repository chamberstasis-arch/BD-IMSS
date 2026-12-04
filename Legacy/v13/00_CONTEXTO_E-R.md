> **Documento histórico:** describe el E-R v13. El modelo vigente es v15; ver `ARQUITECTURA_v15.md`.

# Contexto del proyecto — Base de datos IMSS (antes del modelo relacional)

Fecha: 2 de diciembre de 2026 · Fuente de verdad: `IMSSv13.drawio`, página **“E-R IMSS v13 (módulos)”**.

Este documento guarda todo lo necesario para pasar del E-R al relacional sin volver a leer el diagrama:
módulos, entidades, relaciones, **tablas puente (join tables)**, decisiones tomadas y pendientes.

## 1. Objetivo y flujo

```
E-R v13  ──►  Modelo relacional  ──►  Scripts PostgreSQL  ──►  Carga de datos  ──►  Revisión
(este doc)    relacional/             sql/                     datos/
```

Documentos que acompañan a este:

| Documento | Para qué |
|---|---|
| `01_PLAN_Y_ROADMAP.md` | Fases, orden de trabajo, estado y puntos para la revisión |
| `02_DATOS_REALES_VS_INVENTADOS.md` | Qué datos del zip son reales, cuáles se inventan y cobertura en % |
| `relacional/IMSS_relacional.drawio` | Modelo relacional (hoja completa, hoja de tablas puente y una por módulo) |

### Fuentes en la carpeta

| Fuente | Qué aporta |
|---|---|
| `IMSSv13.drawio` | E-R vigente (7 páginas: el diagrama y las notas de cambios v4–v13) |
| `Legacy/Formatos_depurados/Transcripcion_formatos.md` | Campos impresos de los formatos IMSS (hecha sobre v7) |
| Transcripción de la revisión en clase | Transcripción automática (mala calidad de audio); **no está en el repositorio** |
| `csv-20261201T222837Z-1-001.zip` | Catálogos y datos capturados, **armados contra `IMSSv7`**, no contra v13; **no está en el repositorio** |
| `Legacy/Formatos/` | Formatos reales con datos personales: **no se comparten ni se copian** |

## 2. Resumen del E-R v13

| Elemento | Cantidad |
|---|---|
| Módulos | 10 |
| Entidades (incluye 9 subtipos y 4 supertipos) | 48 |
| Relaciones (rombos) | 61 |
| Generalizaciones (triángulos ES) | 4 |
| Atributos multivaluados | 10 |
| **Tablas resultantes en el relacional** | **62** = 48 de entidades + 10 de multivaluados + 4 tablas puente |

Notación del diagrama: flecha = lado «uno» · sin flecha = «muchos» · doble línea = participación total ·
doble rombo = identificadora · elipse punteada = derivado · doble elipse = multivaluado · subrayado = PK.

---

## 3. Tablas puente (join tables) — respuesta corta

Una tabla puente existe cuando la relación es **N:M**. En v13 hay tres grupos:

### 3.1 Tablas puente nuevas (el rombo N:M se convierte en tabla) — **4**

| # | Rombo | Entidades | Tabla | PK | Atributos propios |
|---|---|---|---|---|---|
| 1 | `Almacena` | Farmacia N — M Medicamento | `farmacia.farmacia_medicamento` | (farmacia_id, medicamento_id) | ninguno en el E-R |
| 2 | `Asigna` | Hospitalizacion N — M Cama | `hospitalizacion.asignacion_cama` | (hospitalizacion_id, cama_id, fecha_hora_inicio) | fecha_hora_inicio, fecha_hora_fin |
| 3 | `Cubre empleo` | Afiliacion N — M Incapacidad | `incapacidad.incapacidad_afiliacion` | (incapacidad_id, afiliacion_id) | ninguno |
| 4 | `Trata` | Empleado — Hospitalizacion | `hospitalizacion.hospitalizacion_empleado` | (hospitalizacion_id, empleado_id) | ninguno |

> **`Trata` está dibujada 1:1 en v13.** Las notas de cambios v13 dicen que “probablemente debería ser N:M”.
> Se implementa **N:M** (con 1:1 un médico solo podría tratar una hospitalización en toda su vida).
> **Confirmar en la revisión** y corregir el diagrama.

### 3.2 Entidades que **ya son** la tabla puente (no crear otra) — **7**

| Entidad (tabla) | Resuelve el N:M entre | Qué la distingue | Restricción clave |
|---|---|---|---|
| `Area_unidad` | Unidad_medica ↔ Area_medica | piso_ala, estatus | UNIQUE (unidad_medica_id, area_medica_id) |
| `Detalle_estudio` | Estudio ↔ Parametro | pertenece a un Bloque | UNIQUE (estudio_id, parametro_id) |
| `Registro_beneficiario` | Asegurado ↔ Beneficiario | Parentesco, fechas | un solo registro vigente por pareja |
| `Afiliacion` | Asegurado ↔ Registro_patronal | Modalidad, puesto, vigencia | — |
| `Detalle_receta` | Receta ↔ Medicamento | dosis, frecuencia, cantidades | — |
| `Detalle_solicitud` | Solicitud_estudio ↔ Estudio | método, área que procesa | UNIQUE (solicitud, estudio) |
| `Resultado` | Detalle_laboratorio ↔ Detalle_estudio | valor | UNIQUE (detalle_solicitud, detalle_estudio) |

### 3.3 Tablas extra que **no** son puente (vienen de atributos multivaluados) — **10**

| Atributo multivaluado | Tabla hija |
|---|---|
| OOAD.telefono | `organizacion.ooad_telefono` |
| Subdelegacion.telefono | `organizacion.subdelegacion_telefono` |
| Unidad_medica.telefono | `organizacion.unidad_medica_telefono` |
| Empleado.telefono | `personal.empleado_telefono` |
| Derechohabiente.telefono | `derechohabiencia.derechohabiente_telefono` |
| Patron.contacto | `afiliacion.patron_contacto` |
| Estudio.indicaciones | `laboratorio.estudio_indicacion` |
| Expediente.alergias | `expediente.expediente_alergia` |
| Expediente.padecimientos_cronicos | `expediente.expediente_padecimiento` |
| Egreso.indicaciones | `hospitalizacion.egreso_indicacion` |

### 3.4 Parecen puente pero **no** lo son (solo llevan llave foránea)

| Rombo | Cardinalidad | Dónde queda |
|---|---|---|
| `Surte` (fecha_surtido) | Farmacia 1 — N Receta | `receta.farmacia_id`, `receta.fecha_surtido` |
| `Adscrito a` (turno) | Consultorio 1 — N Derechohabiente | `derechohabiente.consultorio_id`, `.turno` |
| `Posee` | Especialidad 1 — N Empleado | `empleado.especialidad_id` |
| `Adscribe` | Area_unidad 1 — N Empleado | `empleado.area_unidad_id` |
| `Corresponde` | Area_medica 1 — N Estudio | `estudio.area_medica_id` |
| `Cuenta` | Farmacia 1 — 1 Unidad_medica | `farmacia.unidad_medica_id` UNIQUE |
| `Concluye en` | Hospitalizacion 1 — 1 Egreso | `egreso.hospitalizacion_id` UNIQUE |
| `puede-ser` | Cita 1 — 0..1 Urgencia | `urgencia.cita_id` (PK y FK) |

---

## 4. Módulos: entidades necesarias y qué hacer en cada uno

Orden de construcción (por dependencias de llaves foráneas):

```
1 Organización ─► 2 Personal ─► 3 Derechohabiencia ─► 4 Afiliación ─► 5 Consulta y urgencias
                                                                          │
              10 Incapacidades ◄─ 9 Expediente ◄─ 8 Hospitalización ◄─ 7 Laboratorio ◄─ 6 Farmacia
```

Notación: **PK** llave primaria · `{M}` multivaluado · `(d)` derivado · `[a, b]` atributo compuesto.

### 4.1 Organización y unidades médicas — esquema `organizacion` (12 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Órgano_Desconcentrado | **organo_id**, nombre | supertipo de OOAD y UMAE |
| OOAD (subtipo) | **ooad_id**, nombre, estado_ubicacion, nombre_director, telefono{M} | ES Órgano |
| UMAE (subtipo) | **umae_id**, nombre, especialidad_principal, director, telefono, domicilio[calle, numero, colonia, codigo_postal, ciudad, municipio, estado] | ES Órgano |
| Subdelegacion | **subdelegacion_id**, nombre, municipio, telefono{M} | Agrupa → OOAD (total) |
| Tipo_unidad_medica | **tipo_unidad_medica_id**, clave, nombre, nivel_atencion | catálogo |
| Unidad_medica | **unidad_medica_id**, numero_unidad, nombre, telefono{M}, hora_apertura, hora_cierre, domicilio[7] | Clasifica → Tipo · Administra → Órgano |
| Area_medica | **area_medica_id**, nombre, descripcion, admite_camas | catálogo (antes “Servicio”) |
| Area_unidad | **area_unidad_id**, piso_ala, estatus | Ofrece → Unidad (total) · Define → Area_medica (total) |
| Consultorio | **consultorio_id**, numero | Dispone → Unidad (total) · Ubica → Area_unidad (total) |

**Qué hacer:** crear catálogos primero; mapear el XOR OOAD/UMAE; garantizar que el consultorio y su
área sean de la misma unidad (llave foránea compuesta).

### 4.2 Personal — esquema `personal` (3 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Especialidad | **especialidad_id**, nombre | catálogo |
| Empleado | **empleado_id**, matricula, curp, nombre[nombres, primer_apellido, segundo_apellido], puesto, tipo_contrato, telefono{M}, cedula_profesional, cedula_especialidad | Posee → Especialidad · Adscribe → Area_unidad |

**Qué hacer:** matrícula y CURP únicas. Empleado es referenciado por casi todos los módulos clínicos
(`Atiende`, `Captura`, `Libera`, `Autoriza`, `Redacta`, `Trata`).

### 4.3 Derechohabiencia — esquema `derechohabiencia` (6 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Derechohabiente | **derechohabiente_id**, curp, nombre[3], sexo, fecha_nacimiento, lugar_nacimiento, estatus, domicilio[calle, numero_exterior, numero_interior, colonia, codigo_postal, ciudad, municipio, estado], telefono{M}, edad(d), con_derecho_servicio_medico(d) | Adscrito a → Consultorio (turno) |
| Asegurado (subtipo) | nss, agregado_medico(d) | Tipifica → Parentesco (total) |
| Beneficiario (subtipo) | — | — |
| Registro_beneficiario | **registro_beneficiario_id**, fecha_alta, fecha_fin_vigencia, agregado_medico(d) | Registra → Asegurado · Es inscrito → Beneficiario · Califica → Parentesco (todas totales) |
| Parentesco | **parentesco_id**, clave, parentesco | catálogo (calidades y parentescos) |

**Qué hacer:** generalización **total y solapada** (una persona puede ser asegurado y beneficiario a la vez).
Subtipos con la misma PK que el supertipo.

### 4.4 Afiliación — esquema `afiliacion` (5 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Patron | **patron_id**, rfc, razon_social, domicilio[7], contacto{M} | — |
| Registro_patronal | **registro_patronal_id**, numero_registro, fraccion, clase, prima, estado | Tramita → Patron (opcional) · Controla → Subdelegacion (total) |
| Modalidad | **modalidad_id**, clave, descripcion, regimen, permite_beneficiarios | catálogo |
| Afiliacion | **afiliacion_id**, puesto_trabajo, fecha_inicio_vigencia, fecha_fin_vigencia, fecha_baja, estado(d) | Cotiza → Asegurado · Inscribe → Registro_patronal · Aplica → Modalidad (todas totales) |

**Qué hacer:** varios empleos a la vez = varias afiliaciones. Registro patronal sin patrón = incorporación
individual voluntaria.

### 4.5 Consulta y urgencias — esquema `consulta` (3 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Cita | **cita_id**, fecha_hora, tipo, motivo, estado | Agenda → Derechohabiente (total) · Brinda → Area_unidad (total) · Aloja → Consultorio · Atiende → Empleado |
| Urgencia | fecha_hora_egreso, destino | puede-ser → Cita (1 : 0..1) |
| Triage (débil) | **triage_id** (parcial), color, motivo_atencion, fecha_hora_inicio, fecha_hora_fin, signos_vitales[talla, peso, temperatura, presion_arterial, frecuencia_cardiaca, glucosa, saturacion_oxigeno], escala_glasgow[apertura_ocular, respuesta_verbal, respuesta_motora] | Clasificada → Urgencia (identificadora) |

**Qué hacer:** `Cita` es el centro del modelo: de ella salen urgencia, hospitalización, receta,
solicitud de estudios, incapacidad y nota de consulta.

### 4.6 Farmacia — esquema `farmacia` (5 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Farmacia | **farmacia_id**, nombre, horario | Cuenta → Unidad_medica (1:1) · Almacena (**puente**) |
| Medicamento | **medicamento_id**, nombre, presentacion, via_administracion | catálogo |
| Receta | **receta_id**, folio, fecha_expedicion, horas_limite, fecha_hora_limite | Emite → Cita (total) · Surte → Farmacia (fecha_surtido) |
| Detalle_receta | **detalle_receta_id**, dosis, frecuencia, duracion_dias, cantidad, cantidad_surtida | Detalla → Receta · Indica → Medicamento (totales) |

### 4.7 Laboratorio y gabinete — esquema `laboratorio` (10 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Estudio | **estudio_id**, nombre, tipo, indicaciones{M} | Corresponde → Area_medica |
| Parametro | **parametro_id**, nombre, seccion, unidad_medida, valor_ref_min, valor_ref_max, valor_ref_texto | — |
| Bloque | **bloque_id**, nombre | Agrupa → Detalle_estudio |
| Detalle_estudio | **detalle_estudio_id** | Mide → Estudio · Mide → Parametro (**puente**) |
| Solicitud_estudio | **solicitud_estudio_id**, folio_solicitud, folio_cita, tipo_solicitud, estado, diagnostico_presuntivo, complemento_diagnostico, fecha_orden, fecha_hora_cita, fecha_hora_admision, fecha_hora_entrega | Ordena → Cita (total) · Reciben → Area_unidad (total) · Captura → Empleado |
| Detalle_solicitud | **detalle_solicitud_id**, metodo, fecha_hora_resultado | Desglosa → Solicitud (total) · Corresponde → Estudio (total) · Procesa → Area_unidad (total) · Libera → Empleado |
| Detalles_laboratorio (subtipo) | — | Arroja → Resultado |
| Detalle_gabinete (subtipo) | interpretacion, archivo | — |
| Resultado | **resultado_id**, valor, fuera_de_rango(d) | Arroja → Detalle_laboratorio · Evalua → Detalle_estudio (totales) |

### 4.8 Hospitalización — esquema `hospitalizacion` (6 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Hospitalizacion | **hospitalizacion_id**, fecha_hora_ingreso, motivo_ingreso, dias_estancia(d) | Deriva → Cita (total) · Asigna (**puente**) · Trata (**puente**) |
| Cama | **cama_id**, numero, ubicacion, estado_operativo | contiene → Area_unidad (total) |
| Egreso | **egreso_id**, fecha_hora, tipo_egreso, persona_recibe, indicaciones{M} | Concluye en → Hospitalizacion (1:1) |

Las notas v13 marcan este módulo como **pendiente de investigar**.

### 4.9 Expediente clínico — esquema `expediente` (8 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Expediente | **expediente_id**, fecha_apertura, tipo_sangre, alergias{M}, padecimientos_cronicos{M} | Abre → Derechohabiente (total) |
| Tipo_nota | **tipo_nota_id**, nombre, contexto | catálogo |
| Nota_medica | **nota_medica_id**, fecha_hora, sintomas, diagnostico, recomendaciones, pronostico, signos_vitales[peso, talla, presion_arterial, temperatura, frecuencia_cardiaca, glucosa, saturacion_oxigeno], imc(d) | Integra → Expediente · Tipifica → Tipo_nota · Redacta → Empleado (totales) |
| Nota_consulta (subtipo) | — | Genera → Cita |
| Nota_urgencia (subtipo) | — | Describe → Urgencia |
| Nota_hospitalizacion (subtipo) | — | Documenta → Hospitalizacion |

**Qué hacer:** generalización **total y disjunta**; el subtipo fija el origen de la nota.

### 4.10 Incapacidades — esquema `incapacidad` (4 tablas)

| Entidad | Atributos | Relaciones (FK) |
|---|---|---|
| Ramo_seguro | **ramo_seguro_id**, clave, nombre, descripcion | catálogo |
| Tipo_incapacidad | **tipo_incapacidad_id**, clave, nombre, descripcion | catálogo |
| Incapacidad | **incapacidad_id**, serie_folio, fecha_expedicion, fecha_inicio, dias_autorizados, documento_identificacion, numero_identificacion, fecha_fin(d), dias_acumulados(d) | Expide → Cita · Ampara → Ramo · Categoriza → Tipo (totales) · Autoriza → Empleado · Cubre empleo (**puente**) |

---

## 5. Reglas de transformación usadas

1. Entidad fuerte → tabla en el esquema de su módulo; PK = el atributo subrayado.
2. 1:N → llave foránea en el lado N. Doble línea → `NOT NULL`.
3. 1:1 → llave foránea con `UNIQUE`.
4. N:M → tabla puente con PK compuesta.
5. Multivaluado → tabla hija `(id_padre, valor)`.
6. Compuesto → una columna por componente.
7. Derivado → vista (o columna generada cuando solo depende de la misma fila).
8. Entidad débil (Triage) → PK = (PK del dueño, discriminador).
9. Generalización → tabla del supertipo + una por subtipo, que comparte la PK.

### Generalizaciones

| Supertipo | Subtipos | Cobertura | Cómo se controla |
|---|---|---|---|
| Órgano_Desconcentrado | OOAD, UMAE | total, disjunta | disparador: un órgano no puede estar en ambos |
| Derechohabiente | Asegurado, Beneficiario | total, solapada | consulta de verificación |
| Detalle_solicitud | Detalles_laboratorio, Detalle_gabinete | disjunta | disparador según `estudio.tipo` |
| Nota_medica | Consulta, Urgencia, Hospitalización | total, disjunta | disparador según `tipo_nota.contexto` |

### Atributos derivados

| Derivado | Cómo se obtiene |
|---|---|
| Derechohabiente.edad | `age(fecha_nacimiento)` (vista) |
| Derechohabiente.con_derecho_servicio_medico | afiliación vigente propia o registro de beneficiario de un asegurado con afiliación vigente (vista) |
| Asegurado / Registro_beneficiario.agregado_medico | número de integrante + sexo + año de nacimiento + calidad (vista; **formato por confirmar**) |
| Afiliacion.estado | según `fecha_baja` y `fecha_fin_vigencia` (vista) |
| Nota_medica.imc | peso / talla² (columna generada) |
| Resultado.fuera_de_rango | valor contra `valor_ref_min` / `max` (vista) |
| Hospitalizacion.dias_estancia | egreso (o hoy) − ingreso (vista) |
| Incapacidad.fecha_fin | fecha_inicio + dias_autorizados − 1 (columna generada) |
| Incapacidad.dias_acumulados | suma de días del mismo derechohabiente y ramo (vista) |

---

## 6. Problemas encontrados en el E-R v13 y decisión tomada

**Revisar estos puntos antes de entregar.** Cada uno ya está resuelto en los scripts.

| # | Hallazgo | Decisión en el relacional | Corregir en el diagrama |
|---|---|---|---|
| H1 | `Trata` dibujada 1:1 | N:M (`hospitalizacion_empleado`) | quitar las dos flechas |
| H2 | `Mide` (Detalle_estudio–Parametro) tiene la flecha en Detalle_estudio: cada parámetro solo podría estar en un estudio. En los datos, 26 parámetros se repiten en varios estudios | Parametro 1 — N Detalle_estudio (puente Estudio↔Parametro) | mover la flecha a Parametro |
| H3 | `Agrupa` (Detalle_estudio–Bloque): flecha en Detalle_estudio, cada bloque agruparía un solo renglón | Bloque 1 — N Detalle_estudio | mover la flecha a Bloque |
| H4 | `Unidad_medica` ya no se relaciona con `Subdelegacion` (en v7 sí) | se respeta v13 (`Administra` → Órgano). **Se pierde la subdelegación de 1,460 unidades del zip** | valorar relación opcional Subdelegacion 1 — N Unidad_medica |
| H5 | Nada distingue qué áreas son de laboratorio o gabinete (pendiente en las notas v13) | se deduce de `Corresponde`: un detalle solo va a un área cuya Area_medica realiza ese estudio | ninguno |
| H6 | `Estudio.area` se quitó; de las 14 áreas de estudio del zip, 10 (Hematología, Química clínica…) caen juntas en “Laboratorio Clínico”; solo imagen, patología, cardiología y neumología conservan área propia | se acepta la pérdida | valorar subáreas |
| H7 | `Parametro.seccion` y `Bloque.nombre` guardan lo mismo | se conservan ambos (apego al E-R) | quitar `seccion` |
| H8 | `Consultorio` llega a la unidad por `Dispone` y por `Ubica` (ciclo redundante) | llave compuesta que obliga a que coincidan | valorar quitar `Dispone` |
| H9 | `Receta.fecha_hora_limite` se puede calcular y no está marcada como derivada | se almacena, con `CHECK` | valorar elipse punteada |
| H10 | `Parentesco` mezcla calidades de asegurado y parentescos, sin atributo que las separe | no se restringe | valorar atributo `aplica_a` |
| H11 | `Almacena` no tiene existencia ni caducidad | puente sin atributos (apego al E-R) | valorar `existencia` |
| H12 | `Posee`: un empleado solo tiene una especialidad | se respeta 1:N | confirmar |
| H13 | La “Constancia de vigencia” de v7 (folio, sello digital, cadena original) ya no existe en v13 | no se crea | confirmar que quedó fuera |
| H14 | Cirugía quedó fuera del alcance (v12) | el catálogo CIE-9-MC del zip no se carga | ninguno |
| H15 | `Egreso` con `Concluye en` | 1:1 como está en v13 | ninguno |

## 7. Reglas de negocio que el diagrama no expresa (van en los scripts)

| Regla | Origen | Mecanismo |
|---|---|---|
| Cada nota tiene exactamente un origen y su contexto coincide con el tipo de nota | v7, v10 | disparador |
| El expediente de la nota es del derechohabiente de la cita / urgencia / hospitalización | v7 | disparador |
| Cada resultado usa un parámetro del estudio de su detalle y no se repite | v7 | disparador + `UNIQUE` |
| Si la modalidad no permite beneficiarios, no se registran | v7 | disparador |
| Incapacidad solo para asegurados y solo cubre sus afiliaciones | v7 | disparador |
| Urgencia y triage solo en citas de tipo urgencia | v7 | disparador |
| Nadie es beneficiario de sí mismo; un registro vigente por pareja | v7 | `CHECK` + exclusión |
| Quien libera estudios o autoriza incapacidades tiene cédula | v7 | disparador |
| Las UMF sin hospitalización no tienen camas; solo áreas que admiten camas | v4, v10 | disparador |
| Una cama y un paciente no tienen asignaciones traslapadas | v10 | restricción de exclusión |
| Unidad de una UMAE es de tercer nivel | v5 | disparador |
| El área que procesa un detalle es de la misma unidad que recibe la solicitud | v13 | disparador |

> La regla v5 “UMAE ⇔ nivel 3” solo se aplica en un sentido: en los datos reales hay 3 hospitales
> psiquiátricos de nivel 3 que no dependen de una UMAE.
