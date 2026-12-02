-- Cada caso intenta violar una regla y DEBE ser rechazado. No deja cambios (ROLLBACK).
-- Requiere los datos de 20_ y 21_ cargados.
--   psql -d imss -f sql/31_pruebas_reglas.sql
\set ON_ERROR_STOP on
BEGIN;

CREATE TEMP TABLE prueba (n serial, regla text, resultado text, detalle text) ON COMMIT DROP;

CREATE FUNCTION pg_temp.debe_fallar(regla text, sentencia text) RETURNS void LANGUAGE plpgsql AS $$
DECLARE afectadas bigint;
BEGIN
    BEGIN
        EXECUTE sentencia;
        GET DIAGNOSTICS afectadas = ROW_COUNT;
        IF afectadas = 0 THEN
            INSERT INTO prueba (regla, resultado, detalle) VALUES (regla, 'SIN CASO', 'no hubo filas que probar');
            RETURN;
        END IF;
        RAISE EXCEPTION 'aceptada' USING ERRCODE = 'P0099';
    EXCEPTION
        WHEN SQLSTATE 'P0099' THEN
            INSERT INTO prueba (regla, resultado, detalle) VALUES (regla, 'FALLA', 'la sentencia inválida fue aceptada');
        WHEN check_violation OR unique_violation OR foreign_key_violation OR exclusion_violation THEN
            INSERT INTO prueba (regla, resultado, detalle) VALUES (regla, 'OK', left(SQLERRM, 90));
    END;
END $$;

SELECT pg_temp.debe_fallar('Órgano OOAD y UMAE a la vez',
  $$INSERT INTO organizacion.umae (organo_id, umae_id) SELECT organo_id, 9999 FROM organizacion.ooad LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Unidad de UMAE que no es de 3er nivel',
  $$UPDATE organizacion.unidad_medica SET organo_id = (SELECT min(organo_id) FROM organizacion.umae)
     WHERE unidad_medica_id = (SELECT unidad_medica_id FROM organizacion.v_unidad_medica WHERE nivel_atencion = 1 LIMIT 1)$$) \g /dev/null

SELECT pg_temp.debe_fallar('Consultorio con área de otra unidad',
  $$INSERT INTO organizacion.consultorio (consultorio_id, unidad_medica_id, area_unidad_id, numero)
    SELECT 999999, 2, area_unidad_id, 'Z' FROM organizacion.area_unidad WHERE unidad_medica_id = 1 LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Urgencia en una cita que no es de urgencia',
  $$INSERT INTO consulta.urgencia (cita_id) SELECT cita_id FROM consulta.cita WHERE tipo = 'consulta' LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Beneficiario de sí mismo',
  $$INSERT INTO derechohabiencia.registro_beneficiario (registro_beneficiario_id, asegurado_id, beneficiario_id, parentesco_id, fecha_alta)
    SELECT 999999, derechohabiente_id, derechohabiente_id, 6, CURRENT_DATE
      FROM derechohabiencia.asegurado JOIN derechohabiencia.beneficiario USING (derechohabiente_id) LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Dos registros vigentes para la misma pareja',
  $$INSERT INTO derechohabiencia.registro_beneficiario (registro_beneficiario_id, asegurado_id, beneficiario_id, parentesco_id, fecha_alta)
    SELECT 999999, asegurado_id, beneficiario_id, parentesco_id, fecha_alta
      FROM derechohabiencia.registro_beneficiario WHERE fecha_fin_vigencia IS NULL LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Beneficiario con modalidad que no los permite (32)',
  $$INSERT INTO derechohabiencia.registro_beneficiario (registro_beneficiario_id, asegurado_id, beneficiario_id, parentesco_id, fecha_alta)
    SELECT 999999, a.asegurado_id, b.derechohabiente_id, 9, CURRENT_DATE
      FROM afiliacion.afiliacion a JOIN afiliacion.modalidad m USING (modalidad_id), derechohabiencia.beneficiario b
     WHERE m.clave = 32 AND a.fecha_baja IS NULL AND a.asegurado_id <> b.derechohabiente_id LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Nota con dos orígenes',
  $$INSERT INTO expediente.nota_urgencia (nota_medica_id, cita_id)
    SELECT n.nota_medica_id, u.cita_id FROM expediente.nota_consulta n, consulta.urgencia u LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Nota en el expediente de otro paciente',
  $$UPDATE expediente.nota_consulta SET cita_id =
       (SELECT c.cita_id FROM consulta.cita c WHERE c.derechohabiente_id <>
          (SELECT e.derechohabiente_id FROM expediente.nota_medica m JOIN expediente.expediente e USING (expediente_id)
            WHERE m.nota_medica_id = nota_consulta.nota_medica_id) LIMIT 1)
     WHERE nota_medica_id = (SELECT min(nota_medica_id) FROM expediente.nota_consulta)$$) \g /dev/null

SELECT pg_temp.debe_fallar('Resultado con parámetro de otro estudio',
  $$INSERT INTO laboratorio.resultado (resultado_id, detalle_solicitud_id, detalle_estudio_id, valor)
    SELECT 999999, d.detalle_solicitud_id, de.detalle_estudio_id, '1'
      FROM laboratorio.detalle_laboratorio l JOIN laboratorio.detalle_solicitud d USING (detalle_solicitud_id)
      JOIN laboratorio.detalle_estudio de ON de.estudio_id <> d.estudio_id LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Estudio de laboratorio registrado como gabinete',
  $$INSERT INTO laboratorio.detalle_gabinete (detalle_solicitud_id)
    SELECT detalle_solicitud_id FROM laboratorio.detalle_laboratorio LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Detalle procesado por un área que no hace el estudio',
  $$UPDATE laboratorio.detalle_solicitud d SET area_unidad_id =
       (SELECT au.area_unidad_id FROM organizacion.area_unidad au WHERE au.area_medica_id = 1 LIMIT 1)
     WHERE detalle_solicitud_id = (SELECT min(detalle_solicitud_id) FROM laboratorio.detalle_solicitud)$$) \g /dev/null

SELECT pg_temp.debe_fallar('Liberar un estudio sin cédula profesional',
  $$UPDATE laboratorio.detalle_solicitud SET empleado_libera_id =
       (SELECT empleado_id FROM personal.empleado WHERE cedula_profesional IS NULL LIMIT 1)
     WHERE detalle_solicitud_id = (SELECT min(detalle_solicitud_id) FROM laboratorio.detalle_solicitud)$$) \g /dev/null

SELECT pg_temp.debe_fallar('Incapacidad a quien no es asegurado',
  $$INSERT INTO incapacidad.incapacidad (incapacidad_id, cita_id, ramo_seguro_id, tipo_incapacidad_id, serie_folio, fecha_expedicion, fecha_inicio, dias_autorizados)
    SELECT 999999, c.cita_id, 1, 1, 'PRUEBA-1', CURRENT_DATE, CURRENT_DATE, 3 FROM consulta.cita c
     WHERE NOT EXISTS (SELECT 1 FROM derechohabiencia.asegurado a WHERE a.derechohabiente_id = c.derechohabiente_id) LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Incapacidad que cubre el empleo de otra persona',
  $$INSERT INTO incapacidad.incapacidad_afiliacion (incapacidad_id, afiliacion_id)
    SELECT i.incapacidad_id, a.afiliacion_id FROM incapacidad.incapacidad i JOIN consulta.cita c USING (cita_id)
      JOIN afiliacion.afiliacion a ON a.asegurado_id <> c.derechohabiente_id LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Cama en una UMF o en área sin camas',
  $$INSERT INTO hospitalizacion.cama (cama_id, area_unidad_id, numero)
    SELECT 999999, area_unidad_id, 'X' FROM organizacion.area_unidad WHERE area_medica_id = 1 LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Dos pacientes en la misma cama a la vez',
  $$INSERT INTO hospitalizacion.asignacion_cama (hospitalizacion_id, cama_id, fecha_hora_inicio, fecha_hora_fin)
    SELECT h.hospitalizacion_id, a.cama_id, a.fecha_hora_inicio, a.fecha_hora_fin
      FROM hospitalizacion.asignacion_cama a JOIN hospitalizacion.hospitalizacion h ON h.hospitalizacion_id <> a.hospitalizacion_id LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Segundo egreso de la misma hospitalización',
  $$INSERT INTO hospitalizacion.egreso (egreso_id, hospitalizacion_id, fecha_hora, tipo_egreso)
    SELECT 999999, hospitalizacion_id, fecha_hora, tipo_egreso FROM hospitalizacion.egreso LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Segunda farmacia en la misma unidad (1:1)',
  $$INSERT INTO farmacia.farmacia (farmacia_id, unidad_medica_id, nombre)
    SELECT 999999, unidad_medica_id, 'Duplicada' FROM farmacia.farmacia LIMIT 1$$) \g /dev/null

SELECT pg_temp.debe_fallar('Receta surtida sin fecha de surtido',
  $$UPDATE farmacia.receta SET fecha_surtido = NULL
     WHERE receta_id = (SELECT min(receta_id) FROM farmacia.receta WHERE farmacia_id IS NOT NULL)$$) \g /dev/null

SELECT n, regla, resultado, detalle FROM prueba ORDER BY n;
SELECT count(*) FILTER (WHERE resultado = 'OK') AS correctas, count(*) AS total FROM prueba;

ROLLBACK;
