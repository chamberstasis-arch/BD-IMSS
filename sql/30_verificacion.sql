-- Verificación posterior a la carga.
--   psql -d imss -f sql/30_verificacion.sql

\echo '== Filas por tabla =='
SELECT table_schema AS modulo, table_name AS tabla,
       (xpath('/row/n/text()', query_to_xml(format('SELECT count(*) AS n FROM %I.%I', table_schema, table_name),
                                            false, true, '')))[1]::text::bigint AS filas
  FROM information_schema.tables
 WHERE table_type = 'BASE TABLE' AND table_schema NOT IN ('pg_catalog', 'information_schema', 'public')
 ORDER BY 1, 2;

\echo '== Participaciones totales del E-R que SQL no declara (todas deben dar 0) =='
SELECT 'Órgano sin subtipo (ES total)' AS regla, count(*) AS violaciones
  FROM organizacion.organo_desconcentrado o
 WHERE NOT EXISTS (SELECT 1 FROM organizacion.ooad x WHERE x.organo_id = o.organo_id)
   AND NOT EXISTS (SELECT 1 FROM organizacion.umae x WHERE x.organo_id = o.organo_id)
UNION ALL
SELECT 'Derechohabiente sin subtipo (ES total)', count(*)
  FROM derechohabiencia.derechohabiente d
 WHERE NOT EXISTS (SELECT 1 FROM derechohabiencia.asegurado x WHERE x.derechohabiente_id = d.derechohabiente_id)
   AND NOT EXISTS (SELECT 1 FROM derechohabiencia.beneficiario x WHERE x.derechohabiente_id = d.derechohabiente_id)
UNION ALL
SELECT 'Beneficiario sin registro con un asegurado', count(*)
  FROM derechohabiencia.beneficiario b
 WHERE NOT EXISTS (SELECT 1 FROM derechohabiencia.registro_beneficiario r WHERE r.beneficiario_id = b.derechohabiente_id)
UNION ALL
SELECT 'Nota médica sin origen (ES total)', count(*)
  FROM expediente.nota_medica n
 WHERE NOT EXISTS (SELECT 1 FROM expediente.nota_consulta x WHERE x.nota_medica_id = n.nota_medica_id)
   AND NOT EXISTS (SELECT 1 FROM expediente.nota_urgencia x WHERE x.nota_medica_id = n.nota_medica_id)
   AND NOT EXISTS (SELECT 1 FROM expediente.nota_hospitalizacion x WHERE x.nota_medica_id = n.nota_medica_id)
UNION ALL
SELECT 'Incapacidad que no cubre ningún empleo (Cubre empleo total)', count(*)
  FROM incapacidad.incapacidad i
 WHERE NOT EXISTS (SELECT 1 FROM incapacidad.incapacidad_afiliacion x WHERE x.incapacidad_id = i.incapacidad_id)
UNION ALL
SELECT 'Hospitalización sin cama (Asigna total)', count(*)
  FROM hospitalizacion.hospitalizacion h
 WHERE NOT EXISTS (SELECT 1 FROM hospitalizacion.asignacion_cama x WHERE x.hospitalizacion_id = h.hospitalizacion_id)
UNION ALL
SELECT 'Egresado con cama sin liberar', count(*)
  FROM hospitalizacion.egreso e
  JOIN hospitalizacion.asignacion_cama a USING (hospitalizacion_id)
 WHERE a.fecha_hora_fin IS NULL
UNION ALL
SELECT 'Urgencia sin triage', count(*)
  FROM consulta.urgencia u
 WHERE NOT EXISTS (SELECT 1 FROM consulta.triage t WHERE t.cita_id = u.cita_id);

\echo '== Muestras de atributos derivados =='
SELECT con_derecho_servicio_medico, count(*) FROM derechohabiencia.v_derechohabiente GROUP BY 1 ORDER BY 1;
SELECT estado, count(*) FROM afiliacion.v_afiliacion GROUP BY 1 ORDER BY 1;
SELECT fuera_de_rango, count(*) FROM laboratorio.v_resultado GROUP BY 1 ORDER BY 1;
SELECT round(avg(dias_estancia), 2) AS estancia_promedio_dias FROM hospitalizacion.v_hospitalizacion;
SELECT max(dias_acumulados) AS max_dias_acumulados FROM incapacidad.v_incapacidad;

\echo '== Datos reales del zip: unidades por nivel y tipo de órgano =='
SELECT nivel_atencion, clase_organo, count(*) FROM organizacion.v_unidad_medica GROUP BY 1, 2 ORDER BY 1, 2;
