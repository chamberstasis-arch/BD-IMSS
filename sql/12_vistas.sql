-- Atributos derivados del E-R (elipses punteadas) y vistas de apoyo.

CREATE VIEW organizacion.v_unidad_medica AS
SELECT um.unidad_medica_id, um.nombre, t.clave AS tipo, t.nivel_atencion,
       od.nombre AS organo, CASE WHEN o.organo_id IS NOT NULL THEN 'OOAD' ELSE 'UMAE' END AS clase_organo,
       um.municipio, um.estado, um.hora_apertura, um.hora_cierre
  FROM organizacion.unidad_medica um
  JOIN organizacion.tipo_unidad_medica t USING (tipo_unidad_medica_id)
  JOIN organizacion.organo_desconcentrado od USING (organo_id)
  LEFT JOIN organizacion.ooad o USING (organo_id);

-- Afiliacion.estado
CREATE VIEW afiliacion.v_afiliacion AS
SELECT a.*,
       CASE WHEN a.fecha_baja <= CURRENT_DATE THEN 'baja'
            WHEN a.fecha_fin_vigencia < CURRENT_DATE THEN 'vencida'
            ELSE 'vigente' END AS estado
  FROM afiliacion.afiliacion a;

-- Derechohabiente.edad y .con_derecho_servicio_medico
CREATE VIEW derechohabiencia.v_derechohabiente AS
SELECT d.*,
       date_part('year', age(CURRENT_DATE, d.fecha_nacimiento))::int AS edad,
       d.estatus = 'Activo' AND (
           EXISTS (SELECT 1 FROM afiliacion.v_afiliacion a
                    WHERE a.asegurado_id = d.derechohabiente_id AND a.estado = 'vigente')
        OR EXISTS (SELECT 1 FROM derechohabiencia.registro_beneficiario r
                     JOIN afiliacion.v_afiliacion a ON a.asegurado_id = r.asegurado_id AND a.estado = 'vigente'
                    WHERE r.beneficiario_id = d.derechohabiente_id
                      AND (r.fecha_fin_vigencia IS NULL OR r.fecha_fin_vigencia >= CURRENT_DATE))
       ) AS con_derecho_servicio_medico
  FROM derechohabiencia.derechohabiente d;

-- Asegurado.agregado_medico y Registro_beneficiario.agregado_medico
-- FORMATO SUPUESTO, POR CONFIRMAR: integrante (1 titular, 2 pareja, 3 hijo, 4 padre/madre)
-- + sexo (M masculino, F femenino) + año de nacimiento + calidad del titular.
CREATE VIEW derechohabiencia.v_agregado_medico AS
SELECT a.derechohabiente_id, a.derechohabiente_id AS asegurado_id, a.nss,
       NULL::int AS registro_beneficiario_id,
       '1' || CASE d.sexo WHEN 'H' THEN 'M' WHEN 'M' THEN 'F' ELSE 'X' END
           || to_char(d.fecha_nacimiento, 'YYYY') || p.clave AS agregado_medico
  FROM derechohabiencia.asegurado a
  JOIN derechohabiencia.derechohabiente d USING (derechohabiente_id)
  JOIN derechohabiencia.parentesco p USING (parentesco_id)
UNION ALL
SELECT r.beneficiario_id, r.asegurado_id, a.nss, r.registro_beneficiario_id,
       CASE WHEN p.clave IN ('CONY', 'CONC', 'UCIV') THEN '2'
            WHEN p.clave IN ('HIJO', 'HEST', 'HINC') THEN '3'
            WHEN p.clave IN ('PADR', 'MADR') THEN '4' ELSE '9' END
           || CASE d.sexo WHEN 'H' THEN 'M' WHEN 'M' THEN 'F' ELSE 'X' END
           || to_char(d.fecha_nacimiento, 'YYYY') || pt.clave
  FROM derechohabiencia.registro_beneficiario r
  JOIN derechohabiencia.derechohabiente d ON d.derechohabiente_id = r.beneficiario_id
  JOIN derechohabiencia.parentesco p ON p.parentesco_id = r.parentesco_id
  JOIN derechohabiencia.asegurado a ON a.derechohabiente_id = r.asegurado_id
  JOIN derechohabiencia.parentesco pt ON pt.parentesco_id = a.parentesco_id;

-- Resultado.fuera_de_rango
CREATE VIEW laboratorio.v_resultado AS
SELECT r.resultado_id, r.detalle_solicitud_id, e.nombre AS estudio, p.nombre AS parametro,
       r.valor, p.unidad_medida, p.valor_ref_min, p.valor_ref_max, p.valor_ref_texto,
       CASE WHEN p.valor_ref_min IS NOT NULL AND r.valor ~ '^-?[0-9]+(\.[0-9]+)?$'
            THEN r.valor::numeric NOT BETWEEN p.valor_ref_min AND p.valor_ref_max END AS fuera_de_rango
  FROM laboratorio.resultado r
  JOIN laboratorio.detalle_estudio de USING (detalle_estudio_id)
  JOIN laboratorio.estudio e USING (estudio_id)
  JOIN laboratorio.parametro p USING (parametro_id);

-- Hospitalizacion.dias_estancia
CREATE VIEW hospitalizacion.v_hospitalizacion AS
SELECT h.*, e.fecha_hora AS fecha_hora_egreso,
       greatest(coalesce(e.fecha_hora::date, CURRENT_DATE) - h.fecha_hora_ingreso::date, 0) AS dias_estancia
  FROM hospitalizacion.hospitalizacion h
  LEFT JOIN hospitalizacion.egreso e USING (hospitalizacion_id);

-- Incapacidad.dias_acumulados (mismo derechohabiente y mismo ramo)
CREATE VIEW incapacidad.v_incapacidad AS
SELECT i.*, c.derechohabiente_id,
       sum(i.dias_autorizados) OVER (PARTITION BY c.derechohabiente_id, i.ramo_seguro_id
                                     ORDER BY i.fecha_inicio, i.incapacidad_id) AS dias_acumulados
  FROM incapacidad.incapacidad i
  JOIN consulta.cita c USING (cita_id);
