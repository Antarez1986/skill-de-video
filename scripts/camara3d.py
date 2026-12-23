# -*- coding: utf-8 -*-
"""CÁMARA 3D: ángulos y movimientos reales alrededor de un objetivo, siempre dentro del escenario.

  angulos:     nivel (altura de ojos) · contrapicado (cámara baja, el sujeto se ve grande) · picado (cámara alta) · hombro (casi sobre el hombro, lateral) · dutch (inclinada, lente ancha)
  movimientos: empuje (dolly in) · retirada (dolly out) · orbita (gira alrededor) · grua (sube o baja) · paneo (la cámara gira sin moverse) · mano (cámara en mano) · deriva (casi quieta, avanza muy poco)
               vertigo (dolly zoom: la cámara se aleja y la lente se cierra; el sujeto no cambia de tamaño pero el fondo «se estira» → momento de descubrimiento)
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


def _prof(cam, p):
    """Profundidad (a lo largo de la mirada) del punto p respecto de la cámara: es la distancia que debe tener el enfoque."""
    y, pt = cam['yaw'], cam['pitch']; fwd = np.array([math.sin(y) * math.cos(pt), math.sin(pt), math.cos(y) * math.cos(pt)], np.float32)
    return float((np.array(p, np.float32) - np.array(cam['pos'], np.float32)) @ fwd)


def camara3d_para(nombre, objetivo, plano='medio', mov='empuje', angulo='nivel', lado=1, sujeto=None):
    E = escenario(nombre); T = np.array(objetivo, np.float32); dist = DIST[plano]; alt = ALT[angulo]; az = lado * AZ[angulo]
    fov = FOV[plano] + (24 if angulo == 'dutch' else 0); roll = lado * .17 if angulo == 'dutch' else 0.0
    a = dict(dist=dist, az=az, alt=alt, T=T.copy()); b = dict(a); mano = 0.0
    if mov == 'empuje': b['dist'] = dist * .70
    elif mov == 'retirada': a['dist'] = dist * .70
    elif mov == 'orbita': a['az'] = az - lado * .30; b['az'] = az + lado * .30
    elif mov == 'grua': a['alt'] = alt - .35; b['alt'] = alt + .50
    elif mov == 'paneo': a['T'] = T + np.array([-.55 * lado, 0, 0], np.float32); b['T'] = T + np.array([.55 * lado, 0, 0], np.float32)
    elif mov == 'mano': b['dist'] = dist * .94; mano = .006
    elif mov == 'vertigo': base = max(dist, 3.0); a['dist'] = base * .75; b['dist'] = base * 1.35          # nunca demasiado cerca: la cabeza no debe llenar la pantalla
    else: b['dist'] = dist * .93; mano = .0025   # deriva
    ca = _cam(E, a['T'], a['dist'], a['az'], a['alt'], fov, roll); cb = _cam(E, b['T'], b['dist'], b['az'], b['alt'], fov, roll)
    if mov == 'vertigo':      # mantiene el tamaño del sujeto: tan(fov/2) proporcional a la distancia
        da0 = float(np.linalg.norm(np.array(ca['pos']) - a['T'])); db0 = float(np.linalg.norm(np.array(cb['pos']) - b['T']))
        cb['fov'] = float(math.degrees(2 * math.atan(math.tan(math.radians(ca['fov']) / 2) * da0 / max(.5, db0))))
    if mov == 'paneo': cb['pos'] = ca['pos']; cb['yaw'], cb['pitch'] = _mirar(ca['pos'], b['T'])       # la cámara no se mueve: solo gira
    S = sujeto if sujeto is not None else objetivo      # el foco va al sujeto real (el personaje), no al punto de mira
    da, db = max(.5, _prof(ca, S)), max(.5, _prof(cb, S))
    return dict(a=ca, b=cb, enfoque=[round(da, 2), round(db, 2)], mano=mano)
