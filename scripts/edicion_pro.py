# -*- coding: utf-8 -*-
"""Acabado PROFESIONAL del render (lo que hace que un short parezca editado con CapCut/Premiere):

  · animaciones de ENTRADA y SALIDA para cualquier capa  ("entrada": {"tipo":"pop","t":.2,"dur":.35})
  · subtítulos con estilo: caja (resaltador), karaoke, pop palabra a palabra, neón, cómic  + énfasis automático
  · gráficos de edición: flecha, circulo (dibujado a mano), subrayado, resaltador, etiqueta, cinta (tercio inferior), ondas (voz), ambiente
  · corrección de color tipo cine ("look": {"preset": "cine"}) y fugas de luz
Se importa desde render_short.py; no se ejecuta solo. Documentación: references/21-edicion-profesional.md
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance


def _hex(h, d=(255, 255, 255)):
    try:
        h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        return d


def _ease_out_back(u, s=1.70158):
    u = min(1.0, max(0.0, u)); return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2


def _ease_out(u): u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3


def _bounce(u):
    u = min(1.0, max(0.0, u))
    if u < 1 / 2.75: return 7.5625 * u * u
    if u < 2 / 2.75: u -= 1.5 / 2.75; return 7.5625 * u * u + .75
    if u < 2.5 / 2.75: u -= 2.25 / 2.75; return 7.5625 * u * u + .9375
    u -= 2.625 / 2.75; return 7.5625 * u * u + .984375


def componer(L, ov):
    """Pega una capa RGBA sobre L (RGBA o RGB)."""
    if L.mode == 'RGBA': L.alpha_composite(ov)
    else: L.paste(ov, (0, 0), ov)


# ───────────────────────── 1) Animaciones de entrada / salida ─────────────────────────
def anim_capa(c, t, dur):
    """Devuelve {'esc','dx','dy','op','rot'} (multiplicadores/desplazamientos) según c['entrada'] y c['salida'].
    tipos: pop · zoom · fundido · desliza_izq · desliza_der · sube · baja · rebote · giro
    entrada: {"tipo":"pop","t":0.2,"dur":0.35}   salida: {"tipo":"fundido","antes":0.3}  (o "t": segundo exacto)"""
    r = dict(esc=1.0, dx=0.0, dy=0.0, op=1.0, rot=0.0)
    e = c.get('entrada')
    if e:
        t0 = e.get('t', 0.0); d = max(.05, e.get('dur', .35)); u = (t - t0) / d
        if u < 0: r['op'] = 0.0; r['esc'] = 0.0
        elif u < 1: _aplicar(r, e.get('tipo', 'pop'), u, entrando=True)
    s = c.get('salida')
    if s:
        d = max(.05, s.get('dur', .3)); t0 = s['t'] if 't' in s else dur - s.get('antes', d) - 0.0
        u = (t - t0) / d
        if u >= 1: r['op'] = 0.0; r['esc'] = 0.0
        elif u > 0: _aplicar(r, s.get('tipo', 'fundido'), u, entrando=False)
    return r


def _aplicar(r, tipo, u, entrando):
    k = _ease_out(u) if entrando else u * u            # k: 0→1 progreso de la animación
    f = (1 - k) if entrando else k                     # f: cuánto «falta» (entrada) o cuánto «se ha ido» (salida)
    if tipo == 'pop':
        r['esc'] *= (_ease_out_back(u) if entrando else max(0.0, 1 - k * .6)); r['op'] *= min(1, u * 3) if entrando else (1 - k)
    elif tipo == 'zoom':
        r['esc'] *= 1 + f * (.6 if entrando else .5); r['op'] *= (1 - f) if entrando else (1 - k)
    elif tipo == 'fundido': r['op'] *= (1 - f)
    elif tipo == 'desliza_izq': r['dx'] += -f * .4 if entrando else -k * .4; r['op'] *= 1 - f * .6
    elif tipo == 'desliza_der': r['dx'] += f * .4 if entrando else k * .4; r['op'] *= 1 - f * .6
    elif tipo == 'sube': r['dy'] += f * .12 if entrando else -k * .12; r['op'] *= (1 - f)
    elif tipo == 'baja': r['dy'] += -f * .12 if entrando else k * .12; r['op'] *= (1 - f)
    elif tipo == 'rebote':
        r['dy'] += (-(1 - _bounce(u)) * .2) if entrando else k * .1; r['op'] *= min(1, u * 4) if entrando else (1 - k)
    elif tipo == 'giro':
        r['rot'] += f * (-28 if entrando else 20); r['esc'] *= (_ease_out_back(u) if entrando else (1 - k * .5)); r['op'] *= (1 - f)
    else: r['op'] *= (1 - f)


# ───────────────────────── 2) Subtítulos con estilo ─────────────────────────
NUM_PALABRAS = set('cero dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco treinta cuarenta cincuenta sesenta setenta ochenta noventa cien ciento doscientos trescientos cuatrocientos quinientos mil millón millones primero primera segundo último última nunca siempre jamás gratis'.split())


def _limpia(w): return ''.join(ch for ch in w.lower() if ch.isalnum() or ch in 'áéíóúüñ')


def es_enfasis(texto, cfg):
    lim = _limpia(texto)
    if lim in {_limpia(x) for x in cfg.get('enfasis', [])}: return True
    if cfg.get('enfasis_auto', True) and (any(ch.isdigit() for ch in texto) or lim in NUM_PALABRAS): return True
    return False


def subtitulos_pro(R, im, t, cfg):
    pal = R.palabras; n = cfg.get('palabras_por_grupo', 3); estilo = cfg.get('estilo', 'clasico')
    grupos = []; g = []
    for i, w in enumerate(pal):
        g.append(i)
        if len(g) >= n or w['t'].rstrip()[-1:] in '.!?…,;:': grupos.append(g); g = []
    if g: grupos.append(g)
    cur = None
    for gi, g in enumerate(grupos):
        ini = pal[g[0]]['ini']; fin = pal[grupos[gi + 1][0]]['ini'] if gi + 1 < len(grupos) else pal[g[-1]]['fin'] + .3
        fin = min(fin, pal[g[-1]]['fin'] + .6)
        if ini - .02 <= t < fin: cur = (g, ini, fin); break
    if not cur: return im
    g, ini, fin = cur
    mayus = cfg.get('mayusculas', True); base = cfg.get('tam', 104) * R.s
    d0 = ImageDraw.Draw(im)
    textos = [(pal[i]['t'].upper() if mayus else pal[i]['t']) for i in g]
    enf = [es_enfasis(pal[i]['t'], cfg) if (estilo != 'clasico' or cfg.get('enfasis')) else False for i in g]
    esc_w = [1.16 if e else 1.0 for e in enf]
    reserva = 1.14 if estilo in ('karaoke', 'caja', 'neon', 'pop') else 1.0      # sitio para el crecimiento de la palabra activa
    maxw = R.W * .90
    for _ in range(4):      # ajusta el tamaño para que NUNCA se salga de pantalla
        f0 = R.fuente(base); esp = d0.textlength(' ', font=f0) * (1.5 if estilo == 'caja' else 1.0)
        anchos = [d0.textlength(tx, font=R.fuente(base * ew)) * reserva for tx, ew in zip(textos, esc_w)]
        lineas = [list(range(len(textos)))]
        if sum(anchos) + esp * (len(textos) - 1) > maxw and len(textos) > 1:     # parte en 2 líneas equilibradas (la división de menor ancho máximo)
            mejor = min(range(1, len(textos)), key=lambda m: max(sum(anchos[:m]) + esp * (m - 1), sum(anchos[m:]) + esp * (len(textos) - m - 1)))
            lineas = [list(range(mejor)), list(range(mejor, len(textos)))]
        peor = max(sum(anchos[k] for k in ls) + esp * (len(ls) - 1) for ls in lineas)
        if peor <= maxw: break
        base *= maxw / peor * .97
    y0 = cfg.get('y', .70) * R.H; alto = base * 1.12
    u_g = min(1, (t - ini) / .14); pop_g = .86 + .14 * _ease_out_back(u_g)
    col = _hex(cfg.get('color', '#ffffff')); col_act = _hex(cfg.get('color_activa', '#ffe14a'))
    col_enf = _hex(cfg.get('color_enfasis', '#7dff6b')); borde = _hex(cfg.get('color_borde', '#1a0b2e'))
    bw = max(2, int(cfg.get('borde', 10) * R.s * base / (cfg.get('tam', 104) * R.s)))
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)) if estilo == 'neon' else None
    gd = ImageDraw.Draw(glow) if glow else None
    rnd = random.Random(g[0] * 7 + 3); inclin = rnd.uniform(-2.5, 2.5) if estilo == 'comic' else 0
    items = []
    for li, idxs in enumerate(lineas):
        tw = sum(anchos[k] for k in idxs) + esp * (len(idxs) - 1)
        x = (R.W - tw) / 2; y = y0 + (li - (len(lineas) - 1) / 2) * alto
        for k in idxs:
            w = pal[g[k]]; act = w['ini'] <= t <= w['fin'] + .05; ya = t >= w['ini']
            cx = x + anchos[k] / 2; x += anchos[k] + esp
            if estilo == 'pop' and not ya: continue
            sc = pop_g
            if estilo == 'pop': sc = .55 + .45 * _ease_out_back((t - w['ini']) / .16)
            elif act and estilo in ('karaoke', 'caja', 'neon'): sc *= 1.10
            sz = base * esc_w[k] * max(.3, sc)
            items.append((k, cx, y, sz, act))
    # 1.ª pasada: cajas (detrás de todo el texto)
    if estilo == 'caja':
        for k, cx, y, sz, act in items:
            if act:
                wk = d0.textlength(textos[k], font=R.fuente(sz)); pad = sz * .20
                d.rounded_rectangle((cx - wk / 2 - pad, y - sz * .60, cx + wk / 2 + pad, y + sz * .60), radius=int(sz * .22), fill=_hex(cfg.get('color_caja', '#ffe14a')) + (255,))
    # 2.ª pasada: textos
    for k, cx, y, sz, act in items:
        f = R.fuente(sz)
        c_txt = col_enf if enf[k] else (col_act if act and estilo in ('clasico', 'karaoke', 'neon', 'comic', 'pop') else col)
        if estilo == 'caja' and act:
            d.text((cx, y), textos[k], font=f, anchor='mm', fill=_hex(cfg.get('color_texto_caja', '#1a0b2e')) + (255,)); continue
        if estilo == 'comic':
            sc2 = _hex(cfg.get('color_sombra', '#ff4fd8')) + (255,)
            d.text((cx + 5 * R.s, y + 7 * R.s), textos[k], font=f, anchor='mm', fill=sc2, stroke_width=bw, stroke_fill=sc2)
        else:
            d.text((cx + 4 * R.s, y + 6 * R.s), textos[k], font=f, anchor='mm', fill=(0, 0, 0, 170), stroke_width=bw, stroke_fill=(0, 0, 0, 170))
        if gd and (act or enf[k]): gd.text((cx, y), textos[k], font=f, anchor='mm', fill=c_txt + (255,), stroke_width=bw + 6, stroke_fill=c_txt + (255,))
        d.text((cx, y), textos[k], font=f, anchor='mm', fill=c_txt + (255,), stroke_width=bw, stroke_fill=borde + (255,))
    if glow is not None:
        gl = glow.filter(ImageFilter.GaussianBlur(14 * R.s)); gl.putalpha(gl.getchannel('A').point(lambda v: min(255, int(v * 1.4)))); componer(im, gl)
    if inclin: ov = ov.rotate(inclin, resample=Image.BICUBIC, center=(R.W / 2, y0))
    componer(im, ov)
    return im


# ───────────────────────── 3) Gráficos de edición ─────────────────────────
def _activo(c, t, dur):
    ini = c.get('ini', 0.0); fin = c.get('fin', dur)
    return ini <= t <= fin, ini, fin


def capa_flecha(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; u = min(1, (t - ini) / .25); k = _ease_out_back(u)
    x, y = c.get('x', .5) * W, c.get('y', .5) * H; largo = c.get('largo', .22) * W * k
    ang = math.radians(c.get('rot', 0)); rebote = math.sin((t - ini) * 7) * .02 * W * (1 if c.get('pulso', True) else 0)
    x += math.cos(ang) * rebote; y += math.sin(ang) * rebote
    x2, y2 = x + math.cos(ang) * largo, y + math.sin(ang) * largo
    col = _hex(c.get('color', '#ffe14a')); gr = max(6, int(c.get('grosor', .016) * W)); borde = _hex(c.get('color_borde', '#1a0b2e'))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    cab = gr * 2.6
    base = (x2 - math.cos(ang) * cab * .6, y2 - math.sin(ang) * cab * .6)
    d.line([(x, y), base], fill=borde + (255,), width=gr + int(8 * R.s))
    p1 = (x2, y2); p2 = (base[0] + math.cos(ang + 1.57) * cab * .75, base[1] + math.sin(ang + 1.57) * cab * .75); p3 = (base[0] + math.cos(ang - 1.57) * cab * .75, base[1] + math.sin(ang - 1.57) * cab * .75)
    d.polygon([p1, p2, p3], fill=borde + (255,), outline=borde + (255,))
    d.line([(x, y), base], fill=col + (255,), width=gr)
    inner = lambda p, a, b: (a[0] + (p[0] - a[0]) * .82, a[1] + (p[1] - a[1]) * .82)
    cx_, cy_ = (p1[0] + p2[0] + p3[0]) / 3, (p1[1] + p2[1] + p3[1]) / 3
    d.polygon([(cx_ + (q[0] - cx_) * .72, cy_ + (q[1] - cy_) * .72) for q in (p1, p2, p3)], fill=col + (255,))
    a = anim_capa(c, t, dur)
    if a['op'] < 1: ov.putalpha(ov.getchannel('A').point(lambda v: int(v * a['op'])))
    componer(L, ov)


def _trazo_mano(d, pts, col, ancho):
    if len(pts) > 1: d.line(pts, fill=col, width=ancho, joint='curve')
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - ancho / 2, p[1] - ancho / 2, p[0] + ancho / 2, p[1] + ancho / 2), fill=col)


def capa_circulo(R, L, c, t, dur):
    """Círculo/óvalo que se DIBUJA solo, a mano alzada, rodeando algo (el truco clásico para señalar)."""
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; prog = min(1, (t - ini) / max(.05, c.get('dur', .5))); prog = _ease_out(prog)
    cx, cy = c.get('x', .5) * W, c.get('y', .5) * H; rx, ry = c.get('ancho', .3) * W / 2, c.get('alto', .12) * H / 2
    col = _hex(c.get('color', '#ff3b3b')); borde = _hex(c.get('color_borde', '#1a0b2e')); gr = max(5, int(c.get('grosor', .011) * W))
    n = 90; total = 2 * math.pi * 1.12 * prog; rnd = random.Random(int(c.get('semilla', 5)))
    ph1, ph2 = rnd.uniform(0, 6), rnd.uniform(0, 6); pts = []
    for i in range(int(n * prog) + 1):
        th = -math.pi / 2 + total * i / n; drift = 1 + .045 * (i / n) + .03 * math.sin(3 * th + ph1) + .02 * math.sin(5 * th + ph2)
        pts.append((cx + math.cos(th) * rx * drift, cy + math.sin(th) * ry * drift))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    _trazo_mano(d, pts, borde + (255,), gr + int(8 * R.s)); _trazo_mano(d, pts, col + (255,), gr)
    a = anim_capa(c, t, dur)
    if a['op'] < 1: ov.putalpha(ov.getchannel('A').point(lambda v: int(v * a['op'])))
    componer(L, ov)


def capa_subrayado(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; prog = _ease_out(min(1, (t - ini) / max(.05, c.get('dur', .35))))
    x0 = (c.get('x', .5) - c.get('ancho', .5) / 2) * W; y = c.get('y', .5) * H; ancho = c.get('ancho', .5) * W * prog
    col = _hex(c.get('color', '#ffe14a')); borde = _hex(c.get('color_borde', '#1a0b2e')); gr = max(5, int(c.get('grosor', .012) * W))
    pts = [(x0 + ancho * i / 40, y + math.sin(i * .55) * 3 * R.s + i * .05) for i in range(41)]
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    _trazo_mano(d, pts, borde + (255,), gr + int(7 * R.s)); _trazo_mano(d, pts, col + (255,), gr)
    componer(L, ov)


def capa_resaltador(R, L, c, t, dur):
    """Marcador fosforito que barre de izquierda a derecha (detrás/encima de un texto o zona)."""
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; prog = _ease_out(min(1, (t - ini) / max(.05, c.get('dur', .3))))
    cx, cy = c.get('x', .5) * W, c.get('y', .5) * H; w, h = c.get('ancho', .5) * W, c.get('alto', .06) * H
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); col = _hex(c.get('color', '#ffe14a'))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx - w / 2 + w * prog, cy + h / 2), radius=int(h * .2), fill=col + (int(255 * c.get('alfa', .55)),))
    componer(L, ov)


def capa_etiqueta(R, L, c, t, dur):
    """Etiqueta con globo y colita que señala un punto: {"t":"BRÚJULA","x":.3,"y":.3,"apunta":[.5,.5]}"""
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    a = anim_capa({**c, 'entrada': c.get('entrada', {'tipo': 'pop', 't': ini, 'dur': .3})}, t, dur)
    if a['esc'] <= .02: return
    W, H = R.W, R.H; txt = c['t'].upper() if c.get('mayus', True) else c['t']; px = c.get('tam', 52) * R.s * a['esc']; f = R.fuente(px)
    d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4))); tw = d0.textlength(txt, font=f); pad = px * .45
    x, y = c.get('x', .5) * W, c.get('y', .3) * H; ax, ay = (c.get('apunta') or [c.get('x', .5), c.get('y', .3) + .1]); ax, ay = ax * W, ay * H
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fondo = _hex(c.get('color_fondo', '#ffffff')); txtc = _hex(c.get('color_texto', '#1a0b2e')); borde = _hex(c.get('color_borde', '#1a0b2e'))
    caja = (x - tw / 2 - pad, y - px * .6 - pad / 2, x + tw / 2 + pad, y + px * .6 + pad / 2)
    ang = math.atan2(ay - y, ax - x); bx, by = x + math.cos(ang) * min(tw / 2, abs(ax - x)), y + math.sin(ang) * px
    cola = [(x - px * .4, y + px * .5), (x + px * .4, y + px * .5), (ax, ay)]
    sw = max(3, int(5 * R.s))
    d.polygon(cola, fill=borde + (255,)); d.rounded_rectangle((caja[0] - sw, caja[1] - sw, caja[2] + sw, caja[3] + sw), radius=int(px * .4), fill=borde + (255,))
    d.polygon([(x - px * .32, y + px * .45), (x + px * .32, y + px * .45), (ax - (ax - x) * .04, ay - (ay - y) * .04)], fill=fondo + (255,))
    d.rounded_rectangle(caja, radius=int(px * .35), fill=fondo + (255,)); d.text((x, y), txt, font=f, anchor='mm', fill=txtc + (255,))
    if a['op'] < 1: ov.putalpha(ov.getchannel('A').point(lambda v: int(v * a['op'])))
    componer(L, ov)


def capa_cinta(R, L, c, t, dur):
    """Tercio inferior/superior animado: título + subtítulo que desliza (para presentar un personaje, lugar o dato)."""
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; u = _ease_out_back((t - ini) / .45); sal = max(0, (t - (fin - .35)) / .35); u = u * (1 - _ease_out(sal))
    y = c.get('y', .22) * H; h = c.get('alto', .085) * H; w = c.get('ancho', .8) * W
    x0 = -w + (W * .06 + w) * min(1.0, max(0.0, u)); col = _hex(c.get('color', '#ffe14a')); fondo = _hex(c.get('color_fondo', '#1a0b2e'))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle((x0 + 10 * R.s, y + 10 * R.s, x0 + w + 10 * R.s, y + h + 10 * R.s), radius=int(h * .18), fill=(0, 0, 0, 120))
    d.rounded_rectangle((x0, y, x0 + w, y + h), radius=int(h * .18), fill=fondo + (240,))
    d.rounded_rectangle((x0, y, x0 + 14 * R.s, y + h), radius=int(h * .1), fill=col + (255,))
    ft = R.fuente(h * .42); d.text((x0 + 34 * R.s, y + h * (.36 if c.get('subtitulo') else .5)), c.get('titulo', '').upper(), font=ft, anchor='lm', fill=(255, 255, 255, 255))
    if c.get('subtitulo'): d.text((x0 + 34 * R.s, y + h * .74), c['subtitulo'], font=R.fuente(h * .26), anchor='lm', fill=col + (255,))
    componer(L, ov)


def capa_ondas(R, L, c, t, dur):
    """Ecualizador que baila con la voz (se mueve solo cuando alguien habla): estilo podcast/clip viral."""
    W, H = R.W, R.H; habla = any(p['ini'] <= t <= p['fin'] + .08 for p in R.palabras) if R.palabras else True
    n = c.get('barras', 28); cx, cy = c.get('x', .5) * W, c.get('y', .88) * H; ancho = c.get('ancho', .6) * W; alto = c.get('alto', .07) * H
    col = _hex(c.get('color', '#7dff6b')); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); bw = ancho / n * .62
    for i in range(n):
        amp = (.5 + .5 * math.sin(t * 11 + i * 1.7) * math.sin(t * 5.3 + i * .6)) if habla else .06
        amp = max(.06, amp * (.55 + .45 * math.sin(i / n * math.pi)))
        x = cx - ancho / 2 + ancho * (i + .5) / n; h = alto * amp
        d.rounded_rectangle((x - bw / 2, cy - h, x + bw / 2, cy + h), radius=int(bw / 2), fill=col + (230,))
    componer(L, ov)


def capa_ambiente(R, L, c, t, dur):
    """Atmósfera: lluvia · bokeh · estrellas · hojas · brasas. {"tipo":"ambiente","estilo":"lluvia","cantidad":80,"opacidad":.5}"""
    W, H = R.W, R.H; estilo = c.get('estilo', 'bokeh'); n = c.get('cantidad', 40); rnd = random.Random(c.get('semilla', 4)); op = c.get('opacidad', .6)
    col = _hex(c.get('color', {'lluvia': '#bcd7ff', 'bokeh': '#ffd9a0', 'estrellas': '#ffffff', 'hojas': '#9ad46b', 'brasas': '#ff9a3c'}.get(estilo, '#ffffff')))
    if estilo == 'bokeh':
        s = 4; ov = Image.new('RGBA', (W // s, H // s), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(n):
            x0, y0, ph, r = rnd.random(), rnd.random(), rnd.random() * 6, rnd.uniform(.02, .07)
            x = ((x0 + .02 * math.sin(t * .4 + ph)) % 1) * W / s; y = ((y0 - .012 * t) % 1) * H / s; rr = r * W / s
            al = int(255 * op * (.45 + .45 * math.sin(t * 1.3 + ph))); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (al,))
        ov = ov.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR); componer(L, ov); return
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i in range(n):
        x0, y0, ph, sz = rnd.random(), rnd.random(), rnd.random() * 6.28, rnd.uniform(.6, 1.4)
        if estilo == 'lluvia':
            x = ((x0 - .12 * t * 0.6) % 1) * W; y = ((y0 + 1.6 * t * sz) % 1) * H; l = 70 * R.s * sz
            d.line([(x, y), (x - l * .22, y + l)], fill=col + (int(255 * op * .8),), width=max(1, int(2 * R.s)))
        elif estilo == 'estrellas':
            x, y = x0 * W, y0 * H * .6; r = (2 + 3 * sz) * R.s * (.5 + .5 * math.sin(t * 3 + ph))
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * op),))
        elif estilo == 'hojas':
            x = ((x0 + .05 * math.sin(t + ph) - .03 * t) % 1) * W; y = ((y0 + .08 * t * sz) % 1) * H; r = 9 * R.s * sz
            d.ellipse((x - r * 1.6, y - r * .7, x + r * 1.6, y + r * .7), fill=col + (int(255 * op),))
        else:   # brasas
            x = ((x0 + .02 * math.sin(t * 2 + ph)) % 1) * W; y = ((y0 - .1 * t * sz) % 1) * H; r = 4 * R.s * sz
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * op * (.5 + .5 * math.sin(t * 6 + ph))),))
    componer(L, ov)


CAPAS = {'flecha': capa_flecha, 'circulo': capa_circulo, 'subrayado': capa_subrayado, 'resaltador': capa_resaltador,
         'etiqueta': capa_etiqueta, 'cinta': capa_cinta, 'ondas': capa_ondas, 'ambiente': capa_ambiente}


# ───────────────────────── 4) Corrección de color y luz ─────────────────────────
PRESETS_COLOR = {  # sombras (color, cantidad), luces (color, cantidad), saturación, contraste, gamma, negro levantado (0-40)
    'cine':      dict(sombras=('#0a4a5c', .42), luces=('#ffa24a', .34), sat=1.08, con=1.10, gamma=1.0, negro=0),
    'neon':      dict(sombras=('#5a1aa8', .40), luces=('#2ee6ff', .30), sat=1.28, con=1.12, gamma=.96, negro=0),
    'calido':    dict(sombras=('#5a2a10', .25), luces=('#ffc27a', .35), sat=1.10, con=1.05, gamma=.98, negro=0),
    'frio':      dict(sombras=('#0a2a5a', .35), luces=('#bfe6ff', .25), sat=.98, con=1.07, gamma=1.0, negro=0),
    'sueno':     dict(sombras=('#6a3a8a', .30), luces=('#ffd0e8', .28), sat=.95, con=.96, gamma=.92, negro=18),
    'comic':     dict(sombras=('#1a0b4a', .20), luces=('#ffe14a', .12), sat=1.38, con=1.22, gamma=1.0, negro=0),
    'noir':      dict(sombras=('#000000', .10), luces=('#ffffff', .05), sat=.12, con=1.35, gamma=1.05, negro=0),
    'vintage':   dict(sombras=('#3a2a10', .30), luces=('#ffe2a8', .30), sat=.82, con=.94, gamma=.96, negro=22),
    'brillante': dict(sombras=('#20305a', .10), luces=('#fff6e0', .15), sat=1.18, con=1.08, gamma=.94, negro=0),
}
_RADIAL = {}
_SOLIDOS = {}


def _solido(tam, col):
    k = (tam, col)
    if k not in _SOLIDOS:
        if len(_SOLIDOS) > 24: _SOLIDOS.clear()
        _SOLIDOS[k] = Image.new('RGB', tam, col)
    return _SOLIDOS[k]


def look_pro(R, im, lk, t):
    """Se aplica dentro de look(): preset de color + fugas de luz + nitidez."""
    p = PRESETS_COLOR.get(lk.get('preset'))
    if p:
        fuerza = min(1.0, lk.get('fuerza', 1.0)); orig = im; p = dict(p, sat=1 + (p['sat'] - 1) * fuerza, con=1 + (p['con'] - 1) * fuerza,
                                                       sombras=(p['sombras'][0], p['sombras'][1] * fuerza), luces=(p['luces'][0], p['luces'][1] * fuerza))   # la fuerza se aplica a los ajustes (sin mezclar dos imágenes)
        lum = im.convert('L')
        if p['negro']: im = im.point(lambda v: int(p['negro'] + v * (255 - p['negro']) / 255))
        if p['gamma'] != 1.0: im = im.point([int(255 * ((i / 255.0) ** p['gamma'])) for i in range(256)] * 3)
        ms = lum.point(lambda v: int(255 * ((1 - v / 255.0) ** 2) * p['sombras'][1])); ml = lum.point(lambda v: int(255 * ((v / 255.0) ** 2) * p['luces'][1]))
        im = Image.composite(_solido(im.size, _hex(p['sombras'][0])), im, ms); im = Image.composite(_solido(im.size, _hex(p['luces'][0])), im, ml)
        im = ImageEnhance.Color(im).enhance(p['sat']); im = ImageEnhance.Contrast(im).enhance(p['con'])
    fl = lk.get('fuga_luz')
    if fl:
        k = (R.W, R.H)
        if k not in _RADIAL:   # degradado radial grande, calculado una sola vez
            pw, ph = round(R.W / 8), round(R.H / 8)
            yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32); dd = np.sqrt(((xx - pw / 2) / (pw / 2)) ** 2 + ((yy - ph / 2) / (ph / 2)) ** 2)
            _RADIAL[k] = Image.fromarray((255 * np.clip(1 - dd, 0, 1) ** 1.6).astype(np.uint8)).resize((int(R.W * 1.5), R.H), Image.BILINEAR)
        per = fl.get('periodo', 6.0); ph_ = (t / per) * 2 * math.pi
        inten = fl.get('intensidad', .30) * (.55 + .45 * math.sin(ph_ * 1.3)); g = _RADIAL[k]
        ox = int((math.sin(ph_) * .5 + .5) * (g.width - R.W)); oy = int((math.cos(ph_ * .8) * .5 + .5) * (g.height - R.H))
        g = g.crop((ox, oy, ox + R.W, oy + R.H)).point(lambda v: int(v * inten))
        im = ImageChops.screen(im, Image.composite(_solido(im.size, _hex(fl.get('color', '#ff9a3c'))), _solido(im.size, (0, 0, 0)), g))
    if lk.get('nitidez'): im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=int(60 * lk['nitidez']), threshold=3))
    return im
