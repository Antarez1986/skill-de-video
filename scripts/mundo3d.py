# -*- coding: utf-8 -*-
"""Capa `mundo3d`: fondo en 3D real con cámara animada, luz y profundidad de campo.

  {"tipo":"mundo3d","escenario":"aula|biblioteca|patio","luz":"dia_calido","res":.4,
   "camara3d":{"a":{pos,yaw,pitch,roll,fov},"b":{…},"mano":.004,"enfoque":[3.2,2.4]},      ← lo escribe director.py (o ponlo a mano; con solo "a" la cámara queda fija)
   "desenfoque":.5,"grano":.035,"aberracion":1.0,"mira_a":"alumno" | [x,y,z],
   "fondo":"tomas/toma_03",   ← usa un fondo renderizado en Blender (carpeta con 0001.png…); la cámara sigue siendo camara3d para ubicar a los personajes
   "pizarra":[ops…]}     ← explicación que se dibuja en el tablero del salón (ver pizarra.py); con pizarra, el director apunta la cámara al tablero
Los personajes `palitos` con "mundo": [x, z] (o {"spot":"frente"}) se ubican en el mundo: tamaño y lugar según la cámara.
`res` = fracción de la resolución final a la que se calcula el 3D (se escala con suavizado; más bajo = más rápido).
"""
import math, os
import numpy as np
from PIL import Image
from edicion_pro import _activo
import escenario3d as E3
import pizarra as PZ

_ULT = {}
_TEX = {}
_FONDOS = {}


def _fondo_externo(c, t, ini, W, H):
    """Fotograma del fondo renderizado fuera (Blender): carpeta con 0001.png, 0002.png… (1 = inicio de la escena)."""
    carpeta = c['fondo']; fps = c.get('fps', 30)
    if carpeta not in _FONDOS: _FONDOS[carpeta] = sorted(f for f in os.listdir(carpeta) if f.lower().endswith(('.png', '.jpg', '.jpeg')))
    fr = _FONDOS[carpeta]
    if not fr: return None
    k = min(len(fr) - 1, max(0, int((t - ini) * fps))); im = Image.open(os.path.join(carpeta, fr[k])).convert('RGB')
    return im if im.size == (W, H) else im.resize((W, H), Image.BICUBIC)


def _textura(c, E, t):
    """Textura del tablero en el instante t (se recalcula solo mientras se está escribiendo)."""
    ops = c.get('pizarra'); pz = E.get('pizarra')
    if not ops or not pz: return None
    fin = max([o.get('ini', 0) + (len(o.get('t', '')) / o.get('vel', 8.0) if o.get('op') == 'texto' else o.get('dur', 1.0) + (1.0 if o.get('op') in ('tabla', 'recta_num') else 0)) for o in ops] + [0]) + .2
    tq = round(min(t, fin) * 20) / 20; asp = (pz['v'][1] - pz['v'][0]) / (pz['u'][1] - pz['u'][0]); tam = (1280, max(256, int(1280 * asp)))
    clave = (id(ops), tq, tam)
    if _TEX.get('k') != clave: _TEX.update(k=clave, a=PZ.dibujar(ops, tq, tam, pz['tipo']))
    return _TEX['a']


def _suave(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def _lerp(a, b, k): return a + (b - a) * k


def camara_en(c, t, ini, fin):
    """Cámara (dict) y distancia de enfoque en el instante t, mezclando los cuadros clave a → b."""
    cm = c.get('camara3d') or {}
    a = cm.get('a') or dict(pos=(0, 1.3, .5), yaw=0, pitch=0, roll=0, fov=62); b = cm.get('b') or a
    k = _suave((t - ini) / max(.2, fin - ini))
    cam = dict(pos=[_lerp(a['pos'][i], b['pos'][i], k) for i in range(3)], yaw=_lerp(a['yaw'], b['yaw'], k), pitch=_lerp(a['pitch'], b['pitch'], k),
               roll=_lerp(a.get('roll', 0), b.get('roll', 0), k), fov=_lerp(a['fov'], b['fov'], k))
    m = cm.get('mano', 0.0)
    if m: cam['yaw'] += m * (math.sin(t * 2.7) + .5 * math.sin(t * 6.3 + 1)); cam['pitch'] += m * .8 * (math.sin(t * 2.1 + 2) + .5 * math.sin(t * 5.1)); cam['roll'] += m * .35 * math.sin(t * 1.7)
    enf = c.get('enfoque', cm.get('enfoque')); enf = _lerp(enf[0], enf[1], k) if isinstance(enf, list) else enf      # "enfoque": [d0, d1] en la capa = cambio de foco manual (rack focus)
    return cam, enf


def capa_mundo3d(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    cam, enf = camara_en(c, t, ini, fin if fin < dur + 1 else dur)
    if c.get('fondo') and os.path.isdir(c['fondo']):      # fondo 3D renderizado en Blender: la cámara sigue siendo la de camara3d (para colocar a los personajes)
        im = _fondo_externo(c, t, ini, R.W, R.H)
        if im is not None:
            L.paste(im.convert('RGBA'), (0, 0)); R._cam3d = dict(cam=cam, enfoque=enf, desenfoque=c.get('desenfoque', .5), escenario=c.get('escenario', 'aula')); return
    res = c.get('res', .4); w = max(64, int(R.W * res) // 2 * 2); h = max(96, int(R.H * res) // 2 * 2); luz = c.get('luz', 'dia_calido'); des = c.get('desenfoque', .5)
    E = E3.escenario(c.get('escenario', 'aula')); tex = _textura(c, E, t - ini); tq = round((t - ini) * 20) if tex is not None else 0
    clave = (c.get('escenario', 'aula'), tq, w, h, luz, round(enf or 0, 2), des, tuple(round(v, 4) for v in cam['pos']), round(cam['yaw'], 4), round(cam['pitch'], 4), round(cam['roll'], 4), round(cam['fov'], 2))
    if _ULT.get('clave') == clave: im = _ULT['im']      # cámara quieta: reutiliza el fotograma
    else:
        im, _ = E3.render(c.get('escenario', 'aula'), cam, w, h, t, luz, enf, des, tex_pizarra=tex); im = im.resize((R.W, R.H), Image.BICUBIC); _ULT.update(clave=clave, im=im)
    arr = None
    ca = c.get('aberracion', 1.0); gr = c.get('grano', .03)
    if ca or gr:
        arr = np.asarray(im, np.float32)
        if ca: s = max(1, int(round(ca * R.W / 540))); arr = np.stack([np.roll(arr[..., 0], s, 1), arr[..., 1], np.roll(arr[..., 2], -s, 1)], axis=2)
        if gr: rng = np.random.default_rng(int(t * 30) % 997); arr = arr + rng.normal(0, gr * 255, (R.H, R.W, 1)).astype(np.float32)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    L.paste(im.convert('RGBA'), (0, 0))
    R._cam3d = dict(cam=cam, enfoque=enf, desenfoque=des, escenario=c.get('escenario', 'aula'))


CAPAS = {'mundo3d': capa_mundo3d}
