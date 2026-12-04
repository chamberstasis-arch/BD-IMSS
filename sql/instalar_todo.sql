-- Instala estructura + datos en una base VACÍA y corre verificación y pruebas (solo psql).
-- Lo normal es usar:  python3 construir.py
-- Manual, desde la carpeta raíz:  createdb imss && psql -v ON_ERROR_STOP=1 -d imss -f sql/instalar_todo.sql
\set ON_ERROR_STOP on
\ir instalar_esquema.sql
\echo '== Datos del zip =='
\ir 20_carga_datos_zip.sql
\echo '== Datos ficticios: carga básica (para la masiva, cambia la línea por \\ir 22_carga_masiva.sql) =='
\ir 21_carga_basica.sql
\echo '== Verificación =='
\ir 30_verificacion.sql
\echo '== Pruebas de reglas (no dejan cambios) =='
\ir 31_pruebas_reglas.sql
