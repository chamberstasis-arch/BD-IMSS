"""Utilidades compartidas: lectura del zip y escritura de CSV + script de carga para psql."""
import csv
import io
import os
import sys
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import lector_xlsx  # noqa: E402

ZIP = os.path.join(RAIZ, 'csv-20261201T222837Z-1-001.zip')


def hoja(nombre_archivo, indice_hoja=0, carpeta=None):
    """Filas de un .xlsx del zip como lista de diccionarios."""
    with zipfile.ZipFile(ZIP) as z:
        candidatos = sorted(n for n in z.namelist() if n.split('/')[-1] == nombre_archivo
                            and (carpeta is None or carpeta in n))
        if not candidatos:
            raise FileNotFoundError(nombre_archivo)
        datos = io.BytesIO(z.read(candidatos[0]))
    filas = lector_xlsx.read(datos)[indice_hoja][1]
    encabezado = filas[0]
    return [{h: (f[i] if i < len(f) else None) for i, h in enumerate(encabezado)} for f in filas[1:]]


def entero(v):
    return None if v in (None, '') else int(float(v))


def texto(v):
    """Texto limpio; los números que Excel guardó como 12.0 vuelven a 12."""
    if v is None:
        return None
    s = ' '.join(str(v).split())
    if s.endswith('.0') and s[:-2].isdigit():
        s = s[:-2]
    return s or None


def cp(v):
    s = texto(v)
    return s.zfill(5) if s else None


def lista(v):
    """Valores multivaluados separados por ';', sin repetidos."""
    vistos = []
    for parte in (v or '').split(';'):
        p = ' '.join(parte.split())
        if p and p not in vistos:
            vistos.append(p)
    return vistos


class Carga:
    """Acumula tablas en orden y genera los CSV y el .sql con \\copy."""

    def __init__(self, carpeta_csv):
        self.carpeta = carpeta_csv
        self.tablas = []

    def tabla(self, nombre, columnas, filas):
        self.tablas.append((nombre, columnas, [list(f) for f in filas]))

    def escribir(self, ruta_sql, titulo, identidades, extra=''):
        os.makedirs(os.path.join(RAIZ, 'datos', self.carpeta), exist_ok=True)
        sql = [f'-- {titulo}',
               '-- ARCHIVO GENERADO. Ejecutar desde la carpeta raíz del proyecto:',
               f'--   psql -v ON_ERROR_STOP=1 -d imss -f {ruta_sql}',
               r'\set ON_ERROR_STOP on', "SET client_encoding = 'UTF8';", 'BEGIN;', '']
        for nombre, columnas, filas in self.tablas:
            rel = f'datos/{self.carpeta}/{nombre}.csv'
            with open(os.path.join(RAIZ, rel), 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f, lineterminator='\n')
                w.writerow(columnas)
                w.writerows(filas)
            sql.append(f"\\copy {nombre} ({', '.join(columnas)}) FROM '{rel}' WITH (FORMAT csv, HEADER true)")
        sql.append('')
        if extra:
            sql += [extra.strip(), '']
        sql.append('-- Los IDs se insertaron explícitos: avanzar las secuencias.')
        for tabla, col in identidades:
            sql.append(f"SELECT setval(pg_get_serial_sequence('{tabla}', '{col}'), "
                       f"(SELECT max({col}) FROM {tabla})) \\g /dev/null")
        sql += ['', 'COMMIT;', 'ANALYZE;', '']
        with open(os.path.join(RAIZ, ruta_sql), 'w', encoding='utf-8') as f:
            f.write('\n'.join(sql))
        total = sum(len(f) for _, _, f in self.tablas)
        for nombre, _, filas in self.tablas:
            print(f'  {nombre:48} {len(filas):>7}')
        print(f'  {"TOTAL":48} {total:>7}')
