# Transcripción de formatos y su destino en el E-R (v7)

Solo se transcribe lo impreso en la plantilla. **No hay datos llenados** (nombres, números, fechas,
diagnósticos, resultados ni firmas): en las imágenes están cubiertos.

Cómo leer la columna **Destino**:

- `Entidad.atributo`: se guarda ahí.
- **Se deriva**: no se guarda en esa entidad; se obtiene siguiendo las relaciones indicadas.
- **No se guarda**: constante de la plantilla o dato de impresión.

“Delegación” en los formatos corresponde a la entidad `Ooad`. “UMF” es una `Unidad medica`.

---

## 1. Constancia de Vigencia de Derechos

Imágenes: `Vigencia_depurado.png` (hoja 1), `Vigencia_2_depurado.png` (hoja 2).

| Sección | Campo impreso | Destino |
|---|---|---|
| Encabezado | Homoclave del trámite · Homoclave del formato · Fecha de publicación en el DOF | No se guarda |
| Datos Generales | NSS | `Asegurado.nss` |
| | CURP | `Derechohabiente.curp` |
| | Nombre(s), primer apellido y segundo apellido | `Derechohabiente.nombre` (nombres, primer_apellido, segundo_apellido) |
| | Sexo | `Derechohabiente.sexo` |
| | Fecha de nacimiento | `Derechohabiente.fecha_nacimiento` |
| | Lugar de nacimiento | `Derechohabiente.lugar_nacimiento` |
| Datos de Aseguramiento | Con derecho al servicio médico | Se deriva: `con_derecho_servicio_medico` |
| | Vigente | `Afiliacion.fecha_fin_vigencia` |
| | Delegación | Se deriva: Consultorio → Unidad medica → Subdelegacion → Ooad |
| | UMF | Se deriva: `Adscrito a` → Consultorio → `Unidad medica.numero_unidad` |
| | Turno | Atributo `turno` de la relación `Adscrito a` |
| | Consultorio | `Consultorio.numero` |
| | Agregado Médico | `Asegurado.agregado_medico` |
| Datos del último patrón (1 o más) | Registro Patronal | `Registro patronal.numero_registro` |
| | Nombre o razón social | `Patron.razon_social` |
| Detalle de vigencia | Estado | Se deriva: `Afiliacion.estado` |
| | Inicio de Vigencia | `Afiliacion.fecha_inicio_vigencia` |
| | Fecha de Constancia | `Constancia vigencia.fecha_hora_emision` |
| Beneficiarios (tabla) | Calidad | `Tipo derechohabiente.calidad`, vía `Registro beneficiario` |
| | Nombre(s) · Primer Apellido · Segundo Apellido · Fecha de Nacimiento · Sexo | `Derechohabiente` (la persona que es `Beneficiario`) |
| | Delegación · UMF · Consultorio · Turno | Igual que el titular (`Adscrito a`) |
| | Con derecho al servicio | Se deriva |
| | Agregado médico | `Registro beneficiario.agregado_medico` |
| Hoja 2 | Leyenda de confidencialidad y nota sobre el último movimiento patronal | No se guarda |
| | Cadena Original (incluye folio, fecha y hora del trámite) | `Constancia vigencia.cadena_original`, `.folio` |
| | Sello Digital | `Constancia vigencia.sello_digital` |
| | Secuencia Notarial | `Constancia vigencia.secuencia_notarial` |
| | Número de Serie | `Constancia vigencia.numero_serie` |
| Pie | Contacto, leyenda legal, número de hoja | No se guarda |

---

## 2. Comprobante de cita — Laboratorio clínico (solicitud de estudios)

Imagen: `Solicitud_estudios_depurado.png`.

Encabezado impreso: Instituto Mexicano del Seguro Social · Dirección de Prestaciones Médicas ·
Delegación · Hospital General de Zona · Laboratorio Clínico · Comprobante de cita.

| Campo impreso | Destino |
|---|---|
| Delegación | Se deriva: Laboratorio → Unidad medica → Subdelegacion → Ooad |
| Hospital General de Zona | Se deriva: Laboratorio → Unidad medica |
| Laboratorio Clínico | `Laboratorio.nombre`, `.tipo` |
| Etiqueta con código de barras (solicitud) | `Solicitud estudio.folio_solicitud` |
| Folio de cita | `Solicitud estudio.folio_cita` |
| Fecha y hora de la cita · “A las” | `Solicitud estudio.fecha_hora_cita` |
| Servicio solicitante | Se deriva: Cita → Servicio unidad → `Servicio.nombre` |
| Tipo de solicitud | `Solicitud estudio.tipo_solicitud` |
| Médico solicitante | Se deriva: Cita → `Atiende` → Empleado |
| Paciente · Edad · Sexo | Se deriva: Cita → Derechohabiente |
| NSS | Se deriva: `Asegurado.nss` (del paciente o de su titular) |
| Agregado médico | Se deriva: Asegurado o Registro beneficiario |
| Diagnóstico | `Solicitud estudio.diagnostico_presuntivo` |
| Complemento del diagnóstico presuntivo | `Solicitud estudio.complemento_diagnostico` |
| “Estudios solicitados” · Estudio (agrupados por área, varios por solicitud) | Un `Detalle solicitud` por cada `Estudio` (`Estudio.area`, `.nombre`) |
| “Indicaciones para la toma de sus estudios” | `Estudio.indicaciones` |
| Fecha de impresión · Página · “Si tiene dudas…” | No se guarda |
| Registro (persona que registró) | Relación `Captura` → Empleado |

---

## 3. Informe de resultados — Laboratorio clínico

Imagen: `Resultado_estudio_depurado.png` (página 1 de 2).

| Campo impreso | Destino |
|---|---|
| Delegación · Hospital General de Zona · Laboratorio Clínico | Se deriva (igual que en la solicitud) |
| Solicitud (número y código de barras) | `Solicitud estudio.folio_solicitud` |
| NSS · Paciente · Edad · Sexo · Agregado médico | Se deriva: Cita → Derechohabiente |
| Unidad · Médico solicitante · Servicio solicitante | Se deriva: Cita |
| Fecha de la orden | `Solicitud estudio.fecha_orden` |
| Fecha de admisión | `Solicitud estudio.fecha_hora_admision` |
| Fecha de entrega | `Solicitud estudio.fecha_hora_entrega` |
| Título del bloque (área) | `Estudio.area` |
| Nombre del estudio | `Estudio.nombre` |
| Subtítulo (fórmula roja, fórmula blanca) | `Parametro.seccion` |
| Renglón | `Parametro.nombre` |
| Resultado | `Resultado.valor` |
| Unidades | `Parametro.unidad_medida` |
| Valores de referencia | `Parametro.valor_ref_min`, `.valor_ref_max` (`.valor_ref_texto` si es cualitativo) |
| Método | `Detalle solicitud.metodo` |
| Resp. Lib. | Relación `Libera` → Empleado |
| Cédula | `Empleado.cedula_profesional` |
| “(+)(-) Valores fuera de rango normal” | Se deriva: `Resultado.fuera_de_rango` |
| Número de página | No se guarda |

### Catálogo impreso (sirve como datos iniciales de `Estudio` y `Parametro`)

Los rangos son los de este informe; en la práctica pueden cambiar según sexo y edad.

| Área | Estudio | Sección | Parámetro | Unidades | Referencia | Método |
|---|---|---|---|---|---|---|
| Coagulación | Grupo ABO y Rh(D) | — | Grupo ABO y Rh(D) | — | — | — |
| Citometría hemática | Biometría hemática | Fórmula roja | Eritrocitos | millones/uL | 4.2 – 5.4 | Citometría de flujo |
| | | | Hemoglobina | g/dL | 12.0 – 16.0 | |
| | | | Hematocrito | % | 38 – 47 | |
| | | | VCM | fL | 76.0 – 96.0 | |
| | | | HCM | pg | 27.0 – 32.0 | |
| | | | C. media de Hb corpuscular | g/dL | 30.0 – 35.0 | |
| | | | ADE RDW | fL | 4_.0 – 59.0 (un dígito ilegible) | |
| | | | Plaquetas | miles/uL | 150 – 400 | |
| | | | MPV | fL | 8.0 – 15.0 | |
| | | | Normoblastos % | — | — | |
| | | Fórmula blanca | Leucocitos | miles/uL | 5.00 – 10.00 | |
| | | | Linfocitos % | % | 21.0 – 40.0 | |
| | | | Monocitos % | % | 3.0 – 7.0 | |
| | | | Eosinófilos % | % | 0.0 – 5.0 | |
| | | | Basófilos % | % | 0.0 – 1.5 | |
| | | | Neutrófilos % | % | 40.0 – 75.0 | |
| | | | Neutrófilos # | miles/uL | 2.00 – 7.50 | |
| | | | Linfocitos # | miles/uL | 1.30 – 4.00 | |
| | | | Monocitos # | miles/uL | 0.15 – 0.70 | |
| | | | Eosinófilos # | miles/uL | 0.00 – 0.50 | |
| | | | Basófilos # | miles/uL | 0.00 – 0.15 | |
| Química clínica | Glucosa | — | Glucosa | mg/dL | 65 – 110 | Fotometría automatizada |

---

## 4. Certificado de incapacidad temporal para el trabajo

Imágenes (tres fotografías del mismo formato, “Copia asegurado”):
`Incapacidad_depurado.png`, `Incapacidad_temporal_depurado.png`,
`Incapacidad_Copia_asegurado_depurado.png`.

### Recuadro del asegurado

| Campo impreso | Destino |
|---|---|
| NSS · Agregado médico | `Asegurado.nss`, `.agregado_medico` |
| Nombre del asegurado · CURP · Fecha de nacimiento · Sexo | `Derechohabiente` |
| Delegación · Unidad · Consultorio · Turno | Se deriva: `Adscrito a` |
| CVE PTAL. | Por confirmar (posiblemente el registro patronal) |
| Documento identificación del asegurado | `Incapacidad.documento_identificacion` |
| Número de identificación | `Incapacidad.numero_identificacion` |
| Código de barras · Serie y Folio | `Incapacidad.serie_folio` |

### Cuerpo

| Campo impreso | Destino |
|---|---|
| Unidad Médica Expedidora | Se deriva: Cita → Servicio unidad → Unidad medica |
| Nivel Atención | `Tipo unidad medica.nivel_atencion` |
| Delegación Expedidora | Se deriva de la unidad expedidora |
| Certificado de Incapacidad Serie | Parte de `Incapacidad.serie_folio` |
| UMF Adscripción · Delegación Adscripción | Se deriva: `Adscrito a` |
| Patrón(es) | Relación `Cubre empleo` → Afiliacion → Registro patronal → Patron |
| Puesto de trabajo | `Afiliacion.puesto_trabajo` |
| Tipo Incapacidad | `Incapacidad.tipo` |
| Días Autorizados (letra) | Se deriva de `dias_autorizados` |
| Número (de días) | `Incapacidad.dias_autorizados` |
| A partir del | `Incapacidad.fecha_inicio` (de aquí se deriva `fecha_fin`) |
| Ramo de Seguro | `Ramo de seguro.nombre` |
| Control Maternidad | `Incapacidad.control_maternidad` |
| Expedido el | `Incapacidad.fecha_expedicion` |
| Probable Riesgo Trabajo | `Incapacidad.probable_riesgo_trabajo` |
| Días Acumulados | Se deriva: `Incapacidad.dias_acumulados` |
| Texto “El incapacitado tiene derecho a subsidio” (incisos a–d) | No se guarda |

### Médicos y pie

| Campo impreso | Destino |
|---|---|
| Nombre y firma del médico | Se deriva: Cita → `Atiende` → Empleado |
| Matrícula | `Empleado.matricula` |
| Cédula Prof. · Cédula Esp. | `Empleado.cedula_profesional`, `.cedula_especialidad` |
| Nombre y firma del médico que autoriza · Matrícula | Relación `Autoriza` → Empleado |
| “Copia asegurado” · aviso sobre cuenta bancaria · Fecha de impresión | No se guarda |
