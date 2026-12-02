# Esquema relacional (generado desde la base instalada)

Notación: **PK** subrayada como `PK`, `FK→tabla`, `?` admite nulo.

## Organización y unidades médicas — `organizacion`

- **organo_desconcentrado** [ENTIDAD] (organo_id `PK`, nombre)
- **ooad** [SUBTIPO] (organo_id `PK` `FK→organizacion.organo_desconcentrado`, ooad_id, estado_ubicacion, nombre_director ?)
- **ooad_telefono** [MULTIVALUADO] (ooad_id `PK` `FK→organizacion.ooad`, telefono `PK`)
- **umae** [SUBTIPO] (organo_id `PK` `FK→organizacion.organo_desconcentrado`, umae_id, especialidad_principal ?, director ?, telefono ?, calle ?, numero ?, colonia ?, codigo_postal ?, ciudad ?, municipio ?, estado ?)
- **subdelegacion** [ENTIDAD] (subdelegacion_id `PK`, ooad_id `FK→organizacion.ooad`, nombre, municipio)
- **subdelegacion_telefono** [MULTIVALUADO] (subdelegacion_id `PK` `FK→organizacion.subdelegacion`, telefono `PK`)
- **tipo_unidad_medica** [ENTIDAD] (tipo_unidad_medica_id `PK`, clave, nombre, nivel_atencion)
- **unidad_medica** [ENTIDAD] (unidad_medica_id `PK`, tipo_unidad_medica_id `FK→organizacion.tipo_unidad_medica`, organo_id `FK→organizacion.organo_desconcentrado`, numero_unidad ?, nombre, hora_apertura ?, hora_cierre ?, calle ?, numero ?, colonia ?, codigo_postal ?, ciudad ?, municipio ?, estado ?)
- **unidad_medica_telefono** [MULTIVALUADO] (unidad_medica_id `PK` `FK→organizacion.unidad_medica`, telefono `PK`)
- **area_medica** [ENTIDAD] (area_medica_id `PK`, nombre, descripcion ?, admite_camas)
- **area_unidad** [ASOCIATIVA] (area_unidad_id `PK`, unidad_medica_id `FK→organizacion.unidad_medica`, area_medica_id `FK→organizacion.area_medica`, piso_ala ?, estatus)
- **consultorio** [ENTIDAD] (consultorio_id `PK`, unidad_medica_id `FK→organizacion.unidad_medica`, area_unidad_id `FK→organizacion.area_unidad`, numero)

## Laboratorio y gabinete — `laboratorio`

- **solicitud_estudio** [ENTIDAD] (solicitud_estudio_id `PK`, cita_id `FK→consulta.cita`, area_unidad_id `FK→organizacion.area_unidad`, empleado_captura_id `FK→personal.empleado` ?, folio_solicitud, folio_cita ?, tipo_solicitud, estado, diagnostico_presuntivo ?, complemento_diagnostico ?, fecha_orden, fecha_hora_cita ?, fecha_hora_admision ?, fecha_hora_entrega ?)
- **detalle_solicitud** [ASOCIATIVA] (detalle_solicitud_id `PK`, solicitud_estudio_id `FK→laboratorio.solicitud_estudio`, estudio_id `FK→laboratorio.estudio`, area_unidad_id `FK→organizacion.area_unidad`, empleado_libera_id `FK→personal.empleado` ?, metodo ?, fecha_hora_resultado ?)
- **detalle_laboratorio** [SUBTIPO] (detalle_solicitud_id `PK` `FK→laboratorio.detalle_solicitud`)
- **detalle_gabinete** [SUBTIPO] (detalle_solicitud_id `PK` `FK→laboratorio.detalle_solicitud`, interpretacion ?, archivo ?)
- **resultado** [ASOCIATIVA] (resultado_id `PK`, detalle_solicitud_id `FK→laboratorio.detalle_laboratorio`, detalle_estudio_id `FK→laboratorio.detalle_estudio`, valor)
- **estudio** [ENTIDAD] (estudio_id `PK`, area_medica_id `FK→organizacion.area_medica` ?, nombre, tipo)
- **estudio_indicacion** [MULTIVALUADO] (estudio_id `PK` `FK→laboratorio.estudio`, indicacion `PK`)
- **detalle_estudio** [ASOCIATIVA] (detalle_estudio_id `PK`, estudio_id `FK→laboratorio.estudio`, parametro_id `FK→laboratorio.parametro`, bloque_id `FK→laboratorio.bloque` ?)
- **parametro** [ENTIDAD] (parametro_id `PK`, nombre, seccion ?, unidad_medida ?, valor_ref_min ?, valor_ref_max ?, valor_ref_texto ?)
- **bloque** [ENTIDAD] (bloque_id `PK`, nombre)

## Afiliación — `afiliacion`

- **patron** [ENTIDAD] (patron_id `PK`, rfc, razon_social, calle ?, numero ?, colonia ?, codigo_postal ?, ciudad ?, municipio ?, estado ?)
- **patron_contacto** [MULTIVALUADO] (patron_id `PK` `FK→afiliacion.patron`, contacto `PK`)
- **registro_patronal** [ENTIDAD] (registro_patronal_id `PK`, patron_id `FK→afiliacion.patron` ?, subdelegacion_id `FK→organizacion.subdelegacion`, numero_registro, fraccion ?, clase ?, prima ?, estado ?)
- **modalidad** [ENTIDAD] (modalidad_id `PK`, clave, descripcion, regimen, permite_beneficiarios)
- **afiliacion** [ASOCIATIVA] (afiliacion_id `PK`, asegurado_id `FK→derechohabiencia.asegurado`, registro_patronal_id `FK→afiliacion.registro_patronal`, modalidad_id `FK→afiliacion.modalidad`, puesto_trabajo ?, fecha_inicio_vigencia, fecha_fin_vigencia ?, fecha_baja ?)

## Derechohabiencia — `derechohabiencia`

- **derechohabiente** [ENTIDAD] (derechohabiente_id `PK`, consultorio_id `FK→organizacion.consultorio` ?, turno ?, curp, nombres, primer_apellido, segundo_apellido ?, sexo, fecha_nacimiento, lugar_nacimiento ?, estatus, calle ?, numero_exterior ?, numero_interior ?, colonia ?, codigo_postal ?, ciudad ?, municipio ?, estado ?)
- **derechohabiente_telefono** [MULTIVALUADO] (derechohabiente_id `PK` `FK→derechohabiencia.derechohabiente`, telefono `PK`)
- **asegurado** [SUBTIPO] (derechohabiente_id `PK` `FK→derechohabiencia.derechohabiente`, parentesco_id `FK→derechohabiencia.parentesco`, nss)
- **beneficiario** [SUBTIPO] (derechohabiente_id `PK` `FK→derechohabiencia.derechohabiente`)
- **parentesco** [ENTIDAD] (parentesco_id `PK`, clave, parentesco)
- **registro_beneficiario** [ASOCIATIVA] (registro_beneficiario_id `PK`, asegurado_id `FK→derechohabiencia.asegurado`, beneficiario_id `FK→derechohabiencia.beneficiario`, parentesco_id `FK→derechohabiencia.parentesco`, fecha_alta, fecha_fin_vigencia ?)

## Consulta y urgencias — `consulta`

- **cita** [ENTIDAD] (cita_id `PK`, derechohabiente_id `FK→derechohabiencia.derechohabiente`, area_unidad_id `FK→organizacion.area_unidad`, consultorio_id `FK→organizacion.consultorio` ?, empleado_id `FK→personal.empleado` ?, fecha_hora, tipo, motivo ?, estado)
- **urgencia** [ENTIDAD] (cita_id `PK` `FK→consulta.cita`, fecha_hora_egreso ?, destino ?)
- **triage** [ENTIDAD] (cita_id `PK` `FK→consulta.urgencia`, triage_id `PK`, color, motivo_atencion, fecha_hora_inicio, fecha_hora_fin ?, talla ?, peso ?, temperatura ?, presion_arterial ?, frecuencia_cardiaca ?, glucosa ?, saturacion_oxigeno ?, apertura_ocular ?, respuesta_verbal ?, respuesta_motora ?)

## Farmacia — `farmacia`

- **farmacia** [ENTIDAD] (farmacia_id `PK`, unidad_medica_id `FK→organizacion.unidad_medica`, nombre, horario ?)
- **farmacia_medicamento** [PUENTE] (farmacia_id `PK` `FK→farmacia.farmacia`, medicamento_id `PK` `FK→farmacia.medicamento`)
- **medicamento** [ENTIDAD] (medicamento_id `PK`, nombre, presentacion, via_administracion)
- **receta** [ENTIDAD] (receta_id `PK`, cita_id `FK→consulta.cita`, farmacia_id `FK→farmacia.farmacia` ?, fecha_surtido ?, folio, fecha_expedicion, horas_limite, fecha_hora_limite)
- **detalle_receta** [ASOCIATIVA] (detalle_receta_id `PK`, receta_id `FK→farmacia.receta`, medicamento_id `FK→farmacia.medicamento`, dosis, frecuencia, duracion_dias, cantidad, cantidad_surtida)

## Personal — `personal`

- **especialidad** [ENTIDAD] (especialidad_id `PK`, nombre)
- **empleado** [ENTIDAD] (empleado_id `PK`, area_unidad_id `FK→organizacion.area_unidad` ?, especialidad_id `FK→personal.especialidad` ?, matricula, curp ?, nombres, primer_apellido, segundo_apellido ?, puesto, tipo_contrato ?, cedula_profesional ?, cedula_especialidad ?)
- **empleado_telefono** [MULTIVALUADO] (empleado_id `PK` `FK→personal.empleado`, telefono `PK`)

## Expediente clínico — `expediente`

- **expediente** [ENTIDAD] (expediente_id `PK`, derechohabiente_id `FK→derechohabiencia.derechohabiente`, fecha_apertura, tipo_sangre ?)
- **expediente_alergia** [MULTIVALUADO] (expediente_id `PK` `FK→expediente.expediente`, alergia `PK`)
- **expediente_padecimiento** [MULTIVALUADO] (expediente_id `PK` `FK→expediente.expediente`, padecimiento `PK`)
- **nota_medica** [ENTIDAD] (nota_medica_id `PK`, expediente_id `FK→expediente.expediente`, tipo_nota_id `FK→expediente.tipo_nota`, empleado_id `FK→personal.empleado`, fecha_hora, sintomas ?, diagnostico ?, recomendaciones ?, pronostico ?, peso ?, talla ?, presion_arterial ?, temperatura ?, frecuencia_cardiaca ?, glucosa ?, saturacion_oxigeno ?, imc ?)
- **tipo_nota** [ENTIDAD] (tipo_nota_id `PK`, nombre, contexto)
- **nota_consulta** [SUBTIPO] (nota_medica_id `PK` `FK→expediente.nota_medica`, cita_id `FK→consulta.cita`)
- **nota_urgencia** [SUBTIPO] (nota_medica_id `PK` `FK→expediente.nota_medica`, cita_id `FK→consulta.urgencia`)
- **nota_hospitalizacion** [SUBTIPO] (nota_medica_id `PK` `FK→expediente.nota_medica`, hospitalizacion_id `FK→hospitalizacion.hospitalizacion`)

## Hospitalización — `hospitalizacion`

- **hospitalizacion** [ENTIDAD] (hospitalizacion_id `PK`, cita_id `FK→consulta.cita`, fecha_hora_ingreso, motivo_ingreso)
- **egreso** [ENTIDAD] (egreso_id `PK`, hospitalizacion_id `FK→hospitalizacion.hospitalizacion`, fecha_hora, tipo_egreso, persona_recibe ?)
- **egreso_indicacion** [MULTIVALUADO] (egreso_id `PK` `FK→hospitalizacion.egreso`, indicacion `PK`)
- **asignacion_cama** [PUENTE] (hospitalizacion_id `PK` `FK→hospitalizacion.hospitalizacion`, cama_id `PK` `FK→hospitalizacion.cama`, fecha_hora_inicio `PK`, fecha_hora_fin ?)
- **hospitalizacion_empleado** [PUENTE] (hospitalizacion_id `PK` `FK→hospitalizacion.hospitalizacion`, empleado_id `PK` `FK→personal.empleado`)
- **cama** [ENTIDAD] (cama_id `PK`, area_unidad_id `FK→organizacion.area_unidad`, numero, ubicacion ?, estado_operativo)

## Incapacidades — `incapacidad`

- **incapacidad** [ENTIDAD] (incapacidad_id `PK`, cita_id `FK→consulta.cita`, ramo_seguro_id `FK→incapacidad.ramo_seguro`, tipo_incapacidad_id `FK→incapacidad.tipo_incapacidad`, empleado_autoriza_id `FK→personal.empleado` ?, serie_folio, fecha_expedicion, fecha_inicio, dias_autorizados, documento_identificacion ?, numero_identificacion ?, fecha_fin ?)
- **incapacidad_afiliacion** [PUENTE] (incapacidad_id `PK` `FK→incapacidad.incapacidad`, afiliacion_id `PK` `FK→afiliacion.afiliacion`)
- **ramo_seguro** [ENTIDAD] (ramo_seguro_id `PK`, clave, nombre, descripcion ?)
- **tipo_incapacidad** [ENTIDAD] (tipo_incapacidad_id `PK`, clave, nombre, descripcion ?)
