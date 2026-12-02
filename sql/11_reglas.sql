-- Reglas de negocio que el E-R no expresa (00_CONTEXTO_E-R.md §7).
-- Limitación conocida: se validan al escribir en la tabla hija; cambiar después el registro padre
-- (por ejemplo, el derechohabiente de una cita que ya tiene notas) no vuelve a validar.

-- 1. Órgano desconcentrado: OOAD y UMAE son disjuntos
CREATE FUNCTION organizacion.fn_organo_disjunto() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_TABLE_NAME = 'ooad' AND EXISTS (SELECT 1 FROM organizacion.umae WHERE organo_id = NEW.organo_id)
       OR TG_TABLE_NAME = 'umae' AND EXISTS (SELECT 1 FROM organizacion.ooad WHERE organo_id = NEW.organo_id) THEN
        RAISE EXCEPTION 'El órgano % no puede ser OOAD y UMAE a la vez', NEW.organo_id USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_disjunto BEFORE INSERT OR UPDATE ON organizacion.ooad
    FOR EACH ROW EXECUTE FUNCTION organizacion.fn_organo_disjunto();
CREATE TRIGGER tg_disjunto BEFORE INSERT OR UPDATE ON organizacion.umae
    FOR EACH ROW EXECUTE FUNCTION organizacion.fn_organo_disjunto();

-- 2. Una unidad que depende de una UMAE es de tercer nivel
CREATE FUNCTION organizacion.fn_unidad_umae_nivel3() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM organizacion.umae WHERE organo_id = NEW.organo_id)
       AND (SELECT nivel_atencion FROM organizacion.tipo_unidad_medica
             WHERE tipo_unidad_medica_id = NEW.tipo_unidad_medica_id) <> 3 THEN
        RAISE EXCEPTION 'La unidad % depende de una UMAE y debe ser de tercer nivel', NEW.nombre USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_umae_nivel BEFORE INSERT OR UPDATE ON organizacion.unidad_medica
    FOR EACH ROW EXECUTE FUNCTION organizacion.fn_unidad_umae_nivel3();

-- 3. Urgencia (y por herencia triage) solo en citas de tipo urgencia
CREATE FUNCTION consulta.fn_urgencia_tipo() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF (SELECT tipo FROM consulta.cita WHERE cita_id = NEW.cita_id) <> 'urgencia' THEN
        RAISE EXCEPTION 'La cita % no es de tipo urgencia', NEW.cita_id USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_tipo BEFORE INSERT OR UPDATE ON consulta.urgencia
    FOR EACH ROW EXECUTE FUNCTION consulta.fn_urgencia_tipo();

CREATE FUNCTION consulta.fn_cita_coherente() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.tipo <> 'urgencia' AND EXISTS (SELECT 1 FROM consulta.urgencia WHERE cita_id = NEW.cita_id) THEN
        RAISE EXCEPTION 'La cita % tiene una urgencia registrada; no puede cambiar de tipo', NEW.cita_id USING ERRCODE = 'check_violation';
    END IF;
    IF NEW.consultorio_id IS NOT NULL AND
       (SELECT unidad_medica_id FROM organizacion.consultorio WHERE consultorio_id = NEW.consultorio_id)
       <> (SELECT unidad_medica_id FROM organizacion.area_unidad WHERE area_unidad_id = NEW.area_unidad_id) THEN
        RAISE EXCEPTION 'El consultorio y el área de la cita son de unidades distintas' USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_coherente BEFORE INSERT OR UPDATE ON consulta.cita
    FOR EACH ROW EXECUTE FUNCTION consulta.fn_cita_coherente();

-- 4. Beneficiarios solo si la modalidad vigente del titular los permite
CREATE FUNCTION derechohabiencia.fn_modalidad_permite() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE vigentes INTEGER; permiten INTEGER;
BEGIN
    SELECT count(*), count(*) FILTER (WHERE m.permite_beneficiarios)
      INTO vigentes, permiten
      FROM afiliacion.afiliacion a JOIN afiliacion.modalidad m USING (modalidad_id)
     WHERE a.asegurado_id = NEW.asegurado_id AND a.fecha_baja IS NULL;
    IF vigentes > 0 AND permiten = 0 AND NEW.fecha_fin_vigencia IS NULL THEN
        RAISE EXCEPTION 'La modalidad del asegurado % no permite beneficiarios', NEW.asegurado_id USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_modalidad BEFORE INSERT OR UPDATE ON derechohabiencia.registro_beneficiario
    FOR EACH ROW EXECUTE FUNCTION derechohabiencia.fn_modalidad_permite();

-- 5. Notas médicas: un solo origen, contexto correcto y expediente del paciente atendido
CREATE FUNCTION expediente.fn_nota_origen() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE ctx_esperado TEXT; ctx TEXT; paciente_nota INTEGER; paciente_origen INTEGER; otros INTEGER;
BEGIN
    ctx_esperado := CASE TG_TABLE_NAME WHEN 'nota_consulta' THEN 'consulta'
                                       WHEN 'nota_urgencia' THEN 'urgencias'
                                       ELSE 'hospitalización' END;
    SELECT t.contexto, e.derechohabiente_id INTO ctx, paciente_nota
      FROM expediente.nota_medica n
      JOIN expediente.tipo_nota t USING (tipo_nota_id)
      JOIN expediente.expediente e USING (expediente_id)
     WHERE n.nota_medica_id = NEW.nota_medica_id;
    IF ctx <> ctx_esperado THEN
        RAISE EXCEPTION 'El tipo de nota es de contexto % y el origen es %', ctx, ctx_esperado USING ERRCODE = 'check_violation';
    END IF;

    SELECT (SELECT count(*) FROM expediente.nota_consulta        WHERE nota_medica_id = NEW.nota_medica_id AND TG_TABLE_NAME <> 'nota_consulta')
         + (SELECT count(*) FROM expediente.nota_urgencia        WHERE nota_medica_id = NEW.nota_medica_id AND TG_TABLE_NAME <> 'nota_urgencia')
         + (SELECT count(*) FROM expediente.nota_hospitalizacion WHERE nota_medica_id = NEW.nota_medica_id AND TG_TABLE_NAME <> 'nota_hospitalizacion')
      INTO otros;
    IF otros > 0 THEN
        RAISE EXCEPTION 'La nota % ya tiene otro origen', NEW.nota_medica_id USING ERRCODE = 'check_violation';
    END IF;

    IF TG_TABLE_NAME = 'nota_hospitalizacion' THEN
        SELECT c.derechohabiente_id INTO paciente_origen
          FROM hospitalizacion.hospitalizacion h JOIN consulta.cita c USING (cita_id)
         WHERE h.hospitalizacion_id = (to_jsonb(NEW) ->> 'hospitalizacion_id')::int;
    ELSE
        SELECT derechohabiente_id INTO paciente_origen
          FROM consulta.cita WHERE cita_id = (to_jsonb(NEW) ->> 'cita_id')::int;
    END IF;
    IF paciente_origen <> paciente_nota THEN
        RAISE EXCEPTION 'El expediente de la nota % no es del paciente atendido', NEW.nota_medica_id USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_origen BEFORE INSERT OR UPDATE ON expediente.nota_consulta
    FOR EACH ROW EXECUTE FUNCTION expediente.fn_nota_origen();
CREATE TRIGGER tg_origen BEFORE INSERT OR UPDATE ON expediente.nota_urgencia
    FOR EACH ROW EXECUTE FUNCTION expediente.fn_nota_origen();
CREATE TRIGGER tg_origen BEFORE INSERT OR UPDATE ON expediente.nota_hospitalizacion
    FOR EACH ROW EXECUTE FUNCTION expediente.fn_nota_origen();

-- 6. Solicitud y detalle: áreas capaces de hacer el estudio, en la misma unidad
CREATE FUNCTION laboratorio.fn_solicitud_area() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM organizacion.area_unidad au JOIN laboratorio.estudio e USING (area_medica_id)
                    WHERE au.area_unidad_id = NEW.area_unidad_id) THEN
        RAISE EXCEPTION 'El área % no realiza estudios', NEW.area_unidad_id USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_area BEFORE INSERT OR UPDATE ON laboratorio.solicitud_estudio
    FOR EACH ROW EXECUTE FUNCTION laboratorio.fn_solicitud_area();

CREATE FUNCTION laboratorio.fn_detalle_solicitud() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE area_estudio INTEGER; area_destino INTEGER; unidad_procesa INTEGER; unidad_recibe INTEGER;
BEGIN
    SELECT area_medica_id INTO area_estudio FROM laboratorio.estudio WHERE estudio_id = NEW.estudio_id;
    SELECT area_medica_id, unidad_medica_id INTO area_destino, unidad_procesa
      FROM organizacion.area_unidad WHERE area_unidad_id = NEW.area_unidad_id;
    SELECT au.unidad_medica_id INTO unidad_recibe
      FROM laboratorio.solicitud_estudio s JOIN organizacion.area_unidad au USING (area_unidad_id)
     WHERE s.solicitud_estudio_id = NEW.solicitud_estudio_id;
    IF area_estudio IS DISTINCT FROM area_destino THEN
        RAISE EXCEPTION 'El área % no realiza el estudio %', NEW.area_unidad_id, NEW.estudio_id USING ERRCODE = 'check_violation';
    END IF;
    IF unidad_procesa <> unidad_recibe THEN
        RAISE EXCEPTION 'El área que procesa debe ser de la unidad que recibe la solicitud' USING ERRCODE = 'check_violation';
    END IF;
    IF NEW.empleado_libera_id IS NOT NULL AND
       (SELECT cedula_profesional FROM personal.empleado WHERE empleado_id = NEW.empleado_libera_id) IS NULL THEN
        RAISE EXCEPTION 'Quien libera un estudio necesita cédula profesional' USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_valida BEFORE INSERT OR UPDATE ON laboratorio.detalle_solicitud
    FOR EACH ROW EXECUTE FUNCTION laboratorio.fn_detalle_solicitud();

-- 7. El subtipo del detalle lo decide el tipo del estudio (disjunta)
CREATE FUNCTION laboratorio.fn_detalle_subtipo() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE esperado TEXT := CASE TG_TABLE_NAME WHEN 'detalle_laboratorio' THEN 'laboratorio' ELSE 'gabinete' END;
BEGIN
    IF (SELECT e.tipo FROM laboratorio.detalle_solicitud d JOIN laboratorio.estudio e USING (estudio_id)
         WHERE d.detalle_solicitud_id = NEW.detalle_solicitud_id) <> esperado THEN
        RAISE EXCEPTION 'El detalle % no corresponde a un estudio de %', NEW.detalle_solicitud_id, esperado USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_subtipo BEFORE INSERT OR UPDATE ON laboratorio.detalle_laboratorio
    FOR EACH ROW EXECUTE FUNCTION laboratorio.fn_detalle_subtipo();
CREATE TRIGGER tg_subtipo BEFORE INSERT OR UPDATE ON laboratorio.detalle_gabinete
    FOR EACH ROW EXECUTE FUNCTION laboratorio.fn_detalle_subtipo();

-- 8. El resultado evalúa un parámetro del mismo estudio solicitado
CREATE FUNCTION laboratorio.fn_resultado_estudio() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF (SELECT estudio_id FROM laboratorio.detalle_solicitud WHERE detalle_solicitud_id = NEW.detalle_solicitud_id)
       <> (SELECT estudio_id FROM laboratorio.detalle_estudio WHERE detalle_estudio_id = NEW.detalle_estudio_id) THEN
        RAISE EXCEPTION 'El parámetro del resultado no pertenece al estudio solicitado' USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_estudio BEFORE INSERT OR UPDATE ON laboratorio.resultado
    FOR EACH ROW EXECUTE FUNCTION laboratorio.fn_resultado_estudio();

-- 9. Incapacidad: solo asegurados, médico autorizador con cédula, solo afiliaciones propias
CREATE FUNCTION incapacidad.fn_incapacidad() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM consulta.cita c JOIN derechohabiencia.asegurado a USING (derechohabiente_id)
                    WHERE c.cita_id = NEW.cita_id) THEN
        RAISE EXCEPTION 'Solo se expide incapacidad a un asegurado' USING ERRCODE = 'check_violation';
    END IF;
    IF NEW.empleado_autoriza_id IS NOT NULL AND
       (SELECT cedula_profesional FROM personal.empleado WHERE empleado_id = NEW.empleado_autoriza_id) IS NULL THEN
        RAISE EXCEPTION 'Quien autoriza una incapacidad necesita cédula profesional' USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_valida BEFORE INSERT OR UPDATE ON incapacidad.incapacidad
    FOR EACH ROW EXECUTE FUNCTION incapacidad.fn_incapacidad();

CREATE FUNCTION incapacidad.fn_cubre_empleo() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF (SELECT c.derechohabiente_id FROM incapacidad.incapacidad i JOIN consulta.cita c USING (cita_id)
         WHERE i.incapacidad_id = NEW.incapacidad_id)
       <> (SELECT asegurado_id FROM afiliacion.afiliacion WHERE afiliacion_id = NEW.afiliacion_id) THEN
        RAISE EXCEPTION 'La afiliación % no es del asegurado incapacitado', NEW.afiliacion_id USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_propia BEFORE INSERT OR UPDATE ON incapacidad.incapacidad_afiliacion
    FOR EACH ROW EXECUTE FUNCTION incapacidad.fn_cubre_empleo();

-- 10. Camas solo en áreas que las admiten y en unidades que hospitalizan
CREATE FUNCTION hospitalizacion.fn_cama_area() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1
                     FROM organizacion.area_unidad au
                     JOIN organizacion.area_medica am USING (area_medica_id)
                     JOIN organizacion.unidad_medica um USING (unidad_medica_id)
                     JOIN organizacion.tipo_unidad_medica t USING (tipo_unidad_medica_id)
                    WHERE au.area_unidad_id = NEW.area_unidad_id
                      AND am.admite_camas
                      AND (t.nivel_atencion > 1 OR t.clave = 'UMFH')) THEN
        RAISE EXCEPTION 'El área % no admite camas', NEW.area_unidad_id USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_area BEFORE INSERT OR UPDATE ON hospitalizacion.cama
    FOR EACH ROW EXECUTE FUNCTION hospitalizacion.fn_cama_area();

-- 11. El egreso no puede ser anterior al ingreso
CREATE FUNCTION hospitalizacion.fn_egreso_fecha() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.fecha_hora < (SELECT fecha_hora_ingreso FROM hospitalizacion.hospitalizacion
                          WHERE hospitalizacion_id = NEW.hospitalizacion_id) THEN
        RAISE EXCEPTION 'El egreso es anterior al ingreso' USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER tg_fecha BEFORE INSERT OR UPDATE ON hospitalizacion.egreso
    FOR EACH ROW EXECUTE FUNCTION hospitalizacion.fn_egreso_fecha();
