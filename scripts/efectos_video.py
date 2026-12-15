# -*- coding: utf-8 -*-
"""Efectos de video por escena + tomas de cámara extra (ver references/26).

En el storyboard, dentro de una escena:   "efectos": [ {"tipo":"onda","ini":.2,"fin":1.0,"x":.5,"y":.45}, {"tipo":"glitch","ini":0,"fin":.4} ]
(ini/fin en segundos de la escena; todos aceptan "fuerza" 0–2.)

  lineas_velocidad  líneas de manga (radial u "horizontal")      onda        onda de choque desde (x,y)
  glitch            cortes y desfase RGB (error / sorpresa)      spotlight   oscurece todo menos un círculo (x,y,radio): señala una cifra
  lupa              lente de aumento sobre (x,y,radio)           destello    destello de lente en (x,y)
  crt               líneas de monitor antiguo + viñeta           blanco_negro / sepia / duotono   color para recuerdos, errores, «antes»
  pixelar           mosaico                                      parpadeo    parpadeo de luz (aviso)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PRESETS_NUEVOS = {
    'paneo_der':  {'zoom': 1.2, 'x': [-.10, .10]},                 'paneo_izq': {'zoom': 1.2, 'x': [.10, -.10]},
    'tilt_arriba': {'zoom': 1.2, 'y': [.08, -.08]},                'tilt_abajo': {'zoom': 1.2, 'y': [-.08, .08]},
    'holandes':   {'rot': [-6, -4], 'zoom': [1.12, 1.2]},
    'grua':       {'y': [.10, -.06], 'zoom': [1.25, 1.0], 'motion_blur': .25},
    'seguimiento': {'x': [-.08, .08], 'mano': .003, 'zoom': 1.12},
    'reaccion':   {'zoom': [1.0, 1.5], 'foco': {'de': [.5, .5], 'a': [.5, .38]}, 'motion_blur': .4},
    'deriva':     {'zoom': [1.05, 1.12], 'x': [-.02, .02], 'mano': .002},
    'plano_general': {'zoom': 1.0}, 'plano_medio': {'zoom': 1.3, 'foco': [.5, .58]},
    'primer_plano': {'zoom': 1.75, 'foco': [.5, .42]}, 'plano_detalle': {'zoom': 2.3, 'foco': [.5, .45]},
}


def _env(u, suave=.18):
    u = min(1, max(0, u)); return min(1, u / suave, (1 - u) / suave) if suave else 1.0


def _rng(t, f=12): return np.random.default_rng(int(t * f) * 7919 + 13)


def lineas_velocidad(R, im, e, u, t):
    W, H = im.size; k = e.get('fuerza', 1.0) * _env(u); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); rng = _rng(t)
    cx, cy = e.get('x', .5) * W, e.get('y', .5) * H; n = int(46 * k) + 6; col = tuple(int(e.get('color', '#ffffff').lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    for _ in range(n):
        if e.get('modo', 'radial') == 'horizontal':
            y = rng.random() * H; x0 = rng.random() * W; d.line([(x0, y), (x0 + W * rng.uniform(.15, .5), y)], fill=col + (int(170 * k),), width=int(rng.uniform(2, 7) * R.s))
        else:
            a = rng.random() * 2 * math.pi; r0 = max(W, H) * rng.uniform(.28, .5); r1 = max(W, H) * rng.uniform(.62, 1.1); w = rng.uniform(.006, .02)
            d.polygon([(cx + math.cos(a - w) * r1, cy + math.sin(a - w) * r1), (cx + math.cos(a + w) * r1, cy + math.sin(a + w) * r1), (cx + math.cos(a) * r0, cy + math.sin(a) * r0)], fill=col + (int(200 * k),))
    out = im.convert('RGBA'); out.alpha_composite(ov); return out.convert('RGB')


def onda(R, im, e, u, t):
    W, H = im.size; a = np.asarray(im); cx, cy = e.get('x', .5) * W, e.get('y', .5) * H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx, dy = xx - cx, yy - cy; d = np.sqrt(dx * dx + dy * dy) + 1e-3
    Rr = u * math.hypot(W, H) * .8; ancho = max(W, H) * .09; amp = e.get('fuerza', 1.0) * W * .06 * (1 - u * .6)
    m = np.exp(-((d - Rr) / ancho) ** 2); off = np.sin((d - Rr) / ancho * math.pi) * m * amp
    x2 = np.clip(xx + dx / d * off, 0, W - 1).astype(np.int32); y2 = np.clip(yy + dy / d * off, 0, H - 1).astype(np.int32)
    out = Image.fromarray(a[y2, x2])
    ring = (m * (1 - u) * 150).astype(np.float32)[..., None]; arr = np.asarray(out).astype(np.float32) + ring; return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def glitch(R, im, e, u, t):
    W, H = im.size; a = np.asarray(im).copy(); rng = _rng(t, 20); k = e.get('fuerza', 1.0)
    for _ in range(int(6 * k) + 2):
        y0 = int(rng.random() * H); h = int(rng.uniform(.01, .07) * H); dx = int(rng.uniform(-.09, .09) * W * k); a[y0:y0 + h] = np.roll(a[y0:y0 + h], dx, axis=1)
    s = int(W * .012 * k) + 1; a[..., 0] = np.roll(a[..., 0], s, axis=1); a[..., 2] = np.roll(a[..., 2], -s, axis=1); return Image.fromarray(a)


def spotlight(R, im, e, u, t):
    W, H = im.size; k = _env(u, .25) * min(1.0, e.get('fuerza', 1.0)); cx, cy = e.get('x', .5) * W, e.get('y', .3) * H; r = e.get('radio', .22) * W
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    m = np.clip((d - r) / (r * .5), 0, 1)[..., None] * k * .72; a = np.asarray(im).astype(np.float32) * (1 - m) + np.array([8, 4, 20], np.float32) * m
    ring = np.clip(1 - np.abs(d - r) / (W * .006), 0, 1)[..., None] * k * 160; return Image.fromarray(np.clip(a + ring * np.array([1, .88, .3], np.float32), 0, 255).astype(np.uint8))


def lupa(R, im, e, u, t):
    W, H = im.size; a = np.asarray(im); cx, cy = e.get('x', .5) * W, e.get('y', .3) * H; r = e.get('radio', .16) * W; z = e.get('zoom', 1.9) * (.6 + .4 * _env(u, .25))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); dentro = d < r
    x2 = np.where(dentro, cx + (xx - cx) / z, xx).clip(0, W - 1).astype(np.int32); y2 = np.where(dentro, cy + (yy - cy) / z, yy).clip(0, H - 1).astype(np.int32)
    out = Image.fromarray(a[y2, x2]); dr = ImageDraw.Draw(out); w = max(6, int(W * .012)); dr.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 225, 74), width=w)
    dr.line([(cx + r * .7, cy + r * .7), (cx + r * 1.35, cy + r * 1.35)], fill=(120, 70, 30), width=w * 2); return out


def destello(R, im, e, u, t):
    W, H = im.size; cx, cy = e.get('x', .75) * W, e.get('y', .2) * H; k = _env(u, .3) * e.get('fuerza', 1.0)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    g = np.exp(-(d / (W * .12)) ** 2) * 1.0 + np.exp(-(np.abs(yy - cy) / (H * .004)) ** 1) * np.exp(-np.abs(xx - cx) / (W * .5)) * .55
    a = np.asarray(im).astype(np.float32) + g[..., None] * k * np.array([255, 235, 190], np.float32) * 1.25; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def crt(R, im, e, u, t):
    a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]; a[::3] *= .72
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = 1 - (((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 1.6); a *= np.clip(v, .55, 1)[..., None]
    s = int(W * .004) + 1; a[..., 0] = np.roll(a[..., 0], s, axis=1); a[..., 2] = np.roll(a[..., 2], -s, axis=1); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def _color(im, f):
    a = np.asarray(im).astype(np.float32); return Image.fromarray(np.clip(f(a), 0, 255).astype(np.uint8))


def blanco_negro(R, im, e, u, t):
    m = _env(u, .2) * e.get('fuerza', 1.0); return Image.blend(im, im.convert('L').convert('RGB'), min(1, m))


def sepia(R, im, e, u, t):
    m = min(1, _env(u, .2) * e.get('fuerza', 1.0)); s = _color(im, lambda a: np.dstack([a @ [.393, .769, .189], a @ [.349, .686, .168], a @ [.272, .534, .131]])); return Image.blend(im, s, m)


def duotono(R, im, e, u, t):
    c1 = np.array([int(e.get('oscuro', '#1a0b2e').lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], np.float32); c2 = np.array([int(e.get('claro', '#ffe14a').lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    g = np.asarray(im.convert('L')).astype(np.float32)[..., None] / 255; d = Image.fromarray((c1 * (1 - g) + c2 * g).astype(np.uint8)); return Image.blend(im, d, min(1, _env(u, .2) * e.get('fuerza', .8)))


def pixelar(R, im, e, u, t):
    W, H = im.size; b = max(2, int(e.get('bloque', 18) * R.s * _env(u, .25) + 2)); return im.resize((max(1, W // b), max(1, H // b)), Image.BILINEAR).resize((W, H), Image.NEAREST)


def parpadeo(R, im, e, u, t):
    k = (.5 + .5 * math.sin(t * e.get('hz', 9) * 2 * math.pi)) * .45 * e.get('fuerza', 1.0); return Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), k)


EFECTOS = {'lineas_velocidad': lineas_velocidad, 'onda': onda, 'glitch': glitch, 'spotlight': spotlight, 'lupa': lupa, 'destello': destello, 'crt': crt,
           'blanco_negro': blanco_negro, 'sepia': sepia, 'duotono': duotono, 'pixelar': pixelar, 'parpadeo': parpadeo}


def aplicar(R, im, efectos, t, dur):
    for e in efectos or []:
        ini = e.get('ini', 0.0); fin = e.get('fin', ini + 1.0)
        if t < ini or t > fin: continue
        f = EFECTOS.get(e.get('tipo'))
        if f: im = f(R, im, e, (t - ini) / max(1e-6, fin - ini), t)
    return im
