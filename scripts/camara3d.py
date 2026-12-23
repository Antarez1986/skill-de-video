# -*- coding: utf-8 -*-
"""CÁMARA 3D: ángulos y movimientos reales alrededor de un objetivo, siempre dentro del escenario.

  angulos:     nivel (altura de ojos) · contrapicado (cámara baja, el sujeto se ve grande) · picado (cámara alta) · hombro (casi sobre el hombro, lateral) · dutch (inclinada, lente ancha)
  movimientos: empuje (dolly in) · retirada (dolly out) · orbita (gira alrededor) · grua (sube o baja) · paneo (la cámara gira sin moverse) · mano (cámara en mano) · deriva (casi quieta, avanza muy poco)
  camara3d_para(escenario, objetivo, plano, mov, angulo, lado)  →  {"a": cam_inicio, "b": cam_final, "mano": amplitud}
"""
import math
import numpy as np
from escenario3d import escenario

ANGULOS = ['nivel', 'contrapicado', 'picado', 'hombro', 'dutch']
DIST = dict(general=5.2, medio=3.2, primer_plano=2.0, detalle=1.45)
FOV = dict(general=66., medio=58., primer_plano=50., detalle=44.)
ALT = dict(nivel=1.35, contrapicado=.40, picado=2.5, hombro=1.5, dutch=1.15)
AZ = dict(nivel=.22, contrapicado=.30, picado=.40, hombro=.80, dutch=.45)
POR_PLANO = dict(general=['nivel', 'picado', 'dutch'], medio=['nivel', 'hombro', 'contrapicado'], primer_plano=['contrapicado', 'nivel', 'dutch', 'hombro'], detalle=['picado', 'nivel', 'contrapicado'])


def elegir_angulos(planos):
    """Un ángulo por escena según su plano; nunca el mismo ángulo dos veces seguidas y reparte los cinco."""
    usados = []; cuenta = {a: 0 for a in ANGULOS}
    for p in planos:
        cand = [a for a in POR_PLANO[p] if not usados or a != usados[-1]] or ANGULOS
        cand = sorted(cand, key=lambda a: (cuenta[a], POR_PLANO[p].index(a) if a in POR_PLANO[p] else 9)); usados.append(cand[0]); cuenta[cand[0]] += 1
    return usados


def _mirar(pos, obj):
    d = np.array(obj, np.float32) - np.array(pos, np.float32); return math.atan2(d[0], d[2]), math.atan2(d[1], math.hypot(d[0], d[2]))


def _clamp(pos, zona):
    return (float(np.clip(pos[0], *zona['x'])), float(np.clip(pos[1], *zona['y'])), float(np.clip(pos[2], *zona['z'])))


def _cam(E, T, dist, az, alt, fov, roll):
    zona = E['zona']; pos = _clamp((T[0] + math.sin(az) * dist, alt, T[2] - math.cos(az) * dist), zona); yaw, pitch = _mirar(pos, T)
    return dict(pos=list(map(float, pos)), yaw=float(yaw), pitch=float(pitch), roll=float(roll), fov=float(fov))


def camara3d_para(nombre, objetivo, plano='medio', mov='empuje', angulo='nivel', lado=1):
    E = escenario(nombre); T = np.array(objetivo, np.float32); dist = DIST[plano]; alt = ALT[angulo]; az = lado * AZ[angulo]
    fov = FOV[plano] + (24 if angulo == 'dutch' else 0); roll = lado * .17 if angulo == 'dutch' else 0.0
    a = dict(dist=dist, az=az, alt=alt, T=T.copy()); b = dict(a); mano = 0.0
    if mov == 'empuje': b['dist'] = dist * .70
    elif mov == 'retirada': a['dist'] = dist * .70
    elif mov == 'orbita': a['az'] = az - lado * .30; b['az'] = az + lado * .30
    elif mov == 'grua': a['alt'] = alt - .35; b['alt'] = alt + .50
    elif mov == 'paneo': a['T'] = T + np.array([-.55 * lado, 0, 0], np.float32); b['T'] = T + np.array([.55 * lado, 0, 0], np.float32)
    elif mov == 'mano': b['dist'] = dist * .94; mano = .006
    else: b['dist'] = dist * .93; mano = .0025   # deriva
    ca = _cam(E, a['T'], a['dist'], a['az'], a['alt'], fov, roll); cb = _cam(E, b['T'], b['dist'], b['az'], b['alt'], fov, roll)
    if mov == 'paneo': cb['pos'] = ca['pos']; cb['yaw'], cb['pitch'] = _mirar(ca['pos'], b['T'])       # la cámara no se mueve: solo gira
    da = float(np.linalg.norm(np.array(ca['pos']) - a['T'])); db = float(np.linalg.norm(np.array(cb['pos']) - b['T']))
    return dict(a=ca, b=cb, enfoque=[round(da, 2), round(db, 2)], mano=mano)
