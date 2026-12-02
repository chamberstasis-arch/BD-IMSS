#!/usr/bin/env python3
"""Convierte los catálogos del zip (armados contra E-R v7) al relacional de E-R v13.

Salida: datos/csv_zip/*.csv y sql/20_carga_datos_zip.sql
Uso:    python3 datos/preparar_datos_zip.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import Carga, cp, entero, hoja, lista, texto  # noqa: E402
from clues import horarios, numeros_de_unidad  # noqa: E402

# --- Decisiones que NO vienen en el zip (ver 02_DATOS_REALES_VS_INVENTADOS.md) ---
AREAS_CON_CAMAS = {9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 27, 30, 31,
                   35, 36, 37, 38, 40, 43, 44}                       # área_medica_id
AREA_DE_ESTUDIO = {'Imagenología y Radiodiagnóstico': 46, 'Anatomía Patológica': 47,
                   'Gabinete de Cardiología': 18, 'Gabinete de Neumología': 26}
AREA_LABORATORIO = 45                                                # resto de áreas de estudio
AREAS_GABINETE = {'Imagenología y Radiodiagnóstico', 'Gabinete de Cardiología', 'Gabinete de Neumología'}
CLAVE_RAMO = {'Enfermedad General': 'EG', 'Riesgo de Trabajo': 'RT', 'Maternidad': 'MAT'}
# Registros patronales cuyo número se sustituye por uno ficticio (posible dato tomado de un documento real)
REGISTROS_RESERVADOS = {1}


def hora(fraccion):
    """Excel guarda la hora como fracción de día."""
    if fraccion in (None, ''):
        return None
    minutos = min(round(float(fraccion) * 1440), 1439)
    return f'{minutos // 60:02d}:{minutos % 60:02d}'


def main():
    c = Carga('csv_zip')

    ooad = hoja('ooad.xlsx')
    umae = hoja('umae.xlsx')
    base_umae = max(entero(r['ooad_id']) for r in ooad)              # organo_id de UMAE = base + umae_id
    subs = hoja('subdelegacion.xlsx')
    tipos = hoja('tipo_unidad_medica.xlsx')
    unidades = hoja('unidad_medica_niveles_completos.xlsx')
    servicios = hoja('servicio.xlsx')
    servicio_unidad = hoja('servicio_unidad.xlsx')

    c.tabla('organizacion.organo_desconcentrado', ['organo_id', 'nombre'],
            [(entero(r['ooad_id']), texto(r['nombre'])) for r in ooad] +
            [(base_umae + entero(r['umae_id']), texto(r['nombre'])) for r in umae])
    c.tabla('organizacion.ooad', ['organo_id', 'ooad_id', 'estado_ubicacion', 'nombre_director'],
            [(entero(r['ooad_id']), entero(r['ooad_id']), texto(r['estado_ubicacion']),
              texto(r['nombre_director'])) for r in ooad])
    c.tabla('organizacion.ooad_telefono', ['ooad_id', 'telefono'],
            [(entero(r['ooad_id']), t) for r in ooad for t in lista(r['telefono'])])
    c.tabla('organizacion.umae',
            ['organo_id', 'umae_id', 'especialidad_principal', 'director', 'telefono', 'calle', 'numero',
             'colonia', 'codigo_postal', 'ciudad', 'municipio', 'estado'],
            [(base_umae + entero(r['umae_id']), entero(r['umae_id']), texto(r['especialidad_principal']),
              texto(r['director']), texto(r['telefono']), texto(r['calle']), texto(r['numero']),
              texto(r['colonia']), cp(r['codigo_postal']), texto(r['ciudad']), texto(r['municipio']),
              texto(r['estado'])) for r in umae])
    c.tabla('organizacion.subdelegacion', ['subdelegacion_id', 'ooad_id', 'nombre', 'municipio'],
            [(entero(r['subdelegacion_id']), entero(r['ooad_id']), texto(r['nombre']), texto(r['municipio']))
             for r in subs])
    c.tabla('organizacion.subdelegacion_telefono', ['subdelegacion_id', 'telefono'],
            [(entero(r['subdelegacion_id']), t) for r in subs for t in lista(r['telefono'])])
    c.tabla('organizacion.tipo_unidad_medica', ['tipo_unidad_medica_id', 'clave', 'nombre', 'nivel_atencion'],
            [(entero(r['tipo_unidad_medica_id']), texto(r['clave']), texto(r['nombre']),
              entero(r['nivel_atencion'])) for r in tipos])

    ooad_de_sub = {entero(r['subdelegacion_id']): entero(r['ooad_id']) for r in subs}

    def organo(u):
        # v13: la unidad depende de un Órgano (OOAD o UMAE); la subdelegación solo sirve para llegar a la OOAD
        if entero(u['umae_id']):
            return base_umae + entero(u['umae_id'])
        return ooad_de_sub[entero(u['subdelegacion_id'])]

    reales = horarios(unidades)                                      # horarios registrados en CLUES
    distintos = sum(1 for u in unidades if entero(u['unidad_medica_id']) in reales
                    and reales[entero(u['unidad_medica_id'])] != (hora(u['hora_apertura']), hora(u['hora_cierre'])))
    print(f'  horarios reales de CLUES: {len(reales)} de {len(unidades)} unidades; {distintos} difieren del zip')

    def horario(u):
        return reales.get(entero(u['unidad_medica_id']), (hora(u['hora_apertura']), hora(u['hora_cierre'])))

    num_clues = numeros_de_unidad(unidades)
    print(f'  número de unidad completado desde el nombre oficial en CLUES: {len(num_clues)}')

    c.tabla('organizacion.unidad_medica',
            ['unidad_medica_id', 'tipo_unidad_medica_id', 'organo_id', 'numero_unidad', 'nombre',
             'hora_apertura', 'hora_cierre', 'calle', 'numero', 'colonia', 'codigo_postal', 'ciudad',
             'municipio', 'estado'],
            [(entero(u['unidad_medica_id']), entero(u['tipo_unidad_medica_id']), organo(u),
              texto(u['numero_unidad']) or num_clues.get(entero(u['unidad_medica_id'])), texto(u['nombre']),
              *horario(u),
              texto(u['calle']), texto(u['numero']), texto(u['colonia']), cp(u['codigo_postal']),
              texto(u['ciudad']), texto(u['municipio']), texto(u['estado'])) for u in unidades])
    c.tabla('organizacion.unidad_medica_telefono', ['unidad_medica_id', 'telefono'],
            [(entero(u['unidad_medica_id']), t) for u in unidades for t in lista(u['telefono'])])
    c.tabla('organizacion.area_medica', ['area_medica_id', 'nombre', 'descripcion', 'admite_camas'],
            [(entero(r['servicio_id']), texto(r['nombre']), texto(r['descripcion']),
              entero(r['servicio_id']) in AREAS_CON_CAMAS) for r in servicios])
    c.tabla('organizacion.area_unidad', ['area_unidad_id', 'unidad_medica_id', 'area_medica_id', 'estatus'],
            [(entero(r['servicio_unidad_id']), entero(r['unidad_medica_id']), entero(r['servicio_id']),
              texto(r['estatus'])) for r in servicio_unidad])

    c.tabla('personal.especialidad', ['especialidad_id', 'nombre'],
            [(entero(r['especialidad_id']), texto(r['nombre'])) for r in hoja('especialidad.xlsx')])
    c.tabla('derechohabiencia.parentesco', ['parentesco_id', 'clave', 'parentesco'],
            [(entero(r['tipo_derechohabiente_id']), texto(r['clave_calidad']), texto(r['calidad']))
             for r in hoja('tipo_derechohabiente.xlsx')])

    patrones = hoja('500 patrones.xlsx')
    c.tabla('afiliacion.patron',
            ['patron_id', 'rfc', 'razon_social', 'calle', 'numero', 'colonia', 'codigo_postal', 'ciudad',
             'municipio', 'estado'],
            [(entero(r['patron_id']), texto(r['rfc']), texto(r['razon_social']), texto(r['calle']),
              texto(r['numero']), texto(r['colonia']), cp(r['codigo_postal']), texto(r['ciudad']),
              texto(r['municipio']), texto(r['estado'])) for r in patrones])
    c.tabla('afiliacion.patron_contacto', ['patron_id', 'contacto'],
            [(entero(r['patron_id']), t) for r in patrones for t in lista(r['telefono'])])
    c.tabla('afiliacion.registro_patronal',
            ['registro_patronal_id', 'patron_id', 'subdelegacion_id', 'numero_registro'],
            [(entero(r['registro_patronal_id']), entero(r['patron_id']), entero(r['subdelegacion_id']),
              f"{entero(r['registro_patronal_id']):011d}" if entero(r['registro_patronal_id']) in REGISTROS_RESERVADOS
              else texto(r['numero_registro'])) for r in hoja('703 registros_patronales.xlsx')])
    c.tabla('afiliacion.modalidad', ['modalidad_id', 'clave', 'descripcion', 'regimen', 'permite_beneficiarios'],
            [(entero(r['modalidad_id']), entero(r['clave']), texto(r['descripcion']), texto(r['regimen']),
              entero(r['permite_beneficiarios']) == 1) for r in hoja('modalidad.xlsx')])

    c.tabla('farmacia.medicamento', ['medicamento_id', 'nombre', 'presentacion', 'via_administracion'],
            [(entero(r['medicamento_id']), texto(r['nombre']), texto(r['presentacion']),
              texto(r['via_administracion'])) for r in hoja('medicamentos.xlsx')])

    estudios = hoja('estudio.xlsx')
    c.tabla('laboratorio.estudio', ['estudio_id', 'area_medica_id', 'nombre', 'tipo'],
            [(entero(r['estudio_id']), AREA_DE_ESTUDIO.get(texto(r['area']), AREA_LABORATORIO),
              texto(r['nombre']), 'gabinete' if texto(r['area']) in AREAS_GABINETE else 'laboratorio')
             for r in estudios])
    c.tabla('laboratorio.estudio_indicacion', ['estudio_id', 'indicacion'],
            [(entero(r['estudio_id']), i) for r in estudios for i in lista(r['indicaciones'])])
    parametros = hoja('parametro.xlsx')
    c.tabla('laboratorio.parametro',
            ['parametro_id', 'nombre', 'seccion', 'unidad_medida', 'valor_ref_min', 'valor_ref_max', 'valor_ref_texto'],
            [(entero(r['parametro_id']), texto(r['nombre']), texto(r['seccion']), texto(r['unidad_medida']),
              None if r['valor_ref_min'] is None else round(float(r['valor_ref_min']), 3),
              None if r['valor_ref_max'] is None else round(float(r['valor_ref_max']), 3),
              texto(r['valor_ref_texto'])) for r in parametros])
    bloques = {}
    for r in parametros:
        if texto(r['seccion']):
            bloques.setdefault(texto(r['seccion']), len(bloques) + 1)
    c.tabla('laboratorio.bloque', ['bloque_id', 'nombre'], [(i, n) for n, i in bloques.items()])
    seccion_de = {entero(r['parametro_id']): texto(r['seccion']) for r in parametros}
    c.tabla('laboratorio.detalle_estudio', ['detalle_estudio_id', 'estudio_id', 'parametro_id', 'bloque_id'],
            [(entero(r['detalle_estudio_id']), entero(r['estudio_id']), entero(r['parametro_id']),
              bloques.get(seccion_de[entero(r['parametro_id'])])) for r in hoja('detalle_estudio.xlsx')])

    c.tabla('incapacidad.ramo_seguro', ['ramo_seguro_id', 'clave', 'nombre'],
            [(entero(r['ramo_seguro_id']), CLAVE_RAMO[texto(r['nombre'])], texto(r['nombre']))
             for r in hoja('ramo_seguro.xlsx')])

    c.escribir('sql/20_carga_datos_zip.sql', 'Carga de los datos contenidos en el zip', [
        ('organizacion.organo_desconcentrado', 'organo_id'), ('organizacion.ooad', 'ooad_id'),
        ('organizacion.umae', 'umae_id'), ('organizacion.subdelegacion', 'subdelegacion_id'),
        ('organizacion.tipo_unidad_medica', 'tipo_unidad_medica_id'),
        ('organizacion.unidad_medica', 'unidad_medica_id'), ('organizacion.area_medica', 'area_medica_id'),
        ('organizacion.area_unidad', 'area_unidad_id'), ('personal.especialidad', 'especialidad_id'),
        ('derechohabiencia.parentesco', 'parentesco_id'), ('afiliacion.patron', 'patron_id'),
        ('afiliacion.registro_patronal', 'registro_patronal_id'), ('afiliacion.modalidad', 'modalidad_id'),
        ('farmacia.medicamento', 'medicamento_id'), ('laboratorio.estudio', 'estudio_id'),
        ('laboratorio.parametro', 'parametro_id'), ('laboratorio.bloque', 'bloque_id'),
        ('laboratorio.detalle_estudio', 'detalle_estudio_id'), ('incapacidad.ramo_seguro', 'ramo_seguro_id'),
    ])


if __name__ == '__main__':
    main()
