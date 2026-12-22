# -*- coding: utf-8 -*-
"""GRÁFICOS DE PRODUCCIÓN con identidad propia (negro + dorado por defecto; cambia la paleta con "paleta"):

  tarjeta_paso  {"tipo":"tarjeta_paso","numero":2,"titulo":"La parte entera","detalle":"va antes de la coma","x":.5,"y":.16,"ini":.2,"fin":3}
                tarjeta con insignia numerada que entra deslizando, con línea de conexión que se dibuja
  pasos         {"tipo":"pasos","pasos":["Historia","Imágenes","Voz","Video"],"activo":[[0,0],[2,1],[4,2]],"y":.1}
                recorrido de pasos con nodos unidos por una línea; los hechos se rellenan con ✓ y el activo late
  titulo_cine   {"tipo":"titulo_cine","antetitulo":"CAPÍTULO 1","titulo":"Números decimales","subtitulo":"4.º de primaria","y":.4,"ini":.1,"fin":2.6}
                título de apertura: banda oscura, palabras que entran una a una y subrayado dorado que se dibuja
  linea_tiempo  {"tipo":"linea_tiempo","pistas":{"VIDEO":[1,1,2,1],"VOZ":"onda","MÚSICA":"onda"},"y":.5,"ini":.2,"fin":5,"leyenda":"LA VOZ SE ESCUCHA CLARA"}
                línea de tiempo de edición con clips y aguja que avanza (para explicar cómo se monta un video)
Paletas: "dorado" (negro+oro) · "neon" · "tiza" (verde pizarra) · "infantil" (colores vivos) — o {"fondo":"#..","acento":"#..","texto":"#.."}
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from edicion_pro import _hex, componer, _activo, _ease_out_back, _ease_out

PALETAS = {
    'dorado':   dict(fondo='#14110d', acento='#f5c542', texto='#ffffff', suave='#2a241a', tenue='#a8996b'),
    'neon':     dict(fondo='#0b0b1c', acento='#2ee6ff', texto='#ffffff', suave='#1a1a38', tenue='#7d86c9'),
    'tiza':     dict(fondo='#17322b', acento='#ffe97a', texto='#f4f4ea', suave='#21463c', tenue='#9fc3b6'),
    'infantil': dict(fondo='#2b1a5e', acento='#ffd23f', texto='#ffffff', suave='#3d2a7a', tenue='#bfa8ff'),
}


def _pal(c):
    p = c.get('paleta', 'dorado')
    base = dict(PALETAS['dorado']); base.update(PALETAS.get(p, {}) if isinstance(p, str) else p)
    return {k: _hex(v) for k, v in base.items()}


def _sombra(ov, caja, r, off=10):
    d = ImageDraw.Draw(ov); d.rounded_rectangle((caja[0] + off, caja[1] + off, caja[2] + off, caja[3] + off), radius=r, fill=(0, 0, 0, 110))


def capa_tarjeta_paso(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; P = _pal(c); s = R.s
    u = _ease_out_back((t - ini) / .5); sal = max(0, (t - (fin - .3)) / .3) if fin < dur + 1 else 0
    u = max(0, u) * (1 - _ease_out(sal))
    if u <= .01: return
    w = c.get('ancho', .84) * W; h = c.get('alto', .115) * H; cx, cy = c.get('x', .5) * W, c.get('y', .16) * H
    x0 = cx - w / 2 - (1 - u) * W * .8; y0 = cy - h / 2
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); r = int(h * .22)
    _sombra(ov, (x0, y0, x0 + w, y0 + h), r)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=r, fill=P['fondo'] + (245,), outline=P['acento'] + (255,), width=max(2, int(3 * s)))
    # insignia
    rr = h * .36; bx, by = x0 + h * .55, y0 + h / 2
    pulso = 1 + .05 * math.sin(t * 5)
    d.ellipse((bx - rr * pulso, by - rr * pulso, bx + rr * pulso, by + rr * pulso), fill=P['acento'] + (255,))
    d.text((bx, by + rr * .04), str(c.get('numero', 1)), font=R.fuente(rr * 1.35), anchor='mm', fill=P['fondo'] + (255,))
    tx = x0 + h * 1.05
    d.text((tx, y0 + h * (.38 if c.get('detalle') else .5)), c.get('titulo', '').upper(), font=R.fuente(h * .32), anchor='lm', fill=P['texto'] + (255,))
    if c.get('detalle'): d.text((tx, y0 + h * .74), c['detalle'], font=R.fuente(h * .22), anchor='lm', fill=P['tenue'] + (255,))
    # línea de conexión que se dibuja hacia abajo
    if c.get('linea', True):
        lg = min(1.0, max(0.0, (t - ini - .3) / .5)) * h * .5
        d.line([(bx, y0 + h), (bx, y0 + h + lg)], fill=P['acento'] + (255,), width=max(2, int(4 * s)))
    componer(L, ov)


def capa_pasos(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; P = _pal(c); s = R.s; pasos = c.get('pasos', ['1', '2', '3']); n = len(pasos)
    act = c.get('activo', 0)
    if isinstance(act, list):
        a = 0
        for tt, idx in sorted(act, key=lambda k: k[0]):
            if t >= tt: a = idx
        act = a
    ancho = c.get('ancho', .70) * W; cx, cy = c.get('x', .5) * W, c.get('y', .1) * H; r = c.get('radio', .034) * W
    u = _ease_out((t - ini) / .5)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    caja = (cx - ancho / 2 - r * 1.2, cy - r * 2.4, cx + ancho / 2 + r * 1.2, cy + r * 3.2)
    _sombra(ov, caja, int(r), 8); d.rounded_rectangle(caja, radius=int(r * 1.2), fill=P['fondo'] + (int(235 * u),))
    xs = [cx - ancho / 2 + ancho * i / max(1, n - 1) for i in range(n)]
    for i in range(n - 1):
        col = P['acento'] if i < act else P['suave']
        d.line([(xs[i] + r, cy), (xs[i + 1] - r, cy)], fill=col + (255,), width=max(3, int(5 * s)))
    for i, x in enumerate(xs):
        hecho, activo = i < act, i == act; rr = r * (1 + (.12 * math.sin(t * 6) if activo else 0))
        d.ellipse((x - rr, cy - rr, x + rr, cy + rr), fill=(P['acento'] if (hecho or activo) else P['suave']) + (255,), outline=P['acento'] + (255,), width=max(2, int(3 * s)))
        if hecho:
            d.line([(x - rr * .45, cy), (x - rr * .1, cy + rr * .38), (x + rr * .5, cy - rr * .4)], fill=P['fondo'] + (255,), width=max(3, int(5 * s)), joint='curve')
        else:
            d.text((x, cy), str(i + 1), font=R.fuente(rr * 1.1), anchor='mm', fill=(P['fondo'] if activo else P['tenue']) + (255,))
        d.text((x, cy + r * 1.75), pasos[i].upper(), font=R.fuente(r * .60), anchor='mm', fill=(P['texto'] if (hecho or activo) else P['tenue']) + (255,))
    componer(L, ov)


def capa_titulo_cine(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; P = _pal(c); s = R.s; cy = c.get('y', .4) * H
    ent = _ease_out((t - ini) / .45); sal = max(0, (t - (fin - .35)) / .35); a = ent * (1 - _ease_out(sal))
    if a <= .01: return
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    alto = c.get('alto', .26) * H
    d.rectangle((0, cy - alto / 2, W, cy + alto / 2), fill=P['fondo'] + (int(215 * a),))
    d.rectangle((0, cy - alto / 2, W, cy - alto / 2 + 5 * s), fill=P['acento'] + (int(255 * a),)); d.rectangle((0, cy + alto / 2 - 5 * s, W, cy + alto / 2), fill=P['acento'] + (int(255 * a),))
    if c.get('antetitulo'):
        d.text((W / 2, cy - alto * .34), c['antetitulo'].upper(), font=R.fuente(alto * .10), anchor='mm', fill=P['acento'] + (int(255 * a),))
    palabras = c.get('titulo', '').split(); px = alto * .24
    fnt = R.fuente(px); tw = [d.textlength(w_, font=fnt) for w_ in palabras]; esp = px * .3
    # saltar a otra línea si no cabe
    lineas, act = [[]], 0
    for w_, ww in zip(palabras, tw):
        if act + ww > W * .88 and lineas[-1]: lineas.append([]); act = 0
        lineas[-1].append((w_, ww)); act += ww + esp
    y = cy - (len(lineas) - 1) * px * .55 + (alto * .02)
    k = 0
    for ln in lineas:
        total = sum(w_[1] for w_ in ln) + esp * (len(ln) - 1); x = W / 2 - total / 2
        for w_, ww in ln:
            uu = _ease_out_back((t - ini - .25 - .16 * k) / .35); k += 1
            if uu > 0:
                off = (1 - min(1, uu)) * px * .6
                d.text((x + ww / 2, y + off + 4 * s), w_, font=fnt, anchor='mm', fill=(0, 0, 0, int(140 * a * min(1, uu))))
                d.text((x + ww / 2, y + off), w_, font=fnt, anchor='mm', fill=P['texto'] + (int(255 * a * min(1, uu)),))
            x += ww + esp
        y += px * 1.1
    g = min(1.0, max(0.0, (t - ini - .35) / .6)); bw = W * .46 * g
    yy = cy + alto * (.33 if c.get('subtitulo') else .38)
    d.rounded_rectangle((W / 2 - bw / 2, yy, W / 2 + bw / 2, yy + 7 * s), radius=int(3 * s), fill=P['acento'] + (int(255 * a),))
    if c.get('subtitulo'):
        d.text((W / 2, yy + alto * .09 + 7 * s), c['subtitulo'], font=R.fuente(alto * .085), anchor='mm', fill=P['tenue'] + (int(255 * a * g),))
    glow = ov.filter(ImageFilter.GaussianBlur(10 * s)); glow.putalpha(glow.getchannel('A').point(lambda v: int(v * .35)))
    componer(L, glow); componer(L, ov)


def capa_linea_tiempo(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; P = _pal(c); s = R.s; pistas = c.get('pistas', {'VIDEO': [1, 1, 1, 1], 'VOZ': 'onda', 'MÚSICA': 'onda'})
    cx, cy = c.get('x', .5) * W, c.get('y', .5) * H; ancho = c.get('ancho', .9) * W; alto_p = c.get('alto_pista', .055) * H
    u = _ease_out((t - ini) / .5); n = len(pistas); tot = alto_p * n * 1.25 + alto_p * .9
    x0, y0 = cx - ancho / 2, cy - tot / 2
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    _sombra(ov, (x0 - 14 * s, y0 - 14 * s, x0 + ancho + 14 * s, y0 + tot + 14 * s), int(18 * s), 8)
    d.rounded_rectangle((x0 - 14 * s, y0 - 14 * s, x0 + ancho + 14 * s, y0 + tot + 14 * s), radius=int(18 * s), fill=P['fondo'] + (int(245 * u),), outline=P['acento'] + (int(255 * u),), width=max(2, int(3 * s)))
    d.text((x0, y0 + alto_p * .25), c.get('titulo', 'LÍNEA DE TIEMPO'), font=R.fuente(alto_p * .42), anchor='lm', fill=P['tenue'] + (255,))
    lab = ancho * .17; area = ancho - lab - 8 * s; rnd = random.Random(c.get('semilla', 7)); fy = y0 + alto_p * .75
    cols = [P['acento'], (90, 190, 255), (255, 120, 150), (120, 230, 150)]
    for j, (nombre, val) in enumerate(pistas.items()):
        yy = fy + j * alto_p * 1.25
        d.text((x0, yy + alto_p / 2), nombre, font=R.fuente(alto_p * .38), anchor='lm', fill=P['tenue'] + (255,))
        d.rounded_rectangle((x0 + lab, yy, x0 + lab + area, yy + alto_p), radius=int(alto_p * .2), fill=P['suave'] + (255,))
        if isinstance(val, list):
            tt = float(sum(val)); xx = x0 + lab
            for k, dv in enumerate(val):
                wv = area * dv / tt; ap = min(1, max(0, (t - ini - .15 * k) / .3))
                if ap > 0:
                    d.rounded_rectangle((xx + 2 * s, yy + 3 * s, xx + wv * ap - 2 * s, yy + alto_p - 3 * s), radius=int(alto_p * .18), fill=cols[(k + j) % 4] + (255,))
                    d.text((xx + wv / 2, yy + alto_p / 2), f'TOMA {k + 1}', font=R.fuente(alto_p * .34), anchor='mm', fill=P['fondo'] + (255,))
                xx += wv
        else:
            rr = random.Random(j * 13 + 5); xx = x0 + lab + 6 * s
            while xx < x0 + lab + area - 6 * s:
                hh = alto_p * (.12 + .38 * rr.random()) * (1 + .12 * math.sin(t * 6 + xx * .05))
                d.line([(xx, yy + alto_p / 2 - hh), (xx, yy + alto_p / 2 + hh)], fill=cols[(j + 1) % 4] + (230,), width=max(2, int(3 * s))); xx += 5 * s
    # aguja
    prog = min(1.0, max(0.0, (t - ini) / max(.5, (fin - ini) if fin < dur + 1 else dur)))
    ax = x0 + lab + area * prog
    d.line([(ax, y0 + alto_p * .5), (ax, fy + n * alto_p * 1.25)], fill=(255, 80, 90, 255), width=max(2, int(4 * s)))
    d.polygon([(ax - 7 * s, y0 + alto_p * .45), (ax + 7 * s, y0 + alto_p * .45), (ax, y0 + alto_p * .75)], fill=(255, 80, 90, 255))
    if c.get('leyenda'):
        ft = R.fuente(alto_p * .42); tw = d.textlength(c['leyenda'], font=ft)
        by = y0 + tot + 40 * s
        d.rounded_rectangle((cx - tw / 2 - 26 * s, by - alto_p * .45, cx + tw / 2 + 26 * s, by + alto_p * .45), radius=int(alto_p * .45), fill=P['fondo'] + (240,), outline=P['acento'] + (255,), width=max(2, int(3 * s)))
        d.text((cx, by), c['leyenda'].upper(), font=ft, anchor='mm', fill=P['texto'] + (255,))
    componer(L, ov)


CAPAS = {'tarjeta_paso': capa_tarjeta_paso, 'pasos': capa_pasos, 'titulo_cine': capa_titulo_cine, 'linea_tiempo': capa_linea_tiempo}
