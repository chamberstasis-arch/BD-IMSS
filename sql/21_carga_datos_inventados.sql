-- Carga de datos INVENTADOS (ficticios)
-- ARCHIVO GENERADO. Ejecutar desde la carpeta raíz del proyecto:
--   psql -v ON_ERROR_STOP=1 -d imss -f sql/21_carga_datos_inventados.sql
\set ON_ERROR_STOP on
SET client_encoding = 'UTF8';
BEGIN;

\copy organizacion.consultorio (consultorio_id, unidad_medica_id, area_unidad_id, numero) FROM 'datos/csv_inventados/organizacion.consultorio.csv' WITH (FORMAT csv, HEADER true)
\copy personal.empleado (empleado_id, area_unidad_id, especialidad_id, matricula, curp, nombres, primer_apellido, segundo_apellido, puesto, tipo_contrato, cedula_profesional, cedula_especialidad) FROM 'datos/csv_inventados/personal.empleado.csv' WITH (FORMAT csv, HEADER true)
\copy personal.empleado_telefono (empleado_id, telefono) FROM 'datos/csv_inventados/personal.empleado_telefono.csv' WITH (FORMAT csv, HEADER true)
\copy derechohabiencia.derechohabiente (derechohabiente_id, consultorio_id, turno, curp, nombres, primer_apellido, segundo_apellido, sexo, fecha_nacimiento, lugar_nacimiento, estatus, calle, numero_exterior, numero_interior, colonia, codigo_postal, ciudad, municipio, estado) FROM 'datos/csv_inventados/derechohabiencia.derechohabiente.csv' WITH (FORMAT csv, HEADER true)
\copy derechohabiencia.derechohabiente_telefono (derechohabiente_id, telefono) FROM 'datos/csv_inventados/derechohabiencia.derechohabiente_telefono.csv' WITH (FORMAT csv, HEADER true)
\copy derechohabiencia.asegurado (derechohabiente_id, parentesco_id, nss) FROM 'datos/csv_inventados/derechohabiencia.asegurado.csv' WITH (FORMAT csv, HEADER true)
\copy derechohabiencia.beneficiario (derechohabiente_id) FROM 'datos/csv_inventados/derechohabiencia.beneficiario.csv' WITH (FORMAT csv, HEADER true)
\copy afiliacion.afiliacion (afiliacion_id, asegurado_id, registro_patronal_id, modalidad_id, puesto_trabajo, fecha_inicio_vigencia, fecha_fin_vigencia, fecha_baja) FROM 'datos/csv_inventados/afiliacion.afiliacion.csv' WITH (FORMAT csv, HEADER true)
\copy derechohabiencia.registro_beneficiario (registro_beneficiario_id, asegurado_id, beneficiario_id, parentesco_id, fecha_alta, fecha_fin_vigencia) FROM 'datos/csv_inventados/derechohabiencia.registro_beneficiario.csv' WITH (FORMAT csv, HEADER true)
\copy consulta.cita (cita_id, derechohabiente_id, area_unidad_id, consultorio_id, empleado_id, fecha_hora, tipo, motivo, estado) FROM 'datos/csv_inventados/consulta.cita.csv' WITH (FORMAT csv, HEADER true)
\copy consulta.urgencia (cita_id, fecha_hora_egreso, destino) FROM 'datos/csv_inventados/consulta.urgencia.csv' WITH (FORMAT csv, HEADER true)
\copy consulta.triage (cita_id, triage_id, color, motivo_atencion, fecha_hora_inicio, fecha_hora_fin, talla, peso, temperatura, presion_arterial, frecuencia_cardiaca, glucosa, saturacion_oxigeno, apertura_ocular, respuesta_verbal, respuesta_motora) FROM 'datos/csv_inventados/consulta.triage.csv' WITH (FORMAT csv, HEADER true)
\copy farmacia.farmacia (farmacia_id, unidad_medica_id, nombre, horario) FROM 'datos/csv_inventados/farmacia.farmacia.csv' WITH (FORMAT csv, HEADER true)
\copy farmacia.farmacia_medicamento (farmacia_id, medicamento_id) FROM 'datos/csv_inventados/farmacia.farmacia_medicamento.csv' WITH (FORMAT csv, HEADER true)
\copy farmacia.receta (receta_id, cita_id, farmacia_id, fecha_surtido, folio, fecha_expedicion, horas_limite, fecha_hora_limite) FROM 'datos/csv_inventados/farmacia.receta.csv' WITH (FORMAT csv, HEADER true)
\copy farmacia.detalle_receta (detalle_receta_id, receta_id, medicamento_id, dosis, frecuencia, duracion_dias, cantidad, cantidad_surtida) FROM 'datos/csv_inventados/farmacia.detalle_receta.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.solicitud_estudio (solicitud_estudio_id, cita_id, area_unidad_id, empleado_captura_id, folio_solicitud, folio_cita, tipo_solicitud, estado, diagnostico_presuntivo, complemento_diagnostico, fecha_orden, fecha_hora_cita, fecha_hora_admision, fecha_hora_entrega) FROM 'datos/csv_inventados/laboratorio.solicitud_estudio.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.detalle_solicitud (detalle_solicitud_id, solicitud_estudio_id, estudio_id, area_unidad_id, empleado_libera_id, metodo, fecha_hora_resultado) FROM 'datos/csv_inventados/laboratorio.detalle_solicitud.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.detalle_laboratorio (detalle_solicitud_id) FROM 'datos/csv_inventados/laboratorio.detalle_laboratorio.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.detalle_gabinete (detalle_solicitud_id, interpretacion, archivo) FROM 'datos/csv_inventados/laboratorio.detalle_gabinete.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.resultado (resultado_id, detalle_solicitud_id, detalle_estudio_id, valor) FROM 'datos/csv_inventados/laboratorio.resultado.csv' WITH (FORMAT csv, HEADER true)
\copy hospitalizacion.cama (cama_id, area_unidad_id, numero, ubicacion, estado_operativo) FROM 'datos/csv_inventados/hospitalizacion.cama.csv' WITH (FORMAT csv, HEADER true)
\copy hospitalizacion.hospitalizacion (hospitalizacion_id, cita_id, fecha_hora_ingreso, motivo_ingreso) FROM 'datos/csv_inventados/hospitalizacion.hospitalizacion.csv' WITH (FORMAT csv, HEADER true)
\copy hospitalizacion.asignacion_cama (hospitalizacion_id, cama_id, fecha_hora_inicio, fecha_hora_fin) FROM 'datos/csv_inventados/hospitalizacion.asignacion_cama.csv' WITH (FORMAT csv, HEADER true)
\copy hospitalizacion.hospitalizacion_empleado (hospitalizacion_id, empleado_id) FROM 'datos/csv_inventados/hospitalizacion.hospitalizacion_empleado.csv' WITH (FORMAT csv, HEADER true)
\copy hospitalizacion.egreso (egreso_id, hospitalizacion_id, fecha_hora, tipo_egreso, persona_recibe) FROM 'datos/csv_inventados/hospitalizacion.egreso.csv' WITH (FORMAT csv, HEADER true)
\copy hospitalizacion.egreso_indicacion (egreso_id, indicacion) FROM 'datos/csv_inventados/hospitalizacion.egreso_indicacion.csv' WITH (FORMAT csv, HEADER true)
\copy expediente.expediente (expediente_id, derechohabiente_id, fecha_apertura, tipo_sangre) FROM 'datos/csv_inventados/expediente.expediente.csv' WITH (FORMAT csv, HEADER true)
\copy expediente.expediente_alergia (expediente_id, alergia) FROM 'datos/csv_inventados/expediente.expediente_alergia.csv' WITH (FORMAT csv, HEADER true)
\copy expediente.expediente_padecimiento (expediente_id, padecimiento) FROM 'datos/csv_inventados/expediente.expediente_padecimiento.csv' WITH (FORMAT csv, HEADER true)
\copy expediente.tipo_nota (tipo_nota_id, nombre, contexto) FROM 'datos/csv_inventados/expediente.tipo_nota.csv' WITH (FORMAT csv, HEADER true)
\copy expediente.nota_medica (nota_medica_id, expediente_id, tipo_nota_id, empleado_id, fecha_hora, sintomas, diagnostico, recomendaciones, pronostico, peso, talla, presion_arterial, temperatura, frecuencia_cardiaca, glucosa, saturacion_oxigeno) FROM 'datos/csv_inventados/expediente.nota_medica.csv' WITH (FORMAT csv, HEADER true)
\copy expediente.nota_consulta (nota_medica_id, cita_id) FROM 'datos/csv_inventados/expediente.nota_consulta.csv' WITH (FORMAT csv, HEADER true)
\copy expediente.nota_urgencia (nota_medica_id, cita_id) FROM 'datos/csv_inventados/expediente.nota_urgencia.csv' WITH (FORMAT csv, HEADER true)
\copy expediente.nota_hospitalizacion (nota_medica_id, hospitalizacion_id) FROM 'datos/csv_inventados/expediente.nota_hospitalizacion.csv' WITH (FORMAT csv, HEADER true)
\copy incapacidad.tipo_incapacidad (tipo_incapacidad_id, clave, nombre, descripcion) FROM 'datos/csv_inventados/incapacidad.tipo_incapacidad.csv' WITH (FORMAT csv, HEADER true)
\copy incapacidad.incapacidad (incapacidad_id, cita_id, ramo_seguro_id, tipo_incapacidad_id, empleado_autoriza_id, serie_folio, fecha_expedicion, fecha_inicio, dias_autorizados, documento_identificacion, numero_identificacion) FROM 'datos/csv_inventados/incapacidad.incapacidad.csv' WITH (FORMAT csv, HEADER true)
\copy incapacidad.incapacidad_afiliacion (incapacidad_id, afiliacion_id) FROM 'datos/csv_inventados/incapacidad.incapacidad_afiliacion.csv' WITH (FORMAT csv, HEADER true)

-- Atributos inventados sobre filas que sí vienen del zip.
-- Primas: valores de referencia por clase de riesgo; la asignación a cada registro es inventada.
UPDATE afiliacion.registro_patronal SET
    clase    = 1 + registro_patronal_id % 5,
    fraccion = lpad((1 + registro_patronal_id * 7 % 276)::text, 3, '0'),
    prima    = (ARRAY[0.54355, 1.13065, 2.59840, 4.65325, 7.58875])[1 + registro_patronal_id % 5],
    estado   = CASE WHEN registro_patronal_id % 23 = 0 THEN 'Suspendido' ELSE 'Activo' END;

UPDATE organizacion.area_unidad SET piso_ala = 'Piso ' || (1 + area_unidad_id % 3)
 WHERE unidad_medica_id IN (13, 22, 28, 107, 120, 181, 183, 196, 212, 220, 247, 258, 261, 264, 304, 317, 355, 378, 404, 410, 442, 451, 466, 467, 474, 478, 500, 513, 529, 553, 554, 558, 604, 608, 643, 653, 699, 700, 702, 714, 715, 770, 793, 803, 827, 831, 854, 884, 888, 891, 900, 918, 925, 980, 988, 989, 1017, 1031, 1052, 1103, 1108, 1119, 1133, 1178, 1181, 1182, 1184, 1189, 1216, 1248, 1252, 1255, 1295, 1351, 1358, 1360, 1361, 1410, 1429, 1454);

UPDATE incapacidad.ramo_seguro SET descripcion = CASE clave
    WHEN 'EG'  THEN 'Padecimiento no relacionado con el trabajo'
    WHEN 'RT'  THEN 'Accidente o enfermedad con motivo del trabajo'
    ELSE 'Descanso antes y después del parto' END;

-- Los IDs se insertaron explícitos: avanzar las secuencias.
SELECT setval(pg_get_serial_sequence('organizacion.consultorio', 'consultorio_id'), (SELECT max(consultorio_id) FROM organizacion.consultorio)) \g /dev/null
SELECT setval(pg_get_serial_sequence('personal.empleado', 'empleado_id'), (SELECT max(empleado_id) FROM personal.empleado)) \g /dev/null
SELECT setval(pg_get_serial_sequence('derechohabiencia.derechohabiente', 'derechohabiente_id'), (SELECT max(derechohabiente_id) FROM derechohabiencia.derechohabiente)) \g /dev/null
SELECT setval(pg_get_serial_sequence('afiliacion.afiliacion', 'afiliacion_id'), (SELECT max(afiliacion_id) FROM afiliacion.afiliacion)) \g /dev/null
SELECT setval(pg_get_serial_sequence('derechohabiencia.registro_beneficiario', 'registro_beneficiario_id'), (SELECT max(registro_beneficiario_id) FROM derechohabiencia.registro_beneficiario)) \g /dev/null
SELECT setval(pg_get_serial_sequence('consulta.cita', 'cita_id'), (SELECT max(cita_id) FROM consulta.cita)) \g /dev/null
SELECT setval(pg_get_serial_sequence('farmacia.farmacia', 'farmacia_id'), (SELECT max(farmacia_id) FROM farmacia.farmacia)) \g /dev/null
SELECT setval(pg_get_serial_sequence('farmacia.receta', 'receta_id'), (SELECT max(receta_id) FROM farmacia.receta)) \g /dev/null
SELECT setval(pg_get_serial_sequence('farmacia.detalle_receta', 'detalle_receta_id'), (SELECT max(detalle_receta_id) FROM farmacia.detalle_receta)) \g /dev/null
SELECT setval(pg_get_serial_sequence('laboratorio.solicitud_estudio', 'solicitud_estudio_id'), (SELECT max(solicitud_estudio_id) FROM laboratorio.solicitud_estudio)) \g /dev/null
SELECT setval(pg_get_serial_sequence('laboratorio.detalle_solicitud', 'detalle_solicitud_id'), (SELECT max(detalle_solicitud_id) FROM laboratorio.detalle_solicitud)) \g /dev/null
SELECT setval(pg_get_serial_sequence('laboratorio.resultado', 'resultado_id'), (SELECT max(resultado_id) FROM laboratorio.resultado)) \g /dev/null
SELECT setval(pg_get_serial_sequence('hospitalizacion.cama', 'cama_id'), (SELECT max(cama_id) FROM hospitalizacion.cama)) \g /dev/null
SELECT setval(pg_get_serial_sequence('hospitalizacion.hospitalizacion', 'hospitalizacion_id'), (SELECT max(hospitalizacion_id) FROM hospitalizacion.hospitalizacion)) \g /dev/null
SELECT setval(pg_get_serial_sequence('hospitalizacion.egreso', 'egreso_id'), (SELECT max(egreso_id) FROM hospitalizacion.egreso)) \g /dev/null
SELECT setval(pg_get_serial_sequence('expediente.expediente', 'expediente_id'), (SELECT max(expediente_id) FROM expediente.expediente)) \g /dev/null
SELECT setval(pg_get_serial_sequence('expediente.tipo_nota', 'tipo_nota_id'), (SELECT max(tipo_nota_id) FROM expediente.tipo_nota)) \g /dev/null
SELECT setval(pg_get_serial_sequence('expediente.nota_medica', 'nota_medica_id'), (SELECT max(nota_medica_id) FROM expediente.nota_medica)) \g /dev/null
SELECT setval(pg_get_serial_sequence('incapacidad.tipo_incapacidad', 'tipo_incapacidad_id'), (SELECT max(tipo_incapacidad_id) FROM incapacidad.tipo_incapacidad)) \g /dev/null
SELECT setval(pg_get_serial_sequence('incapacidad.incapacidad', 'incapacidad_id'), (SELECT max(incapacidad_id) FROM incapacidad.incapacidad)) \g /dev/null

COMMIT;
ANALYZE;
