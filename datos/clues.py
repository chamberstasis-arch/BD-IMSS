"""Datos REALES de cada unidad tomados del catálogo CLUES (registro nacional de establecimientos) del zip.

- Horarios: hoja HORARIOS_202610. Los de unidad_medica_niveles_completos.xlsx son una regla fija por unidad.
- Número de unidad cuando el zip lo dejó vacío y viene escrito en el nombre oficial.
Cada unidad se empareja con su clave CLUES por código postal, nombre, número, calle y teléfono.
"""
import collections
import io
import re
import unicodedata
import zipfile

import lector_xlsx
from comun import ZIP, cp, entero, hoja, texto

ARCHIVO_CLUES = 'CLUES_IMSS_Filtrado (Habilitar edición).xlsx'
ARCHIVO_COMPLETO = 'ESTABLECIMIENTO_SALUD_202610.xlsx'
PUNTAJE_MINIMO = 8


def _norm(s):
    s = unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', s)


def _puntaje(u, c):
    s = 0
    a, b = _norm(u['calle']), _norm(c['VIALIDAD'])
    if a and a == b:
        s += 4
    elif a and b and (a in b or b in a):
        s += 2
    if _norm(texto(u['numero'])) == _norm(c['NUMERO EXTERIOR']):
        s += 2
    mios = {re.sub(r'\D', '', t) for t in (u['telefono'] or '').split(';')} - {''}
    suyos = {re.sub(r'\D', '', c[k] or '') for k in ('TELEFONO 1 DEL ESTABLECIMIENTO', 'TELEFONO 2 DEL ESTABLECIMIENTO')}
    if mios & suyos:
        s += 3
    if _norm(u['nombre']) == _norm(c['NOMBRE DE LA UNIDAD']):
        s += 8
    numero = texto(u['numero_unidad'])
    numeros = re.findall(r'\b(\d+[A-Z]?)\b', (c['NOMBRE DE LA UNIDAD'] or '').upper())
    if numero and numero.upper() in numeros:
        s += 4
    elif numero and numeros:
        s -= 3
    tipologia = _norm(c['CLAVE DE TIPOLOGIA'])
    if tipologia and _norm(u['nombre']).startswith(tipologia):
        s += 2
    return s


def emparejar(unidades, catalogo=None):
    """{unidad_medica_id: (clave CLUES, puntaje)}, asignando primero las coincidencias más fuertes."""
    catalogo = catalogo or hoja(ARCHIVO_CLUES, 2)
    por_cp = collections.defaultdict(list)
    for c in catalogo:
        por_cp[cp(c['CODIGO POSTAL'])].append(c)
    pares = [(_puntaje(u, c), entero(u['unidad_medica_id']), c['CLUES'])
             for u in unidades for c in por_cp[cp(u['codigo_postal'])]]
    asignadas, usadas = {}, set()
    for s, u, clave in sorted(pares, key=lambda p: (-p[0], p[1], p[2])):
        if s >= PUNTAJE_MINIMO and u not in asignadas and clave not in usadas:
            asignadas[u] = (clave, s)
            usadas.add(clave)
    return asignadas


def numeros_de_unidad(unidades):
    """{unidad_medica_id: número} solo cuando el zip lo dejó vacío y el nombre oficial trae un único número."""
    catalogo = hoja(ARCHIVO_CLUES, 2)
    nombre_oficial = {c['CLUES']: (c['NOMBRE DE LA UNIDAD'] or '').upper() for c in catalogo}
    asignadas = emparejar(unidades, catalogo)
    numeros = {}
    for u in unidades:
        i = entero(u['unidad_medica_id'])
        if i in asignadas and not texto(u['numero_unidad']):
            encontrados = re.findall(r'\b(\d+[A-Z]?)\b', nombre_oficial[asignadas[i][0]])
            if len(encontrados) == 1:
                numeros[i] = encontrados[0]
    return numeros


def _minutos(h):
    m = re.fullmatch(r'(\d{1,2}):(\d{2})', h or '')
    return None if not m else min(int(m[1]) * 60 + int(m[2]), 1439)


def horarios(unidades):
    """{unidad_medica_id: ('HH:MM', 'HH:MM')} con la apertura más temprana y el cierre más tardío."""
    asignadas = emparejar(unidades)
    buscadas = {clave: u for u, (clave, _) in asignadas.items()}
    with zipfile.ZipFile(ZIP) as z:
        nombre = next(n for n in z.namelist() if n.endswith(ARCHIVO_COMPLETO))
        datos = io.BytesIO(z.read(nombre))
    salida = {}
    for fila in lector_xlsx.filas_de_hoja(datos, 'HORARIOS_202610'):
        u = buscadas.get(fila.get(0))
        if u is None:
            continue
        tramos = []
        for k in range(1, max(fila) + 1, 9):             # bloques: 7 días + inicio + fin
            ini, fin = _minutos(fila.get(k + 7)), _minutos(fila.get(k + 8))
            if ini is None or fin is None:
                continue
            tramos.append((0, 1439) if fin <= ini else (ini, fin))   # da la vuelta al reloj = 24 h
        if tramos:
            a, b = min(t[0] for t in tramos), max(t[1] for t in tramos)
            salida[u] = (f'{a // 60:02d}:{a % 60:02d}', f'{b // 60:02d}:{b % 60:02d}')
    return salida
