-- Instala estructura + datos en una base VACÍA y corre la verificación.
-- Ejecutar desde la carpeta raíz del proyecto:
--   createdb imss
--   psql -v ON_ERROR_STOP=1 -d imss -f sql/instalar_todo.sql
\set ON_ERROR_STOP on
\ir instalar_esquema.sql
\echo '== Datos del zip =='
\ir 20_carga_datos_zip.sql
\echo '== Datos inventados =='
\ir 21_carga_datos_inventados.sql
\ir 30_verificacion.sql
\echo '== Pruebas de reglas (no dejan cambios) =='
\ir 31_pruebas_reglas.sql
