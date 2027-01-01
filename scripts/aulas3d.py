# -*- coding: utf-8 -*-
"""SALONES 3D: cinco aulas distintas, detalladas, con tablero donde se dibuja y muchas vistas de cámara.

  aula          salón clásico: tablero verde, pupitres de madera en filas, tarima del profesor, ventanas, bandera de Colombia, corcho, mapa, reloj
  aula_moderna  salón luminoso: pizarra blanca + pantalla de proyección, mesas de a dos con sillas de colores, ventanales con persianas, plantas
  aula_primaria salón de primaria: colores vivos, friso del abecedario, tablero bajo, mesitas pequeñas, tapete de lectura, casilleros, juguetes
  sala_computo  sala de informática: filas de computadores, pizarra y proyector, aire acondicionado, piso de baldosa
  aula_grupos   trabajo en equipo: cuatro islas de mesas con sillas, rincón de lectura, carteles

Cada salón trae: puntos (pizarra, centro, alumno…), spots donde poner al personaje (junto_pizarra, frente, pasillo, ventana, centro) y vistas de cámara fijas:
  pizarra_frontal · pov_alumno · pov_profesor · esquina_alta · cenital · rasante · tres_cuartos · contraluz
"""
import json, os
import numpy as np

COL = (.99, .82, .10), (.99, .82, .10), (.0, .22, .62), (.80, .10, .16)     # bandera de Colombia (arriba → abajo)


def _c(c, s, mat='madera', col=(.8, .8, .8), sombra=False, emi=None, top=None):
    d = dict(c=tuple(float(v) for v in c), s=tuple(float(v) for v in s), mat=mat, col=tuple(float(v) for v in col), sombra=sombra)
    if emi: d['emi'] = emi
    if top: d['top'] = top
    return d


def pupitre(x, z, col=(.84, .63, .39), silla=(.35, .45, .75), esc=1.0, cuaderno=(.9, .4, .4)):
    h = .70 * esc; m = (.33, .35, .40)
    b = [_c((x, h, z), (.72 * esc, .04, .50 * esc), 'madera', col), _c((x - .32 * esc, 0, z), (.04, h, .44 * esc), 'metal', m, True), _c((x + .32 * esc, 0, z), (.04, h, .44 * esc), 'metal', m, True),
         _c((x, .43 * esc, z - .55 * esc), (.40 * esc, .04, .40 * esc), 'color', silla), _c((x, .47 * esc, z - .75 * esc), (.40 * esc, .36 * esc, .03), 'color', silla), _c((x, 0, z - .55 * esc), (.06, .43 * esc, .06), 'metal', m)]
    if cuaderno: b.append(_c((x - .12 * esc, h + .04, z + .03), (.20 * esc, .012, .27 * esc), 'color', cuaderno))
    return b


def mesa(x, z, ancho=1.2, fondo=.6, h=.72, col=(.90, .86, .78), n_sillas=2, silla=(.95, .55, .25), lado=-1):
    b = [_c((x, h, z), (ancho, .04, fondo), 'madera', col), _c((x - ancho / 2 + .04, 0, z), (.04, h, fondo - .06), 'metal', (.3, .32, .38), True), _c((x + ancho / 2 - .04, 0, z), (.04, h, fondo - .06), 'metal', (.3, .32, .38), True)]
    for k in range(n_sillas):
        sx = x + (k - (n_sillas - 1) / 2) * (ancho / max(1, n_sillas)); zz = z + lado * (fondo / 2 + .28)
        b += [_c((sx, .42, zz), (.38, .04, .38), 'color', silla), _c((sx, .46, zz + lado * .19), (.38, .34, .03), 'color', silla)]
    return b


def escritorio_profesor(x, z, y0=0.0, compu=True, col=(.55, .36, .20)):
    b = [_c((x, y0 + .76, z), (1.5, .05, .70), 'madera', col), _c((x - .70, y0, z), (.05, .76, .62), 'madera', tuple(np.array(col) * .8), True), _c((x + .70, y0, z), (.05, .76, .62), 'madera', tuple(np.array(col) * .8), True), _c((x, y0 + .2, z + .3), (1.35, .55, .03), 'madera', tuple(np.array(col) * .85))]
    if compu: b += [_c((x - .25, y0 + .81, z + .05), (.46, .28, .03), 'pantalla', (.1, .1, .12)), _c((x - .25, y0 + .81, z + .03), (.10, .12, .05), 'metal', (.25, .25, .28)), _c((x - .25, y0 + .81, z - .22), (.40, .015, .14), 'metal', (.18, .18, .2)), _c((x + .35, y0 + .81, z - .05), (.22, .05, .30), 'color', (.9, .85, .3))]
    return b


def estante(x, z, ancho=1.2, alto=1.9, fondo=.35, cara='x+'):
    s = (fondo, alto, ancho) if cara in ('x+', 'x-') else (ancho, alto, fondo); return [_c((x, 0, z), s, 'libros', (.5, .33, .2), True, top='madera')]


def planta(x, z, alto=.9):
    return [_c((x, 0, z), (.28, .26, .28), 'color', (.7, .4, .28), True), _c((x, .26, z), (.42, alto * .55, .42), 'hojas', (.2, .55, .25), True), _c((x, .26 + alto * .45, z), (.30, alto * .4, .30), 'hojas', (.28, .62, .3))]


def basurero(x, z): return [_c((x, 0, z), (.28, .36, .28), 'metal', (.35, .38, .45), True)]


def lampara_fl(x, y, z, largo=1.2, eje='z'):
    return _c((x, y, z), (.16, .05, largo) if eje == 'z' else (largo, .05, .16), 'color', (.95, .95, .9), emi=2.2)


def ventilador(x, y, z): return [_c((x, y, z), (.12, .1, .12), 'metal', (.3, .3, .3)), _c((x, y + .08, z), (1.1, .015, .12), 'metal', (.8, .8, .78)), _c((x, y + .08, z), (.12, .015, 1.1), 'metal', (.8, .8, .78))]


def _clamp(p, S, m=.2): return (float(np.clip(p[0], S['x0'] + m, S['x1'] - m)), float(np.clip(p[1], .2, S['y1'] - .1)), float(np.clip(p[2], S['z0'] + m, S['z1'] - m)))


def carteles_disponibles():
    """Carteles de assets_salon/carteles.json cuyo archivo existe (los crea crear_carteles.py; puedes añadir los tuyos)."""
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets_salon'); ruta = os.path.join(base, 'carteles.json')
    try: lista = json.load(open(ruta, encoding='utf-8'))
    except Exception: return []
    return [e['archivo'] for e in lista if os.path.exists(os.path.join(base, e['archivo']))]


def _poner_carteles(E, desfase=0):
    """Cambia cada rectángulo «cartel» de color por un cartel con imagen, repartiéndolos para que no se repitan en un mismo salón."""
    pos = carteles_disponibles(); k = desfase
    if not pos: return
    for P in E['planos']:
        if not isinstance(P, dict): continue
        for i, d in enumerate(P.get('deco', [])):
            if d['t'] == 'cartel': P['deco'][i] = dict(t='imagen', u=d['u'], v=d['v'], ruta=pos[k % len(pos)]); k += 1


def _final(E, bx=None):
    """Completa el salón: tablero, puntos de interés y vistas de cámara fijas."""
    S = E['sala']; E['pizarra'] = None; _poner_carteles(E, sum(map(ord, E['nombre'])) % 5)
    for k, P in enumerate(E['planos']):
        if isinstance(P, dict):
            for d in P.get('deco', []):
                if d['t'] == 'pizarra': E['pizarra'] = dict(plano=k, u=d['u'], v=d['v'], tipo=d.get('tipo', 'verde'))
    cx, cz = (S['x0'] + S['x1']) / 2, (S['z0'] + S['z1']) / 2; pz = E['pizarra']; bcx = (pz['u'][0] + pz['u'][1]) / 2; bcy = (pz['v'][0] + pz['v'][1]) / 2; bz = S['z1']
    E['puntos'].update(pizarra=(bcx, bcy, bz - .05), centro=(cx, 1.0, cz)); E.setdefault('zona', dict(x=(S['x0'] + .4, S['x1'] - .4), y=(.3, S['y1'] - .25), z=(S['z0'] + .3, S['z1'] - 1.6)))
    V = dict(pizarra_frontal=((bcx, 1.45, bz - 3.4), (bcx, bcy, bz), 56), pov_alumno=((bcx + .9, 1.05, S['z0'] + (S['z1'] - S['z0']) * .42), (bcx, bcy, bz), 62),
             pov_profesor=((bcx - .5, 1.62, bz - 1.0), (cx, 1.0, S['z0'] + 1.0), 72), esquina_alta=((S['x1'] - .25, S['y1'] - .3, S['z0'] + .35), (S['x0'] + 1.2, .6, S['z1'] - 1.8), 76),
             cenital=((cx, S['y1'] - .1, cz), (cx, 0.0, cz + .45), 88), rasante=((cx - 1.2, .22, S['z0'] + .5), (cx + .5, .55, S['z1'] - 1.2), 72),
             tres_cuartos=((S['x1'] - .5, 1.5, S['z0'] + 2.2), (bcx - .3, bcy, bz), 60), contraluz=((S['x1'] - .4, 1.15, cz - .5), (S['x0'] + .2, 1.7, cz + .6), 66))
    E['vistas'] = {k: dict(pos=_clamp(p, S), target=t, fov=f) for k, (p, t, f) in V.items()}
    return E


# ───────────────────────── 1 · aula clásica ─────────────────────────
def aula():
    S = dict(x0=-3., x1=3., y0=0., y1=3., z0=0., z1=8.5); cajas = []
    cols = [(.84, .63, .39), (.78, .58, .34)]
    for j, z in enumerate((2.7, 3.9, 5.1)):
        for i, x in enumerate((-2.2, -.75, .75, 2.2)): cajas += pupitre(x, z, cols[(i + j) % 2], silla=[(.35, .45, .75), (.85, .5, .25)][(i + j) % 2])
    cajas += [_c((0, 0, 7.75), (5.2, .12, 1.5), 'madera', (.45, .30, .2)), *escritorio_profesor(.0, 7.6, y0=.12), _c((.55, .12, 7.0), (.42, .04, .42), 'color', (.35, .45, .75)), *estante(2.75, 6.6, 1.4, 1.9), *planta(-2.6, 7.9), *basurero(2.6, 1.0), *planta(2.6, 8.1, .8)]
    for z in (1.8, 4.3, 6.8):
        for x in (-1.3, 1.3): cajas.append(lampara_fl(x, 2.93, z))
    cajas += ventilador(0, 2.85, 3.3) + ventilador(0, 2.85, 6.2)
    izq = dict(m='pared_deco', eje='z', arriba=(.96, .89, .74), zocalo=(.44, .66, .77), deco=[dict(t='ventana', u=(1.0, 2.6), v=(1.0, 2.5)), dict(t='ventana', u=(3.4, 5.0), v=(1.0, 2.5), persiana=.25), dict(t='ventana', u=(5.8, 7.4), v=(1.0, 2.5)), dict(t='cartel', u=(.15, .7), v=(1.4, 2.0), col=(.95, .6, .45))])
    der = dict(m='pared_deco', eje='z', arriba=(.96, .89, .74), zocalo=(.44, .66, .77), deco=[dict(t='puerta', u=(1.0, 2.1), v=(0, 2.1)), dict(t='corcho', u=(2.7, 4.5), v=(1.15, 2.15)), dict(t='cartel', u=(4.8, 5.5), v=(1.3, 2.1), col=(.5, .78, .6)),
                                                                                              dict(t='franjas', u=(6.0, 7.6), v=(1.5, 2.4), cols=COL), dict(t='cartel', u=(7.8, 8.3), v=(1.4, 2.0), col=(.95, .85, .4))])
    fondo = dict(m='pared_deco', eje='x', arriba=(.96, .89, .74), zocalo=(.44, .66, .77), deco=[dict(t='pizarra', u=(-2.1, 2.1), v=(.95, 2.3), tipo='verde'), dict(t='circ', u=2.55, v=2.7, r=.17, manecillas=True), dict(t='abecedario', u=(-2.1, 2.1), v=(2.42, 2.7)), dict(t='mapa', u=(-2.9, -2.35), v=(1.1, 2.0))])
    frente = dict(m='pared_deco', eje='x', arriba=(.96, .89, .74), zocalo=(.44, .66, .77), deco=[dict(t='cartel', u=(-1.5, 1.5), v=(1.4, 2.2), col=(.95, .75, .55))])
    E = dict(nombre='aula', sala=S, planos=[izq, der, dict(m='piso_madera'), dict(m='techo', paneles=[(-1.4, -.5, 1.2, 2.4), (.5, 1.4, 1.2, 2.4), (-1.4, -.5, 3.7, 4.9), (.5, 1.4, 3.7, 4.9), (-1.4, -.5, 6.2, 7.4), (.5, 1.4, 6.2, 7.4)]), frente, fondo], cajas=cajas,
             ventanas=[], vent_y=(1, 2), lamparas=[(x, 2.8, z) for x in (-1.3, 1.3) for z in (1.8, 4.3, 6.8)], puntos=dict(alumno=(.8, 1.0, 5.2), ventana=(-2.9, 1.6, 4.0), puerta=(2.9, 1.1, 1.5), escritorio=(0, 1.0, 7.6)),
             spots=dict(junto_pizarra=(2.45, 0, 7.0), frente=(0.0, 0, 6.2), pasillo=(0.0, 0, 2.0), ventana=(-1.6, 0, 3.2), centro=(0, 0, 4.0)), sol_dir=(-.62, .55, .34))
    return _final(E)


# ───────────────────────── 2 · aula moderna ─────────────────────────
def aula_moderna():
    S = dict(x0=-3.5, x1=3.5, y0=0., y1=3.2, z0=0., z1=9.); cajas = []; sc = [(.95, .55, .25), (.2, .65, .7), (.9, .75, .2), (.55, .4, .75)]
    for j, z in enumerate((2.8, 4.2, 5.6)):
        for i, x in enumerate((-2.4, -.8, .8, 2.4)): cajas += mesa(x, z, 1.2, .6, .72, (.95, .94, .90), 2, sc[(i + j) % 4])
    cajas += [*escritorio_profesor(-1.8, 8.0, 0, True, (.85, .85, .88)), _c((-1.8, .5, 7.2), (.4, .04, .4), 'color', (.2, .65, .7)), *planta(-3.1, 8.5, 1.1), *planta(3.1, 1.0, 1.0), *estante(-3.15, 5.0, 1.8, 1.0), *basurero(3.0, 8.4)]
    for z in (2.0, 4.5, 7.0):
        for x in (-2.0, 0, 2.0): cajas.append(lampara_fl(x, 3.13, z, 1.6, 'x'))
    cajas.append(_c((.0, 3.0, 5.0), (.35, .15, .4), 'metal', (.25, .25, .3)))      # proyector
    izq = dict(m='pared_deco', eje='z', arriba=(.97, .97, .96), zocalo=(.80, .86, .93), zocalo_h=.15, deco=[dict(t='ventana', u=(.8, 3.0), v=(.9, 2.8), persiana=.3), dict(t='ventana', u=(3.6, 5.8), v=(.9, 2.8), persiana=.3), dict(t='ventana', u=(6.4, 8.4), v=(.9, 2.8), persiana=.3)])
    der = dict(m='pared_deco', eje='z', arriba=(.97, .97, .96), zocalo=(.80, .86, .93), zocalo_h=.15, deco=[dict(t='puerta', u=(1.0, 2.1), v=(0, 2.1), col=(.9, .9, .92)), dict(t='cartel', u=(3.0, 4.2), v=(1.2, 2.2), col=(.4, .75, .85)), dict(t='cartel', u=(4.6, 5.8), v=(1.2, 2.2), col=(.95, .7, .4)), dict(t='corcho', u=(6.2, 8.0), v=(1.1, 2.2)), dict(t='circ', u=2.7, v=2.75, r=.16, manecillas=True)])
    fondo = dict(m='pared_deco', eje='x', arriba=(.72, .85, .95), zocalo=(.72, .85, .95), zocalo_h=.0, deco=[dict(t='pizarra', u=(-3.1, .5), v=(.9, 2.25), tipo='blanca'), dict(t='proyeccion', u=(1.0, 3.2), v=(1.2, 2.6), emi=.25)])
    frente = dict(m='pared_deco', eje='x', arriba=(.97, .97, .96), zocalo=(.80, .86, .93), zocalo_h=.15, deco=[dict(t='cartel', u=(-1.2, 1.2), v=(1.5, 2.3), col=(.6, .8, .9))])
    E = dict(nombre='aula_moderna', sala=S, planos=[izq, der, dict(m='piso_baldosa'), dict(m='techo', paneles=[(x - .7, x + .7, z - .1, z + .1) for x in (-2, 0, 2) for z in (2.0, 4.5, 7.0)]), frente, fondo], cajas=cajas, ventanas=[], vent_y=(1, 2),
             lamparas=[(x, 3.0, z) for x in (-2, 0, 2) for z in (2.0, 4.5, 7.0)], puntos=dict(alumno=(.8, 1.0, 5.6), ventana=(-3.4, 1.7, 4.5), escritorio=(-1.8, 1.0, 8.0)),
             spots=dict(junto_pizarra=(-.2 + 1.3, 0, 7.8), frente=(-1.3, 0, 7.0), pasillo=(0, 0, 2.0), ventana=(-2.0, 0, 3.6), centro=(0, 0, 4.2)), sol_dir=(-.58, .6, .30), sol_k=.5)
    return _final(E)


# ───────────────────────── 3 · aula de primaria ─────────────────────────
def aula_primaria():
    S = dict(x0=-3.2, x1=3.2, y0=0., y1=2.9, z0=0., z1=8.); cajas = []; sc = [(.95, .35, .35), (.3, .6, .95), (.98, .8, .2), (.35, .8, .5)]
    cajas.append(_c((0, 0, 3.3), (3.4, .02, 3.0), 'tela', (.35, .55, .85)))                       # tapete de lectura
    for j, z in enumerate((5.4, 6.6)):
        for i, x in enumerate((-2.1, -.7, .7, 2.1)): cajas += mesa(x, z, 1.0, .55, .52, [(.98, .85, .5), (.7, .88, .95)][(i + j) % 2], 2, sc[(i + j) % 4])
    for i in range(5): cajas += [_c((3.0, 0, 1.3 + i * 1.0), (.4, .9 + .15 * (i % 2), .9), 'color', sc[i % 4], True)]       # casilleros
    for x, z, k in ((-.7, 3.0, 0), (.4, 3.5, 1), (-.2, 4.0, 2), (1.0, 2.6, 3)): cajas.append(_c((x, .0, z), (.26, .26, .26), 'color', sc[k]))          # cubos de juguete
    cajas += [*escritorio_profesor(-2.2, 7.4, 0, False, (.8, .6, .35)), *planta(-3.0, 1.0, .9), *planta(2.7, 7.6, .9), *estante(-3.0, 4.0, 1.6, 1.3), *basurero(2.8, .6)]
    for z in (2.0, 4.5, 6.8): cajas.append(lampara_fl(0, 2.83, z, 1.8, 'x'))
    cajas += ventilador(0, 2.78, 3.6)
    izq = dict(m='pared_deco', eje='z', arriba=(1.0, .93, .62), zocalo=(.45, .75, .9), zocalo_h=.9, deco=[dict(t='ventana', u=(1.0, 2.8), v=(.95, 2.4), persiana=.0), dict(t='ventana', u=(4.0, 5.8), v=(.95, 2.4)), dict(t='cartel', u=(6.4, 7.5), v=(1.3, 2.2), col=(.95, .5, .5))])
    der = dict(m='pared_deco', eje='z', arriba=(1.0, .93, .62), zocalo=(.45, .75, .9), zocalo_h=.9, deco=[dict(t='puerta', u=(.3, 1.2), v=(0, 2.0)), dict(t='corcho', u=(6.0, 7.6), v=(1.2, 2.2)), dict(t='cartel', u=(2.9, 3.8), v=(1.7, 2.5), col=(.5, .8, .7)), dict(t='cartel', u=(4.2, 5.1), v=(1.7, 2.5), col=(.95, .8, .4))])
    fondo = dict(m='pared_deco', eje='x', arriba=(1.0, .93, .62), zocalo=(.45, .75, .9), zocalo_h=.9, deco=[dict(t='abecedario', u=(-3.0, 3.0), v=(2.35, 2.7)), dict(t='pizarra', u=(-2.4, 1.2), v=(.75, 1.95), tipo='verde'), dict(t='franjas', u=(1.7, 2.9), v=(1.5, 2.1), cols=COL), dict(t='circ', u=2.4, v=1.1, r=.16, manecillas=True)])
    frente = dict(m='pared_deco', eje='x', arriba=(1.0, .93, .62), zocalo=(.45, .75, .9), zocalo_h=.9, deco=[dict(t='mapa', u=(-1.3, 1.3), v=(1.1, 2.2)), dict(t='cartel', u=(-3.0, -2.0), v=(1.3, 2.2), col=(.9, .5, .7))])
    E = dict(nombre='aula_primaria', sala=S, planos=[izq, der, dict(m='piso_baldosa'), dict(m='techo', paneles=[(-.9, .9, z - .1, z + .1) for z in (2.0, 4.5, 6.8)]), frente, fondo], cajas=cajas, ventanas=[], vent_y=(1, 2),
             lamparas=[(0, 2.7, 2.0), (0, 2.7, 4.5), (0, 2.7, 6.8)], puntos=dict(alumno=(0, .8, 4.0), ventana=(-3.1, 1.6, 2.0), tapete=(0, .5, 3.3)), spots=dict(junto_pizarra=(1.7, 0, 7.2), frente=(-.6, 0, 6.2), tapete=(0, 0, 3.4), pasillo=(0, 0, 1.8), centro=(0, 0, 4.0)),
             zona=dict(x=(-2.8, 2.6), y=(.3, 2.6), z=(.3, 6.4)), sol_dir=(-.62, .55, .34))
    return _final(E)


# ───────────────────────── 4 · sala de informática ─────────────────────────
def sala_computo():
    S = dict(x0=-3.5, x1=3.5, y0=0., y1=3.0, z0=0., z1=9.5); cajas = []
    for lado in (-1, 1):
        for z in (2.2, 3.8, 5.4, 7.0):
            x = lado * 2.45
            cajas += [_c((x, .74, z), (1.1, .04, .8), 'madera', (.78, .78, .8)), _c((x - .5 * lado, 0, z), (.04, .74, .74), 'metal', (.3, .32, .38), True), _c((x + .5 * lado, 0, z), (.04, .74, .74), 'metal', (.3, .32, .38), True),
                      _c((x, .78, z + .15), (.5, .32, .04), 'pantalla', (.1, .1, .12)), _c((x, .78, z + .13), (.10, .14, .05), 'metal', (.2, .2, .22)), _c((x, .78, z - .12), (.42, .015, .14), 'metal', (.18, .18, .2)),
                      _c((x - .36 * lado, .78, z + .1), (.16, .34, .30), 'metal', (.25, .26, .3)), _c((x, .45, z - .62), (.42, .05, .42), 'color', (.2, .22, .3)), _c((x, .5, z - .82), (.42, .38, .04), 'color', (.2, .22, .3)), _c((x, 0, z - .62), (.07, .45, .07), 'metal', (.3, .3, .34))]
    cajas += [*escritorio_profesor(-1.2, 8.7, 0, True, (.35, .38, .45)), *planta(3.0, 9.0, 1.0), *basurero(-3.1, 1.0), _c((0, 2.95, 5.0), (.35, .15, .4), 'metal', (.25, .25, .3))]
    for z in (2.0, 4.0, 6.0, 8.0):
        for x in (-1.6, 1.6): cajas.append(lampara_fl(x, 2.93, z, 1.4, 'x'))
    izq = dict(m='pared_deco', eje='z', arriba=(.84, .88, .94), zocalo=(.30, .36, .48), zocalo_h=1.0, deco=[dict(t='ventana', u=(1.0, 2.6), v=(1.3, 2.5), persiana=.9), dict(t='ventana', u=(4.0, 5.6), v=(1.3, 2.5), persiana=.9), dict(t='rect', u=(7.0, 8.2), v=(2.2, 2.7), col=(.9, .9, .92)), dict(t='cartel', u=(8.4, 9.2), v=(1.4, 2.2), col=(.4, .7, .9))])
    der = dict(m='pared_deco', eje='z', arriba=(.84, .88, .94), zocalo=(.30, .36, .48), zocalo_h=1.0, deco=[dict(t='puerta', u=(.8, 1.9), v=(0, 2.1), col=(.5, .55, .6)), dict(t='rect', u=(3.0, 4.4), v=(2.15, 2.65), col=(.93, .93, .95)), dict(t='cartel', u=(5.0, 6.2), v=(1.3, 2.3), col=(.35, .75, .6)), dict(t='cartel', u=(6.6, 7.8), v=(1.3, 2.3), col=(.95, .7, .4))])
    fondo = dict(m='pared_deco', eje='x', arriba=(.84, .88, .94), zocalo=(.30, .36, .48), zocalo_h=1.0, deco=[dict(t='pizarra', u=(-3.0, -.2), v=(1.0, 2.3), tipo='blanca'), dict(t='proyeccion', u=(.4, 2.9), v=(1.1, 2.6), emi=.3), dict(t='circ', u=-3.2, v=2.7, r=.14, manecillas=True)])
    frente = dict(m='pared_deco', eje='x', arriba=(.84, .88, .94), zocalo=(.30, .36, .48), zocalo_h=1.0, deco=[dict(t='cartel', u=(-2, 2), v=(1.6, 2.4), col=(.5, .7, .95))])
    E = dict(nombre='sala_computo', sala=S, planos=[izq, der, dict(m='piso_baldosa'), dict(m='techo', paneles=[(x - .7, x + .7, z - .1, z + .1) for x in (-1.6, 1.6) for z in (2.0, 4.0, 6.0, 8.0)]), frente, fondo], cajas=cajas, ventanas=[], vent_y=(1, 2),
             lamparas=[(x, 2.85, z) for x in (-1.6, 1.6) for z in (2.0, 4.0, 6.0, 8.0)], puntos=dict(alumno=(2.2, 1.0, 5.4), pantalla=(2.45, 1.0, 5.5), escritorio=(-1.2, 1.0, 8.7)), spots=dict(junto_pizarra=(.0, 0, 8.3), frente=(-1.2, 0, 7.4), pasillo=(0, 0, 3.0), centro=(0, 0, 5.0)),
             zona=dict(x=(-3.0, 3.0), y=(.3, 2.8), z=(.3, 7.4)), sol_dir=(-.58, .6, .30), sol_k=.6)
    return _final(E)


# ───────────────────────── 5 · trabajo en equipo ─────────────────────────
def aula_grupos():
    S = dict(x0=-3.5, x1=3.5, y0=0., y1=3.0, z0=0., z1=8.5); cajas = []; sc = [(.35, .6, .95), (.95, .5, .3), (.4, .8, .5), (.9, .75, .25)]
    for g, (gx, gz) in enumerate(((-1.7, 3.2), (1.7, 3.2), (-1.7, 5.7), (1.7, 5.7))):
        cajas += [_c((gx, .72, gz), (1.5, .04, 1.0), 'madera', [(.9, .8, .6), (.75, .85, .9), (.85, .9, .7), (.95, .85, .7)][g]), _c((gx - .65, 0, gz), (.05, .72, .9), 'metal', (.3, .32, .38), True), _c((gx + .65, 0, gz), (.05, .72, .9), 'metal', (.3, .32, .38), True)]
        for dx, dz, lado in ((-.4, -.78, 1), (.4, -.78, 1), (-.4, .78, -1), (.4, .78, -1)):
            cajas += [_c((gx + dx, .43, gz + dz), (.38, .04, .38), 'color', sc[g]), _c((gx + dx, .47, gz + dz - lado * .19), (.38, .34, .03), 'color', sc[g])]
        cajas.append(_c((gx, .76, gz), (.22, .1, .22), 'color', sc[(g + 1) % 4]))
    cajas += [*escritorio_profesor(2.2, 7.7, 0, True, (.55, .36, .2)), *estante(-3.25, 7.2, 1.8, 1.4), _c((-2.4, 0, 1.2), (1.4, .02, 1.4), 'tela', (.75, .45, .3)), _c((-2.9, .0, 1.2), (.3, .45, 1.0), 'color', (.9, .5, .4)), *planta(3.0, .8, 1.0), *basurero(-3.1, 8.2)]
    for z in (2.0, 4.5, 7.0):
        for x in (-1.7, 1.7): cajas.append(lampara_fl(x, 2.93, z, 1.5))
    izq = dict(m='pared_deco', eje='z', arriba=(.96, .90, .78), zocalo=(.55, .75, .6), deco=[dict(t='ventana', u=(1.0, 2.8), v=(1.0, 2.5)), dict(t='ventana', u=(3.8, 5.6), v=(1.0, 2.5), persiana=.4), dict(t='cartel', u=(6.2, 7.0), v=(1.4, 2.2), col=(.9, .6, .6))])
    der = dict(m='pared_deco', eje='z', arriba=(.96, .90, .78), zocalo=(.55, .75, .6), deco=[dict(t='puerta', u=(.9, 2.0), v=(0, 2.1)), dict(t='corcho', u=(3.0, 5.0), v=(1.1, 2.2)), dict(t='cartel', u=(5.4, 6.2), v=(1.3, 2.2), col=(.5, .75, .9)), dict(t='cartel', u=(6.5, 7.3), v=(1.3, 2.2), col=(.95, .8, .4)), dict(t='franjas', u=(7.5, 8.3), v=(1.7, 2.3), cols=COL)])
    fondo = dict(m='pared_deco', eje='x', arriba=(.96, .90, .78), zocalo=(.55, .75, .6), deco=[dict(t='pizarra', u=(-3.0, 1.0), v=(.95, 2.3), tipo='verde'), dict(t='circ', u=2.6, v=2.6, r=.17, manecillas=True), dict(t='mapa', u=(1.4, 2.8), v=(1.0, 1.9))])
    frente = dict(m='pared_deco', eje='x', arriba=(.96, .90, .78), zocalo=(.55, .75, .6), deco=[dict(t='abecedario', u=(-3.2, 3.2), v=(2.3, 2.6)), dict(t='cartel', u=(-1.2, 1.2), v=(1.1, 2.0), col=(.95, .75, .55))])
    E = dict(nombre='aula_grupos', sala=S, planos=[izq, der, dict(m='piso_madera'), dict(m='techo', paneles=[(x - .8, x + .8, z - .1, z + .1) for x in (-1.7, 1.7) for z in (2.0, 4.5, 7.0)]), frente, fondo], cajas=cajas, ventanas=[], vent_y=(1, 2),
             lamparas=[(x, 2.8, z) for x in (-1.7, 1.7) for z in (2.0, 4.5, 7.0)], puntos=dict(alumno=(0, 1.0, 4.5), grupo=(-1.7, .9, 3.2), rincon=(-2.6, .6, 1.2)), spots=dict(junto_pizarra=(1.6, 0, 7.6), frente=(-.8, 0, 7.0), pasillo=(0, 0, 1.4), rincon=(-1.6, 0, 1.5), centro=(0, 0, 4.4)),
             zona=dict(x=(-3.0, 3.0), y=(.3, 2.8), z=(.3, 6.6)), sol_dir=(-.62, .55, .34), sol_k=.8)
    return _final(E)


AULAS = {'aula': aula, 'aula_moderna': aula_moderna, 'aula_primaria': aula_primaria, 'sala_computo': sala_computo, 'aula_grupos': aula_grupos}
