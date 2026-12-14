# -*- coding: utf-8 -*-
"""Gráficos de producción para render_short.py: tarjeta de título, rótulo de presentadora, tarjeta de cierre y pizarra de tiza.
(Ver references/22.) Todas aceptan "ini"/"fin" en segundos DE LA ESCENA.

  titulo   {"tipo":"titulo","titulo":"Las partes de la división","subtitulo":"Matemáticas · 4.º primaria","logo":"assets/logo-ninja-x/logo_completo.webp","ini":0,"fin":2.6}
  rotulo   {"tipo":"rotulo","nombre":"Profe Sakura","detalle":"División · 4.º","ini":.6,"fin":4,"y":.66}
  cierre   {"tipo":"cierre","pregunta":"¿Y si fuera 7 × 6?","pie":"Sigue practicando","ini":0,"confeti":true}
  pizarra  {"tipo":"pizarra","lineas":["17 ÷ 5 = 3","sobran 2"],"x":.5,"y":.30,"ancho":.84,"alto":.26,"ini":.3,"cps":14,"colores":["#ffffff","#ffe14a"]}
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw

AMARILLO = (255, 225, 74); OSCURO = (26, 11, 46)


def _rgb(h, d=(255, 255, 255)):
    try: h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except Exception: return d


def _salto(u):          # entrada con rebote suave
    u = min(1, max(0, u)); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2


def _ajustar(d, R, texto, ancho_px, px, minimo=36):
    f = R.fuente(px)
    while d.textlength(texto, font=f) > ancho_px and px > minimo * R.s:
        px *= .93; f = R.fuente(px)
    return f, px


def _estrella(d, cx, cy, r, col, giro=0.0):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * .45; a = giro - math.pi / 2 + i * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=OSCURO, width=max(2, int(r * .12)))


def _ventana(c, t, d_in=.45, d_out=.4):
    ini = c.get('ini', 0.0); fin = c.get('fin', ini + 2.6)
    if t < ini or t > fin + d_out: return None
    a = min(1, (t - ini) / d_in) if t < fin else 1 - min(1, (t - fin) / d_out)
    return a, (_salto((t - ini) / d_in) if t < fin else a)


def titulo(R, L, c, t, dur):
    v = _ventana(c, t)
    if v is None: return
    a, k = v; d = ImageDraw.Draw(L); W, H = R.W, R.H
    if c.get('oscurecer', True): L.alpha_composite(Image.new('RGBA', (W, H), (10, 4, 26, int(110 * a))))      # atenúa la escena mientras se lee el título
    w = W * .88; cx = W / 2; cy = c.get('y', .24) * H - (1 - k) * H * .25
    f, px = _ajustar(d, R, c['titulo'], w * .86, c.get('tam', 96) * R.s)
    sub = c.get('subtitulo'); fs = R.fuente(px * .52) if sub else None
    h = px * 1.5 + (px * .78 if sub else 0)
    caja = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    d.rounded_rectangle((caja[0] + 8 * R.s, caja[1] + 12 * R.s, caja[2] + 8 * R.s, caja[3] + 12 * R.s), radius=44 * R.s, fill=(0, 0, 0, int(110 * a)))
    d.rounded_rectangle(caja, radius=44 * R.s, fill=OSCURO + (int(238 * a),), outline=_rgb(c.get('borde', '#ffe14a')) + (int(255 * a),), width=max(5, int(10 * R.s)))
    ty = cy - (px * .30 if sub else 0)
    d.text((cx, ty), c['titulo'], font=f, anchor='mm', fill=_rgb(c.get('color', '#ffe14a')) + (int(255 * a),), stroke_width=max(3, int(8 * R.s)), stroke_fill=OSCURO + (int(255 * a),))
    if sub: d.text((cx, cy + px * .52), sub, font=fs, anchor='mm', fill=(255, 255, 255, int(255 * a)), stroke_width=max(2, int(5 * R.s)), stroke_fill=OSCURO + (int(255 * a),))
    giro = t * 1.4
    _estrella(d, caja[0] + 10 * R.s, caja[1] + 4 * R.s, 34 * R.s * k, AMARILLO + (int(255 * a),), giro); _estrella(d, caja[2] - 10 * R.s, caja[3] - 4 * R.s, 28 * R.s * k, (255, 120, 190, int(255 * a)), -giro)
    if c.get('logo'):
        lg = R.img(c['logo']); hh = int(.085 * H * k); ww = int(lg.width * hh / lg.height); lg = lg.resize((max(2, ww), max(2, hh)), Image.LANCZOS)
        if a < 1: lg.putalpha(lg.getchannel('A').point(lambda x: int(x * a)))
        L.paste(lg, (int(cx - ww / 2), int(caja[1] - hh * 1.05)), lg)


def rotulo(R, L, c, t, dur):
    v = _ventana(c, t, .35, .3)
    if v is None: return
    a, k = v; d = ImageDraw.Draw(L); W, H = R.W, R.H
    f1 = R.fuente(c.get('tam', 62) * R.s); f2 = R.fuente(c.get('tam', 62) * R.s * .6)
    w = max(d.textlength(c['nombre'], font=f1), d.textlength(c.get('detalle', ''), font=f2)) + 110 * R.s
    x0 = -w * (1 - k) + W * .04; y = c.get('y', .66) * H; h = (62 + (40 if c.get('detalle') else 0)) * R.s * 1.35
    d.rounded_rectangle((x0 + 6 * R.s, y + 8 * R.s, x0 + w + 6 * R.s, y + h + 8 * R.s), radius=26 * R.s, fill=(0, 0, 0, 100))
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=26 * R.s, fill=OSCURO + (235,), outline=_rgb(c.get('borde', '#ff5ab4')), width=max(4, int(7 * R.s)))
    d.rounded_rectangle((x0 + 14 * R.s, y + 16 * R.s, x0 + 26 * R.s, y + h - 16 * R.s), radius=6 * R.s, fill=_rgb(c.get('acento', '#ffe14a')))
    d.text((x0 + 48 * R.s, y + h * (.36 if c.get('detalle') else .5)), c['nombre'], font=f1, anchor='lm', fill=(255, 255, 255), stroke_width=max(2, int(4 * R.s)), stroke_fill=OSCURO)
    if c.get('detalle'): d.text((x0 + 48 * R.s, y + h * .75), c['detalle'], font=f2, anchor='lm', fill=AMARILLO)


def cierre(R, L, c, t, dur):
    ini = max(0.0, dur - c['desde_fin']) if 'desde_fin' in c else c.get('ini', 0.0)     # desde_fin: segundos antes de terminar la escena
    if t < ini: return
    k = _salto((t - ini) / .5); d = ImageDraw.Draw(L); W, H = R.W, R.H; cx, cy = W / 2, c.get('y', .40) * H
    w = W * .86 * min(1, k); pulso = 1 + .025 * math.sin((t - ini) * 5)
    f, px = _ajustar(d, R, c['pregunta'], W * .74, c.get('tam', 110) * R.s)
    h = (px * 1.7 + (px * .7 if c.get('pie') else 0)) * pulso
    caja = (cx - w / 2 * pulso, cy - h / 2, cx + w / 2 * pulso, cy + h / 2)
    d.rounded_rectangle((caja[0] + 9 * R.s, caja[1] + 13 * R.s, caja[2] + 9 * R.s, caja[3] + 13 * R.s), radius=50 * R.s, fill=(0, 0, 0, 110))
    d.rounded_rectangle(caja, radius=50 * R.s, fill=_rgb(c.get('fondo', '#5b2a9a')) + (245,), outline=AMARILLO, width=max(6, int(11 * R.s)))
    d.text((cx, cy - (px * .22 if c.get('pie') else 0)), c['pregunta'], font=f, anchor='mm', fill=AMARILLO, stroke_width=max(3, int(8 * R.s)), stroke_fill=OSCURO)
    if c.get('pie'): d.text((cx, cy + px * .72), c['pie'], font=R.fuente(px * .5), anchor='mm', fill=(255, 255, 255), stroke_width=max(2, int(5 * R.s)), stroke_fill=OSCURO)
    for j in range(3):
        _estrella(d, caja[0] + (40 + j * 70) * R.s, caja[1] - 18 * R.s - 10 * R.s * math.sin((t - ini) * 4 + j), 26 * R.s, [AMARILLO, (255, 120, 190), (90, 227, 125)][j], (t - ini) * 1.2 + j)
    if c.get('confeti', True):
        from capas_mates import confeti; confeti(R, L, dict(cantidad=60, ini=ini + .2, semilla=11), t, dur)


_RUIDO = {}


def _tablero(R, w, h):
    k = (int(w), int(h))
    if k in _RUIDO: return _RUIDO[k].copy()
    g = np.linspace(0, 1, h)[:, None, None]; base = np.array([34, 82, 60], np.float32) * (1 - g * .25) + np.array([22, 58, 44], np.float32) * g * .25
    rng = np.random.default_rng(3); nz = rng.normal(0, 5, (h, w, 1)).astype(np.float32)
    polvo = (rng.random((h, w, 1)) > .997).astype(np.float32) * 40
    arr = np.clip(base + np.zeros((h, w, 3), np.float32) + nz + polvo, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr).convert('RGBA'); _RUIDO[k] = im; return im.copy()


def pizarra(R, L, c, t, dur):
    ini = c.get('ini', 0.0)
    if t < ini: return
    W, H = R.W, R.H; w = int(c.get('ancho', .84) * W); h = int(c.get('alto', .26) * H); cx, cy = c.get('x', .5) * W, c.get('y', .30) * H
    k = _salto((t - ini) / .4); fr = max(8, int(h * .06))
    tab = _tablero(R, w, h); d2 = ImageDraw.Draw(tab)
    lineas = c.get('lineas', []); cols = [_rgb(x) for x in c.get('colores', ['#ffffff', '#ffe14a', '#ff9ad5', '#9be7ff'])]
    cps = c.get('cps', 14.0); tam = c.get('tam', min(120, h / (len(lineas) + .6) / R.s * .9)) * R.s; f = R.fuente(tam); tt = max(0.0, t - ini - .4)
    y = fr * 1.2; escritos = 0
    for i, ln in enumerate(lineas):
        n = len(ln); ya = tt * cps - escritos; escritos += n
        if ya <= 0: break
        vis = ln[:int(min(n, ya))]
        rnd = random.Random(i * 7)
        d2.text((w / 2 + rnd.uniform(-2, 2), y + tam * .55), vis, font=f, anchor='mm', fill=cols[i % len(cols)] + (235,))
        y += tam * 1.25
    out = Image.new('RGBA', (w + 2 * fr, h + 2 * fr + int(fr * .8)), (0, 0, 0, 0)); do = ImageDraw.Draw(out)
    do.rounded_rectangle((fr * .2 + 6, fr * .2 + 10, w + 2 * fr - fr * .2 + 6, h + 2 * fr - fr * .2 + 10), radius=fr, fill=(0, 0, 0, 90))
    do.rounded_rectangle((0, 0, w + 2 * fr - 1, h + 2 * fr - 1), radius=fr, fill=(150, 98, 52, 255), outline=(96, 58, 28, 255), width=max(2, fr // 4))
    out.paste(tab, (fr, fr)); do.rounded_rectangle((fr * 1.5, h + 2 * fr - fr * .1, w + fr * .5, h + 2 * fr + fr * .7), radius=fr // 3, fill=(130, 84, 44, 255))
    s = max(.05, k); ow, oh = int(out.width * s), int(out.height * s)
    out = out.resize((max(2, ow), max(2, oh)), Image.LANCZOS); L.paste(out, (int(cx - ow / 2), int(cy - oh / 2)), out)


CAPAS = {'titulo': titulo, 'rotulo': rotulo, 'cierre': cierre, 'pizarra': pizarra}
