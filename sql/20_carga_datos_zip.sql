-- Carga de los datos contenidos en el zip
-- ARCHIVO GENERADO. Ejecutar desde la carpeta raíz del proyecto:
--   psql -v ON_ERROR_STOP=1 -d imss -f sql/20_carga_datos_zip.sql
\set ON_ERROR_STOP on
SET client_encoding = 'UTF8';
BEGIN;

\copy organizacion.organo_desconcentrado (organo_id, nombre) FROM 'datos/csv_zip/organizacion.organo_desconcentrado.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.ooad (organo_id, ooad_id, estado_ubicacion, nombre_director) FROM 'datos/csv_zip/organizacion.ooad.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.ooad_telefono (ooad_id, telefono) FROM 'datos/csv_zip/organizacion.ooad_telefono.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.umae (organo_id, umae_id, especialidad_principal, director, telefono, calle, numero, colonia, codigo_postal, ciudad, municipio, estado) FROM 'datos/csv_zip/organizacion.umae.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.subdelegacion (subdelegacion_id, ooad_id, nombre, municipio) FROM 'datos/csv_zip/organizacion.subdelegacion.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.subdelegacion_telefono (subdelegacion_id, telefono) FROM 'datos/csv_zip/organizacion.subdelegacion_telefono.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.tipo_unidad_medica (tipo_unidad_medica_id, clave, nombre, nivel_atencion) FROM 'datos/csv_zip/organizacion.tipo_unidad_medica.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.unidad_medica (unidad_medica_id, tipo_unidad_medica_id, organo_id, numero_unidad, nombre, hora_apertura, hora_cierre, calle, numero, colonia, codigo_postal, ciudad, municipio, estado) FROM 'datos/csv_zip/organizacion.unidad_medica.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.unidad_medica_telefono (unidad_medica_id, telefono) FROM 'datos/csv_zip/organizacion.unidad_medica_telefono.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.area_medica (area_medica_id, nombre, descripcion, admite_camas) FROM 'datos/csv_zip/organizacion.area_medica.csv' WITH (FORMAT csv, HEADER true)
\copy organizacion.area_unidad (area_unidad_id, unidad_medica_id, area_medica_id, estatus) FROM 'datos/csv_zip/organizacion.area_unidad.csv' WITH (FORMAT csv, HEADER true)
\copy personal.especialidad (especialidad_id, nombre) FROM 'datos/csv_zip/personal.especialidad.csv' WITH (FORMAT csv, HEADER true)
\copy derechohabiencia.parentesco (parentesco_id, clave, parentesco) FROM 'datos/csv_zip/derechohabiencia.parentesco.csv' WITH (FORMAT csv, HEADER true)
\copy afiliacion.patron (patron_id, rfc, razon_social, calle, numero, colonia, codigo_postal, ciudad, municipio, estado) FROM 'datos/csv_zip/afiliacion.patron.csv' WITH (FORMAT csv, HEADER true)
\copy afiliacion.patron_contacto (patron_id, contacto) FROM 'datos/csv_zip/afiliacion.patron_contacto.csv' WITH (FORMAT csv, HEADER true)
\copy afiliacion.registro_patronal (registro_patronal_id, patron_id, subdelegacion_id, numero_registro) FROM 'datos/csv_zip/afiliacion.registro_patronal.csv' WITH (FORMAT csv, HEADER true)
\copy afiliacion.modalidad (modalidad_id, clave, descripcion, regimen, permite_beneficiarios) FROM 'datos/csv_zip/afiliacion.modalidad.csv' WITH (FORMAT csv, HEADER true)
\copy farmacia.medicamento (medicamento_id, nombre, presentacion, via_administracion) FROM 'datos/csv_zip/farmacia.medicamento.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.estudio (estudio_id, area_medica_id, nombre, tipo) FROM 'datos/csv_zip/laboratorio.estudio.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.estudio_indicacion (estudio_id, indicacion) FROM 'datos/csv_zip/laboratorio.estudio_indicacion.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.parametro (parametro_id, nombre, seccion, unidad_medida, valor_ref_min, valor_ref_max, valor_ref_texto) FROM 'datos/csv_zip/laboratorio.parametro.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.bloque (bloque_id, nombre) FROM 'datos/csv_zip/laboratorio.bloque.csv' WITH (FORMAT csv, HEADER true)
\copy laboratorio.detalle_estudio (detalle_estudio_id, estudio_id, parametro_id, bloque_id) FROM 'datos/csv_zip/laboratorio.detalle_estudio.csv' WITH (FORMAT csv, HEADER true)
\copy incapacidad.ramo_seguro (ramo_seguro_id, clave, nombre) FROM 'datos/csv_zip/incapacidad.ramo_seguro.csv' WITH (FORMAT csv, HEADER true)

-- Los IDs se insertaron explícitos: avanzar las secuencias.
SELECT setval(pg_get_serial_sequence('organizacion.organo_desconcentrado', 'organo_id'), (SELECT max(organo_id) FROM organizacion.organo_desconcentrado)) \g /dev/null
SELECT setval(pg_get_serial_sequence('organizacion.ooad', 'ooad_id'), (SELECT max(ooad_id) FROM organizacion.ooad)) \g /dev/null
SELECT setval(pg_get_serial_sequence('organizacion.umae', 'umae_id'), (SELECT max(umae_id) FROM organizacion.umae)) \g /dev/null
SELECT setval(pg_get_serial_sequence('organizacion.subdelegacion', 'subdelegacion_id'), (SELECT max(subdelegacion_id) FROM organizacion.subdelegacion)) \g /dev/null
SELECT setval(pg_get_serial_sequence('organizacion.tipo_unidad_medica', 'tipo_unidad_medica_id'), (SELECT max(tipo_unidad_medica_id) FROM organizacion.tipo_unidad_medica)) \g /dev/null
SELECT setval(pg_get_serial_sequence('organizacion.unidad_medica', 'unidad_medica_id'), (SELECT max(unidad_medica_id) FROM organizacion.unidad_medica)) \g /dev/null
SELECT setval(pg_get_serial_sequence('organizacion.area_medica', 'area_medica_id'), (SELECT max(area_medica_id) FROM organizacion.area_medica)) \g /dev/null
SELECT setval(pg_get_serial_sequence('organizacion.area_unidad', 'area_unidad_id'), (SELECT max(area_unidad_id) FROM organizacion.area_unidad)) \g /dev/null
SELECT setval(pg_get_serial_sequence('personal.especialidad', 'especialidad_id'), (SELECT max(especialidad_id) FROM personal.especialidad)) \g /dev/null
SELECT setval(pg_get_serial_sequence('derechohabiencia.parentesco', 'parentesco_id'), (SELECT max(parentesco_id) FROM derechohabiencia.parentesco)) \g /dev/null
SELECT setval(pg_get_serial_sequence('afiliacion.patron', 'patron_id'), (SELECT max(patron_id) FROM afiliacion.patron)) \g /dev/null
SELECT setval(pg_get_serial_sequence('afiliacion.registro_patronal', 'registro_patronal_id'), (SELECT max(registro_patronal_id) FROM afiliacion.registro_patronal)) \g /dev/null
SELECT setval(pg_get_serial_sequence('afiliacion.modalidad', 'modalidad_id'), (SELECT max(modalidad_id) FROM afiliacion.modalidad)) \g /dev/null
SELECT setval(pg_get_serial_sequence('farmacia.medicamento', 'medicamento_id'), (SELECT max(medicamento_id) FROM farmacia.medicamento)) \g /dev/null
SELECT setval(pg_get_serial_sequence('laboratorio.estudio', 'estudio_id'), (SELECT max(estudio_id) FROM laboratorio.estudio)) \g /dev/null
SELECT setval(pg_get_serial_sequence('laboratorio.parametro', 'parametro_id'), (SELECT max(parametro_id) FROM laboratorio.parametro)) \g /dev/null
SELECT setval(pg_get_serial_sequence('laboratorio.bloque', 'bloque_id'), (SELECT max(bloque_id) FROM laboratorio.bloque)) \g /dev/null
SELECT setval(pg_get_serial_sequence('laboratorio.detalle_estudio', 'detalle_estudio_id'), (SELECT max(detalle_estudio_id) FROM laboratorio.detalle_estudio)) \g /dev/null
SELECT setval(pg_get_serial_sequence('incapacidad.ramo_seguro', 'ramo_seguro_id'), (SELECT max(ramo_seguro_id) FROM incapacidad.ramo_seguro)) \g /dev/null

COMMIT;
ANALYZE;
