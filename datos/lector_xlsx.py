"""Lector mínimo de .xlsx (solo valores), usando únicamente la biblioteca estándar."""
import re
import zipfile
import xml.etree.ElementTree as ET

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
RNS = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def _col(ref):
    n = 0
    for ch in re.match(r'[A-Z]+', ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def filas_de_hoja(path, nombre_hoja):
    """Recorre una hoja fila por fila (para archivos grandes). Entrega diccionarios {columna: valor}."""
    z = zipfile.ZipFile(path)
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for _, el in ET.iterparse(z.open('xl/sharedStrings.xml')):
            if el.tag == NS + 'si':
                shared.append(''.join(t.text or '' for t in el.iter(NS + 't')))
                el.clear()
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    targets = {r.get('Id'): r.get('Target') for r in rels}
    hoja = next(s for s in wb.find(NS + 'sheets') if s.get('name') == nombre_hoja)
    target = targets[hoja.get(RNS + 'id')].lstrip('/')
    if not target.startswith('xl/'):
        target = 'xl/' + target
    for _, el in ET.iterparse(z.open(target)):
        if el.tag != NS + 'row':
            continue
        row = {}
        for c in el.findall(NS + 'c'):
            kind, v = c.get('t'), c.find(NS + 'v')
            if kind == 's':
                val = shared[int(v.text)] if v is not None else None
            elif kind == 'inlineStr':
                val = ''.join(x.text or '' for x in c.iter(NS + 't'))
            else:
                val = v.text if v is not None else None
            if val not in (None, ''):
                row[_col(c.get('r'))] = val
        el.clear()
        yield row


def read(path):
    """Devuelve [(nombre_hoja, [filas])]. `path` puede ser ruta o archivo en memoria."""
    z = zipfile.ZipFile(path)
    names = z.namelist()
    shared = []
    if 'xl/sharedStrings.xml' in names:
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall(NS + 'si'):
            shared.append(''.join(t.text or '' for t in si.iter(NS + 't')))
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    targets = {r.get('Id'): r.get('Target') for r in rels}
    out = []
    for sheet in wb.find(NS + 'sheets'):
        target = targets[sheet.get(RNS + 'id')].lstrip('/')
        if not target.startswith('xl/'):
            target = 'xl/' + target
        rows = []
        with z.open(target) as f:
            for _, el in ET.iterparse(f):
                if el.tag != NS + 'row':
                    continue
                row, pos = {}, 0
                for c in el.findall(NS + 'c'):
                    ref = c.get('r')
                    i = _col(ref) if ref else pos
                    pos = i + 1
                    kind, v = c.get('t'), c.find(NS + 'v')
                    if kind == 's':
                        val = shared[int(v.text)] if v is not None else None
                    elif kind == 'inlineStr':
                        val = ''.join(x.text or '' for x in c.iter(NS + 't'))
                    else:
                        val = v.text if v is not None else None
                    if val is not None and val != '':
                        row[i] = val
                if row:
                    rows.append([row.get(i) for i in range(max(row) + 1)])
                el.clear()
        out.append((sheet.get('name'), rows))
    return out
