# -*- coding: utf-8 -*-
"""Capas pensadas para explicar matemáticas a niños (se usan dentro de "capas" del storyboard; ver references/14).

  operacion  ecuación que aparece ficha por ficha, con rebote:  {"tipo":"operacion","tokens":["7","×","8","=","56"],"x":.5,"y":.3,"ini":.3,"paso":.5}
  matriz     filas × columnas de estrellas/círculos que aparecen en orden: {"tipo":"matriz","filas":7,"columnas":8,"y":.45,"ancho":.8,"forma":"estrella"}
  fraccion   pizza o barra partida: {"tipo":"fraccion","num":3,"den":4,"estilo":"pizza|barra","y":.42,"radio":.22}
  recta      recta numérica con saltos: {"tipo":"recta","desde":0,"hasta":10,"saltos":[{"a":4,"t":.8},{"a":9,"t":1.8}],"y":.5}
  contador   número que cuenta hasta un valor: {"tipo":"contador","desde":0,"hasta":56,"ini":.2,"dur_cuenta":1.2,"y":.3}
  tarjeta    cuadro tipo pizarra con título y líneas: {"tipo":"tarjeta","titulo":"Truco","lineas":["7 × 8","= 7 × 4 × 2"],"y":.4}
  confeti    celebración que cae: {"tipo":"confeti","cantidad":70,"ini":0}
Todas aceptan "ini" (segundo de la escena en que aparecen) y colores en hexadecimal.
"""
import math, random
from PIL import Image, ImageDraw

PALETA = ['#ff5a7a', '#ffb02e', '#ffe14a', '#5be37d', '#3fc1ff', '#9b7bff', '#ff7ad9']


def _rgb(h, d=(255, 255, 255)):
    try:
        h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except Exception: return d


def _rebote(u):
    return 1 - abs(math.cos(u * math.pi * 2.5)) * (1 - u) ** 1.5 if u < 1 else 1.0


def _golpe(u): return 1 - (1 - min(1, max(0, u))) ** 4


def _estrella(cx, cy, r, p=5):
    pts = []
    for i in range(p * 2):
        rr = r if i % 2 == 0 else r * .46; a = -math.pi / 2 + i * math.pi / p
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _forma(d, forma, cx, cy, r, col, borde):
    bw = max(2, int(r * .14))
    if forma == 'estrella': d.polygon(_estrella(cx, cy, r * 1.15), fill=col, outline=borde, width=bw)
    elif forma == 'cuadrado': d.rounded_rectangle((cx - r, cy - r, cx + r, cy + r), radius=r * .25, fill=col, outline=borde, width=bw)
    elif forma == 'corazon':
        d.ellipse((cx - r, cy - r, cx, cy), fill=col); d.ellipse((cx, cy - r, cx + r, cy), fill=col)
        d.polygon([(cx - r, cy - r * .35), (cx + r, cy - r * .35), (cx, cy + r)], fill=col)
    else: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=borde, width=bw)


def _sobre(R, L, dibujar, escala=1.0, cx=0, cy=0, opacidad=1.0):
    """Dibuja en una capa aparte con supersampling suave y la pega en L."""
    pass


def operacion(R, L, c, t, dur):
    toks = c.get('tokens', []); ini = c.get('ini', 0.3); paso = c.get('paso', 0.45)
    if not toks or t < ini: return
    px = c.get('tam', 130) * R.s; d = ImageDraw.Draw(L)
    f = R.fuente(px); sep = px * .35; pad = px * .22
    ancho = lambda tk, ff: d.textlength(tk, font=ff) + 2 * pad
    while sum(ancho(tk, f) for tk in toks) + sep * (len(toks) - 1) > R.W * .82 and px > 40 * R.s:
        px *= .92; f = R.fuente(px); sep = px * .35; pad = px * .22
    total = sum(ancho(tk, f) for tk in toks) + sep * (len(toks) - 1)
    x = c.get('x', .5) * R.W - total / 2; y = c.get('y', .3) * R.H
    col_n = _rgb(c.get('color_numero', '#ffe14a')); col_op = _rgb(c.get('color_operador', '#ffffff')); col_res = _rgb(c.get('color_resultado', '#5be37d'))
    ops = set('+-−×x*÷/=·:<>≠R') | {'r', 'y', 'más', 'menos'}
    etiq = c.get('etiquetas') or []; res_idx = c.get('resultado', None); res_idx = (len(toks) - 1) if res_idx is None else res_idx
    resalt = c.get('resaltar', None)
    for i, tk in enumerate(toks):
        w = ancho(tk, f); ti = ini + i * paso
        if t >= ti:
            u = min(1, (t - ti) / .28); k = .35 + .65 * _rebote(u)
            esres = (i == res_idx and tk not in ops and len(toks) > 2)
            esop = tk in ops
            col = col_res if esres else (col_op if esop else col_n)
            cx = x + w / 2; h = px * 1.35
            if c.get('caja', True) and not esop:
                caja = (cx - w * k / 2, y - h * k / 2, cx + w * k / 2, y + h * k / 2)
                d.rounded_rectangle((caja[0] + 5 * R.s, caja[1] + 8 * R.s, caja[2] + 5 * R.s, caja[3] + 8 * R.s), radius=px * .25, fill=(0, 0, 0, 90))
                d.rounded_rectangle(caja, radius=px * .25, fill=(26, 11, 46, 235), outline=col, width=max(3, int(6 * R.s)))
            if resalt == i:                                  # la ficha que se está nombrando late
                k *= 1 + .07 * math.sin((t - ti) * 9)
            ff = R.fuente(px * k)
            d.text((cx, y), tk, font=ff, anchor='mm', fill=col, stroke_width=max(2, int(8 * R.s)), stroke_fill=(26, 11, 46))
            if i < len(etiq) and etiq[i]:                    # rótulo debajo (dividendo, divisor…)
                fe = R.fuente(c.get('tam_etiqueta', 46) * R.s * (px / (c.get('tam', 130) * R.s)) * (1.12 if resalt == i else 1))
                ce = _rgb(c.get('color_etiqueta', '#ffffff')) if resalt != i else _rgb('#ffe14a')
                ew = d.textlength(etiq[i], font=fe) / 2 + 8 * R.s; ex = min(max(cx, ew + 6 * R.s), R.W - ew - 6 * R.s)   # que no se salga de la pantalla
                d.text((ex, y + h * .62 + 30 * R.s), etiq[i], font=fe, anchor='mm', fill=ce, stroke_width=max(2, int(6 * R.s)), stroke_fill=(26, 11, 46))
            if esres and t - ti > .3:                       # latido del resultado
                pass
        x += w + sep


def matriz(R, L, c, t, dur):
    fi, co = int(c.get('filas', 3)), int(c.get('columnas', 4)); ini = c.get('ini', 0.2); paso = c.get('paso', 0.05)
    if t < ini: return
    ancho = c.get('ancho', .8) * R.W; celda = min(ancho / co, c.get('alto', .38) * R.H / fi); r = celda * .38
    x0 = c.get('x', .5) * R.W - celda * co / 2 + celda / 2; y0 = c.get('y', .45) * R.H - celda * fi / 2 + celda / 2
    cols = [_rgb(h) for h in c.get('colores', PALETA)]; forma = c.get('forma', 'estrella'); por = c.get('color_por', 'fila')
    d = ImageDraw.Draw(L); n = 0; total = int(c.get('total', fi * co))
    for i in range(fi):
        for j in range(co):
            if i * co + j >= total: continue
            ti = ini + n * paso; n += 1
            if t < ti: continue
            u = min(1, (t - ti) / .25); k = .2 + .8 * _rebote(u)
            col = cols[(i if por == 'fila' else j if por == 'columna' else (i + j)) % len(cols)]
            _forma(d, forma, x0 + j * celda, y0 + i * celda, r * k, col, (26, 11, 46))
    if c.get('rotulo') and t >= ini + max(1, n) * paso:
        d.text((c.get('x', .5) * R.W, y0 + celda * fi / 2 + celda * .55), c['rotulo'], font=R.fuente(c.get('tam', 90) * R.s), anchor='mm',
               fill=_rgb(c.get('color_rotulo', '#ffe14a')), stroke_width=int(8 * R.s), stroke_fill=(26, 11, 46))


def fraccion(R, L, c, t, dur):
    num, den = int(c.get('num', 1)), int(c.get('den', 2)); ini = c.get('ini', .2)
    if t < ini: return
    cx, cy = c.get('x', .5) * R.W, c.get('y', .42) * R.H; r = c.get('radio', .22) * R.W
    d = ImageDraw.Draw(L); col = _rgb(c.get('color', '#ff9f43')); vacio = _rgb(c.get('color_vacio', '#fff3d6')); borde = (26, 11, 46)
    paso = c.get('paso', .3)
    if c.get('estilo', 'pizza') == 'barra':
        w = r * 2.6; h = r * .7; x0 = cx - w / 2; y0 = cy - h / 2
        for i in range(den):
            ti = ini + i * paso
            if t < ti: continue
            u = min(1, (t - ti) / .25); k = _rebote(u)
            d.rounded_rectangle((x0 + w / den * i, y0 + h * (1 - k) / 2, x0 + w / den * (i + 1), y0 + h - h * (1 - k) / 2), radius=8,
                                fill=col if i < num else vacio, outline=borde, width=max(3, int(6 * R.s)))
    else:
        for i in range(den):
            ti = ini + i * paso
            if t < ti: continue
            u = min(1, (t - ti) / .25); k = .3 + .7 * _rebote(u)
            a0 = -90 + 360 / den * i; a1 = -90 + 360 / den * (i + 1)
            mid = math.radians((a0 + a1) / 2); sal = (1 - k) * 0 + (r * .06 if i < num else 0)
            ox, oy = math.cos(mid) * sal, math.sin(mid) * sal
            d.pieslice((cx - r * k + ox, cy - r * k + oy, cx + r * k + ox, cy + r * k + oy), a0, a1, fill=col if i < num else vacio, outline=borde, width=max(3, int(6 * R.s)))
    if t >= ini + den * paso:
        d.text((cx, cy + r * (1.35 if c.get('estilo', 'pizza') != 'barra' else .95)), f'{num}/{den}', font=R.fuente(c.get('tam', 140) * R.s), anchor='mm',
               fill=_rgb('#ffe14a'), stroke_width=int(10 * R.s), stroke_fill=(26, 11, 46))


def recta(R, L, c, t, dur):
    a, b = c.get('desde', 0), c.get('hasta', 10); ini = c.get('ini', .2)
    if t < ini: return
    d = ImageDraw.Draw(L); x0 = c.get('x', .5) * R.W - c.get('ancho', .86) * R.W / 2; x1 = x0 + c.get('ancho', .86) * R.W; y = c.get('y', .5) * R.H
    u = min(1, (t - ini) / .4); xe = x0 + (x1 - x0) * _golpe(u)
    d.line((x0, y, xe, y), fill=(255, 255, 255), width=max(4, int(10 * R.s)))
    pos = lambda v: x0 + (x1 - x0) * (v - a) / (b - a)
    paso_t = c.get('paso_marca', 1); n = int((b - a) / paso_t)
    f = R.fuente(c.get('tam', 62) * R.s)
    for i in range(n + 1):
        v = a + i * paso_t; xv = pos(v)
        if xv > xe: break
        d.line((xv, y - 18 * R.s, xv, y + 18 * R.s), fill=(255, 255, 255), width=max(3, int(7 * R.s)))
        if n <= 21 or i % 5 == 0:
            d.text((xv, y + 62 * R.s), (f'{v:.2f}'.rstrip('0').rstrip('.') if c.get('coma') else f'{v:g}').replace('.', ',' if c.get('coma') else '.'), font=f, anchor='mm', fill=(255, 255, 255), stroke_width=int(5 * R.s), stroke_fill=(26, 11, 46))
    for v in c.get('marcar', []):
        if t > ini + .4: d.ellipse((pos(v) - 22 * R.s, y - 22 * R.s, pos(v) + 22 * R.s, y + 22 * R.s), fill=_rgb('#ff5a7a'), outline=(26, 11, 46), width=int(5 * R.s))
    sal = c.get('saltos', [])
    if sal:
        pts = [(ini + .4, c.get('inicio', a))] + [(s['t'], s['a']) for s in sal]
        cur = pts[0][1]; alt = 0
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if t0 <= t <= t1:
                uu = (t - t0) / max(1e-6, t1 - t0); cur = v0 + (v1 - v0) * uu; alt = math.sin(uu * math.pi) * c.get('altura', .06) * R.H; break
            if t > t1: cur = v1
        px, py = pos(cur), y - 40 * R.s - alt
        d.ellipse((px - 34 * R.s, py - 34 * R.s, px + 34 * R.s, py + 34 * R.s), fill=_rgb('#ffe14a'), outline=(26, 11, 46), width=int(6 * R.s))


def contador(R, L, c, t, dur):
    ini = c.get('ini', .2); a, b = c.get('desde', 0), c.get('hasta', 10); dc = c.get('dur_cuenta', 1.2)
    if t < ini: return
    u = min(1, (t - ini) / dc); v = int(round(a + (b - a) * _golpe(u)))
    k = 1 + (.18 * math.sin((t - ini - dc) * 14) * math.exp(-(t - ini - dc) * 6) if t > ini + dc else 0)
    d = ImageDraw.Draw(L)
    d.text((c.get('x', .5) * R.W, c.get('y', .3) * R.H), f'{c.get("prefijo", "")}{v}{c.get("sufijo", "")}', font=R.fuente(c.get('tam', 260) * R.s * k), anchor='mm',
           fill=_rgb(c.get('color', '#ffe14a')), stroke_width=int(14 * R.s), stroke_fill=(26, 11, 46))


def tarjeta(R, L, c, t, dur):
    ini = c.get('ini', .2)
    if t < ini: return
    u = min(1, (t - ini) / .3); k = .4 + .6 * _rebote(u)
    d = ImageDraw.Draw(L); cx, cy = c.get('x', .5) * R.W, c.get('y', .4) * R.H
    w = c.get('ancho', .84) * R.W * k; lineas = c.get('lineas', []); tam = c.get('tam', 78) * R.s
    ft = R.fuente(tam * 1.15 * k); fl = R.fuente(tam * k)
    h = (tam * 1.6 * k if c.get('titulo') else 0) + len(lineas) * tam * 1.35 * k + tam * .8 * k
    caja = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    d.rounded_rectangle((caja[0] + 8 * R.s, caja[1] + 12 * R.s, caja[2] + 8 * R.s, caja[3] + 12 * R.s), radius=36 * R.s, fill=(0, 0, 0, 100))
    d.rounded_rectangle(caja, radius=36 * R.s, fill=_rgb(c.get('fondo', '#1d2b53')) + (240,), outline=_rgb(c.get('borde', '#ffe14a')), width=max(4, int(9 * R.s)))
    y = caja[1] + tam * .6 * k
    if c.get('titulo'):
        d.text((cx, y + tam * .35 * k), c['titulo'], font=ft, anchor='mm', fill=_rgb(c.get('color_titulo', '#ffe14a'))); y += tam * 1.4 * k
    for i, l in enumerate(lineas):
        if t >= ini + .25 + i * c.get('paso', .5):
            d.text((cx, y + tam * .55 * k), l, font=fl, anchor='mm', fill=_rgb(c.get('color_texto', '#ffffff'))); y += tam * 1.35 * k


def confeti(R, L, c, t, dur):
    ini = c.get('ini', 0)
    if t < ini: return
    rnd = random.Random(c.get('semilla', 5)); d = ImageDraw.Draw(L); tt = t - ini
    for i in range(int(c.get('cantidad', 70))):
        x0 = rnd.random(); v = rnd.uniform(.35, .8); ph = rnd.random() * 6; col = _rgb(PALETA[i % len(PALETA)]); w = rnd.uniform(14, 30) * R.s
        y = ((tt * v + rnd.random()) % 1.2 - .1) * R.H; x = (x0 + math.sin(tt * 2 + ph) * .03) * R.W
        a = tt * 6 + ph; dx, dy = math.cos(a) * w, math.sin(a) * w * .5
        d.polygon([(x - dx, y - dy), (x + dy, y - dx * .4), (x + dx, y + dy), (x - dy, y + dx * .4)], fill=col)


CAPAS = {'operacion': operacion, 'matriz': matriz, 'fraccion': fraccion, 'recta': recta, 'contador': contador, 'tarjeta': tarjeta, 'confeti': confeti}


from presentadora import CAPAS as _CAPAS_PRES, cargar_envolvente   # noqa: E402  (poses y caras con sincronización de labios)
CAPAS.update(_CAPAS_PRES)
from graficos import CAPAS as _CAPAS_GRAF   # noqa: E402  (título, rótulo, cierre, pizarra)
CAPAS.update(_CAPAS_GRAF)
