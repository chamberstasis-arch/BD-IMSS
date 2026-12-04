#!/usr/bin/env bash
# Auditoría del 4 de diciembre de 2026: dos pruebas que solo se pueden hacer con psql.
#   1. Mutación: quita un disparador a la vez y corre sql/31. Si sql/31 sigue pasando, ninguna prueba vigila esa regla.
#   2. Concurrencia: dos sesiones crean a la vez un ingreso abierto para el mismo paciente.
# Uso, desde la carpeta raíz y con la base ya construida (nadie más conectado a ella, porque se usa como plantilla):
#   bash auditoria/mutacion_y_concurrencia.sh imss
# Crea y borra las bases <base>_mut y <base>_conc. No modifica <base>.
set -u
BASE=${1:?indica la base construida, por ejemplo: imss}
cd "$(dirname "$0")/.."
q() { psql -XAtq -v ON_ERROR_STOP=1 "$@"; }

echo "== 1. Mutación: ¿sql/31 nota que falta cada regla?"
q -d "$BASE" -F '|' -c "SELECT n.nspname || '.' || c.relname, t.tgname FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid
                         JOIN pg_namespace n ON n.oid = c.relnamespace WHERE NOT t.tgisinternal ORDER BY 1, 2" |
while IFS='|' read -r tabla disparador; do
    dropdb --if-exists "${BASE}_mut" && createdb -T "$BASE" "${BASE}_mut" || exit 1
    q -d "${BASE}_mut" -c "DROP TRIGGER $disparador ON $tabla"
    if q -d "${BASE}_mut" -f sql/31_pruebas_reglas.sql >/dev/null 2>&1; then
        echo "  NO DETECTADO  $tabla.$disparador"
    else
        echo "  detectado     $tabla.$disparador"
    fi
done
dropdb --if-exists "${BASE}_mut"

echo "== 2. Concurrencia: dos ingresos abiertos para el mismo paciente"
dropdb --if-exists "${BASE}_conc" && createdb -T "$BASE" "${BASE}_conc" || exit 1
read -r P C1 C2 K1 K2 < <(q -d "${BASE}_conc" -F ' ' -c "
WITH p AS (SELECT c.derechohabiente_id AS p FROM consulta.cita c WHERE c.estado = 'atendida'
             AND NOT EXISTS (SELECT 1 FROM hospitalizacion.ingreso i JOIN consulta.cita c2 USING (cita_id) WHERE c2.derechohabiente_id = c.derechohabiente_id)
           GROUP BY 1 HAVING count(*) >= 2 ORDER BY 1 LIMIT 1),
     k AS (SELECT cama_id FROM hospitalizacion.cama k WHERE censable AND estado_operativo = 'disponible'
             AND NOT EXISTS (SELECT 1 FROM hospitalizacion.asigna a WHERE a.cama_id = k.cama_id
                              AND (a.fecha_hora_fin IS NULL OR a.fecha_hora_fin > localtimestamp - interval '1 day'))
           ORDER BY 1 LIMIT 2)
SELECT p, (SELECT min(cita_id) FROM consulta.cita WHERE derechohabiente_id = p AND estado = 'atendida'),
          (SELECT max(cita_id) FROM consulta.cita WHERE derechohabiente_id = p AND estado = 'atendida'),
          (SELECT min(cama_id) FROM k), (SELECT max(cama_id) FROM k) FROM p")
sesion() {  # aislamiento id cita cama espera_antes espera_dentro
    psql -XAtq -d "${BASE}_conc" >/dev/null 2>&1 <<EOF
SELECT pg_sleep($5);
BEGIN ISOLATION LEVEL $1;
SELECT 1 FROM consulta.cita LIMIT 1;
SELECT pg_sleep($6);
INSERT INTO hospitalizacion.ingreso VALUES ($2, $3, localtimestamp, 'consulta_externa', 'x', 'x');
INSERT INTO hospitalizacion.asigna (asigna_id, ingreso_id, cama_id, fecha_hora_inicio) VALUES ($2, $2, $4, localtimestamp);
COMMIT;
EOF
}
for nivel in "READ COMMITTED" "REPEATABLE READ"; do
    q -d "${BASE}_conc" -c "DELETE FROM hospitalizacion.asigna WHERE asigna_id >= 990001; DELETE FROM hospitalizacion.ingreso WHERE ingreso_id >= 990001"
    sesion "$nivel" 990001 "$C1" "$K1" 0 1.5 &
    sesion "$nivel" 990002 "$C2" "$K2" 0.5 0 &
    wait
    abiertos=$(q -d "${BASE}_conc" -c "SELECT count(*) FROM hospitalizacion.ingreso i JOIN consulta.cita c USING (cita_id)
        WHERE c.derechohabiente_id = $P AND NOT EXISTS (SELECT 1 FROM hospitalizacion.egreso e WHERE e.ingreso_id = i.ingreso_id)")
    echo "  $nivel: el paciente quedó con $abiertos ingreso(s) abierto(s) (la regla permite 1)"
done
dropdb --if-exists "${BASE}_conc"
