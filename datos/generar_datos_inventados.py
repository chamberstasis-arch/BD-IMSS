#!/usr/bin/env python3
"""Genera datos FICTICIOS para las tablas que el zip no cubre.

Todo es reproducible (semilla fija) y reconocible como inventado:
  CURP con entidad 'XX' (no existe) · NSS que inicia con '00' · matrícula 'F…' · folios 'FIC-…'
  teléfonos que inician con '000'
Los domicilios salen del catálogo geográfico del zip (direcciones reales asignadas al azar).

Salida: datos/csv_inventados/*.csv y sql/21_carga_datos_inventados.sql
Uso:    python3 datos/generar_datos_inventados.py   (requiere haber cargado antes 20_carga_datos_zip.sql)
"""
import os
import random
import sys
import unicodedata
from collections import defaultdict
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import Carga, cp, entero, hoja, texto  # noqa: E402

R = random.Random(20261202)
HOY = date(2026, 12, 2)
AHORA = datetime(2026, 12, 2)
N_HOGARES = 1300

HOMBRES = ['José', 'Juan', 'Luis', 'Carlos', 'Miguel', 'Jorge', 'Pedro', 'Raúl', 'Héctor', 'Iván', 'Diego',
           'Andrés', 'Fernando', 'Ricardo', 'Emilio', 'Mateo', 'Santiago', 'Óscar', 'Arturo', 'Saúl']
MUJERES = ['María', 'Guadalupe', 'Ana', 'Laura', 'Sofía', 'Fernanda', 'Carmen', 'Patricia', 'Daniela',
           'Valeria', 'Ximena', 'Rosa', 'Elena', 'Lucía', 'Adriana', 'Paola', 'Regina', 'Irma', 'Julia', 'Renata']
APELLIDOS = ['Hernández', 'García', 'Martínez', 'López', 'González', 'Pérez', 'Rodríguez', 'Sánchez',
             'Ramírez', 'Cruz', 'Flores', 'Gómez', 'Morales', 'Vázquez', 'Jiménez', 'Reyes', 'Díaz', 'Torres',
             'Gutiérrez', 'Ruiz', 'Mendoza', 'Aguilar', 'Ortiz', 'Moreno', 'Castillo', 'Romero', 'Álvarez',
             'Méndez', 'Chávez', 'Rivera', 'Juárez', 'Ramos', 'Domínguez', 'Herrera', 'Medina', 'Castro']
PUESTOS = ['Auxiliar administrativo', 'Operador de producción', 'Vendedor', 'Docente', 'Chofer', 'Contador',
           'Técnico de mantenimiento', 'Analista', 'Almacenista', 'Supervisor']

CONSULTA_AREAS = {1: 'Medicina Familiar', 3: None, 8: 'Medicina de Urgencias', 9: 'Medicina de Urgencias',
                  12: 'Medicina Interna', 14: 'Pediatría', 16: 'Ginecología y Obstetricia',
                  17: 'Traumatología y Ortopedia', 18: 'Cardiología', 25: 'Nefrología', 26: 'Neumología',
                  32: 'Dermatología', 33: 'Oftalmología'}
APOYO_AREAS = {45: ('Químico clínico', 'Patología Clínica', 2),
               46: ('Médico radiólogo', 'Imagenología Diagnóstica y Terapéutica', 1),
               47: ('Médico patólogo', 'Anatomía Patológica', 1)}
AREAS_ESTUDIO = (45, 46, 47, 18, 26)
AREAS_HOSPITAL = (12, 13, 14, 16, 17, 18)


def plano(s):
    s = s.upper().replace('Ñ', 'X')
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def vocal(s):
    return next((c for c in s[1:] if c in 'AEIOU'), 'X')


def consonante(s):
    return next((c for c in s[1:] if c.isalpha() and c not in 'AEIOU'), 'X')


class Unicos:
    def __init__(self):
        self.vistos = set()

    def __call__(self, fabrica):
        while True:
            v = fabrica()
            if v not in self.vistos:
                self.vistos.add(v)
                return v


unico_curp, unico_nss = Unicos(), Unicos()


def curp(nombre, ap1, ap2, nacimiento, sexo):
    n, a, b = plano(nombre), plano(ap1), plano(ap2)
    base = f'{a[0]}{vocal(a)}{b[0]}{n[0]}{nacimiento:%y%m%d}{sexo}XX{consonante(a)}{consonante(b)}{consonante(n)}'
    return unico_curp(lambda: base + R.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') + str(R.randrange(10)))


def nss():
    return unico_nss(lambda: f'00{R.randrange(10**9):09d}')


def telefono():
    return f'000 {R.randrange(1000):03d} {R.randrange(10000):04d}'


def fecha_entre(a, b):
    if b <= a:
        return a
    return a + timedelta(days=R.randrange((b - a).days + 1))


def anios(f, n):
    try:
        return f.replace(year=f.year + n)
    except ValueError:
        return f.replace(year=f.year + n, day=28)


def edad(nac, en=HOY):
    return en.year - nac.year - ((en.month, en.day) < (nac.month, nac.day))


def nacimiento_con_edad(lo, hi):
    return fecha_entre(anios(HOY, -hi - 1) + timedelta(days=1), anios(HOY, -lo))


def main():
    # ------------------------------------------------------------------ catálogos del zip
    tipos = {entero(r['tipo_unidad_medica_id']): (texto(r['clave']), entero(r['nivel_atencion']))
             for r in hoja('tipo_unidad_medica.xlsx')}
    unidades = {entero(r['unidad_medica_id']): r for r in hoja('unidad_medica_niveles_completos.xlsx')}
    areas = defaultdict(dict)                                   # unidad -> {area_medica: area_unidad}
    for r in hoja('servicio_unidad.xlsx'):
        areas[entero(r['unidad_medica_id'])][entero(r['servicio_id'])] = entero(r['servicio_unidad_id'])
    ooad_de_sub = {entero(r['subdelegacion_id']): entero(r['ooad_id']) for r in hoja('subdelegacion.xlsx')}
    estado_ooad = {entero(r['ooad_id']): texto(r['estado_ubicacion']) for r in hoja('ooad.xlsx')}
    registros = hoja('703 registros_patronales.xlsx')
    especialidad = {texto(r['nombre']): entero(r['especialidad_id']) for r in hoja('especialidad.xlsx')}
    medicamentos = {entero(r['medicamento_id']): texto(r['presentacion']) for r in hoja('medicamentos.xlsx')}
    estudios = {entero(r['estudio_id']): r for r in hoja('estudio.xlsx')}
    from preparar_datos_zip import AREA_DE_ESTUDIO, AREA_LABORATORIO, AREAS_GABINETE
    area_estudio = {i: AREA_DE_ESTUDIO.get(texto(e['area']), AREA_LABORATORIO) for i, e in estudios.items()}
    parametros = {entero(r['parametro_id']): r for r in hoja('parametro.xlsx')}
    renglones = defaultdict(list)                               # estudio -> [(detalle_estudio_id, parametro)]
    for r in hoja('detalle_estudio.xlsx'):
        renglones[entero(r['estudio_id'])].append((entero(r['detalle_estudio_id']), parametros[entero(r['parametro_id'])]))
    direcciones = defaultdict(list)
    for r in hoja('38,333 direcciones.xlsx'):
        direcciones[texto(r['estado'])].append(r)
    todas_direcciones = [d for v in direcciones.values() for d in v]
    sintomas = hoja('1,000 sintomas.xlsx')
    por_gravedad = defaultdict(list)
    for s in sintomas:
        por_gravedad[texto(s['gravedad_tipica'])].append(texto(s['descripcion']))
    diagnosticos = [f"{texto(d['clave_cie10'])} {texto(d['descripcion'])}" for d in hoja('1,000 diagnosticos.xlsx')]
    estados = sorted(v for v in set(estado_ooad.values()) if v)

    filas = defaultdict(list)

    # ------------------------------------------------------------------ unidades "activas"
    def nivel(u):
        return tipos[entero(unidades[u]['tipo_unidad_medica_id'])][1]

    def clave(u):
        return tipos[entero(unidades[u]['tipo_unidad_medica_id'])][0]

    umf = R.sample(sorted(u for u in unidades if clave(u) == 'UMF' and 1 in areas[u]), 45)
    hgz = R.sample(sorted(u for u in unidades if nivel(u) == 2 and 9 in areas[u] and 12 in areas[u]
                          and 45 in areas[u] and entero(unidades[u]['subdelegacion_id'])), 30)
    alta = R.sample(sorted(u for u in unidades if entero(unidades[u]['umae_id'])
                           and any(a in areas[u] for a in AREAS_HOSPITAL)), 5)
    activas = umf + hgz + alta

    def ooad_unidad(u):
        s = entero(unidades[u]['subdelegacion_id'])
        return ooad_de_sub.get(s) if s else None

    # ------------------------------------------------------------------ consultorios y empleados
    consultorios = defaultdict(list)                            # (unidad, area_medica) -> [(consultorio, médico)]
    medicos = defaultdict(list)                                 # (unidad, area_medica) -> [empleado con cédula]
    medicos_unidad, capturistas = defaultdict(list), defaultdict(list)

    def empleado(u, area, puesto, esp=None, cedula=True):
        eid = len(filas['empleado']) + 1
        sexo = R.choice('HM')
        nom, a1, a2 = R.choice(HOMBRES if sexo == 'H' else MUJERES), R.choice(APELLIDOS), R.choice(APELLIDOS)
        ced = f'00{eid:06d}' if cedula else None
        ced_esp = f'00{500000 + eid:06d}' if cedula and esp and R.random() < 0.8 else None
        filas['empleado'].append((eid, areas[u].get(area), especialidad.get(esp) if esp else None, f'F{eid:07d}',
                                  curp(nom, a1, a2, nacimiento_con_edad(24, 64), sexo), nom, a1, a2, puesto,
                                  R.choices(['Base', 'Confianza', 'Temporal'], [75, 10, 15])[0], ced, ced_esp))
        if R.random() < 0.6:
            filas['empleado_telefono'].append((eid, telefono()))
        return eid

    for u in activas:
        num = 0
        for area, esp in CONSULTA_AREAS.items():
            if area not in areas[u]:
                continue
            cuantos = (4 if u in umf else 2) if area == 1 else (3 if area == 9 else 1)
            for _ in range(cuantos):
                num += 1
                cid = len(filas['consultorio']) + 1
                filas['consultorio'].append((cid, u, areas[u][area], str(num)))
                puesto = {1: 'Médico familiar', 3: 'Estomatólogo'}.get(area, 'Médico especialista')
                m = empleado(u, area, puesto, esp)
                consultorios[(u, area)].append((cid, m))
                medicos[(u, area)].append(m)
                medicos_unidad[u].append(m)
        for area, (puesto, esp, cuantos) in APOYO_AREAS.items():
            if area in areas[u]:
                for _ in range(cuantos):
                    medicos[(u, area)].append(empleado(u, area, puesto, esp))
        base = 1 if 1 in areas[u] else 9
        for _ in range(2):
            empleado(u, base, 'Enfermería', cedula=R.random() < 0.5)
        capturistas[u].append(empleado(u, base, 'Asistente médica', cedula=False))

    # ------------------------------------------------------------------ hogares
    personas = {}
    asegurados = {}                                             # id -> calidad (parentesco_id)
    beneficiarios = []                                          # (titular, persona, parentesco)

    def persona(sexo, nac, ap1, ap2, hogar):
        pid = len(personas) + 1
        nom = R.choice(HOMBRES if sexo == 'H' else MUJERES)
        d = hogar['dir']
        filas['derechohabiente'].append((
            pid, hogar['consultorio'], hogar['turno'], curp(nom, ap1, ap2, nac, sexo), nom, ap1, ap2, sexo, nac,
            R.choice(estados), R.choices(['Activo', 'Baja'], [97, 3])[0], texto(d['calle']),
            texto(d['numero_exterior']), texto(d['numero_interior']), texto(d['colonia']), cp(d['codigo_postal']),
            texto(d['ciudad']), texto(d['municipio']), texto(d['estado'])))
        if R.random() < 0.7:
            filas['derechohabiente_telefono'].append((pid, telefono()))
        personas[pid] = dict(sexo=sexo, nac=nac, nombre=f'{nom} {ap1}', hogar=hogar)
        return pid

    for _ in range(N_HOGARES):
        u = R.choice(umf)
        i = R.randrange(len(consultorios[(u, 1)]))
        estado = texto(unidades[u]['estado'])
        hogar = dict(umf=u, consultorio=consultorios[(u, 1)][i][0], medico=consultorios[(u, 1)][i][1],
                     turno='Matutino' if R.random() < 0.6 else 'Vespertino',
                     dir=R.choice(direcciones.get(estado) or todas_direcciones))
        calidad = R.choices([1, 2, 3, 4, 5], [70, 10, 14, 3, 3])[0]
        lo, hi = {1: (19, 64), 2: (16, 24), 3: (60, 85), 4: (25, 60), 5: (25, 60)}[calidad]
        sexo, nac = R.choice('HM'), nacimiento_con_edad(lo, hi)
        ap1, ap2 = R.choice(APELLIDOS), R.choice(APELLIDOS)
        titular = persona(sexo, nac, ap1, ap2, hogar)
        asegurados[titular] = calidad
        if calidad == 2:
            continue
        e = edad(nac)
        pareja_ap = R.choice(APELLIDOS)
        if e >= 22 and R.random() < 0.55:
            s = 'M' if sexo == 'H' else 'H'
            p = persona(s, nacimiento_con_edad(max(18, e - 6), e + 6), pareja_ap, R.choice(APELLIDOS), hogar)
            beneficiarios.append((titular, p, R.choices([6, 7, 8], [70, 27, 3])[0]))
            if R.random() < 0.2 and edad(personas[p]['nac']) <= 64:
                asegurados[p] = 1
        if 22 <= e <= 60:
            for _ in range(R.choices([0, 1, 2, 3], [30, 28, 28, 14])[0]):
                ec = R.randrange(0, max(1, min(24, e - 18)))
                h = persona(R.choice('HM'), nacimiento_con_edad(ec, ec), ap1, pareja_ap, hogar)
                rel = 11 if R.random() < 0.02 and ec >= 16 else (9 if ec < 16 else 10)
                beneficiarios.append((titular, h, rel))
        if 25 <= e <= 55 and R.random() < 0.15:
            s = R.choice('HM')
            ep = min(95, e + R.randrange(22, 36))
            p = persona(s, nacimiento_con_edad(ep, ep), ap1 if s == 'H' else ap2, R.choice(APELLIDOS), hogar)
            beneficiarios.append((titular, p, 12 if s == 'H' else 13))

    filas['asegurado'] = [(p, c, nss()) for p, c in asegurados.items()]
    filas['beneficiario'] = [(p,) for p in sorted({b for _, b, _ in beneficiarios})]

    # ------------------------------------------------------------------ afiliaciones
    reg_ooad, reg_conv, reg_uni = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in registros:
        o = ooad_de_sub[entero(r['subdelegacion_id'])]
        rid, pat = entero(r['registro_patronal_id']), entero(r['patron_id'])
        if pat is None:
            reg_conv[o].append(rid)
        else:
            reg_ooad[o].append(rid)
            if pat <= 40:
                reg_uni[o].append(rid)
    planos = lambda d: [x for v in d.values() for x in v]  # noqa: E731
    afil = defaultdict(list)                                    # asegurado -> [(id, inicio, baja)]

    def afiliar(p, registro, modalidad, inicio, fin=None, baja=None, puesto=None):
        aid = len(filas['afiliacion']) + 1
        filas['afiliacion'].append((aid, p, registro, modalidad, puesto, inicio, fin, baja))
        afil[p].append((aid, inicio, baja))

    for p, calidad in asegurados.items():
        o = ooad_unidad(personas[p]['hogar']['umf'])
        minimo = max(anios(personas[p]['nac'], 15), date(2000, 1, 1))
        if calidad == 2:
            afiliar(p, R.choice(reg_uni.get(o) or planos(reg_uni)), 4,
                    fecha_entre(date(2024, 8, 1), date(2026, 8, 31)), fin=date(2027, 7, 31), puesto='Estudiante')
        elif calidad in (3, 4, 5):
            modalidad = {3: 1, 4: 5, 5: 11}[calidad]
            afiliar(p, R.choice(reg_conv.get(o) or planos(reg_conv)), modalidad,
                    fecha_entre(max(minimo, date(2015, 1, 1)), date(2025, 12, 31)))
        else:
            posibles = reg_ooad.get(o) or planos(reg_ooad)
            mods, pesos = [1, 6, 8, 10], [85, 5, 5, 5]
            inicio = fecha_entre(max(minimo, date(2012, 1, 1)), date(2025, 10, 31))
            azar = R.random()
            r1, r2 = R.sample(posibles, 2) if len(posibles) > 1 else (posibles[0], posibles[0])
            if azar < 0.04:                                     # sin empleo vigente
                afiliar(p, r1, 1, inicio, baja=fecha_entre(inicio, date(2026, 6, 30)), puesto=R.choice(PUESTOS))
                continue
            afiliar(p, r1, R.choices(mods, pesos)[0], inicio, puesto=R.choice(PUESTOS))
            if azar < 0.16 and inicio - minimo > timedelta(days=400):   # empleo anterior
                antes = fecha_entre(minimo, inicio - timedelta(days=200))
                afiliar(p, r2, 1, antes, baja=fecha_entre(antes, inicio - timedelta(days=1)), puesto=R.choice(PUESTOS))
            elif azar > 0.93 and r2 != r1:                              # dos empleos a la vez
                afiliar(p, r2, 1, fecha_entre(inicio, date(2025, 11, 30)), puesto=R.choice(PUESTOS))

    for titular, b, rel in beneficiarios:
        nac = personas[b]['nac']
        desde = max(min(a[1] for a in afil[titular]), nac)
        alta_b = fecha_entre(desde, min(HOY, desde + timedelta(days=900)))
        fin = {9: anios(nac, 16), 10: anios(nac, 25)}.get(rel)
        if fin is not None and fin < alta_b:
            fin = alta_b
        rid = len(filas['registro_beneficiario']) + 1
        filas['registro_beneficiario'].append((rid, titular, b, rel, alta_b, fin))

    # ------------------------------------------------------------------ citas, urgencias, triage
    hospitales_ooad = defaultdict(list)
    for u in hgz:
        hospitales_ooad[ooad_unidad(u)].append(u)
    citas = []

    def hospital_para(p):
        return R.choice(hospitales_ooad.get(ooad_unidad(personas[p]['hogar']['umf'])) or hgz)

    def momento(desde, hasta, todo_el_dia=False):
        d = fecha_entre(desde, hasta)
        h = R.randrange(24) if todo_el_dia else R.randrange(8, 20)
        return datetime(d.year, d.month, d.day, h, R.choice([0, 15, 30, 45]))

    for p, info in personas.items():
        desde = max(date(2025, 12, 1), info['nac'] + timedelta(days=1))
        if desde > HOY:
            continue
        for _ in range(R.choices([0, 1, 2, 3, 4, 6], [18, 24, 24, 18, 11, 5])[0]):
            e, sexo = edad(info['nac']), info['sexo']
            if R.random() < 0.18:
                u = hospital_para(p)
                area = 10 if e < 15 and 10 in areas[u] else 9
                cons = R.choice(consultorios[(u, area)]) if consultorios.get((u, area)) else None
                if cons is None:
                    medico = R.choice(medicos_unidad[u])
                    cons = (None, medico)
                fh = momento(desde, HOY - timedelta(days=1), todo_el_dia=True)
                tipo, motivo = 'urgencia', R.choice(por_gravedad[R.choice(['Moderada', 'Grave'])])
            else:
                tipo = 'consulta'
                u, area = info['hogar']['umf'], 1
                cons = (info['hogar']['consultorio'], info['hogar']['medico'])
                if R.random() < 0.18:
                    u2 = hospital_para(p) if R.random() < 0.85 else R.choice(alta)
                    ops = [a for (x, a) in consultorios if x == u2 and a not in (1, 9)
                           and (a != 14 or e < 16) and (a != 16 or (sexo == 'M' and e >= 12))]
                    if ops:
                        u, area = u2, R.choice(ops)
                        cons = R.choice(consultorios[(u, area)])
                fh = momento(desde, date(2026, 12, 31))
                motivo = R.choice(por_gravedad['Leve'] + por_gravedad['Moderada'])
            if fh > AHORA:
                estado = 'programada'
            elif tipo == 'urgencia':
                estado = 'atendida'
            else:
                estado = R.choices(['atendida', 'cancelada', 'no asistió'], [86, 6, 8])[0]
            citas.append(dict(p=p, u=u, area=area, cons=cons[0], medico=cons[1], fh=fh, tipo=tipo,
                              estado=estado, motivo=motivo))
    citas.sort(key=lambda c: c['fh'])
    for i, c in enumerate(citas, 1):
        c['id'] = i
        filas['cita'].append((i, c['p'], areas[c['u']][c['area']], c['cons'], c['medico'], c['fh'], c['tipo'],
                              c['motivo'], c['estado']))

    def vitales(p, grave=False):
        e = edad(personas[p]['nac'])
        talla = round(R.uniform(50, 70) if e < 1 else 75 + e * 6.3 + R.uniform(-6, 6) if e < 15
                      else R.gauss(171 if personas[p]['sexo'] == 'H' else 158, 6), 1)
        imc = R.uniform(15, 20) if e < 12 else R.uniform(19, 34)
        peso = round(imc * (talla / 100) ** 2, 2)
        ta = f'{R.randrange(95, 160 if grave else 135)}/{R.randrange(60, 100 if grave else 88)}'
        return dict(peso=peso, talla=talla, ta=ta, temp=round(R.uniform(36.0, 39.5 if grave else 37.4), 1),
                    fc=R.randrange(60, 125 if grave else 95), glu=R.randrange(70, 220 if grave else 125),
                    sat=R.randrange(86 if grave else 94, 101))

    hosp_candidatas = []
    for c in citas:
        if c['tipo'] != 'urgencia':
            continue
        destino = R.choices(['domicilio', 'hospitalización', 'traslado', 'alta voluntaria'], [78, 15, 4, 3])[0]
        egreso = c['fh'] + timedelta(hours=R.randrange(2, 11))
        c['egreso_urg'] = egreso
        filas['urgencia'].append((c['id'], egreso, destino))
        color = R.choices(['Rojo', 'Naranja', 'Amarillo', 'Verde', 'Azul'], [5, 13, 40, 34, 8])[0]
        niveles = [color]
        if color in ('Amarillo', 'Verde') and R.random() < 0.1:      # reclasificación: empeora
            niveles.append('Naranja' if color == 'Amarillo' else 'Amarillo')
        for n, col in enumerate(niveles, 1):
            ini = c['fh'] + timedelta(minutes=5 + (n - 1) * 40)
            v = vitales(c['p'], col in ('Rojo', 'Naranja'))
            glasgow = (4, 5, 6) if col != 'Rojo' else (R.randrange(1, 4), R.randrange(1, 5), R.randrange(2, 6))
            filas['triage'].append((c['id'], n, col, c['motivo'], ini, ini + timedelta(minutes=R.randrange(3, 12)),
                                    v['talla'], v['peso'], v['temp'], v['ta'], v['fc'], v['glu'], v['sat'], *glasgow))
        if destino == 'hospitalización':
            hosp_candidatas.append((c, egreso))
    programadas = [c for c in citas if c['tipo'] == 'consulta' and c['estado'] == 'atendida' and c['u'] in hgz + alta]
    for c in R.sample(programadas, min(70, len(programadas))):
        hosp_candidatas.append((c, c['fh'] + timedelta(hours=3)))

    # ------------------------------------------------------------------ farmacia
    farmacia_de = {}
    unidades_farmacia = sorted(set(umf) | {u for u in unidades if nivel(u) >= 2})
    surtido = {}
    for u in unidades_farmacia:
        fid = len(filas['farmacia']) + 1
        farmacia_de[u] = fid
        filas['farmacia'].append((fid, u, f"Farmacia {texto(unidades[u]['nombre'])}",
                                  '24 horas' if nivel(u) >= 2 else 'Lunes a viernes 08:00-20:00'))
        surtido[fid] = sorted(R.sample(sorted(medicamentos), 60 if nivel(u) == 1 else 120))
        filas['farmacia_medicamento'] += [(fid, m) for m in surtido[fid]]

    for c in citas:
        if c['estado'] != 'atendida' or c['u'] not in farmacia_de or R.random() > 0.57:
            continue
        rid = len(filas['receta']) + 1
        exp = c['fh'] + timedelta(minutes=R.randrange(15, 45))
        fs = exp + timedelta(minutes=R.randrange(10, 2800))
        fid = farmacia_de[c['u']]
        if R.random() > 0.85 or fs > AHORA:
            fid_s, fs = None, None
        else:
            fid_s = fid
        filas['receta'].append((rid, c['id'], fid_s, fs, f'FIC-R{rid:07d}', exp, 72, exp + timedelta(hours=72)))
        for m in R.sample(surtido[fid], R.choices([1, 2, 3], [45, 35, 20])[0]):
            pres = medicamentos[m].lower()
            dosis = ('1 tableta' if 'tableta' in pres else '1 cápsula' if 'cápsula' in pres
                     else '10 mL' if 'solución' in pres or 'suspensión' in pres else '1 aplicación')
            cant = R.randrange(1, 5)
            dada = 0 if fid_s is None else (cant if R.random() < 0.9 else R.randrange(0, cant))
            filas['detalle_receta'].append((len(filas['detalle_receta']) + 1, rid, m, dosis,
                                            R.choice(['cada 8 horas', 'cada 12 horas', 'cada 24 horas']),
                                            R.choice([3, 5, 7, 10, 14, 30]), cant, dada))

    # ------------------------------------------------------------------ estudios
    for c in citas:
        if c['estado'] != 'atendida' or R.random() > (0.28 if c['tipo'] == 'urgencia' else 0.18):
            continue
        u = c['u']
        posibles = [i for i in estudios if area_estudio[i] in areas[u] and area_estudio[i] in AREAS_ESTUDIO]
        if not posibles:
            continue
        elegidos = R.sample(posibles, min(len(posibles), R.choices([1, 2, 3], [50, 32, 18])[0]))
        sid = len(filas['solicitud_estudio']) + 1
        urgente = c['tipo'] == 'urgencia'
        orden = c['fh'] + timedelta(minutes=15)
        if urgente:
            cita_lab = orden + timedelta(minutes=20)
        else:
            d = orden + timedelta(days=R.randrange(1, 21))
            cita_lab = d.replace(hour=R.randrange(7, 11), minute=R.choice([0, 20, 40]))
        admision = cita_lab + timedelta(minutes=R.randrange(0, 25))
        entrega = admision + timedelta(hours=R.randrange(2, 6) if urgente else R.randrange(20, 74))
        if R.random() < 0.04:
            estado, admision, entrega = 'cancelada', None, None
        elif entrega <= AHORA:
            estado = 'entregada'
        elif admision <= AHORA:
            estado, entrega = 'en proceso', None
        else:
            estado, admision, entrega = 'solicitada', None, None
        principal = min((area_estudio[i] for i in elegidos), key=AREAS_ESTUDIO.index)
        filas['solicitud_estudio'].append((sid, c['id'], areas[u][principal], R.choice(capturistas[u]),
                                           f'FIC-S{sid:07d}', f'FIC-C{sid:07d}',
                                           'urgente' if urgente else 'ordinaria', estado, R.choice(diagnosticos),
                                           None, orden, cita_lab, admision, entrega))
        for i in elegidos:
            did = len(filas['detalle_solicitud']) + 1
            gab = texto(estudios[i]['area']) in AREAS_GABINETE
            listo = estado == 'entregada'
            quien = medicos.get((u, area_estudio[i]))
            metodo = R.choice(['Radiografía digital', 'Ultrasonografía', 'Registro electrofisiológico'] if gab else
                              ['Fotometría automatizada', 'Citometría de flujo', 'Inmunoensayo', 'Microscopía'])
            filas['detalle_solicitud'].append((did, sid, i, areas[u][area_estudio[i]],
                                               R.choice(quien) if listo and quien else None, metodo,
                                               entrega if listo else None))
            if gab:
                filas['detalle_gabinete'].append((did, 'Sin alteraciones aparentes (texto ficticio).' if listo else None,
                                                  f'ficticio/gabinete/{did:07d}.dcm' if listo else None))
                continue
            filas['detalle_laboratorio'].append((did,))
            if not listo:
                continue
            for de, par in renglones[i]:
                if par['valor_ref_min'] is not None:
                    lo, hi = float(par['valor_ref_min']), float(par['valor_ref_max'])
                    margen = (hi - lo) * 0.12 if R.random() < 0.25 else -(hi - lo) * 0.05
                    valor = f'{max(0.0, R.uniform(lo - margen, hi + margen)):.{2 if hi < 20 else 1}f}'
                else:
                    ref = texto(par['valor_ref_texto']) or 'Normal'
                    if 'Negativo' in ref:
                        valor = 'Negativo' if R.random() < 0.9 else 'Positivo'
                    elif 'No reactivo' in ref:
                        valor = 'No reactivo' if R.random() < 0.95 else 'Reactivo'
                    else:
                        valor = ref[:100]
                filas['resultado'].append((len(filas['resultado']) + 1, did, de, valor))

    # ------------------------------------------------------------------ hospitalización
    camas = defaultdict(list)                                   # area_unidad -> [(cama, [intervalos])]

    def libre(intervalos, ini, fin):
        f = fin or datetime.max
        return all(f <= a or ini >= (b or datetime.max) for a, b in intervalos)

    def ocupar(au, ini, fin, excluir=None):
        for cama, intervalos in camas[au]:
            if cama != excluir and libre(intervalos, ini, fin):
                intervalos.append((ini, fin))
                return cama
        cid = len(filas['cama']) + 1
        n = len(camas[au]) + 1
        filas['cama'].append((cid, au, f'C-{n:02d}', f'Sala {1 + (n - 1) // 6}',
                              R.choices(['disponible', 'en limpieza', 'mantenimiento'], [94, 4, 2])[0]))
        camas[au].append((cid, [(ini, fin)]))
        return cid

    ocupado_paciente = defaultdict(list)
    hospitalizaciones = []
    for c, ingreso in sorted(hosp_candidatas, key=lambda x: x[1]):
        u = c['u']
        e = edad(personas[c['p']]['nac'])
        ops = [a for a in AREAS_HOSPITAL if a in areas[u] and (a != 14 or e < 16)
               and (a != 16 or (personas[c['p']]['sexo'] == 'M' and e >= 14))]
        if e < 16 and 14 in ops:
            ops = [14]
        if not ops or ingreso >= AHORA:
            continue
        fin = ingreso + timedelta(days=R.choices([1, 2, 3, 5, 8, 12], [28, 25, 20, 15, 8, 4])[0], hours=R.randrange(8))
        if fin >= AHORA:
            fin = None
        if not libre(ocupado_paciente[c['p']], ingreso, fin):
            continue
        ocupado_paciente[c['p']].append((ingreso, fin))
        hid = len(filas['hospitalizacion']) + 1
        filas['hospitalizacion'].append((hid, c['id'], ingreso, c['motivo']))
        au = areas[u][R.choice(ops)]
        if fin and fin - ingreso > timedelta(days=3) and R.random() < 0.2:      # cambio de cama
            medio = ingreso + (fin - ingreso) / 2
            medio = medio.replace(second=0, microsecond=0)
            c1 = ocupar(au, ingreso, medio)
            filas['asignacion_cama'].append((hid, c1, ingreso, medio))
            filas['asignacion_cama'].append((hid, ocupar(au, medio, fin, excluir=c1), medio, fin))
        else:
            filas['asignacion_cama'].append((hid, ocupar(au, ingreso, fin), ingreso, fin))
        equipo = R.sample(medicos_unidad[u], min(len(medicos_unidad[u]), R.randrange(1, 4)))
        filas['hospitalizacion_empleado'] += [(hid, m) for m in equipo]
        if fin:
            eid = len(filas['egreso']) + 1
            filas['egreso'].append((eid, hid, fin, R.choices(['alta médica', 'alta voluntaria', 'traslado'], [90, 5, 5])[0],
                                    'El propio paciente' if e >= 18 and R.random() < 0.5 else 'Familiar responsable (ficticio)'))
            for ind in R.sample(['Reposo relativo en casa', 'Acudir a su UMF en 7 días', 'Tomar los medicamentos indicados',
                                 'Acudir a urgencias ante datos de alarma', 'Dieta blanda'], R.randrange(1, 4)):
                filas['egreso_indicacion'].append((eid, ind))
        hospitalizaciones.append(dict(id=hid, cita=c, ingreso=ingreso, fin=fin, equipo=equipo))

    # ------------------------------------------------------------------ expediente y notas
    primera = {}
    for c in citas:
        primera.setdefault(c['p'], c['fh'].date())
    for p, info in personas.items():
        tope = min(primera.get(p, HOY), HOY)
        filas['expediente'].append((p, p, fecha_entre(max(info['nac'], date(2010, 1, 1)), tope),
                                    R.choices(['O+', 'A+', 'B+', 'O-', 'A-', 'AB+', 'B-', 'AB-'], [59, 24, 9, 3, 2, 2, 0.6, 0.4])[0]))
        if R.random() < 0.18:
            for a in R.sample(['Penicilina', 'Sulfonamidas', 'AINEs', 'Látex', 'Mariscos', 'Polen'], R.choice([1, 1, 2])):
                filas['expediente_alergia'].append((p, a))
        if edad(info['nac']) > 35 and R.random() < 0.38:
            for a in R.sample(['Diabetes mellitus tipo 2', 'Hipertensión arterial', 'Asma', 'Dislipidemia',
                               'Hipotiroidismo', 'Enfermedad renal crónica'], R.choice([1, 1, 2])):
                filas['expediente_padecimiento'].append((p, a))

    catalogo_notas = [('Inicial', 'consulta'), ('Evolución', 'consulta'), ('Interconsulta', 'consulta'),
                      ('Referencia', 'consulta'), ('Inicial', 'urgencias'), ('Evolución', 'urgencias'),
                      ('Ingreso', 'hospitalización'), ('Evolución', 'hospitalización'), ('Egreso', 'hospitalización')]
    filas['tipo_nota'] = [(i, n, x) for i, (n, x) in enumerate(catalogo_notas, 1)]
    tipo_nota = {v: i for i, v in enumerate(catalogo_notas, 1)}

    def nota(p, tipo, quien, fh, grave=False):
        nid = len(filas['nota_medica']) + 1
        v = vitales(p, grave)
        filas['nota_medica'].append((
            nid, p, tipo_nota[tipo], quien, fh, R.choice(por_gravedad['Moderada' if not grave else 'Grave']),
            R.choice(diagnosticos),
            R.choice(['Control en un mes', 'Continuar tratamiento y vigilar datos de alarma', 'Dieta y ejercicio',
                      'Solicitar estudios de control', 'Abundantes líquidos y reposo']),
            R.choices(['Bueno', 'Reservado', 'Malo'], [82, 15, 3])[0], v['peso'], v['talla'], v['ta'], v['temp'],
            v['fc'], v['glu'], v['sat']))
        return nid

    vistos = set()
    for c in citas:
        if c['estado'] != 'atendida':
            continue
        if c['tipo'] == 'consulta':
            t = 'Evolución' if c['p'] in vistos else 'Inicial'
            if R.random() < 0.05:
                t = R.choice(['Interconsulta', 'Referencia'])
            vistos.add(c['p'])
            filas['nota_consulta'].append((nota(c['p'], (t, 'consulta'), c['medico'], c['fh'] + timedelta(minutes=10)), c['id']))
        else:
            pasos = ['Inicial'] + (['Evolución'] if R.random() < 0.3 else [])
            for k, t in enumerate(pasos):
                nid = nota(c['p'], (t, 'urgencias'), c['medico'], c['fh'] + timedelta(minutes=30 + 90 * k), True)
                filas['nota_urgencia'].append((nid, c['id']))
    for h in hospitalizaciones:
        pasos = [('Ingreso', h['ingreso'] + timedelta(minutes=40))]
        hasta = h['fin'] or AHORA
        for d in range(1, min(4, max(1, (hasta - h['ingreso']).days))):
            pasos.append(('Evolución', h['ingreso'] + timedelta(days=d)))
        if h['fin']:
            pasos.append(('Egreso', h['fin'] - timedelta(minutes=30)))
        for t, fh in pasos:
            nid = nota(h['cita']['p'], (t, 'hospitalización'), R.choice(h['equipo']), fh, t == 'Ingreso')
            filas['nota_hospitalizacion'].append((nid, h['id']))

    # ------------------------------------------------------------------ incapacidades
    filas['tipo_incapacidad'] = [(1, 'INI', 'Inicial', 'Primer certificado del padecimiento'),
                                 (2, 'SUB', 'Subsecuente', 'Continuación de una incapacidad previa'),
                                 (3, 'REC', 'Recaída', 'Reaparición del padecimiento después del alta')]

    def vigentes(p, dia):
        return [a for a, ini, baja in afil.get(p, []) if ini <= dia and (baja is None or baja > dia)]

    aptas = [c for c in citas if c['estado'] == 'atendida' and asegurados.get(c['p']) in (1, 5)
             and 18 <= edad(personas[c['p']]['nac']) <= 65 and vigentes(c['p'], c['fh'].date())]
    for c in R.sample(aptas, min(320, len(aptas))):
        iid = len(filas['incapacidad']) + 1
        p, dia = c['p'], c['fh'].date()
        maternidad = personas[p]['sexo'] == 'M' and edad(personas[p]['nac']) <= 45 and R.random() < 0.15
        ramo = 3 if maternidad else R.choices([1, 2], [86, 14])[0]
        dias = R.choice([42, 84]) if ramo == 3 else R.randrange(7, 46) if ramo == 2 else R.choice([1, 2, 3, 3, 5, 7, 14, 28])
        doctores = medicos_unidad.get(c['u'])
        filas['incapacidad'].append((iid, c['id'], ramo, R.choices([1, 2, 3], [70, 25, 5])[0],
                                     R.choice(doctores) if doctores and R.random() < 0.55 else None,
                                     f'FIC-I{iid:07d}', dia, dia, dias,
                                     R.choice(['INE', 'Pasaporte', 'Cartilla de salud']), f'FIC{iid:09d}'))
        filas['incapacidad_afiliacion'] += [(iid, a) for a in vigentes(p, dia)]

    # ------------------------------------------------------------------ escritura
    plan = [
        ('organizacion.consultorio', 'consultorio_id unidad_medica_id area_unidad_id numero'),
        ('personal.empleado', 'empleado_id area_unidad_id especialidad_id matricula curp nombres primer_apellido segundo_apellido puesto tipo_contrato cedula_profesional cedula_especialidad'),
        ('personal.empleado_telefono', 'empleado_id telefono'),
        ('derechohabiencia.derechohabiente', 'derechohabiente_id consultorio_id turno curp nombres primer_apellido segundo_apellido sexo fecha_nacimiento lugar_nacimiento estatus calle numero_exterior numero_interior colonia codigo_postal ciudad municipio estado'),
        ('derechohabiencia.derechohabiente_telefono', 'derechohabiente_id telefono'),
        ('derechohabiencia.asegurado', 'derechohabiente_id parentesco_id nss'),
        ('derechohabiencia.beneficiario', 'derechohabiente_id'),
        ('afiliacion.afiliacion', 'afiliacion_id asegurado_id registro_patronal_id modalidad_id puesto_trabajo fecha_inicio_vigencia fecha_fin_vigencia fecha_baja'),
        ('derechohabiencia.registro_beneficiario', 'registro_beneficiario_id asegurado_id beneficiario_id parentesco_id fecha_alta fecha_fin_vigencia'),
        ('consulta.cita', 'cita_id derechohabiente_id area_unidad_id consultorio_id empleado_id fecha_hora tipo motivo estado'),
        ('consulta.urgencia', 'cita_id fecha_hora_egreso destino'),
        ('consulta.triage', 'cita_id triage_id color motivo_atencion fecha_hora_inicio fecha_hora_fin talla peso temperatura presion_arterial frecuencia_cardiaca glucosa saturacion_oxigeno apertura_ocular respuesta_verbal respuesta_motora'),
        ('farmacia.farmacia', 'farmacia_id unidad_medica_id nombre horario'),
        ('farmacia.farmacia_medicamento', 'farmacia_id medicamento_id'),
        ('farmacia.receta', 'receta_id cita_id farmacia_id fecha_surtido folio fecha_expedicion horas_limite fecha_hora_limite'),
        ('farmacia.detalle_receta', 'detalle_receta_id receta_id medicamento_id dosis frecuencia duracion_dias cantidad cantidad_surtida'),
        ('laboratorio.solicitud_estudio', 'solicitud_estudio_id cita_id area_unidad_id empleado_captura_id folio_solicitud folio_cita tipo_solicitud estado diagnostico_presuntivo complemento_diagnostico fecha_orden fecha_hora_cita fecha_hora_admision fecha_hora_entrega'),
        ('laboratorio.detalle_solicitud', 'detalle_solicitud_id solicitud_estudio_id estudio_id area_unidad_id empleado_libera_id metodo fecha_hora_resultado'),
        ('laboratorio.detalle_laboratorio', 'detalle_solicitud_id'),
        ('laboratorio.detalle_gabinete', 'detalle_solicitud_id interpretacion archivo'),
        ('laboratorio.resultado', 'resultado_id detalle_solicitud_id detalle_estudio_id valor'),
        ('hospitalizacion.cama', 'cama_id area_unidad_id numero ubicacion estado_operativo'),
        ('hospitalizacion.hospitalizacion', 'hospitalizacion_id cita_id fecha_hora_ingreso motivo_ingreso'),
        ('hospitalizacion.asignacion_cama', 'hospitalizacion_id cama_id fecha_hora_inicio fecha_hora_fin'),
        ('hospitalizacion.hospitalizacion_empleado', 'hospitalizacion_id empleado_id'),
        ('hospitalizacion.egreso', 'egreso_id hospitalizacion_id fecha_hora tipo_egreso persona_recibe'),
        ('hospitalizacion.egreso_indicacion', 'egreso_id indicacion'),
        ('expediente.expediente', 'expediente_id derechohabiente_id fecha_apertura tipo_sangre'),
        ('expediente.expediente_alergia', 'expediente_id alergia'),
        ('expediente.expediente_padecimiento', 'expediente_id padecimiento'),
        ('expediente.tipo_nota', 'tipo_nota_id nombre contexto'),
        ('expediente.nota_medica', 'nota_medica_id expediente_id tipo_nota_id empleado_id fecha_hora sintomas diagnostico recomendaciones pronostico peso talla presion_arterial temperatura frecuencia_cardiaca glucosa saturacion_oxigeno'),
        ('expediente.nota_consulta', 'nota_medica_id cita_id'),
        ('expediente.nota_urgencia', 'nota_medica_id cita_id'),
        ('expediente.nota_hospitalizacion', 'nota_medica_id hospitalizacion_id'),
        ('incapacidad.tipo_incapacidad', 'tipo_incapacidad_id clave nombre descripcion'),
        ('incapacidad.incapacidad', 'incapacidad_id cita_id ramo_seguro_id tipo_incapacidad_id empleado_autoriza_id serie_folio fecha_expedicion fecha_inicio dias_autorizados documento_identificacion numero_identificacion'),
        ('incapacidad.incapacidad_afiliacion', 'incapacidad_id afiliacion_id'),
    ]
    c = Carga('csv_inventados')
    for tabla, columnas in plan:
        c.tabla(tabla, columnas.split(), filas[tabla.split('.')[1]])

    extra = f"""
-- Atributos inventados sobre filas que sí vienen del zip.
-- Primas: valores de referencia por clase de riesgo; la asignación a cada registro es inventada.
UPDATE afiliacion.registro_patronal SET
    clase    = 1 + registro_patronal_id % 5,
    fraccion = lpad((1 + registro_patronal_id * 7 % 276)::text, 3, '0'),
    prima    = (ARRAY[0.54355, 1.13065, 2.59840, 4.65325, 7.58875])[1 + registro_patronal_id % 5],
    estado   = CASE WHEN registro_patronal_id % 23 = 0 THEN 'Suspendido' ELSE 'Activo' END;

UPDATE organizacion.area_unidad SET piso_ala = 'Piso ' || (1 + area_unidad_id % 3)
 WHERE unidad_medica_id IN ({', '.join(map(str, sorted(activas)))});

UPDATE incapacidad.ramo_seguro SET descripcion = CASE clave
    WHEN 'EG'  THEN 'Padecimiento no relacionado con el trabajo'
    WHEN 'RT'  THEN 'Accidente o enfermedad con motivo del trabajo'
    ELSE 'Descanso antes y después del parto' END;
"""
    c.escribir('sql/21_carga_datos_inventados.sql', 'Carga de datos INVENTADOS (ficticios)', [
        ('organizacion.consultorio', 'consultorio_id'), ('personal.empleado', 'empleado_id'),
        ('derechohabiencia.derechohabiente', 'derechohabiente_id'), ('afiliacion.afiliacion', 'afiliacion_id'),
        ('derechohabiencia.registro_beneficiario', 'registro_beneficiario_id'), ('consulta.cita', 'cita_id'),
        ('farmacia.farmacia', 'farmacia_id'), ('farmacia.receta', 'receta_id'),
        ('farmacia.detalle_receta', 'detalle_receta_id'), ('laboratorio.solicitud_estudio', 'solicitud_estudio_id'),
        ('laboratorio.detalle_solicitud', 'detalle_solicitud_id'), ('laboratorio.resultado', 'resultado_id'),
        ('hospitalizacion.cama', 'cama_id'), ('hospitalizacion.hospitalizacion', 'hospitalizacion_id'),
        ('hospitalizacion.egreso', 'egreso_id'), ('expediente.expediente', 'expediente_id'),
        ('expediente.tipo_nota', 'tipo_nota_id'), ('expediente.nota_medica', 'nota_medica_id'),
        ('incapacidad.tipo_incapacidad', 'tipo_incapacidad_id'), ('incapacidad.incapacidad', 'incapacidad_id'),
    ], extra)


if __name__ == '__main__':
    main()
