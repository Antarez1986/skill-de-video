# -*- coding: utf-8 -*-
"""PIZARRA: explicaciones que se DIBUJAN en el tablero del salón 3D, trazo a trazo y letra por letra (tiza sobre verde o marcador sobre blanca).

En la capa mundo3d:  {"tipo":"mundo3d","escenario":"aula","pizarra":[ {op}, {op}, … ]}      (el tablero ya existe en cada salón)
Coordenadas del tablero: x, y entre 0 y 1 (0,0 = arriba a la izquierda); tamaños (tam, grosor) como fracción del ALTO del tablero. Tiempos en segundos desde que empieza la escena.

Operaciones:
  {"op":"texto","t":"2,35","x":.1,"y":.2,"tam":.16,"col":"amarillo","ini":.5,"vel":8,"ancla":"izq|centro"}      se escribe letra por letra (vel = letras por segundo)
  {"op":"linea","x0":..,"y0":..,"x1":..,"y1":..,"col":"blanco","ini":0,"dur":.5,"grosor":.012}
  {"op":"flecha", …igual que línea…}     {"op":"subrayado","x0":..,"x1":..,"y":..}     {"op":"circulo","x":..,"y":..,"rx":..,"ry":..}     {"op":"caja","x0":..,"y0":..,"x1":..,"y1":..}
  {"op":"recta_num","x0":.08,"x1":.92,"y":.6,"desde":2,"hasta":3,"paso":.1,"marcar":[2.35],"ini":1,"dur":2}      recta numérica con coma decimal
  {"op":"barra","x0":..,"x1":..,"y":..,"alto":.14,"den":10,"num":5,"ini":1,"dur":1.5,"col":"naranja"}            barra de fracción que se va pintando
  {"op":"cuadricula","x":..,"y":..,"ancho":.3,"alto":.5,"filas":10,"cols":10,"llenas":25,"ini":1,"dur":2}        cuadrícula 10×10 que se va rellenando
  {"op":"tabla","x0":..,"y0":..,"x1":..,"y1":..,"filas":[["U","d","c"],["2","3","5"]],"ini":1}                      tabla con encabezado
  {"op":"borrar","ini":6}                                                  borra todo lo anterior (el tablero queda limpio) y sigue escribiendo
Colores: blanco · amarillo · rosa · azul · verde · naranja · rojo (en pizarra blanca se oscurecen solos).
Plantillas listas:  plantilla('decimales_recta', numero='2,35')  ·  plantilla('decimales_barra', num=5)  ·  plantilla('decimales_posicional', numero='2,35')  ·  plantilla('decimales_cuadricula', llenas=25)
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
FUENTE = os.path.join(QUI, '..', 'fuentes', 'LilitaOne-Regular.ttf')
COLORES = dict(blanco=(247, 247, 240), amarillo=(255, 226, 90), rosa=(255, 150, 180), azul=(140, 205, 255), verde=(150, 240, 150), naranja=(255, 168, 80), rojo=(255, 105, 105), negro=(30, 30, 40))
OSCURO = dict(blanco=(30, 30, 40), amarillo=(190, 130, 0), rosa=(200, 50, 110), azul=(30, 90, 190), verde=(20, 140, 60), naranja=(220, 100, 0), rojo=(200, 30, 30), negro=(20, 20, 30))
_FONTS = {}; _RUIDO = {}


def _font(px):
    px = max(8, int(px))
    if px not in _FONTS:
        try: _FONTS[px] = ImageFont.truetype(FUENTE, px)
        except Exception: _FONTS[px] = ImageFont.load_default()
    return _FONTS[px]


def _col(nombre, tipo):
    if isinstance(nombre, (list, tuple)): return tuple(nombre)
    return (COLORES if tipo == 'verde' else OSCURO).get(nombre, COLORES['blanco'] if tipo == 'verde' else OSCURO['blanco'])


def _p(t, ini, dur): return min(1.0, max(0.0, (t - ini) / max(.05, dur)))


class _Lienzo:
    def __init__(self, W, H, tipo, seed):
        self.W, self.H, self.tipo = W, H, tipo; self.im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im); self.r = random.Random(seed)

    def trazo(self, pts, col, w):
        w = max(1.5, w); pts = [(x + self.r.uniform(-.7, .7), y + self.r.uniform(-.7, .7)) for x, y in pts]
        self.d.line(pts, fill=col + (236,), width=int(w), joint='curve')
        for x, y in (pts[0], pts[-1]): self.d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col + (236,))

    def linea(self, x0, y0, x1, y1, col, w, p=1.0):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 40)); pts = [(x0 + (x1 - x0) * p * k / n, y0 + (y1 - y0) * p * k / n) for k in range(n + 1)]; self.trazo(pts, col, w)

    def texto(self, s, x, y, px, col, ancla='izq'):
        f = _font(px); anch = sum(self.d.textlength(ch, font=f) for ch in s)
        cx = x - (anch / 2 if ancla == 'centro' else 0)
        for ch in s:
            ox, oy = self.r.uniform(-1.2, 1.2), self.r.uniform(-2.2, 2.2)
            self.d.text((cx + ox, y + oy), ch, font=f, fill=col + (238,), anchor='lm'); cx += self.d.textlength(ch, font=f)

    def elipse(self, cx, cy, rx, ry, col, w, p=1.0):
        n = 48; pts = [(cx + rx * math.cos(-math.pi / 2 + 2 * math.pi * k / n * p), cy + ry * math.sin(-math.pi / 2 + 2 * math.pi * k / n * p)) for k in range(int(n * p) + 1)]
        if len(pts) > 1: self.trazo(pts, col, w)


def _ruido(W, H):
    if (W, H) not in _RUIDO:
        rng = np.random.default_rng(11); a = rng.random((H, W)).astype(np.float32); b = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
        _RUIDO[(W, H)] = .72 + .28 * (b - b.min()) / (b.max() - b.min() + 1e-6)
    return _RUIDO[(W, H)]


def dibujar(ops, t, tam=(1024, 512), tipo='verde'):
    """Textura RGBA (float 0-1, alto×ancho×4) del tablero en el instante t."""
    W, H = tam; L = _Lienzo(W, H, tipo, 5); ultimo = 0.0
    for o in ops:
        if o.get('op') == 'borrar' and o.get('ini', 0) <= t: ultimo = max(ultimo, o['ini'])
    for o in ops:
        op = o.get('op'); ini = o.get('ini', 0.0)
        if op == 'borrar' or ini < ultimo or t < ini: continue
        col = _col(o.get('col', 'blanco'), tipo); gw = o.get('grosor', .012) * H; dur = o.get('dur', .6)
        if op == 'texto':
            s = o['t']; n = int(len(s) * _p(t, ini, len(s) / o.get('vel', 8.0)) + (0 if len(s) == 0 else 0)); n = min(len(s), max(1, math.ceil(len(s) * _p(t, ini, len(s) / o.get('vel', 8.0)))))
            L.texto(s[:n], o['x'] * W, o['y'] * H, o.get('tam', .14) * H, col, o.get('ancla', 'izq'))
        elif op in ('linea', 'flecha'):
            p = _p(t, ini, dur); x0, y0, x1, y1 = o['x0'] * W, o['y0'] * H, o['x1'] * W, o['y1'] * H; L.linea(x0, y0, x1, y1, col, gw, p)
            if op == 'flecha' and p > .97:
                a = math.atan2(y1 - y0, x1 - x0); h = gw * 5
                for da in (2.5, -2.5): L.linea(x1, y1, x1 + h * math.cos(a + da * .6), y1 + h * math.sin(a + da * .6), col, gw)
        elif op == 'subrayado': L.linea(o['x0'] * W, o['y'] * H, o['x1'] * W, o['y'] * H + 3, col, gw, _p(t, ini, dur))
        elif op == 'circulo': L.elipse(o['x'] * W, o['y'] * H, o['rx'] * W, o['ry'] * H, col, gw, _p(t, ini, dur))
        elif op == 'caja':
            x0, y0, x1, y1 = o['x0'] * W, o['y0'] * H, o['x1'] * W, o['y1'] * H; p = _p(t, ini, dur) * 4; seg = [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
            for k, (a, b, c, d) in enumerate(seg):
                pk = min(1.0, max(0.0, p - k))
                if pk > 0: L.linea(a, b, c, d, col, gw, pk)
        elif op == 'recta_num':
            x0, x1, y = o['x0'] * W, o['x1'] * W, o['y'] * H; p = _p(t, ini, dur); L.linea(x0, y, x1, y, col, gw, min(1, p * 2))
            des, has, paso = o['desde'], o['hasta'], o['paso']; n = int(round((has - des) / paso))
            for k in range(n + 1):
                if p < .3 + .7 * k / max(1, n): break
                v = des + k * paso; xx = x0 + (x1 - x0) * k / n; mayor = k in (0, n); L.linea(xx, y - (14 if mayor else 8), xx, y + (14 if mayor else 8), col, gw * .8)
                if mayor or n <= 12 or k % 2 == 0: L.texto(f'{v:.2f}'.rstrip('0').rstrip('.').replace('.', ','), xx, y + 36, o.get('tam', .075) * H, col, 'centro')
            if p >= 1:
                for mv in o.get('marcar', []):
                    xx = x0 + (x1 - x0) * (mv - des) / (has - des); L.elipse(xx, y, 11, 11, _col('rojo', tipo), gw * 1.3)
                    L.texto(f'{mv:.2f}'.rstrip('0').rstrip('.').replace('.', ','), xx, y - 52, o.get('tam', .075) * H * 1.2, _col('amarillo', tipo), 'centro')
        elif op == 'barra':
            x0, x1, y, h = o['x0'] * W, o['x1'] * W, o['y'] * H, o.get('alto', .14) * H; den, num = o.get('den', 10), o.get('num', 5); p = _p(t, ini, dur); w = (x1 - x0) / den
            for k in range(den):
                xa = x0 + k * w; L.d.rectangle((xa, y, xa + w, y + h), outline=col + (236,), width=3)
                if k < num * p + 1e-6 and p > 0 and k < math.ceil(num * p): L.d.rectangle((xa + 4, y + 4, xa + w - 4, y + h - 4), fill=_col(o.get('col', 'naranja'), tipo) + (200,))
            if p >= 1 and o.get('etiqueta', True): L.texto(f'{num}/{den}', (x0 + x1) / 2, y + h + 34, .09 * H, _col('amarillo', tipo), 'centro')
        elif op == 'cuadricula':
            x0, y0, ww, hh = o['x'] * W, o['y'] * H, o['ancho'] * W, o['alto'] * H; fi, co = o.get('filas', 10), o.get('cols', 10); ll = int(round(o.get('llenas', 0) * _p(t, ini, dur)))
            cw, ch = ww / co, hh / fi
            for k in range(fi * co):
                r_, c_ = divmod(k, co); xa, ya = x0 + c_ * cw, y0 + r_ * ch
                if k < ll: L.d.rectangle((xa + 1, ya + 1, xa + cw - 1, ya + ch - 1), fill=_col(o.get('col', 'rosa'), tipo) + (190,))
            for r_ in range(fi + 1): L.d.line([(x0, y0 + r_ * ch), (x0 + ww, y0 + r_ * ch)], fill=col + (200,), width=2)
            for c_ in range(co + 1): L.d.line([(x0 + c_ * cw, y0), (x0 + c_ * cw, y0 + hh)], fill=col + (200,), width=2)
        elif op == 'tabla':
            x0, y0, x1, y1 = o['x0'] * W, o['y0'] * H, o['x1'] * W, o['y1'] * H; filas = o['filas']; nf, nc = len(filas), len(filas[0]); cw, ch = (x1 - x0) / nc, (y1 - y0) / nf
            vis = int(nf * nc * _p(t, ini, o.get('dur', 1.5)) + .999)
            L.linea(x0, y0, x1, y0, col, gw); L.linea(x0, y1, x1, y1, col, gw)
            for r_ in range(nf + 1): L.linea(x0, y0 + r_ * ch, x1, y0 + r_ * ch, col, gw * .6)
            for c_ in range(nc + 1): L.linea(x0 + c_ * cw, y0, x0 + c_ * cw, y1, col, gw * .6)
            for k in range(min(vis, nf * nc)):
                r_, c_ = divmod(k, nc); L.texto(str(filas[r_][c_]), x0 + c_ * cw + cw / 2, y0 + r_ * ch + ch / 2, min(ch * .55, cw * .5), _col('amarillo' if r_ == 0 else o.get('col', 'blanco'), tipo), 'centro')
    im = L.im.filter(ImageFilter.GaussianBlur(.7)); a = np.asarray(im, np.float32) / 255.0; a[..., 3] *= _ruido(W, H)       # textura de tiza
    return a


# ───────────────────────── plantillas ─────────────────────────
def plantilla(nombre, **kw):
    """Lista de operaciones lista para usar en la capa mundo3d ("pizarra": plantilla('decimales_recta', numero='2,35'))."""
    f = {'decimales_recta': _t_recta, 'decimales_barra': _t_barra, 'decimales_posicional': _t_posicional, 'decimales_cuadricula': _t_cuadricula}[nombre]; return f(**kw)


def _num(s): return float(str(s).replace(',', '.'))


def _t_recta(numero='2,35', ini=.3):
    v = _num(numero); d = math.floor(v)
    return [dict(op='texto', t='Números decimales', x=.5, y=.12, tam=.14, col='amarillo', ini=ini, ancla='centro', vel=11), dict(op='subrayado', x0=.22, x1=.78, y=.2, col='amarillo', ini=ini + 1.4),
            dict(op='recta_num', x0=.08, x1=.92, y=.58, desde=d, hasta=d + 1, paso=.1, marcar=[v], ini=ini + 2.0, dur=2.2),
            dict(op='texto', t=f'{d} < {numero} < {d + 1}', x=.5, y=.86, tam=.13, col='blanco', ini=ini + 4.6, ancla='centro', vel=9)]


def _t_barra(num=5, den=10, ini=.3):
    return [dict(op='texto', t='Décimos', x=.5, y=.12, tam=.14, col='amarillo', ini=ini, ancla='centro'), dict(op='subrayado', x0=.34, x1=.66, y=.2, col='amarillo', ini=ini + .9),
            dict(op='barra', x0=.06, x1=.94, y=.36, alto=.2, den=den, num=num, ini=ini + 1.2, dur=1.8, col='naranja'),
            dict(op='texto', t=f'{num}/{den} = 0,{num}', x=.5, y=.82, tam=.15, col='verde', ini=ini + 3.4, ancla='centro', vel=9)]


def _t_posicional(numero='2,35', ini=.3):
    ent, dec = str(numero).split(','); dec = (dec + '00')[:2]
    return [dict(op='texto', t='Valor de posición', x=.5, y=.11, tam=.13, col='amarillo', ini=ini, ancla='centro'),
            dict(op='tabla', x0=.12, y0=.24, x1=.88, y1=.7, filas=[['Unidades', 'Décimos', 'Centésimos'], [ent, dec[0], dec[1]]], ini=ini + 1.0, dur=2.0),
            dict(op='texto', t=f'{numero} = {ent} + 0,{dec[0]} + 0,0{dec[1]}', x=.5, y=.86, tam=.12, col='blanco', ini=ini + 3.6, ancla='centro', vel=10)]


def _t_cuadricula(llenas=25, ini=.3):
    return [dict(op='texto', t='Centésimos', x=.28, y=.2, tam=.14, col='amarillo', ini=ini, ancla='centro'),
            dict(op='cuadricula', x=.52, y=.08, ancho=.4, alto=.82, filas=10, cols=10, llenas=llenas, ini=ini + .8, dur=2.2, col='rosa'),
            dict(op='texto', t=f'{llenas}/100', x=.28, y=.52, tam=.16, col='blanco', ini=ini + 3.0, ancla='centro'), dict(op='texto', t=f'= 0,{llenas:02d}', x=.28, y=.74, tam=.16, col='verde', ini=ini + 3.8, ancla='centro')]
