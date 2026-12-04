#!/usr/bin/env python3
"""Convierte los catálogos oficiales para v15 (Catalogos_BD_IMSS_v15-*.zip, carpeta 01_carga_directa_postgresql)
en los CSV y el script de carga del modelo IMSS_relacional_v15.drawio.

El zip ya trae una hoja por tabla, con las columnas de v15. Aquí solo se:
  · restaura lo que Excel alteró: códigos postales sin el cero inicial (1645 -> 01645) y teléfonos guardados como
    número en notación científica (4.499139022E9 -> 4499139022);
  · reparten las columnas que v15 modela aparte: el teléfono de OOAD, unidad médica y subdelegación va a su tabla
    multivaluada (telefono_ooad, telefono_unidad, telefono_subdelegacion) y el correo del patrón a contacto_patron;
  · sustituye el número del registro patronal reservado (posible dato tomado de un documento real).
Cada dato que cambia (no los formatos de Excel) queda en datos/ajustes_zip.csv.

Salida: datos/csv_zip/*.csv y sql/20_carga_datos_zip.sql
Uso:    python3 datos/preparar_datos_zip.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import Ajustes, Carga, cp, digitos, entero, hoja, lista, ruta_zip, texto  # noqa: E402

# Registros patronales cuyo número se sustituye por uno ficticio (el zip trae uno que parece tomado de un documento real)
REGISTROS_RESERVADOS = {1}
DOMICILIO = ['calle', 'numero', 'colonia', 'codigo_postal', 'ciudad', 'municipio', 'estado']


def hora(v):
    """'08:00:00' tal cual; si Excel la guardó como fracción de día, se convierte."""
    s = texto(v)
    if s is None or ':' in s:
        return s
    minutos = min(round(float(s) * 1440), 1439)
    return f'{minutos // 60:02d}:{minutos % 60:02d}:00'


def booleano(v):
    return {'1': True, '0': False, 'true': True, 'false': False}[texto(v).lower()]


def decimal(v):
    s = texto(v)
    return None if s is None else s


def main():
    print(f'  zip: {os.path.basename(ruta_zip())}')
    c = Carga('csv_zip')
    a = Ajustes()

    def h(nombre):
        return hoja(nombre, carpeta='01_carga_directa_postgresql')

    def domicilio(tabla, id_, r):
        return (a.recortar(f'{tabla}.calle', id_, r['calle'], 120), a.recortar(f'{tabla}.numero', id_, r['numero'], 10) or 'S/N',
                a.recortar(f'{tabla}.colonia', id_, r['colonia'], 80), cp(r['codigo_postal']),
                a.recortar(f'{tabla}.ciudad', id_, r['ciudad'], 80), texto(r['municipio']), texto(r['estado']))

    # ---------------------------------------------------------------- organización
    c.tabla('organizacion.organo_desconcentrado', ['organo_id', 'nombre'],
            [(entero(r['organo_id']), texto(r['nombre'])) for r in h('01_organo_desconcentrado.xlsx')])
    c.tabla('organizacion.tipo_unidad_medica', ['tipo_unidad_medica_id', 'clave', 'nombre', 'nivel_atencion'],
            [(entero(r['tipo_unidad_medica_id']), texto(r['clave']), texto(r['nombre']), entero(r['nivel_atencion']))
             for r in h('02_tipo_unidad_medica.xlsx')])
    c.tabla('organizacion.area_medica', ['area_medica_id', 'nombre', 'descripcion', 'categoria', 'admite_camas'],
            [(entero(r['area_medica_id']), texto(r['nombre']), texto(r['descripcion']), texto(r['categoria']),
              booleano(r['admite_camas'])) for r in h('03_area_medica.xlsx')])
    umae = h('14_umae.xlsx')
    c.tabla('organizacion.umae', ['organo_id', 'nombre', 'director', 'telefono', 'especialidad_principal', *DOMICILIO],
            [(entero(r['organo_id']), texto(r['nombre']), texto(r['director']),
              a.telefono('umae.telefono', entero(r['organo_id']), r['telefono']),
              a.recortar('umae.especialidad_principal', entero(r['organo_id']), r['especialidad_principal'], 80),
              *domicilio('umae', entero(r['organo_id']), r)) for r in umae])
    ooad = h('15_ooad.xlsx')
    c.tabla('organizacion.ooad', ['organo_id', 'nombre', 'nombre_director', 'estado_ubicacion'],
            [(entero(r['organo_id']), texto(r['nombre']), texto(r['nombre_director']), texto(r['estado_ubicacion']))
             for r in ooad])
    c.tabla('organizacion.telefono_ooad', ['organo_id', 'telefono'],
            [(entero(r['organo_id']), t) for r in ooad
             for t in a.telefonos('telefono_ooad.telefono', entero(r['organo_id']), r['telefono'])])
    subs = h('18_subdelegacion.xlsx')
    c.tabla('organizacion.subdelegacion', ['subdelegacion_id', 'ooad_id', 'nombre', 'municipio'],
            [(entero(r['subdelegacion_id']), entero(r['ooad_id']), texto(r['nombre']), texto(r['municipio'])) for r in subs])
    c.tabla('organizacion.telefono_subdelegacion', ['subdelegacion_id', 'telefono'],
            [(entero(r['subdelegacion_id']), t) for r in subs
             for t in a.telefonos('telefono_subdelegacion.telefono', entero(r['subdelegacion_id']), r['telefono'])])
    unidades = h('16_unidad_medica.xlsx')
    c.tabla('organizacion.unidad_medica',
            ['unidad_medica_id', 'tipo_unidad_medica_id', 'organo_id', 'numero_unidad', 'nombre', 'hora_apertura',
             'hora_cierre', *DOMICILIO],
            [(entero(u['unidad_medica_id']), entero(u['tipo_unidad_medica_id']), entero(u['organo_id']),
              texto(u['numero_unidad']), a.recortar('unidad_medica.nombre', entero(u['unidad_medica_id']), u['nombre'], 120),
              hora(u['hora_apertura']), hora(u['hora_cierre']), *domicilio('unidad_medica', entero(u['unidad_medica_id']), u))
             for u in unidades])
    c.tabla('organizacion.telefono_unidad', ['unidad_medica_id', 'telefono'],
            [(entero(u['unidad_medica_id']), t) for u in unidades
             for t in a.telefonos('telefono_unidad.telefono', entero(u['unidad_medica_id']), u['telefono'])])
    c.tabla('organizacion.area_unidad', ['area_unidad_id', 'unidad_medica_id', 'area_medica_id', 'piso_ala', 'estatus'],
            [(entero(r['area_unidad_id']), entero(r['unidad_medica_id']), entero(r['area_medica_id']), texto(r['piso_ala']),
              texto(r['estatus'])) for r in h('19_area_unidad.xlsx')])

    # ---------------------------------------------------------------- personal, derechohabiencia, afiliación
    c.tabla('personal.especialidad', ['especialidad_id', 'nombre'],
            [(entero(r['especialidad_id']), texto(r['nombre'])) for r in h('10_especialidad.xlsx')])
    c.tabla('derechohabiencia.parentesco', ['parentesco_id', 'clave', 'parentesco'],
            [(entero(r['parentesco_id']), texto(r['clave']), a.recortar('parentesco.parentesco', entero(r['parentesco_id']), r['parentesco'], 40))
             for r in h('08_parentesco.xlsx')])
    patrones = h('06_patron.xlsx')
    c.tabla('afiliacion.patron', ['patron_id', 'rfc', 'razon_social', *DOMICILIO, 'telefono'],
            [(entero(r['patron_id']), texto(r['rfc']), a.recortar('patron.razon_social', entero(r['patron_id']), r['razon_social'], 150),
              *domicilio('patron', entero(r['patron_id']), r), a.telefono('patron.telefono', entero(r['patron_id']), r['telefono']))
             for r in patrones])
    # v15 no tiene correo: es un contacto del patrón (atributo multivaluado)
    c.tabla('afiliacion.contacto_patron', ['patron_id', 'contacto'],
            [(entero(r['patron_id']), x) for r in patrones for x in lista(r['correo_electronico'])])

    def registro(r):
        i = entero(r['registro_patronal_id'])
        numero = texto(r['numero_registro'])
        if i in REGISTROS_RESERVADOS:
            a.anotar('registro_patronal.numero_registro', i, '(reservado)', f'{i:011d}',
                     'se sustituye por uno ficticio: parece tomado de un documento real')
            numero = f'{i:011d}'
        return (i, entero(r['patron_id']), entero(r['subdelegacion_id']), numero, entero(r['clase']),
                digitos(r['fraccion']).zfill(3), decimal(r['prima']), texto(r['estado']))

    c.tabla('afiliacion.registro_patronal',
            ['registro_patronal_id', 'patron_id', 'subdelegacion_id', 'numero_registro', 'clase', 'fraccion', 'prima', 'estado'],
            [registro(r) for r in h('21_registro_patronal.xlsx')])
    c.tabla('afiliacion.modalidad', ['modalidad_id', 'clave', 'regimen', 'descripcion', 'permite_beneficiarios'],
            [(entero(r['modalidad_id']), texto(r['clave']), texto(r['regimen']).lower(), texto(r['descripcion']),
              booleano(r['permite_beneficiarios'])) for r in h('07_modalidad.xlsx')])

    # ---------------------------------------------------------------- farmacia, laboratorio, expediente, incapacidad
    c.tabla('farmacia.medicamento', ['medicamento_id', 'nombre', 'presentacion', 'via_administracion'],
            [(entero(r['medicamento_id']), texto(r['nombre']), texto(r['presentacion']), texto(r['via_administracion']))
             for r in h('09_medicamento.xlsx')])
    c.tabla('laboratorio.estudio', ['estudio_id', 'area_medica_id', 'nombre', 'tipo', 'indicaciones'],
            [(entero(r['estudio_id']), entero(r['area_medica_id']), texto(r['nombre']), texto(r['tipo']), texto(r['indicaciones']))
             for r in h('17_estudio.xlsx')])
    c.tabla('laboratorio.parametro', ['parametro_id', 'nombre', 'unidad_medida', 'valor_ref_min', 'valor_ref_max', 'valor_ref_texto'],
            [(entero(r['parametro_id']), texto(r['nombre']), texto(r['unidad_medida']), decimal(r['valor_ref_min']),
              decimal(r['valor_ref_max']), texto(r['valor_ref_texto'])) for r in h('05_parametro.xlsx')])
    c.tabla('laboratorio.bloque', ['bloque_id', 'nombre'],
            [(entero(r['bloque_id']), texto(r['nombre'])) for r in h('04_bloque.xlsx')])
    c.tabla('laboratorio.detalle_estudio', ['detalle_estudio_id', 'estudio_id', 'parametro_id', 'bloque_id'],
            [(entero(r['detalle_estudio_id']), entero(r['estudio_id']), entero(r['parametro_id']), entero(r['bloque_id']))
             for r in h('20_detalle_estudio.xlsx')])
    c.tabla('expediente.tipo_nota', ['tipo_nota_id', 'nombre', 'contexto'],
            [(entero(r['tipo_nota_id']), texto(r['nombre']), texto(r['contexto'])) for r in h('11_tipo_nota.xlsx')])
    c.tabla('incapacidad.ramo_seguro', ['ramo_seguro_id', 'clave', 'nombre', 'descripcion'],
            [(entero(r['ramo_seguro_id']), texto(r['clave']), texto(r['nombre']), texto(r['descripcion']))
             for r in h('12_ramo_seguro.xlsx')])
    c.tabla('incapacidad.tipo_incapacidad', ['tipo_incapacidad_id', 'clave', 'nombre', 'descripcion'],
            [(entero(r['tipo_incapacidad_id']), texto(r['clave']), texto(r['nombre']), texto(r['descripcion']))
             for r in h('13_tipo_incapacidad.xlsx')])

    c.escribir('sql/20_carga_datos_zip.sql', 'Carga de los catálogos oficiales (zip Catalogos_BD_IMSS_v15)', [
        ('organizacion.organo_desconcentrado', 'organo_id'), ('organizacion.subdelegacion', 'subdelegacion_id'),
        ('organizacion.tipo_unidad_medica', 'tipo_unidad_medica_id'),
        ('organizacion.unidad_medica', 'unidad_medica_id'), ('organizacion.area_medica', 'area_medica_id'),
        ('organizacion.area_unidad', 'area_unidad_id'), ('personal.especialidad', 'especialidad_id'),
        ('derechohabiencia.parentesco', 'parentesco_id'), ('afiliacion.patron', 'patron_id'),
        ('afiliacion.registro_patronal', 'registro_patronal_id'), ('afiliacion.modalidad', 'modalidad_id'),
        ('farmacia.medicamento', 'medicamento_id'), ('laboratorio.estudio', 'estudio_id'),
        ('laboratorio.parametro', 'parametro_id'), ('laboratorio.bloque', 'bloque_id'),
        ('laboratorio.detalle_estudio', 'detalle_estudio_id'), ('expediente.tipo_nota', 'tipo_nota_id'),
        ('incapacidad.ramo_seguro', 'ramo_seguro_id'), ('incapacidad.tipo_incapacidad', 'tipo_incapacidad_id'),
    ])
    a.escribir()


if __name__ == '__main__':
    main()
