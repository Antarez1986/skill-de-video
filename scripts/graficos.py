# -*- coding: utf-8 -*-
"""Gráficos de producción para render_short.py: tarjeta de título, rótulo de presentadora, tarjeta de cierre y pizarra de tiza.
(Ver references/22.) Todas aceptan "ini"/"fin" en segundos DE LA ESCENA.

  titulo   {"tipo":"titulo","titulo":"Las partes de la división","subtitulo":"Matemáticas · 4.º primaria","logo":"assets/logo-ninja-x/logo_completo.webp","ini":0,"fin":2.6}
  rotulo   {"tipo":"rotulo","nombre":"Profe Sakura","detalle":"División · 4.º","ini":.6,"fin":4,"y":.66}
  cierre   {"tipo":"cierre","pregunta":"¿Y si fuera 7 × 6?","pie":"Sigue practicando","ini":0,"confeti":true}
  pizarra  {"tipo":"pizarra","lineas":["17 ÷ 5 = 3","sobran 2"],"x":.5,"y":.30,"ancho":.84,"alto":.26,"ini":.3,"cps":14,"colores":["#ffffff","#ffe14a"]}
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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




# ───────────────────────── globo, marcador, sello, aula ─────────────────────────
def _vent(c, t, d_in=.3, d_out=.25):
    ini = c.get('ini', 0.0); fin = c.get('fin')
    if t < ini: return None
    if fin is not None and t > fin + d_out: return None
    a = min(1, (t - ini) / d_in)
    if fin is not None and t > fin: a *= 1 - (t - fin) / d_out
    return max(0.0, a), _salto((t - ini) / d_in)


def globo(R, L, c, t, dur):
    v = _vent(c, t)
    if v is None: return
    a, k = v; d = ImageDraw.Draw(L); W, H = R.W, R.H; cx, cy = c.get('x', .5) * W, c.get('y', .3) * H
    lineas = c['texto'].split('\n'); px = c.get('tam', 66) * R.s; f = R.fuente(px)
    w = min(W * c.get('ancho', .72), max(d.textlength(l, font=f) for l in lineas) + px * 1.3); h = px * 1.35 * len(lineas) + px * .8
    w *= k; h *= k; caja = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2); col = _rgb(c.get('fondo', '#ffffff'))
    tx, ty = (c['cola'][0] * W, c['cola'][1] * H) if c.get('cola') else (cx, cy + h)
    dx, dy = tx - cx, ty - caja[3]; dist = math.hypot(dx, dy); lim = px * 2.4
    if dist > lim: tx, ty = cx + dx * lim / dist, caja[3] + dy * lim / dist          # cola corta: apunta en la dirección sin cruzar media pantalla
    if c.get('estilo', 'habla') == 'pensar':
        for j, rr in enumerate((.05, .035, .022)):
            px_ = cx + (tx - cx) * (.45 + j * .22); py_ = caja[3] + (ty - caja[3]) * (.12 + j * .26)
            d.ellipse((px_ - rr * W * k, py_ - rr * W * k, px_ + rr * W * k, py_ + rr * W * k), fill=col + (255,), outline=OSCURO, width=max(3, int(5 * R.s)))
    else:
        bx = min(max(tx, caja[0] + w * .2), caja[2] - w * .2)
        d.polygon([(bx - px * .35, caja[3] - 6), (bx + px * .35, caja[3] - 6), (tx, ty)], fill=col + (255,), outline=OSCURO)
        d.line([(bx - px * .35, caja[3] - 6), (tx, ty), (bx + px * .35, caja[3] - 6)], fill=OSCURO, width=max(3, int(6 * R.s)), joint='curve')
    d.rounded_rectangle(caja, radius=px * .8, fill=col + (255,), outline=OSCURO, width=max(4, int(7 * R.s)))
    if k > .85:
        y = cy - (len(lineas) - 1) * px * .67
        for l in lineas: d.text((cx, y), l, font=f, anchor='mm', fill=_rgb(c.get('color', '#1a0b2e'))); y += px * 1.35


def marcador(R, L, c, t, dur):
    ini = c.get('ini', 0.0)
    if t < ini: return
    fin = c.get('fin'); 
    if fin is not None and t > fin + .3: return
    u = min(1, (t - ini) / c.get('dur', .6)); u = u * u * (3 - 2 * u)
    if fin is not None and t > fin: u *= max(0, 1 - (t - fin) / .3)
    W, H = R.W, R.H; cx, cy = c['x'] * W, c['y'] * H; w, h = c.get('ancho', .2) * W, c.get('alto', .1) * H
    col = _rgb(c.get('color', '#ff4d6d')); gr = max(6, int(c.get('grosor', 12) * R.s)); d = ImageDraw.Draw(L); forma = c.get('forma', 'circulo')
    if forma == 'circulo':
        n = int(40 * u) + 2; pts = []
        for i in range(n + 1):
            a = -math.pi / 2 + (i / 40) * 2 * math.pi * 1.06; r = 1 + .05 * (i / 40)
            pts.append((cx + math.cos(a) * w / 2 * r, cy + math.sin(a) * h / 2 * r))
        d.line(pts, fill=col + (255,), width=gr, joint='curve')
    elif forma == 'subrayado':
        x1 = cx - w / 2 + w * u
        pts = [(cx - w / 2 + (x1 - (cx - w / 2)) * i / 20, cy + math.sin(i * .9) * gr * .35) for i in range(21)]
        d.line(pts, fill=col + (255,), width=gr, joint='curve')
    else:   # flecha que apunta hacia (x, y) desde arriba-izquierda con rebote
        off = (1 - u) * W * .12 + math.sin(t * 7) * W * .008 * u; ex, ey = cx - off, cy - off
        sx, sy = ex - w * .55, ey - h * 1.6
        d.line([(sx, sy), (ex, ey)], fill=col + (255,), width=gr)
        ang = math.atan2(ey - sy, ex - sx); L2 = gr * 3
        d.polygon([(ex, ey), (ex - L2 * math.cos(ang - .5), ey - L2 * math.sin(ang - .5)), (ex - L2 * math.cos(ang + .5), ey - L2 * math.sin(ang + .5))], fill=col + (255,))


def sello(R, L, c, t, dur):
    v = _vent(c, t, .35)
    if v is None: return
    a, k = v; d = ImageDraw.Draw(L); W, H = R.W, R.H; cx, cy = c.get('x', .5) * W, c.get('y', .3) * H; r = c.get('tam', 120) * R.s * k
    sim = c.get('simbolo', 'check'); col = {'check': (60, 200, 110), 'cruz': (230, 70, 90), 'estrella': (255, 200, 50)}.get(sim, (60, 200, 110))
    d.ellipse((cx - r + 6, cy - r + 10, cx + r + 6, cy + r + 10), fill=(0, 0, 0, 100)); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,), outline=OSCURO, width=max(4, int(8 * R.s)))
    gw = max(8, int(r * .22))
    if sim == 'check': d.line([(cx - r * .45, cy + r * .02), (cx - r * .12, cy + r * .38), (cx + r * .5, cy - r * .35)], fill=(255, 255, 255), width=gw, joint='curve')
    elif sim == 'cruz':
        d.line([(cx - r * .4, cy - r * .4), (cx + r * .4, cy + r * .4)], fill=(255, 255, 255), width=gw); d.line([(cx + r * .4, cy - r * .4), (cx - r * .4, cy + r * .4)], fill=(255, 255, 255), width=gw)
    else: _estrella(d, cx, cy, r * .62, (255, 255, 255, 255), t * 1.5)


_AULA = {}


def _grad(d, w, h, c0, c1, y0=0, y1=None):
    y1 = h if y1 is None else y1
    for y in range(y0, y1): g = (y - y0) / max(1, y1 - y0); d.line([(0, y), (w, y)], fill=tuple(int(c0[i] + (c1[i] - c0[i]) * g) for i in range(3)))


def _libros(d, x0, x1, base, alto, cols, seed=1):
    rng = random.Random(seed); x = x0
    while x < x1 - 8:
        bw = rng.randint(10, 20); bh = int(alto * rng.uniform(.62, .98)); c = cols[rng.randrange(len(cols))]
        d.rectangle((x, base - bh, x + bw, base), fill=c, outline=(60, 34, 20)); d.line([(x + 3, base - bh + 6), (x + 3, base - 6)], fill=(255, 255, 255), width=1); x += bw + 1


def _fondo_aula(w, h, estilo):
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); cols = [(255, 120, 140), (255, 214, 90), (120, 200, 255), (150, 230, 160), (200, 160, 255), (255, 160, 90)]
    if estilo in ('calido', 'frio'): return None
    if estilo == 'sala_pc':
        _grad(d, w, h, (205, 222, 240), (178, 198, 222), 0, int(h * .66)); d.rectangle((0, int(h * .66), w, h), fill=(120, 126, 142))
        for x in range(0, w, int(w * .12)): d.line([(x, int(h * .66)), (x - int(w * .1), h)], fill=(104, 110, 126), width=2)
        for i in range(3): d.rounded_rectangle((int(w * (.08 + i * .30)), int(h * .06), int(w * (.30 + i * .30)), int(h * .09)), radius=6, fill=(255, 255, 240))
        d.rectangle((int(w * .06), int(h * .16), int(w * .40), int(h * .40)), fill=(30, 60, 90), outline=(240, 240, 245), width=5)
        for r in range(7):
            for c in range(16): d.text((int(w * .075) + c * 11, int(h * .18) + r * 15), random.Random(r * 16 + c).choice('01'), fill=(110, 255, 160))
        for k in range(3):
            x0 = int(w * (.05 + k * .31)); d.rectangle((x0, int(h * .56), x0 + int(w * .28), int(h * .60)), fill=(150, 112, 70), outline=(90, 62, 36), width=3)
            d.rectangle((x0 + 6, int(h * .60), x0 + 14, int(h * .68)), fill=(90, 62, 36)); d.rectangle((x0 + int(w * .28) - 14, int(h * .60), x0 + int(w * .28) - 6, int(h * .68)), fill=(90, 62, 36))
            for m in range(2):
                mx = x0 + 10 + m * int(w * .135); d.rounded_rectangle((mx, int(h * .43), mx + int(w * .12), int(h * .555)), radius=6, fill=(60, 66, 90), outline=(30, 34, 50), width=3)
                d.rectangle((mx + 5, int(h * .445), mx + int(w * .12) - 5, int(h * .535)), fill=[(110, 210, 255), (130, 230, 180), (255, 214, 120)][(k + m) % 3])
        return im
    if estilo == 'biblioteca':
        _grad(d, w, h, (120, 84, 56), (96, 64, 42), 0, int(h * .68)); d.rectangle((0, int(h * .68), w, h), fill=(150, 98, 60))
        for x in range(0, w, int(w * .09)): d.line([(x, int(h * .68)), (x - int(w * .08), h)], fill=(124, 78, 46), width=2)
        for bx in (int(w * .03), int(w * .52)):
            d.rectangle((bx, int(h * .08), bx + int(w * .45), int(h * .66)), fill=(86, 54, 32), outline=(58, 34, 20), width=5)
            for r in range(4):
                base = int(h * (.20 + r * .14)); _libros(d, bx + 8, bx + int(w * .45) - 8, base, int(h * .11), cols, seed=r + bx); d.rectangle((bx + 4, base, bx + int(w * .45) - 4, base + 7), fill=(120, 80, 48))
        d.ellipse((int(w * .24), int(h * .78), int(w * .76), int(h * .96)), fill=(150, 60, 80)); d.ellipse((int(w * .30), int(h * .81), int(w * .70), int(h * .93)), fill=(190, 90, 110))
        d.rounded_rectangle((int(w * .28), int(h * .66), int(w * .72), int(h * .72)), radius=8, fill=(166, 112, 64), outline=(100, 66, 36), width=4)
        return im
    if estilo == 'laboratorio':
        d.rectangle((0, 0, w, h), fill=(232, 240, 244))
        for x in range(0, w, 34): d.line([(x, 0), (x, int(h * .68))], fill=(210, 222, 230), width=1)
        for y in range(0, int(h * .68), 34): d.line([(0, y), (w, y)], fill=(210, 222, 230), width=1)
        d.rectangle((0, int(h * .68), w, h), fill=(150, 168, 180))
        d.rectangle((int(w * .08), int(h * .08), int(w * .50), int(h * .36)), fill=(255, 255, 255), outline=(60, 70, 90), width=5)
        for r in range(4):
            for c in range(8): d.rectangle((int(w * .09) + c * int(w * .05), int(h * .09) + r * int(h * .065), int(w * .09) + c * int(w * .05) + int(w * .045), int(h * .09) + r * int(h * .065) + int(h * .058)), fill=cols[(r + c) % 6])
        d.rectangle((int(w * .04), int(h * .56), int(w * .96), int(h * .62)), fill=(120, 128, 140), outline=(70, 76, 90), width=4); d.rectangle((int(w * .04), int(h * .62), int(w * .96), int(h * .78)), fill=(96, 104, 118))
        for i, c in enumerate(((255, 100, 130), (120, 220, 160), (110, 180, 255), (255, 210, 90))):
            x = int(w * (.14 + i * .20)); d.polygon([(x - 6, int(h * .44)), (x + 6, int(h * .44)), (x + 28, int(h * .56)), (x - 28, int(h * .56))], fill=(235, 245, 250), outline=(60, 70, 90)); d.polygon([(x - 18, int(h * .50)), (x + 18, int(h * .50)), (x + 28, int(h * .56)), (x - 28, int(h * .56))], fill=c)
        mx = int(w * .80); d.rectangle((mx - 10, int(h * .40), mx + 10, int(h * .56)), fill=(70, 76, 96)); d.arc((mx - 30, int(h * .36), mx + 30, int(h * .52)), 200, 340, fill=(70, 76, 96), width=8)
        return im
    if estilo == 'patio':
        _grad(d, w, h, (120, 195, 245), (225, 240, 255), 0, int(h * .62)); d.ellipse((int(w * .78), int(h * .06), int(w * .92), int(h * .13)), fill=(255, 235, 120))
        for cx, cy in ((.2, .12), (.55, .2)): d.ellipse((w * cx, h * cy, w * (cx + .22), h * (cy + .06)), fill=(255, 255, 255)); d.ellipse((w * (cx + .06), h * (cy - .03), w * (cx + .18), h * (cy + .05)), fill=(255, 255, 255))
        d.rectangle((int(w * .08), int(h * .30), int(w * .92), int(h * .60)), fill=(240, 130, 90), outline=(150, 70, 50), width=4); d.polygon([(int(w * .05), int(h * .30)), (int(w * .5), int(h * .18)), (int(w * .95), int(h * .30))], fill=(190, 80, 70))
        for r in range(2):
            for c in range(6): d.rectangle((int(w * .12) + c * int(w * .13), int(h * .35) + r * int(h * .10), int(w * .12) + c * int(w * .13) + int(w * .08), int(h * .35) + r * int(h * .10) + int(h * .07)), fill=(170, 220, 250), outline=(255, 255, 255), width=3)
        d.rectangle((int(w * .44), int(h * .48), int(w * .56), int(h * .60)), fill=(130, 84, 50)); d.rectangle((0, int(h * .60), w, h), fill=(110, 190, 90))
        d.rectangle((int(w * .06), int(h * .46), int(w * .10), int(h * .64)), fill=(120, 80, 44)); d.ellipse((int(w * .0), int(h * .30), int(w * .17), int(h * .50)), fill=(70, 160, 80))
        for x in range(0, w, int(w * .05)): d.rectangle((x, int(h * .62), x + 5, int(h * .70)), fill=(240, 240, 235))
        d.rectangle((0, int(h * .66), w, int(h * .68)), fill=(240, 240, 235))
        return im
    if estilo == 'espacio':
        _grad(d, w, h, (10, 6, 34), (36, 14, 70)); rng = random.Random(4)
        for _ in range(int(w * h / 900)): x, y = rng.randrange(w), rng.randrange(h); r = rng.choice((1, 1, 1, 2)); d.ellipse((x, y, x + r, y + r), fill=(255, 255, rng.choice((255, 200))))
        neb = Image.new('RGBA', (w, h), (0, 0, 0, 0)); nd = ImageDraw.Draw(neb)
        for cx, cy, r, c in ((.2, .3, .3, (150, 60, 200, 90)), (.8, .6, .35, (60, 120, 220, 80)), (.5, .85, .3, (230, 80, 150, 70))): nd.ellipse((w * (cx - r), h * (cy - r * .6), w * (cx + r), h * (cy + r * .6)), fill=c)
        im.alpha_composite(neb.filter(ImageFilter.GaussianBlur(w * .06)))
        d = ImageDraw.Draw(im); d.ellipse((int(w * .62), int(h * .10), int(w * .92), int(h * .10) + int(w * .30)), fill=(255, 170, 90)); d.arc((int(w * .56), int(h * .14), int(w * .98), int(h * .24)), 195, 345, fill=(255, 230, 170), width=8)
        d.ellipse((int(w * .08), int(h * .62), int(w * .30), int(h * .62) + int(w * .22)), fill=(120, 180, 255)); d.ellipse((int(w * .13), int(h * .65), int(w * .20), int(h * .69)), fill=(170, 215, 255))
        d.ellipse((int(w * .66), int(h * .72), int(w * .76), int(h * .72) + int(w * .10)), fill=(210, 210, 225))
        return im
    return None


def aula(R, L, c, t, dur):
    """Fondo ilustrado: estilos calido | frio (aula), sala_pc (informática), biblioteca, laboratorio, patio, espacio. Se dibuja una vez y se reutiliza."""
    W, H = R.W, R.H; estilo = c.get('estilo', 'calido'); k = (W, H, estilo)
    if k not in _AULA:
        S = 2; w, h = W // S, H // S; im = _fondo_aula(w, h, estilo)
        if im is None:
            im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); cal = estilo == 'calido'
            for y in range(h): g = y / h; d.line([(0, y), (w, y)], fill=(int(250 - 28 * g), int(228 - 30 * g), int(190 - 24 * g)) if cal else (int(214 - 20 * g), int(232 - 18 * g), int(244 - 12 * g)), width=1)
            d.rectangle((0, int(h * .66), w, h), fill=(168, 118, 70)); [d.line([(x, int(h * .66)), (x - int(w * .12), h)], fill=(140, 94, 52), width=2) for x in range(0, w + int(w * .3), int(w * .1))]
            d.rectangle((0, int(h * .64), w, int(h * .665)), fill=(120, 80, 44))
            vx0, vy0, vx1, vy1 = int(w * .56), int(h * .10), int(w * .94), int(h * .38)
            d.rounded_rectangle((vx0 - 10, vy0 - 10, vx1 + 10, vy1 + 10), radius=12, fill=(250, 250, 245)); d.rectangle((vx0, vy0, vx1, vy1), fill=(150, 210, 245))
            for yy in range(vy0, vy1): d.line([(vx0, yy), (vx1, yy)], fill=(int(150 + 80 * (yy - vy0) / (vy1 - vy0)), int(210 + 30 * (yy - vy0) / (vy1 - vy0)), 245))
            d.line([((vx0 + vx1) // 2, vy0), ((vx0 + vx1) // 2, vy1)], fill=(250, 250, 245), width=8); d.line([(vx0, (vy0 + vy1) // 2), (vx1, (vy0 + vy1) // 2)], fill=(250, 250, 245), width=8)
            d.ellipse((vx0 + 20, vy0 + 18, vx0 + 90, vy0 + 58), fill=(255, 255, 255)); d.ellipse((vx1 - 110, vy0 + 50, vx1 - 40, vy0 + 86), fill=(255, 255, 255))
            cx0, cy0, cx1, cy1 = int(w * .06), int(h * .12), int(w * .46), int(h * .36)
            d.rounded_rectangle((cx0 - 8, cy0 - 8, cx1 + 8, cy1 + 8), radius=10, fill=(140, 90, 48)); d.rectangle((cx0, cy0, cx1, cy1), fill=(214, 164, 104))
            cols = [(255, 120, 140), (255, 214, 90), (120, 200, 255), (150, 230, 160), (200, 160, 255)]
            for i in range(7):
                px_ = cx0 + 14 + (i % 4) * int((cx1 - cx0) / 4.1); py_ = cy0 + 14 + (i // 4) * int((cy1 - cy0) / 2.1); pw, ph = int((cx1 - cx0) * .2), int((cy1 - cy0) * .38)
                d.rectangle((px_, py_, px_ + pw, py_ + ph), fill=cols[i % 5]); d.ellipse((px_ + pw // 2 - 4, py_ + 2, px_ + pw // 2 + 4, py_ + 10), fill=(220, 40, 60))
            sy = int(h * .50); d.rectangle((int(w * .56), sy, int(w * .96), sy + 10), fill=(120, 80, 44)); x = int(w * .58)
            for i in range(9):
                bw = int(w * .026) + (i % 3) * 4; bh = int(h * .06) + (i % 4) * 8; d.rectangle((x, sy - bh, x + bw, sy), fill=cols[i % 5], outline=(70, 40, 20)); x += bw + 3
            d.rectangle((int(w * .05), int(h * .40), int(w * .50), int(h * .43)), fill=(200, 150, 90))
            d.ellipse((int(w * .09), int(h * .35), int(w * .15), int(h * .40)), fill=(90, 180, 90)); d.rectangle((int(w * .10), int(h * .395), int(w * .14), int(h * .43)), fill=(190, 90, 60))
        im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(c.get('desenfoque', 2.2) * R.s)); _AULA[k] = im
    L.paste(_AULA[k], (0, 0))


# ───────────────────────── quiz, cuenta regresiva, comparador ─────────────────────────
def quiz(R, L, c, t, dur):
    """Pregunta con opciones A/B/C; en «revelar» (s) la correcta se pone verde con check y las demás se apagan."""
    ini = c.get('ini', 0.0)
    if t < ini: return
    W, H = R.W, R.H; d = ImageDraw.Draw(L); ops = c['opciones']; k = _salto((t - ini) / .4); cy = c.get('y', .30) * H; cx = W / 2
    f, px = _ajustar(d, R, c['pregunta'], W * .78, c.get('tam', 84) * R.s); fo = R.fuente(px * .85); bh = px * 1.5; gap = px * .35; ph = px * 1.8 + len(ops) * (bh + gap) + gap; w = W * .86 * min(1, k)
    top = cy - ph / 2; d.rounded_rectangle((cx - w / 2 + 8 * R.s, top + 12 * R.s, cx + w / 2 + 8 * R.s, top + ph + 12 * R.s), radius=46 * R.s, fill=(0, 0, 0, 100))
    d.rounded_rectangle((cx - w / 2, top, cx + w / 2, top + ph), radius=46 * R.s, fill=OSCURO + (240,), outline=AMARILLO, width=max(5, int(9 * R.s)))
    d.text((cx, top + px * 1.0), c['pregunta'], font=f, anchor='mm', fill=AMARILLO, stroke_width=max(3, int(7 * R.s)), stroke_fill=OSCURO)
    rev = c.get('revelar'); revelado = rev is not None and t >= rev; ok = int(c.get('correcta', 0)); y = top + px * 1.8 + gap
    for i, o in enumerate(ops):
        ti = ini + .35 + i * .18
        if t < ti: y += bh + gap; continue
        kk = _salto((t - ti) / .3); wb = (w - 70 * R.s) * min(1, kk); x0 = cx - wb / 2
        if revelado: col = (60, 200, 110) if i == ok else (90, 84, 110); txt = (255, 255, 255) if i == ok else (170, 165, 190)
        else: col = (80, 120, 230); txt = (255, 255, 255)
        d.rounded_rectangle((x0, y, x0 + wb, y + bh), radius=bh * .4, fill=col + (255,), outline=OSCURO, width=max(3, int(6 * R.s)))
        d.ellipse((x0 + bh * .14, y + bh * .14, x0 + bh * .86, y + bh * .86), fill=(255, 255, 255, 255), outline=OSCURO, width=max(2, int(4 * R.s)))
        d.text((x0 + bh * .5, y + bh * .5), 'ABCD'[i], font=R.fuente(px * .7), anchor='mm', fill=OSCURO)
        d.text((x0 + bh * 1.2, y + bh * .5), str(o), font=fo, anchor='lm', fill=txt, stroke_width=max(2, int(4 * R.s)), stroke_fill=OSCURO if i == ok and revelado or not revelado else (60, 56, 80))
        if revelado and i == ok:
            r = bh * .32; cx2, cy2 = x0 + wb - bh * .6, y + bh * .5; d.ellipse((cx2 - r, cy2 - r, cx2 + r, cy2 + r), fill=(255, 255, 255, 255), outline=OSCURO, width=3)
            d.line([(cx2 - r * .5, cy2), (cx2 - r * .1, cy2 + r * .45), (cx2 + r * .55, cy2 - r * .4)], fill=(60, 200, 110), width=max(5, int(r * .3)), joint='curve')
        y += bh + gap


def cuenta_regresiva(R, L, c, t, dur):
    ini = c.get('ini', 0.0); desde = int(c.get('desde', 3))
    if t < ini: return
    tt = t - ini; n = desde - int(tt)
    if n < 0 or (n == 0 and not c.get('texto_final')): return
    W, H = R.W, R.H; d = ImageDraw.Draw(L); fr = tt - int(tt); cx, cy = c.get('x', .5) * W, c.get('y', .36) * H; r = c.get('tam', 150) * R.s
    k = 1 + .25 * (1 - min(1, fr / .25)) ** 2; col = [(255, 90, 120), (255, 190, 60), (90, 215, 130)][min(2, max(0, desde - n)) % 3] if n > 0 else (90, 215, 130)
    d.ellipse((cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25), fill=OSCURO + (225,), outline=(255, 255, 255), width=max(4, int(7 * R.s)))
    if n > 0: d.arc((cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25), -90, -90 + 360 * (1 - fr), fill=col, width=max(10, int(24 * R.s)))
    txt = str(n) if n > 0 else c.get('texto_final', '¡YA!'); f = R.fuente(r * (1.5 if n > 0 else .8) * k)
    d.text((cx, cy), txt, font=f, anchor='mm', fill=col, stroke_width=max(4, int(11 * R.s)), stroke_fill=(255, 255, 255) if n == 0 else OSCURO)


def comparar(R, L, c, t, dur):
    """Dos imágenes con una barra que barre: ANTES / DESPUÉS, mal / bien, mito / verdad."""
    ini = c.get('ini', 0.0)
    if t < ini: return
    W, H = R.W, R.H; w = int(c.get('ancho', .84) * W); h = int(c.get('alto', .30) * H); cx, cy = c.get('x', .5) * W, c.get('y', .36) * H; a = R.img(c['izquierda']); b = R.img(c['derecha'])
    def cubrir(im):
        k = max(w / im.width, h / im.height); im2 = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.BILINEAR); return im2.crop(((im2.width - w) // 2, (im2.height - h) // 2, (im2.width - w) // 2 + w, (im2.height - h) // 2 + h))
    base = Image.new('RGBA', (w, h), (245, 245, 250, 255)); ia, ib = cubrir(a), cubrir(b); base.paste(ia, (0, 0), ia)
    b0, b1 = c.get('barrido', [.8, 2.0]); u = min(1, max(0, (t - ini - b0) / max(.01, b1 - b0))); u = u * u * (3 - 2 * u); px = int(w * (1 - u))
    if px < w: base.paste(ib.crop((px, 0, w, h)), (px, 0), ib.crop((px, 0, w, h)))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=int(36 * R.s), fill=255); base.putalpha(m)
    d = ImageDraw.Draw(L); x0, y0 = cx - w / 2, cy - h / 2; d.rounded_rectangle((x0 - 10, y0 - 10, x0 + w + 10, y0 + h + 10), radius=int(44 * R.s), fill=(255, 255, 255, 255), outline=OSCURO, width=max(4, int(7 * R.s)))
    L.paste(base, (int(x0), int(y0)), base); d = ImageDraw.Draw(L)
    d.line([(x0 + px, y0), (x0 + px, y0 + h)], fill=(255, 255, 255), width=max(6, int(10 * R.s))); r = 28 * R.s; d.ellipse((x0 + px - r, cy - r, x0 + px + r, cy + r), fill=AMARILLO + (255,), outline=OSCURO, width=4)
    et = c.get('etq', ['ANTES', 'DESPUÉS']); f = R.fuente(54 * R.s)
    for i, (txt, xx, col) in enumerate(((et[0], x0 + 24 * R.s, (255, 90, 120)), (et[1], x0 + w - 24 * R.s, (90, 215, 130)))):
        tw = d.textlength(txt, font=f) + 36 * R.s; xa = xx if i == 0 else xx - tw
        d.rounded_rectangle((xa, y0 + 20 * R.s, xa + tw, y0 + 20 * R.s + 72 * R.s), radius=22 * R.s, fill=col + (255,), outline=OSCURO, width=4); d.text((xa + tw / 2, y0 + 56 * R.s), txt, font=f, anchor='mm', fill=(255, 255, 255), stroke_width=3, stroke_fill=OSCURO)


# ───────────────────────── clip de video ─────────────────────────
import hashlib, glob, subprocess, tempfile
_CLIPS = {}


def _ruta_clip(r):
    for c in (r, os.path.join(os.getcwd(), r), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', r)):
        if os.path.exists(c): return os.path.abspath(c)
    raise FileNotFoundError(f'No encuentro el clip: {r} (ponlo en public/clips/ del proyecto)')


def _frames_clip(ruta, ancho_px, fps, alfa):
    k = (ruta, ancho_px, fps, alfa)
    if k in _CLIPS: return _CLIPS[k]
    h = hashlib.md5(f'{ruta}|{os.path.getmtime(ruta)}|{ancho_px}|{fps}|{alfa}'.encode()).hexdigest()[:12]
    d = os.path.join(tempfile.gettempdir(), 'estudio_clips', h); ext = 'png' if alfa else 'jpg'
    if not glob.glob(os.path.join(d, f'*.{ext}')):
        os.makedirs(d, exist_ok=True)
        cmd = ['ffmpeg', '-v', 'error', '-i', ruta, '-vf', f'fps={fps},scale={ancho_px}:-2', '-an'] + (['-c:v', 'png'] if alfa else ['-q:v', '3']) + [os.path.join(d, f'%05d.{ext}')]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode: raise RuntimeError('ffmpeg no pudo leer el clip: ' + r.stderr[-300:])
    fr = sorted(glob.glob(os.path.join(d, f'*.{ext}'))); _CLIPS[k] = fr; return fr


_ULT = {}


def clip(R, L, c, t, dur):
    """Inserta un clip .mp4/.webm/.mov (Veo, Sora, grabación de pantalla, tuyo). ajuste: 'caber' (recuadro) o 'cubrir' (pantalla completa)."""
    ini = c.get('ini', 0.0); fin = c.get('fin')
    if t < ini or (fin is not None and t > fin + .3): return
    W, H = R.W, R.H; cubrir = c.get('ajuste', 'caber') == 'cubrir'
    ancho_px = int(W if cubrir else c.get('ancho', .8) * W); FPS = c.get('fps', 15)
    fr = _frames_clip(_ruta_clip(c['ruta']), ancho_px, FPS, bool(c.get('alfa')))
    if not fr: return
    rec = c.get('recorte', [0, None]); tl = (t - ini) * c.get('velocidad', 1.0) + rec[0]
    n = len(fr); fin_n = int((rec[1] * FPS)) if rec[1] else n; i0 = int(rec[0] * FPS); i = int(tl * FPS)
    if c.get('bucle', True): i = i0 + (i - i0) % max(1, fin_n - i0)
    i = max(0, min(i, min(n, fin_n) - 1))
    im = _ULT.get(fr[i]) or Image.open(fr[i]).convert('RGBA')
    if len(_ULT) > 24: _ULT.clear()
    _ULT[fr[i]] = im
    a = min(1.0, (t - ini) / .25) if not (fin is not None and t > fin) else max(0, 1 - (t - fin) / .3)
    if cubrir:
        k = max(W / im.width, H / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.BILINEAR)
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)); px, py = 0, 0
    else:
        k = _salto((t - ini) / .35) if c.get('entrada', True) else 1.0; w2 = max(2, int(im.width * k)); h2 = max(2, int(im.height * k)); im = im.resize((w2, h2), Image.BILINEAR)
        px = int(c.get('x', .5) * W - w2 / 2); py = int(c.get('y', .4) * H - h2 / 2)
        rad = int(c.get('radio', 36) * R.s)
        if rad and not c.get('alfa'):
            m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=rad, fill=255); im.putalpha(m)
        if c.get('marco', True):
            d = ImageDraw.Draw(L); d.rounded_rectangle((px - 10, py - 10, px + w2 + 10, py + h2 + 10), radius=rad + 8, fill=(255, 255, 255, int(255 * a)), outline=OSCURO + (int(255 * a),), width=max(3, int(5 * R.s)))
            d.rounded_rectangle((px + 8, py + 14, px + w2 + 8, py + h2 + 14), radius=rad, fill=(0, 0, 0, int(80 * a)))
    if a < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    L.paste(im, (px, py), im)


CAPAS = {'quiz': quiz, 'cuenta_regresiva': cuenta_regresiva, 'comparar': comparar, 'clip': clip, 'titulo': titulo, 'rotulo': rotulo, 'cierre': cierre, 'pizarra': pizarra, 'globo': globo, 'marcador': marcador, 'sello': sello, 'aula': aula}
