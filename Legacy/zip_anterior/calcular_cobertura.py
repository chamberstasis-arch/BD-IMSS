#!/usr/bin/env python3
"""Mide qué parte del modelo relacional cubre el zip y genera 02_DATOS_REALES_VS_INVENTADOS.md.

Todo porcentaje del documento sale de aquí: columnas y conteos se leen de la base instalada,
las verificaciones se hacen contra los archivos del zip, y el origen de cada columna está en ORIGEN.
Uso (desde la raíz del proyecto):  PGDATABASE=imss python3 datos/calcular_cobertura.py
"""
import collections
import csv
import io
import os
import re
import subprocess
import sys
import unicodedata
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lector_xlsx                                    # noqa: E402
from clues import ARCHIVO_CLUES, emparejar            # noqa: E402
from comun import RAIZ, ZIP, cp, entero, hoja, lista, texto  # noqa: E402

CATEGORIAS = {
    'V': ('🟢', 'Real verificado', 'coincide con el catálogo oficial CLUES (cotejado aquí)'),
    'D': ('🟩', 'Real según el zip', 'el zip lo declara de fuente oficial; no se cotejó aquí'),
    'R': ('🔵', 'Derivado', 'se obtiene de un dato real con una regla'),
    'S': ('🟡', 'Sintético del zip', 'viene en el zip, pero fue generado o no es verificable'),
    'M': ('🟠', 'Ficticio con valores del zip', 'asignación inventada usando textos o domicilios de catálogos del zip'),
    'I': ('🔴', 'Inventado', 'creado por nuestro generador; el zip no trae nada'),
    'N': ('⚪', 'Sin dato', 'la columna quedó vacía'),
}
REAL, DEL_ZIP, INVENTAR = 'VDR', 'VDRS', 'MIN'

DOM = 'calle numero colonia codigo_postal ciudad municipio estado'
VITALES = 'peso talla presion_arterial temperatura frecuencia_cardiaca glucosa saturacion_oxigeno'
DOMD = 'calle numero_exterior numero_interior colonia codigo_postal ciudad municipio estado'
ORIGEN = {  # tabla -> {columna: categoría | [(categoría, condición SQL), ..., categoría por defecto]}
    'organizacion.organo_desconcentrado': {'nombre': 'D'},
    'organizacion.ooad': {'nombre estado_ubicacion nombre_director': 'D'},
    'organizacion.telefono_ooad': {'organo_id telefono': 'D'},
    'organizacion.umae': {f'nombre especialidad_principal director telefono {DOM}': 'D'},
    'organizacion.subdelegacion': {'ooad_id nombre municipio': 'D'},
    'organizacion.telefono_subdelegacion': {'subdelegacion_id telefono': 'D'},
    'organizacion.tipo_unidad_medica': {'clave nombre nivel_atencion': 'D'},
    'organizacion.unidad_medica': {'organo_id': 'R',
                                   f'tipo_unidad_medica_id nombre hora_apertura hora_cierre {DOM}': 'CLUES',
                                   'numero_unidad': 'CLUES'},
    'organizacion.telefono_unidad': {'unidad_medica_id telefono': 'CLUES'},
    'organizacion.area_medica': {'nombre descripcion': 'D', 'categoria admite_camas': 'I'},
    'organizacion.area_unidad': {'unidad_medica_id area_medica_id estatus': 'S', 'piso_ala': 'I'},
    'organizacion.consultorio': {'unidad_medica_id area_unidad_id numero': 'I'},
    'personal.especialidad': {'nombre': 'D'},
    'personal.empleado': {'area_unidad_id especialidad_id matricula curp nombres primer_apellido segundo_apellido '
                          'puesto tipo_contrato cedula_profesional cedula_especialidad': 'I'},
    'personal.telefono_empleado': {'empleado_id telefono': 'I'},
    'derechohabiencia.parentesco': {'clave parentesco': 'D'},
    'derechohabiencia.derechohabiente': {'curp nombres primer_apellido segundo_apellido sexo fecha_nacimiento estatus': 'I',
                                         f'lugar_nacimiento {DOMD}': 'M'},
    'derechohabiencia.telefono_derechohabiente': {'derechohabiente_id telefono': 'I'},
    'derechohabiencia.asegurado': {'parentesco_id nss': 'I'},
    'derechohabiencia.beneficiario': {'derechohabiente_id': 'I'},
    'derechohabiencia.registro_beneficiario': {'asegurado_id beneficiario_id parentesco_id fecha_alta fecha_fin_vigencia': 'I'},
    'derechohabiencia.adscripcion': {'derechohabiente_id consultorio_id turno fecha_inicio fecha_fin': 'I'},
    'afiliacion.patron': {'razon_social': [('D', 'patron_id <= 40'), 'S'], f'rfc telefono {DOM}': 'S'},
    'afiliacion.contacto_patron': {'patron_id contacto': 'S'},
    'afiliacion.registro_patronal': {'patron_id subdelegacion_id': 'S', 'fraccion clase prima estado': 'I',
                                     'numero_registro': [('I', 'registro_patronal_id = 1'), 'S']},
    'afiliacion.modalidad': {'clave descripcion regimen permite_beneficiarios': 'D'},
    'afiliacion.afiliacion': {'asegurado_id registro_patronal_id modalidad_id puesto_trabajo fecha_inicio_vigencia '
                              'fecha_fin_vigencia fecha_baja': 'I'},
    'consulta.cita': {'derechohabiente_id area_unidad_id consultorio_id empleado_id fecha_hora tipo estado': 'I', 'motivo': 'M'},
    'consulta.urgencia': {'fecha_hora_egreso destino': 'I'},
    'consulta.triage': {f'cita_id color fecha_hora_inicio fecha_hora_fin {VITALES} apertura_ocular respuesta_verbal respuesta_motora': 'I',
                        'motivo_atencion': 'M'},
    'farmacia.farmacia': {'unidad_medica_id nombre horario': 'I'},
    'farmacia.medicamento': {'nombre presentacion via_administracion': 'D'},
    'farmacia.almacena': {'farmacia_id medicamento_id': 'I'},
    'farmacia.receta': {'cita_id farmacia_id fecha_surtido folio fecha_expedicion horas_limite': 'I'},
    'farmacia.detalle_receta': {'receta_id medicamento_id dosis frecuencia duracion_dias cantidad cantidad_surtida': 'I'},
    'laboratorio.estudio': {'area_medica_id tipo': 'R', 'nombre indicaciones': 'D'},
    'laboratorio.parametro': {'nombre unidad_medida valor_ref_min valor_ref_max valor_ref_texto': 'D'},
    'laboratorio.bloque': {'nombre': 'R'},
    'laboratorio.detalle_estudio': {'estudio_id parametro_id': 'D', 'bloque_id': 'R'},
    'laboratorio.solicitud_estudio': {'cita_id area_unidad_id empleado_captura_id folio_solicitud tipo_solicitud estado '
                                      'complemento_diagnostico fecha_orden fecha_hora_admision fecha_hora_entrega': 'I',
                                      'diagnostico_presuntivo': 'M'},
    'laboratorio.detalle_solicitud': {'solicitud_estudio_id estudio_id area_unidad_id empleado_libera_id metodo fecha_hora_resultado': 'I'},
    'laboratorio.detalle_laboratorio': {'detalle_solicitud_id': 'I'},
    'laboratorio.detalle_gabinete': {'interpretacion archivo': 'I'},
    'laboratorio.resultado': {'detalle_solicitud_id detalle_estudio_id valor_numerico valor_texto': 'I'},
    'hospitalizacion.ingreso': {'cita_id fecha_hora_ingreso via_procedencia': 'I', 'motivo_ingreso diagnostico_ingreso': 'M'},
    'hospitalizacion.cama': {'area_unidad_id numero ubicacion estado_operativo censable': 'I'},
    'hospitalizacion.asigna': {'ingreso_id cama_id fecha_hora_inicio fecha_hora_fin motivo_cambio': 'I'},
    'hospitalizacion.medico_trata': {'ingreso_id empleado_id rol fecha_hora_inicio fecha_hora_fin': 'I'},
    'hospitalizacion.egreso': {'ingreso_id fecha_hora tipo_egreso condicion_clinica indicaciones persona_recibe': 'I',
                               'diagnostico_egreso': 'M'},
    'expediente.expediente': {'derechohabiente_id fecha_apertura tipo_sangre': 'I'},
    'expediente.alergia_expediente': {'expediente_id alergia': 'I'},
    'expediente.padecimiento_expediente': {'expediente_id padecimiento': 'I'},
    'expediente.tipo_nota': {'nombre contexto': 'I'},
    'expediente.nota_medica': {'expediente_id tipo_nota_id empleado_id fecha_hora recomendaciones pronostico': 'I',
                               'sintomas diagnostico': 'M'},
    'expediente.nota_consulta': {f'cita_id {VITALES}': 'I'},
    'expediente.nota_urgencia': {'cita_id': 'I'},
    'incapacidad.ramo_seguro': {'clave': 'R', 'nombre': 'D', 'descripcion': 'I'},
    'incapacidad.tipo_incapacidad': {'clave nombre descripcion': 'I'},
    'incapacidad.incapacidad': {'cita_id ramo_seguro_id tipo_incapacidad_id empleado_autoriza_id serie_folio fecha_expedicion '
                                'fecha_inicio dias_autorizados documento_identificacion numero_identificacion': 'I'},
    'incapacidad.cubre_empleo': {'incapacidad_id afiliacion_id': 'I'},
}

MODULOS = {'organizacion': 'Organización y unidades', 'laboratorio': 'Laboratorio y gabinete', 'afiliacion': 'Afiliación',
           'derechohabiencia': 'Derechohabiencia', 'consulta': 'Consulta y urgencias', 'farmacia': 'Farmacia',
           'personal': 'Personal', 'expediente': 'Expediente clínico', 'hospitalizacion': 'Hospitalización',
           'incapacidad': 'Incapacidades'}

CATALOGOS = {  # tablas de catálogo / infraestructura (el resto es operación diaria)
    'organizacion.organo_desconcentrado', 'organizacion.ooad', 'organizacion.telefono_ooad', 'organizacion.umae',
    'organizacion.subdelegacion', 'organizacion.telefono_subdelegacion', 'organizacion.tipo_unidad_medica',
    'organizacion.unidad_medica', 'organizacion.telefono_unidad', 'organizacion.area_medica',
    'organizacion.area_unidad', 'organizacion.consultorio', 'personal.especialidad', 'derechohabiencia.parentesco',
    'afiliacion.modalidad', 'afiliacion.patron', 'afiliacion.contacto_patron', 'afiliacion.registro_patronal',
    'farmacia.medicamento', 'farmacia.farmacia', 'farmacia.almacena', 'laboratorio.estudio',
    'laboratorio.parametro', 'laboratorio.bloque', 'laboratorio.detalle_estudio',
    'incapacidad.ramo_seguro', 'incapacidad.tipo_incapacidad', 'expediente.tipo_nota', 'hospitalizacion.cama'}

# archivo del zip -> (uso, destino / motivo, columnas aprovechadas: None = todas)
USOS = {'C': 'Carga directa', 'E': 'Completa datos reales', 'A': 'Insumo auxiliar', 'X': 'Redundante', 'Z': 'No aplica'}
ARCHIVOS = {
    'ooad.xlsx': ('C', 'organo_desconcentrado, ooad, telefono_ooad', None),
    'umae.xlsx': ('C', 'organo_desconcentrado, umae (director viene vacío)', None),
    'subdelegacion.xlsx': ('C', 'subdelegacion, telefono_subdelegacion', None),
    'tipo_unidad_medica.xlsx': ('C', 'tipo_unidad_medica', None),
    'unidad_medica_niveles_completos.xlsx': ('C', 'unidad_medica, telefono_unidad (horarios reemplazados por CLUES)',
                                             'unidad_medica_id tipo_unidad_medica_id subdelegacion_id umae_id numero_unidad '
                                             'nombre telefono calle numero colonia codigo_postal ciudad municipio estado'),
    'servicio.xlsx': ('C', 'area_medica', None),
    'servicio_unidad.xlsx': ('C', 'area_unidad (sintético)', None),
    'especialidad.xlsx': ('C', 'especialidad', None),
    'tipo_derechohabiente.xlsx': ('C', 'parentesco', None),
    'modalidad.xlsx': ('C', 'modalidad', None),
    '500 patrones.xlsx': ('C', 'patron, contacto_patron (460 sintéticos)', None),
    '703 registros_patronales.xlsx': ('C', 'registro_patronal (sintético)', None),
    'medicamentos.xlsx': ('C', 'medicamento', None),
    'estudio.xlsx': ('C', 'estudio (indicaciones como texto)', None),
    'parametro.xlsx': ('C', 'parametro, bloque', None),
    'detalle_estudio.xlsx': ('C', 'detalle_estudio', None),
    'ramo_seguro.xlsx': ('C', 'ramo_seguro', None),
    'CLUES_IMSS_Filtrado (Habilitar edición).xlsx': ('E', 'verifica unidades y completa números de unidad',
                                                     ['CLUES', 'NOMBRE DE LA UNIDAD', 'CODIGO POSTAL', 'VIALIDAD', 'NUMERO EXTERIOR',
                                                      'TELEFONO 1 DEL ESTABLECIMIENTO', 'TELEFONO 2 DEL ESTABLECIMIENTO',
                                                      'CLAVE DE TIPOLOGIA', 'ENTIDAD', 'MUNICIPIO', 'LOCALIDAD', 'ASENTAMIENTO']),
    'ESTABLECIMIENTO_SALUD_202610.xlsx': ('E', 'horarios reales de las 1,487 unidades (hoja HORARIOS_202610)', 'hoja HORARIOS'),
    '38,333 direcciones.xlsx': ('A', 'domicilios para derechohabientes ficticios',
                                'calle numero_exterior numero_interior colonia codigo_postal ciudad municipio estado'),
    '1,000 diagnosticos.xlsx': ('A', 'texto de diagnósticos (catálogo sintético; v15 no tiene tabla)', 'clave_cie10 descripcion'),
    '1,000 sintomas.xlsx': ('A', 'texto de síntomas y motivos (sintético; v15 no tiene tabla)', 'descripcion gravedad_tipica'),
    'triage_niveles.xlsx': ('A', 'solo el dominio de colores del triage', 'color'),
    'unidad_medica_nivel_1.xlsx': ('X', 'partición de niveles_completos', ''),
    'unidad_medica_nivel_2.xlsx': ('X', 'partición de niveles_completos', ''),
    'unidad_medica_nivel_3.xlsx': ('X', 'partición de niveles_completos', ''),
    '10mil direcciones.xlsx': ('X', 'contenido casi por completo en el de 38,333', ''),
    'matriz_servicios_por_tipo_unidad.xlsx (576)': ('X', 'regla con la que se generó servicio_unidad', ''),
    'matriz_servicios_por_tipo_unidad.xlsx (236)': ('X', 'versión anterior de la matriz; ya no reproduce nada', ''),
    'Catálogo de procedimientos quirúrgicos CIE-9-MC.xlsx': ('Z', 'el modelo v15 no tiene cirugía', ''),
}


# ------------------------------------------------------------------------------------ base de datos
def psql(sql):
    r = subprocess.run(['psql', '-XAtq', '-F', '\t', '-v', 'ON_ERROR_STOP=1', '-c', sql],
                       check=True, capture_output=True, text=True)
    return [linea.split('\t') for linea in r.stdout.splitlines() if linea]


def columnas_de_negocio():
    filas = psql("""
      SELECT n.nspname || '.' || c.relname, a.attname,
             a.attidentity <> '' OR a.attgenerated <> '' OR EXISTS (SELECT 1 FROM pg_attrdef d WHERE d.adrelid = c.oid
                 AND d.adnum = a.attnum AND pg_get_expr(d.adbin, d.adrelid) LIKE 'nextval%'),
             EXISTS (SELECT 1 FROM pg_constraint k WHERE k.conrelid = c.oid AND k.contype = 'p' AND k.conkey = ARRAY[a.attnum])
             AND EXISTS (SELECT 1 FROM pg_constraint k WHERE k.conrelid = c.oid AND k.contype = 'f' AND k.conkey = ARRAY[a.attnum]),
             EXISTS (SELECT 1 FROM pg_constraint k WHERE k.conrelid = c.oid AND k.contype = 'f' AND a.attnum = ANY (k.conkey))
        FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
       WHERE c.relkind = 'r' AND n.nspname NOT IN ('pg_catalog', 'information_schema', 'public')
       ORDER BY 1, a.attnum""")
    por_tabla = collections.defaultdict(list)
    for tabla, col, identidad, heredada, es_fk in filas:
        por_tabla[tabla].append((col, identidad == 't', heredada == 't', es_fk == 't'))
    salida, llaves = {}, set()
    for tabla, cols in por_tabla.items():
        negocio = [c for c in cols if not c[1] and not c[2]]
        if not negocio:                                   # subtipo sin atributos: su llave dice qué filas son
            negocio = [c for c in cols if c[2]]
        salida[tabla] = [c[0] for c in negocio]
        llaves |= {(tabla, c[0]) for c in negocio if c[3]}
    return salida, llaves


# ------------------------------------------------------------------------------------ cotejo con CLUES
def _n(s):
    s = unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', s)


def cotejar_clues():
    """{(tabla, columna): Counter(V/D)} para unidades médicas, comparando lo cargado con CLUES."""
    cargadas = {}
    for tabla in ('organizacion.unidad_medica', 'organizacion.telefono_unidad', 'organizacion.tipo_unidad_medica'):
        with open(os.path.join(RAIZ, 'datos', 'csv_zip', tabla + '.csv'), encoding='utf-8') as f:
            cargadas[tabla] = list(csv.DictReader(f))
    originales = hoja('unidad_medica_niveles_completos.xlsx')
    ficha = {c['CLUES']: c for c in hoja(ARCHIVO_CLUES, 2)}
    par = emparejar(originales)
    clave_tipo = {t['tipo_unidad_medica_id']: t['clave'] for t in cargadas['organizacion.tipo_unidad_medica']}

    def sin_numero(s):
        return 'sn' if _n(s) in ('sn', 'sinnumero') else _n(s)

    def igual(a, b):
        a, b = _n(a), _n(b)
        return bool(a) and bool(b) and (a == b or a in b or b in a)

    pruebas = {
        'tipo_unidad_medica_id': lambda u, c: _n(clave_tipo[u['tipo_unidad_medica_id']]).startswith(_n(c['CLAVE DE TIPOLOGIA']))
                                              or _n(c['CLAVE DE TIPOLOGIA']).startswith(_n(clave_tipo[u['tipo_unidad_medica_id']])),
        'numero_unidad': lambda u, c: u['numero_unidad'].upper() in re.findall(r'\d+[A-Z]?', (c['NOMBRE DE LA UNIDAD'] or '').upper()),
        'nombre': lambda u, c: igual(u['nombre'], c['NOMBRE DE LA UNIDAD']),
        'hora_apertura': lambda u, c: True,               # se cargan directamente de CLUES
        'hora_cierre': lambda u, c: True,
        'calle': lambda u, c: igual(u['calle'], c['VIALIDAD']),
        'numero': lambda u, c: sin_numero(u['numero']) == sin_numero(texto(c['NUMERO EXTERIOR'])),
        'colonia': lambda u, c: igual(u['colonia'], c['ASENTAMIENTO']),
        'codigo_postal': lambda u, c: u['codigo_postal'] == cp(c['CODIGO POSTAL']),
        'ciudad': lambda u, c: igual(u['ciudad'], c['LOCALIDAD']) or igual(u['ciudad'], c['MUNICIPIO']),
        'municipio': lambda u, c: igual(u['municipio'], c['MUNICIPIO']),
        'estado': lambda u, c: igual(u['estado'], c['ENTIDAD']),
    }
    res = collections.defaultdict(collections.Counter)
    for u in cargadas['organizacion.unidad_medica']:
        i = int(u['unidad_medica_id'])
        c = ficha[par[i][0]] if i in par else None
        for col, prueba in pruebas.items():
            if u[col] and not (col == 'numero_unidad' and u[col] == 'S/N'):
                res[('organizacion.unidad_medica', col)]['V' if c and prueba(u, c) else 'D'] += 1
    for t in cargadas['organizacion.telefono_unidad']:
        i = int(t['unidad_medica_id'])
        c = ficha[par[i][0]] if i in par else None
        suyos = {re.sub(r'\D', '', c[k] or '') for k in ('TELEFONO 1 DEL ESTABLECIMIENTO', 'TELEFONO 2 DEL ESTABLECIMIENTO')} if c else set()
        cat = 'V' if re.sub(r'\D', '', t['telefono']) in suyos else 'D'
        res[('organizacion.telefono_unidad', 'telefono')][cat] += 1
        res[('organizacion.telefono_unidad', 'unidad_medica_id')][cat] += 1
    vacios = sum(u['numero_unidad'] == 'S/N' for u in cargadas['organizacion.unidad_medica'])
    res[('organizacion.unidad_medica', 'numero_unidad')]['N'] += vacios
    return res, len(par), len(originales)


def clasificar():
    negocio, llaves = columnas_de_negocio()
    esperado = {(t, c) for t, cols in negocio.items() for c in cols}
    declarado = {(t, c): spec for t, m in ORIGEN.items() for grupo, spec in m.items() for c in grupo.split()}
    if esperado != set(declarado):
        raise SystemExit(f'ORIGEN no coincide con la base.\n sin clasificar: {sorted(esperado - set(declarado))}\n'
                         f' sobran: {sorted(set(declarado) - esperado)}')
    clues, emparejadas, total_unidades = cotejar_clues()
    res = {}
    for (tabla, col), spec in sorted(declarado.items()):
        if spec == 'CLUES':
            res[(tabla, col)] = clues.get((tabla, col), collections.Counter())
            continue
        reglas = spec if isinstance(spec, list) else [spec]
        cuenta, usadas = collections.Counter(), []
        for regla in reglas:
            cat, cond = regla if isinstance(regla, tuple) else (regla, None)
            filtros = [f'{col} IS NOT NULL'] + ([f'({cond})'] if cond else []) + [f'NOT ({c})' for c in usadas]
            n = int(psql(f"SELECT count(*) FROM {tabla} WHERE {' AND '.join(filtros)}")[0][0])
            if cond:
                usadas.append(cond)
            if n:
                cuenta[cat] += n
        res[(tabla, col)] = cuenta
    return negocio, llaves, res, emparejadas, total_unidades


# ------------------------------------------------------------------------------------ medidas
def reparto(columnas, res):
    """Columnas equivalentes por categoría: cada columna vale 1, repartida según el origen de sus valores."""
    total = collections.Counter()
    for k in columnas:
        n = sum(res[k].values())
        if n == 0:
            total['N'] += 1
        else:
            for cat, v in res[k].items():
                total[cat] += v / n
    return total


def pct(parte, todo):
    return f'{100 * parte / todo:.1f} %' if todo else '—'


def suma(c, cats):
    return sum(c[x] for x in cats)


def tabla_md(encabezado, filas):
    return ['| ' + ' | '.join(encabezado) + ' |', '|' + '|'.join('---' for _ in encabezado) + '|'] + \
           ['| ' + ' | '.join(str(x) for x in f) + ' |' for f in filas] + ['']


# ------------------------------------------------------------------------------------ archivos del zip
def revisar_archivos():
    filas_por, encabezados = {}, {}
    with zipfile.ZipFile(ZIP) as z:
        nombres = [n for n in z.namelist() if not n.endswith('/')]
        for n in nombres:
            base = n.split('/')[-1]
            if not base.endswith('.xlsx'):
                continue
            if base.startswith('ESTABLECIMIENTO'):
                filas_por[base], encabezados[base] = '68,026 (horarios)', None
                continue
            hojas = lector_xlsx.read(io.BytesIO(z.read(n)))
            indice = 2 if base == ARCHIVO_CLUES else 0
            datos = hojas[indice][1]
            if base.startswith('matriz'):
                base = f'{base} ({len(datos) - 1})'
            filas_por[base] = f'{len(datos) - 1:,}'
            encabezados[base] = [h for h in datos[0] if h]
    documentos = sorted(n.split('/')[-1] for n in nombres if not n.endswith('.xlsx'))
    if set(filas_por) != set(ARCHIVOS):
        raise SystemExit(f'Archivos sin clasificar: {set(filas_por) ^ set(ARCHIVOS)}')
    return filas_por, encabezados, documentos


def redundancias():
    base = {r['unidad_medica_id']: r for r in hoja('unidad_medica_niveles_completos.xlsx')}
    partes = [r for n in (1, 2, 3) for r in hoja(f'unidad_medica_nivel_{n}.xlsx')]
    iguales = sum(base.get(r['unidad_medica_id']) == r for r in partes)

    def llave(r):
        return tuple(texto(r[k]) for k in ('calle', 'numero_exterior', 'numero_interior', 'colonia', 'codigo_postal'))
    grandes = {llave(r) for r in hoja('38,333 direcciones.xlsx')}
    chicas = hoja('10mil direcciones.xlsx')
    dentro = sum(llave(r) in grandes for r in chicas)

    su = hoja('servicio_unidad.xlsx')
    tipo = {entero(u['unidad_medica_id']): entero(u['tipo_unidad_medica_id']) for u in base.values()}
    reales = {(entero(r['unidad_medica_id']), entero(r['servicio_id']), texto(r['estatus'])) for r in su}
    matrices = {}
    with zipfile.ZipFile(ZIP) as z:
        for n in (x for x in z.namelist() if x.endswith('matriz_servicios_por_tipo_unidad.xlsx')):
            filas = lector_xlsx.read(io.BytesIO(z.read(n)))[0][1]
            regla = collections.defaultdict(list)
            for f in filas[1:]:
                regla[entero(f[0])].append((entero(f[1]), texto(f[2])))
            generadas = {(u, s, e) for u, t in tipo.items() for s, e in regla.get(t, [])}
            matrices[len(filas) - 1] = (len(generadas & reales), len(generadas), len(reales))
    return (iguales, len(partes), len(base)), (dentro, len(chicas)), matrices


# ------------------------------------------------------------------------------------ documento
def documento():
    negocio, llaves, res, emparejadas, total_unidades = clasificar()
    todas = list(res)
    total = reparto(todas, res)
    n_col = len(todas)
    celdas = collections.Counter()
    for c in res.values():
        celdas.update(c)
    n_celdas = sum(celdas.values())
    filas_tabla = {t: int(psql(f'SELECT count(*) FROM {t}')[0][0]) for t in negocio}

    def estado_tabla(t):
        c = reparto([(t, col) for col in negocio[t]], res)
        if suma(c, DEL_ZIP) == 0:
            return 'inventada'
        return 'zip completa' if suma(c, 'IM') == 0 else 'zip con huecos'
    estados = collections.Counter(estado_tabla(t) for t in negocio)
    del_zip = [t for t in negocio if estado_tabla(t) != 'inventada']
    con_real = [t for t in negocio if suma(reparto([(t, c) for c in negocio[t]], res), REAL) > 0]
    cat_t = [t for t in negocio if t in CATALOGOS]
    op_t = [t for t in negocio if t not in CATALOGOS]
    col_cat = reparto([k for k in todas if k[0] in CATALOGOS], res)
    n_cat = sum(1 for k in todas if k[0] in CATALOGOS)
    col_op = reparto([k for k in todas if k[0] not in CATALOGOS], res)
    n_op = n_col - n_cat
    fk = reparto(sorted(llaves), res)

    filas_por, encabezados, documentos = revisar_archivos()
    uso = collections.Counter(v[0] for v in ARCHIVOS.values())
    n_arch = len(ARCHIVOS)
    (niv_ig, niv_n, niv_base), (dir_in, dir_n), matrices = redundancias()

    o = ['# Datos reales vs. datos inventados', '',
         '> Documento generado por `datos/calcular_cobertura.py` a partir de la base instalada y del zip',
         '> `csv-20261201T222837Z-1-001.zip`. Ningún porcentaje está estimado a mano.', '',
         '## 1. Respuesta corta', '']
    o += tabla_md(['¿Qué tan útil es el zip frente a lo que pide el modelo?', 'Resultado'], [
        ['**Columnas de negocio que el zip llena** (real + sintético)', f'**{pct(suma(total, DEL_ZIP), n_col)}** de {n_col}'],
        ['Columnas de negocio con **dato real** (verificado, declarado o derivado)', f'**{pct(suma(total, REAL), n_col)}**'],
        ['Columnas que el zip trae pero **no son reales**', pct(total['S'], n_col)],
        ['Columnas que **hubo que inventar o quedan vacías**', f'**{pct(suma(total, INVENTAR), n_col)}**'],
        ['Tablas que reciben datos del zip', f'{len(del_zip)} de {len(negocio)} (**{pct(len(del_zip), len(negocio))}**)'],
        ['Tablas con al menos un dato real', f'{len(con_real)} de {len(negocio)} ({pct(len(con_real), len(negocio))})'],
        ['Tablas de **catálogo / infraestructura** cubiertas', f'{sum(t in del_zip for t in cat_t)} de {len(cat_t)} (**{pct(sum(t in del_zip for t in cat_t), len(cat_t))}**)'],
        ['Tablas de **operación diaria** cubiertas', f'{sum(t in del_zip for t in op_t)} de {len(op_t)} (**{pct(sum(t in del_zip for t in op_t), len(op_t))}**)'],
        ['Relaciones (columnas FK) que el zip ya trae', pct(suma(fk, DEL_ZIP), len(llaves))],
        ['Hojas de cálculo del zip que aportan datos a la base', f'{uso["C"] + uso["E"]} de {n_arch} ({pct(uso["C"] + uso["E"], n_arch)})'],
        ['Hojas de cálculo aprovechadas de algún modo (incluye insumos auxiliares)', f'{uso["C"] + uso["E"] + uso["A"]} de {n_arch} ({pct(uso["C"] + uso["E"] + uso["A"], n_arch)})'],
    ])
    o += ['**En una frase:** el zip resuelve bien los **catálogos** (estructura del IMSS, unidades, laboratorio, '
          'medicamentos, modalidades) y **no trae nada de la operación** (personas, citas, notas, recetas, resultados, '
          'hospitalización, incapacidades). Eso último se inventó completo.', '',
          '## 2. Cómo se midió', '',
          f'- Universo: **{n_col} columnas de negocio** en {len(negocio)} tablas. Se excluyen los identificadores artificiales '
          'y los atributos derivados (IMC, fecha fin, edad…), porque no se capturan.',
          '- *Columnas*: cada columna vale 1 y se reparte según el origen de sus valores no nulos. Es la medida de '
          '**cuánto de lo que hay que conseguir** resuelve el zip.',
          '- *Valores*: cuenta de celdas cargadas. Depende del volumen que se decidió generar, así que solo sirve de referencia.', '']
    o += tabla_md(['', 'Origen', 'Significado', 'Columnas', '% columnas', 'Valores cargados', '% valores'],
                  [[e, n, d, f'{total[k]:.1f}', pct(total[k], n_col), f'{celdas[k]:,}' if k != 'N' else '0',
                    pct(celdas[k], n_celdas) if k != 'N' else '—'] for k, (e, n, d) in CATEGORIAS.items()])
    o += tabla_md(['Grupo', 'Tablas', 'Columnas', '🟢🟩🔵 real', '🟡 sintético zip', '🟠🔴⚪ inventar / vacío'], [
        ['Catálogo / infraestructura', len(cat_t), n_cat, pct(suma(col_cat, REAL), n_cat), pct(col_cat['S'], n_cat), pct(suma(col_cat, INVENTAR), n_cat)],
        ['Operación diaria', len(op_t), n_op, pct(suma(col_op, REAL), n_op), pct(col_op['S'], n_op), pct(suma(col_op, INVENTAR), n_op)]])

    o += ['## 3. Por módulo', '']
    filas = []
    for esquema, titulo in MODULOS.items():
        ts = [t for t in negocio if t.startswith(esquema + '.')]
        ks = [k for k in todas if k[0] in ts]
        c = reparto(ks, res)
        filas.append([titulo, f'{sum(t in del_zip for t in ts)}/{len(ts)}', len(ks), pct(suma(c, REAL), len(ks)),
                      pct(c['S'], len(ks)), pct(suma(c, INVENTAR), len(ks))])
    filas.sort(key=lambda f: -float(f[3].split()[0]))
    o += tabla_md(['Módulo', 'Tablas con datos del zip', 'Columnas', 'Real', 'Sintético zip', 'Inventar / vacío'], filas)

    o += ['## 4. Qué datos puedes sacar (reales)', '',
          'Tablas cargadas desde el zip. La columna «Detalle» dice qué columnas **no** son reales.', '']
    filas = []
    for t in sorted(del_zip, key=lambda t: list(MODULOS).index(t.split('.')[0])):
        c = reparto([(t, col) for col in negocio[t]], res)
        n = len(negocio[t])
        malas = collections.defaultdict(list)
        for col in negocio[t]:
            cnt = res[(t, col)]
            if not cnt:
                malas['⚪'].append(col)
            for k in 'SMI':
                if cnt[k]:
                    malas[CATEGORIAS[k][0]].append(col)
        detalle = '; '.join(f'{e} {", ".join(v)}' for e, v in malas.items()) or 'todo real'
        filas.append([f'`{t}`', f'{filas_tabla[t]:,}', pct(suma(c, REAL), n), detalle])
    o += tabla_md(['Tabla', 'Filas', '% columnas reales', 'Detalle'], filas)

    o += ['### 4.1 Cotejo de las unidades médicas contra CLUES', '',
          f'{emparejadas:,} de {total_unidades:,} unidades se emparejaron con su registro CLUES (código postal como llave de '
          'búsqueda; nombre, número, calle y teléfono como puntaje). Coincidencia por columna:', '']
    filas = []
    for (t, col), c in res.items():
        if t.startswith('organizacion.unidad_medica') and (c['V'] or c['D']):
            filas.append([f'`{t.split(".")[1]}.{col}`', f'{c["V"]:,}', f'{c["D"]:,}', pct(c['V'], c['V'] + c['D'])])
    o += tabla_md(['Columna', 'Coincide', 'No coincide (queda como «según el zip»)', '% verificado'], filas)
    o += ['La comparación de texto ignora acentos, mayúsculas y signos; una diferencia no implica error, solo que no se pudo '
          'confirmar automáticamente. Las horas se **cargan desde CLUES**: las del archivo de unidades eran una regla fija.', '']

    o += ['## 5. Qué datos hay que inventar', '',
          'Ya están generados (ficticios, semilla fija) en `sql/21_carga_datos_inventados.sql`. La última columna dice qué haría '
          'falta para sustituirlos por reales.', '']
    reemplazo = [
        ('Consultorios, camas, farmacias y existencias', 'organizacion.consultorio, hospitalizacion.cama, farmacia.farmacia, farmacia.almacena',
         'Levantamiento en una unidad concreta; no son datos personales, **sí se podrían capturar reales**.'),
        ('Catálogos chicos faltantes', 'incapacidad.tipo_incapacidad, expediente.tipo_nota',
         'Capturar a mano desde el formato oficial en blanco (pocas filas). **Prioridad alta, costo mínimo.**'),
        ('Personas', 'personal.empleado, personal.telefono_empleado, derechohabiencia.derechohabiente, derechohabiencia.telefono_derechohabiente, derechohabiencia.asegurado, derechohabiencia.beneficiario, derechohabiencia.registro_beneficiario, derechohabiencia.adscripcion, afiliacion.afiliacion',
         'Datos personales: **deben seguir siendo ficticios**.'),
        ('Atención médica', 'consulta.cita, consulta.urgencia, consulta.triage, farmacia.receta, farmacia.detalle_receta',
         'Datos clínicos de personas: ficticios.'),
        ('Laboratorio (operación)', 'laboratorio.solicitud_estudio, laboratorio.detalle_solicitud, laboratorio.detalle_laboratorio, laboratorio.detalle_gabinete, laboratorio.resultado',
         'Ficticios; los estudios y rangos de referencia sí vienen del zip.'),
        ('Expediente', 'expediente.expediente, expediente.alergia_expediente, expediente.padecimiento_expediente, expediente.nota_medica, expediente.nota_consulta, expediente.nota_urgencia',
         'Ficticios. Un catálogo CIE-10 oficial mejoraría los diagnósticos.'),
        ('Hospitalización e incapacidades', 'hospitalizacion.ingreso, hospitalizacion.asigna, hospitalizacion.medico_trata, hospitalizacion.egreso, incapacidad.incapacidad, incapacidad.cubre_empleo',
         'Ficticios.'),
    ]
    inventadas = {t for t in negocio if estado_tabla(t) == 'inventada'}
    listadas = {t for _, ts, _ in reemplazo for t in ts.split(', ')}
    if inventadas != listadas:
        raise SystemExit(f'Sección 5 desactualizada: {inventadas ^ listadas}')
    o += tabla_md(['Grupo', 'Tablas (filas generadas)', 'Cómo volverlo real'],
                  [[g, ', '.join(f'`{t.split(".")[1]}` ({filas_tabla[t]:,})' for t in ts.split(', ')), como]
                   for g, ts, como in reemplazo])
    huecos = [(t, col) for (t, col), c in res.items() if estado_tabla(t) == 'zip con huecos' and (c['I'] or c['M'] or not c)]
    o += ['### 5.1 Huecos dentro de tablas que sí vienen del zip', '']
    notas = {
        ('organizacion.area_medica', 'categoria'): 'Clasificación nuestra de las 50 áreas. **Revisar.**',
        ('organizacion.unidad_medica', 'numero_unidad'): 'Sin número en el zip ni en CLUES: se cargó «S/N».',
        ('organizacion.area_medica', 'admite_camas'): 'Supuesto nuestro: qué áreas pueden tener camas. **Revisar.**',
        ('organizacion.area_unidad', 'piso_ala'): 'Solo en las unidades con actividad simulada.',
        ('organizacion.umae', 'director'): 'El zip lo trae vacío en las 25; no se inventaron nombres.',
        ('afiliacion.registro_patronal', 'numero_registro'): 'Un valor (fila 1) sustituido por uno ficticio para no publicarlo.',
        ('afiliacion.registro_patronal', 'fraccion'): 'Inventada.',
        ('afiliacion.registro_patronal', 'clase'): 'Inventada.',
        ('afiliacion.registro_patronal', 'prima'): 'Valor de referencia por clase; asignación inventada.',
        ('afiliacion.registro_patronal', 'estado'): 'Inventado.',
        ('incapacidad.ramo_seguro', 'descripcion'): 'Redactada por nosotros.',
    }
    o += tabla_md(['Columna', 'Nota'], [[f'`{t}.{c}`', notas.get((t, c), 'Pendiente.')] for t, c in huecos])
    vacias = [f'`{t}.{c}`' for (t, c), v in res.items() if not v]
    o += [f'Columnas totalmente vacías en la base: {", ".join(vacias) or "ninguna"}.', '']
    sin_tel = int(psql('SELECT count(*) FROM organizacion.unidad_medica u WHERE NOT EXISTS (SELECT 1 FROM organizacion.telefono_unidad t WHERE t.unidad_medica_id = u.unidad_medica_id)')[0][0])
    sin_num = int(psql("SELECT count(*) FROM organizacion.unidad_medica WHERE numero_unidad = 'S/N'")[0][0])
    o += [f'Además: **{sin_tel}** unidades siguen sin teléfono (en CLUES solo aparece relleno, no un número) y **{sin_num}** sin número '
          'de unidad (su nombre oficial no trae uno; quedan como «S/N»). Los datos recortados o transformados para caber en v15 '
          'están en `datos/ajustes_zip.csv`.', '']

    o += ['## 6. Utilidad del zip, archivo por archivo', '',
          f'El zip trae **{n_arch} hojas de cálculo** y {len(documentos)} documentos.', '']
    o += tabla_md(['Uso', 'Archivos', '%'], [[USOS[k], uso[k], pct(uso[k], n_arch)] for k in USOS])
    filas = []
    for nombre, (u, destino, usadas) in sorted(ARCHIVOS.items(), key=lambda a: (list(USOS).index(a[1][0]), a[0].lower())):
        cab = encabezados[nombre]
        if cab is None:
            aprovecha = 'hoja de horarios (1 de 3 hojas)'
        else:
            n = len(cab) if usadas is None else len(usadas if isinstance(usadas, list) else usadas.split())
            aprovecha = f'{n}/{len(cab)} ({pct(n, len(cab))})'
        filas.append([nombre, filas_por[nombre], USOS[u], aprovecha, destino])
    o += tabla_md(['Archivo', 'Filas', 'Uso', 'Columnas aprovechadas', 'Destino / motivo'], filas)
    o += ['Comprobaciones de redundancia:', '',
          f'- `unidad_medica_nivel_1/2/3`: {niv_ig:,} de {niv_n:,} filas son idénticas a las de `niveles_completos` ({niv_base:,}).',
          f'- `10mil direcciones`: {dir_in:,} de {dir_n:,} ({pct(dir_in, dir_n)}) ya están en el de 38,333 (misma calle, números, colonia y CP).']
    for n, (comunes, generadas, reales) in sorted(matrices.items(), reverse=True):
        o.append(f'- Matriz de {n} reglas: genera {generadas:,} asignaciones, de las que {comunes:,} coinciden con las {reales:,} de `servicio_unidad` '
                 f'({pct(comunes, reales)}).' + (' Por eso `area_unidad` se marca **sintética**.' if comunes == reales else ''))
    o += ['', f'Documentos ({len(documentos)}): son notas de armado y respaldo de fuentes, no datos para cargar: ' + ', '.join(f'`{d}`' for d in documentos) + '.', '',
          'El zip se armó contra el **E-R v7**; `datos/preparar_datos_zip.py` lo adapta al relacional v15.', '',
          '## 7. Advertencias antes de presentar los datos como reales', '',
          '1. `area_unidad` (qué servicios tiene cada unidad) **no es un dato del IMSS**: es una regla por tipo de unidad.',
          '2. De los 500 patrones, 460 son empresas inventadas; RFC, teléfonos, domicilios y los registros patronales no son verificables, tampoco para las 40 instituciones educativas.',
          '3. Nombres de directores, teléfonos de OOAD y subdelegación, medicamentos, estudios y rangos de referencia son «reales según el zip»: conviene cotejar una muestra antes de la entrega.',
          '4. Síntomas y diagnósticos salen de catálogos que el propio zip clasifica como sintéticos.',
          '5. Todo lo personal es ficticio y está marcado para reconocerlo: CURP con entidad `XX`, NSS que inicia en `00`, matrículas `F…`, folios `FIC-…`, teléfonos `000…` (10 dígitos), cédulas `00…`.',
          '6. El modelo v15 no liga la unidad médica con su subdelegación; ese dato del zip solo se usó para saber su OOAD.', '',
          '## Anexo. Origen columna por columna', '']
    for esquema, titulo in MODULOS.items():
        o += [f'### {titulo}', '']
        filas = []
        for t in (t for t in negocio if t.startswith(esquema + '.')):
            for col in negocio[t]:
                c = res[(t, col)]
                n = sum(c.values())
                if not n:
                    origen = '⚪ Sin dato'
                else:
                    origen = ' + '.join(f'{CATEGORIAS[k][0]} {CATEGORIAS[k][1]}' + (f' {pct(v, n)}' if len(c) > 1 else '')
                                        for k, v in sorted(c.items(), key=lambda x: -x[1]))
                filas.append([f'`{t.split(".")[1]}.{col}`', f'{n:,}', origen])
        o += tabla_md(['Columna', 'Valores', 'Origen'], filas)
    with open(os.path.join(RAIZ, '02_DATOS_REALES_VS_INVENTADOS.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(o))
    print('\n'.join(o[:o.index('## 4. Qué datos puedes sacar (reales)')]))
    print({k: round(v, 1) for k, v in total.items()}, n_col, len(llaves), estados)


if __name__ == '__main__':
    documento()
