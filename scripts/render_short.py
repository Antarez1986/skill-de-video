#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RENDERIZADOR de shorts 9:16 a partir de un storyboard JSON (ver references/09-storyboard-json.md).

  python3 scripts/render_short.py --storyboard storyboard.json --voz public/voz.wav --tiempos tiempos.json --salida salida/short.mp4
  python3 scripts/render_short.py ... --borrador          # 540x960, 24 fps: para revisar rápido
  python3 scripts/render_short.py ... --solo-fotograma 3.5 --salida revision/f.png   # un solo fotograma (t en segundos)

Solo necesita Python 3 + Pillow + numpy + ffmpeg. No gasta tokens: el ordenador dibuja los ~1.200 fotogramas.
"""
import argparse, json, math, os, random, subprocess, sys, wave, shutil
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance

sys.path.insert(0, os.path.dirname(__file__))
from lib_referencias import resolver, leer_manifest, RAIZ_SKILL, normalizar
from capas_mates import CAPAS as CAPAS_MATES
from nivel_a import CAPAS as CAPAS_A, PRESETS_SUBS
import audio_pro
from transiciones import TIPOS as TRANS_EXTRA, aplicar as TRANS_EXTRA_FN
from efectos_video import aplicar as aplicar_efectos, PRESETS_NUEVOS
from edicion_pro import CAPAS as CAPAS_PRO, anim_capa, subtitulos_pro, look_pro, componer

FUENTE = os.path.join(RAIZ_SKILL, 'fuentes', 'LilitaOne-Regular.ttf')


# ───────────────────────── utilidades ─────────────────────────
def hex_rgb(h, defecto=(255, 255, 255)):
    try:
        h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        return defecto


def lerp(a, b, t): return a + (b - a) * t


EASES = {
    'lineal': lambda t: t,
    'suave': lambda t: t * t * (3 - 2 * t),
    'entra': lambda t: t * t,
    'sale': lambda t: 1 - (1 - t) ** 2,
    'rebote': lambda t: 1 - abs(math.cos(t * math.pi * 2.5)) * (1 - t) ** 1.5 if t < 1 else 1,
    'golpe': lambda t: 1 - (1 - t) ** 4,
}


def valor(spec, t, dur, defecto=0.0):
    """spec: número | [a,b] (de principio a fin de la escena) | [[t,v],...] (fotogramas clave en segundos)
       | {"de":a,"a":b,"ease":"suave","ini":s,"fin":s}"""
    if spec is None: return defecto
    if isinstance(spec, (int, float)): return float(spec)
    if isinstance(spec, dict):
        ini = spec.get('ini', 0.0); fin = spec.get('fin', dur)
        u = 0.0 if fin <= ini else min(1, max(0, (t - ini) / (fin - ini)))
        return lerp(spec.get('de', 0), spec.get('a', 0), EASES.get(spec.get('ease', 'suave'), EASES['suave'])(u))
    if isinstance(spec, list):
        if len(spec) == 2 and all(isinstance(v, (int, float)) for v in spec):
            u = 0 if dur <= 0 else min(1, max(0, t / dur)); return lerp(spec[0], spec[1], EASES['suave'](u))
        kf = sorted(spec, key=lambda k: k[0])
        if t <= kf[0][0]: return float(kf[0][1])
        for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
            if t0 <= t <= t1:
                return lerp(v0, v1, EASES['suave']((t - t0) / max(1e-6, t1 - t0)))
        return float(kf[-1][1])
    return defecto


# ───────────────────────── imágenes y personajes ─────────────────────────
@lru_cache(maxsize=600)
def img(ruta):
    p = resolver(ruta)
    if not p:
        raise FileNotFoundError(f'No encuentro la imagen {ruta}. Busca con scripts/buscar_referencias.py o ejecuta sincronizar_repo.py')
    return Image.open(p).convert('RGBA')


@lru_cache(maxsize=900)
def img_escalada(ruta, w, h):
    return img(ruta).resize((max(1, w), max(1, h)), Image.LANCZOS)


PRESETS_CAMARA = {  # "camara": {"preset": "empuje"} → se pueden sobreescribir claves a mano
    'empuje':     {'zoom': [1.0, 1.22], 'motion_blur': .35},
    'retirada':   {'zoom': [1.22, 1.0], 'motion_blur': .35},
    'revelacion': {'zoom': [1.4, 1.0], 'foco': {'de': [.5, .33], 'a': [.5, .5]}, 'motion_blur': .4},
    'mano':       {'mano': .004, 'zoom': 1.05},
    'vertigo':    {'zoom': [1.0, 1.45], 'vertigo': True, 'motion_blur': .3},
    'orbita':     {'rot': [-3, 3], 'x': [-.12, .12], 'zoom': 1.1, 'motion_blur': .3},
    'latido':     {'pulso': {'amp': .025, 'hz': 2.2}, 'zoom': 1.04},
    'terremoto':  {'shake': .012, 'aberracion': 8, 'zoom': 1.06},
    'caida':      {'y': [0, -.18], 'zoom': [1.0, 1.1], 'motion_blur': .4},
    'suspenso':   {'zoom': [1.0, 1.12], 'mano': .0025, 'profundidad': .6},
    'impacto':    {'zoom': [1.12, 1.0], 'aberracion': 10, 'motion_blur': .5},
}
PRESETS_CAMARA.update(PRESETS_NUEVOS)   # paneos, grúa, holandés, planos clásicos (efectos_video.py)


def foco_en(spec, t, dur):
    """foco: [fx,fy] fijo · {"de":[x,y],"a":[x,y],"ease":"suave","ini":s,"fin":s} animado (travelling del punto de interés)."""
    if not spec: return .5, .5
    if isinstance(spec, dict):
        ini = spec.get('ini', 0.0); fin = spec.get('fin', dur)
        u = 0.0 if fin <= ini else min(1, max(0, (t - ini) / (fin - ini))); u = EASES.get(spec.get('ease', 'suave'), EASES['suave'])(u)
        return lerp(spec['de'][0], spec['a'][0], u), lerp(spec['de'][1], spec['a'][1], u)
    return spec[0], spec[1]


@lru_cache(maxsize=500)
def img_desenfocada(ruta, w, h, radio):
    return img_escalada(ruta, w, h).filter(ImageFilter.GaussianBlur(radio))


def desenfoque_direccional(im, k):
    """Estela horizontal (latigazo): promedio de copias desplazadas."""
    if k < 2: return im
    a = np.asarray(im, dtype=np.float32); n = 6
    acc = sum(np.roll(a, int(k * j / (n - 1)) - k // 2, axis=1) for j in range(n)) / n
    return Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))


class Personajes:
    """Lee data/personajes.json + manifest.js (anclas de los pies) y entrega el fotograma de cada animación."""
    def __init__(self):
        with open(os.path.join(RAIZ_SKILL, 'data', 'personajes.json'), encoding='utf-8') as f:
            self.cat = json.load(f)['personajes']
        self.man = {}

    def anim(self, pj, nombre):
        c = self.cat[pj]
        a = c['animaciones'].get(nombre) or c['animaciones'][c['animaciones'].keys().__iter__().__next__()]
        if pj not in self.man: self.man[pj] = leer_manifest(c.get('manifest', pj))
        return a

    def fotograma(self, pj, nombre, t, bucle=True):
        a = self.anim(pj, nombre)
        archivos = a['archivos']; fps = a.get('fps', 12)
        i = int(t * fps)
        i = i % len(archivos) if (bucle and a.get('bucle', True)) else min(i, len(archivos) - 1)
        ruta = archivos[i]
        # ancla de los pies desde el manifest (si existe), si no centro-abajo
        base = os.path.basename(ruta); ax = ay = None
        for k, lista in (self.man.get(pj) or {}).items():
            if isinstance(lista, list):
                for e in lista:
                    if isinstance(e, dict) and e.get('file') == base:
                        ax, ay = e['ax'], e['ay']; break
            if ax is not None: break
        im = img(ruta)
        if ax is None: ax, ay = im.width / 2, im.height
        return ruta, ax, ay, self.cat[pj].get('altura_ref', 245)


PJ = None


# ───────────────────────── escena ─────────────────────────
class Render:
    def __init__(self, sb, W, H, tiempos=None, borrador=False):
        self.sb = sb; self.W = W; self.H = H; self.s = W / 1080.0
        sub = sb.get('subtitulos')
        if isinstance(sub, dict) and sub.get('preset') in PRESETS_SUBS:     # presets de letras: viral · limpio · cine
            sb['subtitulos'] = {**PRESETS_SUBS[sub['preset']], **{k: v for k, v in sub.items() if k != 'preset'}}
        self.fps = sb.get('fps', 30)
        self.tiempos = tiempos
        self.pj = Personajes()
        self.cache_cielo = {}
        self.vineta = None
        self.grano = [np.random.default_rng(i).integers(0, 255, (H // 2, W // 2), dtype=np.uint8) for i in range(6)]
        self.grano = [Image.fromarray(g).resize((W, H), Image.BILINEAR).convert('RGB') for g in self.grano]
        self.fuente_cache = {}
        self.resolver_tiempos()

    # ----- tiempos de escena a partir de la voz -----
    def resolver_tiempos(self):
        esc = self.sb['escenas']; ant = self.sb.get('anticipo', 0.06)
        pal = (self.tiempos or {}).get('palabras')
        self.palabras = pal or []
        if pal and all('texto' in e for e in esc):
            idx = 0; ini = []
            for e in esc:
                n = len(e['texto'].split())
                ini.append(0.0 if idx == 0 else max(0.0, pal[min(idx, len(pal) - 1)]['ini'] - ant)); idx += n
            fin_total = pal[-1]['fin'] + self.sb.get('cola', 0.9)
            for i, e in enumerate(esc):
                e['_ini'] = ini[i]; e['_fin'] = ini[i + 1] if i + 1 < len(ini) else fin_total
            if idx != len(pal):
                print(f'⚠ El texto de las escenas suma {idx} palabras pero la voz/guion tiene {len(pal)}. Revisa que los "texto" cubran el guion completo.')
        else:
            t = 0.0
            for e in esc:
                d = e.get('dur', 3.0); e['_ini'] = e.get('ini', t); e['_fin'] = e['_ini'] + d; t = e['_fin']
        self.dur = esc[-1]['_fin']

    def escena_en(self, t):
        for i, e in enumerate(self.sb['escenas']):
            if e['_ini'] <= t < e['_fin']: return i
        return len(self.sb['escenas']) - 1

    # ----- fondo -----
    def cielo(self, colores):
        k = tuple(colores)
        if k not in self.cache_cielo:
            cs = [hex_rgb(c) for c in colores]
            a = np.zeros((self.H, 1, 3), np.float32)
            for y in range(self.H):
                u = y / (self.H - 1) * (len(cs) - 1); i = min(int(u), len(cs) - 2); f = u - i
                a[y, 0] = [lerp(cs[i][c], cs[i + 1][c], f) for c in range(3)]
            self.cache_cielo[k] = Image.fromarray(np.repeat(a, self.W, 1).astype(np.uint8), 'RGB').convert('RGBA')
        return self.cache_cielo[k].copy()

    def fuente(self, px):
        px = int(px)
        if px not in self.fuente_cache:
            try: self.fuente_cache[px] = ImageFont.truetype(FUENTE, px)
            except Exception: self.fuente_cache[px] = ImageFont.load_default()
        return self.fuente_cache[px]

    def pegar(self, lienzo, im, cx, cy, ancla='centro', opacidad=1.0, rot=0.0):
        if rot:
            im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        if opacidad < 1.0:
            a = im.getchannel('A').point(lambda v: int(v * opacidad)); im = im.copy(); im.putalpha(a)
        x = int(cx - im.width / 2); y = int(cy - im.height / 2) if ancla == 'centro' else int(cy - im.height)
        if x >= self.W or y >= self.H or x + im.width <= 0 or y + im.height <= 0: return
        lienzo.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y), min(im.width, self.W - x), min(im.height, self.H - y)))

    def capa_imagen(self, L, c, t, dur, cam):
        W, H = self.W, self.H
        A = anim_capa(c, t, dur)
        if A['esc'] < .02 or A['op'] <= 0: return
        im0 = img(c['ruta'])
        if 'ancho' in c: w = c['ancho'] * W
        elif 'altura' in c: w = c['altura'] * H * im0.width / im0.height
        else: w = W
        w *= valor(c.get('escala'), t, dur, 1.0) * A['esc']
        h = w * im0.height / im0.width
        wq, hq = int(round(w / 4) * 4), int(round(h / 4) * 4)
        par = c.get('parallax', 0.0)
        rad = c.get('desenfoque')
        if rad is None and getattr(self, 'prof', 0) > 0:   # profundidad de campo automática por parallax
            rad = self.prof * 7 * (.3 - par) / .3 if par < .3 else (min(12, self.prof * 9 * (par - 1.1) / .4) if par > 1.1 else 0)
        rad = round((rad or 0) * self.s * 2) / 2
        im = img_desenfocada(c['ruta'], wq, hq, rad) if rad >= 0.5 else img_escalada(c['ruta'], wq, hq)
        if c.get('espejo'): im = ImageOps_mirror(im)
        x = (valor(c.get('x', 0.5), t, dur, 0.5) + A['dx']) * W - cam[0] * par * W
        y = (valor(c.get('y', 0.5), t, dur, 0.5) + A['dy']) * H - cam[1] * par * H
        if 'flotar' in c:
            f = c['flotar']; y += math.sin(t * f.get('vel', 1.0) * 2 * math.pi + c.get('fase', 0)) * f.get('amp', 0.01) * H
        op = valor(c.get('opacidad'), t, dur, 1.0) * A['op']
        if c.get('tinte'):
            im = tintar(im, hex_rgb(c['tinte']), c.get('tinte_fuerza', 0.3))
        if c.get('repetir_x'):
            paso = im.width - c.get('solape', 0)
            x0 = (x % paso) - paso
            while x0 < W:
                self.pegar(L, im, x0 + im.width / 2, y, c.get('ancla', 'centro'), op); x0 += paso
        else:
            self.pegar(L, im, x, y, c.get('ancla', 'centro'), op, valor(c.get('rot'), t, dur, 0.0) + A['rot'])

    def capa_personaje(self, L, c, t, dur, cam):
        W, H = self.W, self.H
        A = anim_capa(c, t, dur)
        if A['esc'] < .02 or A['op'] <= 0: return
        anim = c.get('anim', 'idle')
        if 'secuencia' in c:  # [[t, "idle"], [1.2, "run"]]
            for t0, an in sorted(c['secuencia'], key=lambda z: z[0]):
                if t >= t0: anim = an; t_anim = t - t0
            else: pass
            t_anim = t - max([z[0] for z in c['secuencia'] if z[0] <= t] or [0])
        else: t_anim = t
        ruta, ax, ay, href = self.pj.fotograma(c['personaje'], anim, t_anim + c.get('desfase', 0))
        im0 = img(ruta)
        k = (c.get('altura', 0.28) * H) / href * valor(c.get('escala'), t, dur, 1.0) * A['esc']
        if getattr(self, 'zoom_ahora', None): k /= max(1.0, self.zoom_ahora)     # vértigo: el sujeto conserva su tamaño en pantalla
        w, h = int(im0.width * k), int(im0.height * k)
        rad = round(c.get('desenfoque', 0) * self.s * 2) / 2
        im = img_desenfocada(ruta, w, h, rad) if rad >= 0.5 else img_escalada(ruta, w, h)
        espejo = c.get('espejo', False)
        mira = self.pj.cat[c['personaje']].get('mira', 'derecha')
        if mira == 'izquierda': espejo = not espejo
        axk = ax * k
        if espejo: im = ImageOps_mirror(im); axk = w - axk
        par = c.get('parallax', 0.0)
        px = (valor(c.get('x', 0.5), t, dur, 0.5) + A['dx']) * W - cam[0] * par * W
        py = (valor(c.get('y', 0.8), t, dur, 0.8) + A['dy']) * H - cam[1] * par * H
        salto = c.get('salto')
        if salto and salto['ini'] <= t <= salto['fin']:
            u = (t - salto['ini']) / (salto['fin'] - salto['ini']); py -= 4 * u * (1 - u) * salto.get('altura', 0.12) * H
        if c.get('sombra', True):
            sh = Image.new('RGBA', (int(w * .8), int(h * .12)), (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, sh.height - 1), fill=(0, 0, 0, 110))
            sh = sh.filter(ImageFilter.GaussianBlur(6 * self.s))
            self.pegar(L, sh, px, py, 'centro', 1.0)
        if c.get('aura'):
            self.aura(L, im, px - axk + w / 2, py - ay * k + h / 2, hex_rgb(c['aura']), c.get('aura_fuerza', 0.5), t)
        im = tintar(im, hex_rgb(c['tinte']), c.get('tinte_fuerza', .3)) if c.get('tinte') else im
        x = int(px - axk); y = int(py - ay * k)
        op = valor(c.get('opacidad'), t, dur, 1.0) * A['op']
        if A['rot']: im = im.rotate(A['rot'], resample=Image.BICUBIC, expand=False)
        if op < 1: a = im.getchannel('A').point(lambda v: int(v * op)); im = im.copy(); im.putalpha(a)
        L.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y), min(w, W - x), min(h, H - y))) if (x < W and y < H and x + w > 0 and y + h > 0) else None

    def aura(self, L, im, cx, cy, col, fuerza, t):
        """Halo de luz alrededor del personaje (con margen para que el desenfoque no se corte en cuadrado)."""
        m = int(46 * self.s)
        base = Image.new('L', (im.width + 2 * m, im.height + 2 * m), 0); base.paste(im.getchannel('A'), (m, m))
        a = base.filter(ImageFilter.GaussianBlur(18 * self.s))
        k = 1.8 * fuerza * (0.8 + 0.2 * math.sin(t * 6))
        a = a.point(lambda v: int(min(255, v * k)))
        g = Image.new('RGBA', a.size, col + (0,)); g.putalpha(a)
        self.pegar(L, g, cx, cy, 'centro')

    def capa_suelo(self, L, c, t, dur, cam):
        """Suelo/puente procedural (evita ampliar sprites pequeños): tablones, piedra o plano."""
        W, H = self.W, self.H
        y0 = valor(c.get('y', .8), t, dur, .8) * H - cam[1] * c.get('parallax', 1.0) * H
        alto = c.get('alto', .2) * H
        col = hex_rgb(c.get('color', '#3a2418')); borde = hex_rgb(c.get('color_borde', '#c98a4b'))
        ov = Image.new('RGBA', (W, int(alto) + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for yy in range(int(alto)):
            u = yy / max(1, alto); k = 1 - .55 * u
            d.line([(0, yy), (W, yy)], fill=tuple(int(v * k) for v in col) + (255,))
        d.rectangle((0, 0, W, max(2, int(10 * self.s))), fill=borde + (255,))
        if c.get('estilo', 'tablones') == 'tablones':
            off = (cam[0] * c.get('parallax', 1.0) * W) % (140 * self.s)
            x = -off
            while x < W:
                d.line([(x, 8 * self.s), (x - 40 * self.s, alto)], fill=(0, 0, 0, 120), width=max(1, int(3 * self.s))); x += 140 * self.s
        if c.get('cuerda', True):
            d.line([(0, -2), (W, -2)], fill=borde + (255,), width=max(1, int(4 * self.s)))
        L.alpha_composite(ov, (0, int(y0)), (0, 0, W, min(ov.height, H - int(y0)))) if 0 <= y0 < H else None

    def capa_niebla(self, L, c, t, dur):
        W, H = self.W, self.H; col = hex_rgb(c.get('color', '#c9b8ff'))
        y0, y1 = c.get('y', .6) * H, (c.get('y', .6) + c.get('alto', .25)) * H
        a = np.zeros((H, 1), np.float32)
        for yy in range(int(y0), int(min(H, y1))):
            u = (yy - y0) / max(1, y1 - y0); a[yy, 0] = math.sin(u * math.pi) * c.get('opacidad', .35) * 255 * (0.85 + 0.15 * math.sin(t * .8))
        ov = Image.new('RGBA', (W, H), col + (0,)); ov.putalpha(Image.fromarray(np.repeat(a, W, 1).astype(np.uint8)))
        L.alpha_composite(ov)

    def capa_pitagoras(self, L, c, t, dur):
        """Triángulo rectángulo con un cuadrado (de cuadraditos) sobre cada lado: para explicar Pitágoras.
        Parámetros: catetos [3,4], x,y (centro), u (lado de un cuadradito, fracción del ancho), progreso (0-1:
        0-.2 triángulo, .2-.5 cuadrados de los catetos, .5-.75 cuadrado de la hipotenusa),
        lados {"a":t,"b":t,"c":t} (segundos en que aparece el número del lado), numeros {"a":t,"b":t,"c":t} (área en el centro),
        resaltar [{"que":"a|b|c|angulo","ini":s,"fin":s}], cuadricula true."""
        W, H = self.W, self.H
        a, b = c.get('catetos', [3, 4]); hip = math.hypot(a, b); entero = abs(hip - round(hip)) < 1e-9
        u = c.get('u', .07) * W
        prog = valor(c.get('progreso'), t, dur, 1.0)
        P0, P1, P2 = (0.0, 0.0), (float(a), 0.0), (0.0, -float(b))
        dx, dy = P2[0] - P1[0], P2[1] - P1[1]; n = (-dy, dx)
        mx, my = (P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2
        if n[0] * (P0[0] - mx) + n[1] * (P0[1] - my) > 0: n = (-n[0], -n[1])
        cuads = {  # base V0-V1, lado hacia fuera
            'a': (P0, P1, (0, a), a, '#ff4fd8'),
            'b': (P0, P2, (-b, 0), b, '#4fd8ff'),
            'c': (P1, P2, n, hip, '#ffd24a')}
        xs = [-b, a + n[0], 0, a]; ys = [-b, -b + n[1], a]
        cx0, cy0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        ox, oy = c.get('x', .5) * W, c.get('y', .43) * H
        P = lambda p: (ox + (p[0] - cx0) * u, oy + (p[1] - cy0) * u)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        sw = max(2, int(5 * self.s))
        res = c.get('resaltar', [])
        def activo(que):
            return any(r.get('que') == que and r.get('ini', 0) <= t <= r.get('fin', dur) for r in res)
        pulso = 0.5 + 0.5 * math.sin(t * 9)
        # triángulo
        k0 = EASES['suave'](min(1, prog / .2))
        if k0 > 0:
            T = [P(P0), P((P1[0] * k0, 0)), P((0, P2[1] * k0))]
            d.polygon(T, fill=(255, 255, 255, 70), outline=None)
            d.line(T + [T[0]], fill=(255, 255, 255, 255), width=sw + 2, joint='curve')
            m = .38; ang = [P((0, 0)), P((m, 0)), P((m, -m)), P((0, -m))]
            if k0 >= 1: d.line(ang[1:] + [ang[1]] if False else [ang[1], ang[2], ang[3]], fill=(255, 255, 255, 255), width=sw)
            if activo('angulo'):
                r = (0.9 + 0.25 * pulso) * u; px, py = P((0.3, -0.3))
                d.ellipse((px - r, py - r, px + r, py + r), outline=(255, 225, 74, 255), width=sw + 2)
        # cuadrados
        ventanas = {'a': (.20, .38), 'b': (.32, .50), 'c': (.50, .75)}
        for key in ('a', 'b', 'c'):
            v0, v1, ex, lado, col = cuads[key]
            f0, f1 = ventanas[key]; k = EASES['golpe'](min(1, max(0, (prog - f0) / (f1 - f0))))
            if k <= 0: continue
            e = (ex[0] * k, ex[1] * k)
            V = [v0, v1, (v1[0] + e[0], v1[1] + e[1]), (v0[0] + e[0], v0[1] + e[1])]
            rgb = hex_rgb(col); hl = activo(key)
            alfa = 125 + (90 * pulso if hl else 0)
            pts = [P(p) for p in V]
            d.polygon(pts, fill=rgb + (int(alfa),))
            nlin = int(round(lado)) if (key != 'c' or entero) else 0
            if c.get('cuadricula', True) and nlin >= 2:
                ed1 = (v1[0] - v0[0], v1[1] - v0[1])
                for i in range(1, nlin):
                    f = i / nlin
                    p1 = (v0[0] + ed1[0] * f, v0[1] + ed1[1] * f); p2 = (p1[0] + e[0], p1[1] + e[1])
                    d.line([P(p1), P(p2)], fill=(255, 255, 255, 120), width=max(1, int(2 * self.s)))
                    q1 = (v0[0] + e[0] * f, v0[1] + e[1] * f); q2 = (q1[0] + ed1[0], q1[1] + ed1[1])
                    d.line([P(q1), P(q2)], fill=(255, 255, 255, 120), width=max(1, int(2 * self.s)))
            d.line(pts + [pts[0]], fill=(255, 255, 255, 255) if hl else rgb + (255,), width=sw + (4 if hl else 0), joint='curve')
        L.alpha_composite(ov)
        # números (encima de todo, con borde)
        d = ImageDraw.Draw(L)
        fb = hex_rgb('#1a0b2e')
        def poner(txt, p, px_, col=(255, 255, 255)):
            f = self.fuente(px_)
            d.text(p, txt, font=f, anchor='mm', fill=col, stroke_width=max(2, int(px_ / 7)), stroke_fill=fb)
        lad = c.get('lados', {})
        vals = {'a': a, 'b': b, 'c': (int(round(hip)) if entero else round(hip, 1))}
        pos = {'a': (a / 2, -0.5), 'b': (0.5, -b / 2), 'c': (a / 2 - 0.55 * (a / hip) * 0 - 0.5 * (b / hip) * .0 + 0.45 * (b / hip), -b / 2 + 0.45 * (a / hip))}
        for key, tt in lad.items():
            if t >= tt:
                u_ = min(1, (t - tt) / .2); poner(str(vals[key]), P(pos[key]), int(1.0 * u * (0.5 + 0.5 * EASES["rebote"](u_))), (255, 225, 74))
        for key, tt in c.get('numeros', {}).items():
            if t >= tt:
                v0, v1, ex, lado, col = cuads[key]
                cen = ((v0[0] + v1[0]) / 2 + ex[0] / 2, (v0[1] + v1[1]) / 2 + ex[1] / 2)
                u_ = min(1, (t - tt) / .25); area = int(round(lado * lado)) if (key != 'c' or entero) else round(hip * hip)
                poner(str(area), P(cen), int(1.5 * u * (0.4 + 0.6 * EASES['rebote'](u_))))

    def capa_particulas(self, L, c, t, dur):
        W, H = self.W, self.H
        n = c.get('cantidad', 40); tipo = c.get('estilo', 'polvo'); col = hex_rgb(c.get('color', '#ffd0e8' if tipo == 'petalos' else '#ffffff'))
        rnd = random.Random(c.get('semilla', 3)); d = ImageDraw.Draw(L, 'RGBA')
        vel = c.get('vel', 1.0)
        for i in range(n):
            x0, y0, ph, sz = rnd.random(), rnd.random(), rnd.random() * 6.28, rnd.uniform(.5, 1.5)
            if tipo == 'petalos': vx, vy = -0.05 * vel, 0.07 * vel
            elif tipo == 'nieve': vx, vy = -0.01 * vel, 0.06 * vel
            elif tipo == 'chispas': vx, vy = 0.01 * vel, -0.12 * vel
            else: vx, vy = 0.01 * vel, -0.01 * vel
            x = ((x0 + vx * t + 0.03 * math.sin(t * 1.5 + ph)) % 1) * W; y = ((y0 + vy * t) % 1) * H
            r = (c.get('tam', 7)) * self.s * sz
            al = int(c.get('opacidad', .8) * 255 * (0.6 + 0.4 * math.sin(t * 3 + ph)))
            if tipo == 'petalos':
                d.ellipse((x - r * 1.4, y - r * .7, x + r * 1.4, y + r * .7), fill=col + (al,))
            elif tipo == 'chispas':
                d.ellipse((x - r * .6, y - r * .6, x + r * .6, y + r * .6), fill=(255, 190, 60, al))
            else:
                d.ellipse((x - r, y - r, x + r, y + r), fill=col + (al,))

    def capa_rayos(self, L, c, t, dur):
        """Rayos de luz diagonales suaves (volumétricos). Se dibujan a 1/4 de resolución (el desenfoque es carísimo a tamaño completo)."""
        W, H = self.W, self.H; q = 4; col = hex_rgb(c.get('color', '#ffe9b0'))
        ov = Image.new('RGBA', (W // q, H // q), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); S = self.s / q
        for i in range(c.get('cantidad', 4)):
            x = (c.get('x', .3) + i * .17) * W / q + math.sin(t * .5 + i) * 30 * S
            d.polygon([(x, 0), (x + 90 * S, 0), (x + 420 * S, H // q), (x + 160 * S, H // q)], fill=col + (int(c.get('opacidad', .12) * 255),))
        ov = ov.filter(ImageFilter.GaussianBlur(22 * S)).resize((W, H), Image.BILINEAR)
        L.alpha_composite(ov)

    def capa_suelo(self, L, c, t, dur, cam):
        """Suelo/puente procedural (evita ampliar sprites pequeños): tablones, piedra o plano."""
        W, H = self.W, self.H
        y0 = valor(c.get('y', .8), t, dur, .8) * H - cam[1] * c.get('parallax', 1.0) * H
        alto = c.get('alto', .2) * H
        col = hex_rgb(c.get('color', '#3a2418')); borde = hex_rgb(c.get('color_borde', '#c98a4b'))
        ov = Image.new('RGBA', (W, int(alto) + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for yy in range(int(alto)):
            u = yy / max(1, alto); k = 1 - .55 * u
            d.line([(0, yy), (W, yy)], fill=tuple(int(v * k) for v in col) + (255,))
        d.rectangle((0, 0, W, max(2, int(10 * self.s))), fill=borde + (255,))
        if c.get('estilo', 'tablones') == 'tablones':
            off = (cam[0] * c.get('parallax', 1.0) * W) % (140 * self.s)
            x = -off
            while x < W:
                d.line([(x, 8 * self.s), (x - 40 * self.s, alto)], fill=(0, 0, 0, 120), width=max(1, int(3 * self.s))); x += 140 * self.s
        if c.get('cuerda', True):
            d.line([(0, -2), (W, -2)], fill=borde + (255,), width=max(1, int(4 * self.s)))
        L.alpha_composite(ov, (0, int(y0)), (0, 0, W, min(ov.height, H - int(y0)))) if 0 <= y0 < H else None

    def capa_niebla(self, L, c, t, dur):
        W, H = self.W, self.H; col = hex_rgb(c.get('color', '#c9b8ff'))
        y0, y1 = c.get('y', .6) * H, (c.get('y', .6) + c.get('alto', .25)) * H
        a = np.zeros((H, 1), np.float32)
        for yy in range(int(y0), int(min(H, y1))):
            u = (yy - y0) / max(1, y1 - y0); a[yy, 0] = math.sin(u * math.pi) * c.get('opacidad', .35) * 255 * (0.85 + 0.15 * math.sin(t * .8))
        ov = Image.new('RGBA', (W, H), col + (0,)); ov.putalpha(Image.fromarray(np.repeat(a, W, 1).astype(np.uint8)))
        L.alpha_composite(ov)

    def capa_pitagoras(self, L, c, t, dur):
        """Triángulo rectángulo con un cuadrado (de cuadraditos) sobre cada lado: para explicar Pitágoras.
        Parámetros: catetos [3,4], x,y (centro), u (lado de un cuadradito, fracción del ancho), progreso (0-1:
        0-.2 triángulo, .2-.5 cuadrados de los catetos, .5-.75 cuadrado de la hipotenusa),
        lados {"a":t,"b":t,"c":t} (segundos en que aparece el número del lado), numeros {"a":t,"b":t,"c":t} (área en el centro),
        resaltar [{"que":"a|b|c|angulo","ini":s,"fin":s}], cuadricula true."""
        W, H = self.W, self.H
        a, b = c.get('catetos', [3, 4]); hip = math.hypot(a, b); entero = abs(hip - round(hip)) < 1e-9
        u = c.get('u', .07) * W
        prog = valor(c.get('progreso'), t, dur, 1.0)
        P0, P1, P2 = (0.0, 0.0), (float(a), 0.0), (0.0, -float(b))
        dx, dy = P2[0] - P1[0], P2[1] - P1[1]; n = (-dy, dx)
        mx, my = (P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2
        if n[0] * (P0[0] - mx) + n[1] * (P0[1] - my) > 0: n = (-n[0], -n[1])
        cuads = {  # base V0-V1, lado hacia fuera
            'a': (P0, P1, (0, a), a, '#ff4fd8'),
            'b': (P0, P2, (-b, 0), b, '#4fd8ff'),
            'c': (P1, P2, n, hip, '#ffd24a')}
        xs = [-b, a + n[0], 0, a]; ys = [-b, -b + n[1], a]
        cx0, cy0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        ox, oy = c.get('x', .5) * W, c.get('y', .43) * H
        P = lambda p: (ox + (p[0] - cx0) * u, oy + (p[1] - cy0) * u)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        sw = max(2, int(5 * self.s))
        res = c.get('resaltar', [])
        def activo(que):
            return any(r.get('que') == que and r.get('ini', 0) <= t <= r.get('fin', dur) for r in res)
        pulso = 0.5 + 0.5 * math.sin(t * 9)
        # triángulo
        k0 = EASES['suave'](min(1, prog / .2))
        if k0 > 0:
            T = [P(P0), P((P1[0] * k0, 0)), P((0, P2[1] * k0))]
            d.polygon(T, fill=(255, 255, 255, 70), outline=None)
            d.line(T + [T[0]], fill=(255, 255, 255, 255), width=sw + 2, joint='curve')
            m = .38; ang = [P((0, 0)), P((m, 0)), P((m, -m)), P((0, -m))]
            if k0 >= 1: d.line(ang[1:] + [ang[1]] if False else [ang[1], ang[2], ang[3]], fill=(255, 255, 255, 255), width=sw)
            if activo('angulo'):
                r = (0.9 + 0.25 * pulso) * u; px, py = P((0.3, -0.3))
                d.ellipse((px - r, py - r, px + r, py + r), outline=(255, 225, 74, 255), width=sw + 2)
        # cuadrados
        ventanas = {'a': (.20, .38), 'b': (.32, .50), 'c': (.50, .75)}
        for key in ('a', 'b', 'c'):
            v0, v1, ex, lado, col = cuads[key]
            f0, f1 = ventanas[key]; k = EASES['golpe'](min(1, max(0, (prog - f0) / (f1 - f0))))
            if k <= 0: continue
            e = (ex[0] * k, ex[1] * k)
            V = [v0, v1, (v1[0] + e[0], v1[1] + e[1]), (v0[0] + e[0], v0[1] + e[1])]
            rgb = hex_rgb(col); hl = activo(key)
            alfa = 125 + (90 * pulso if hl else 0)
            pts = [P(p) for p in V]
            d.polygon(pts, fill=rgb + (int(alfa),))
            nlin = int(round(lado)) if (key != 'c' or entero) else 0
            if c.get('cuadricula', True) and nlin >= 2:
                ed1 = (v1[0] - v0[0], v1[1] - v0[1])
                for i in range(1, nlin):
                    f = i / nlin
                    p1 = (v0[0] + ed1[0] * f, v0[1] + ed1[1] * f); p2 = (p1[0] + e[0], p1[1] + e[1])
                    d.line([P(p1), P(p2)], fill=(255, 255, 255, 120), width=max(1, int(2 * self.s)))
                    q1 = (v0[0] + e[0] * f, v0[1] + e[1] * f); q2 = (q1[0] + ed1[0], q1[1] + ed1[1])
                    d.line([P(q1), P(q2)], fill=(255, 255, 255, 120), width=max(1, int(2 * self.s)))
            d.line(pts + [pts[0]], fill=(255, 255, 255, 255) if hl else rgb + (255,), width=sw + (4 if hl else 0), joint='curve')
        L.alpha_composite(ov)
        # números (encima de todo, con borde)
        d = ImageDraw.Draw(L)
        fb = hex_rgb('#1a0b2e')
        def poner(txt, p, px_, col=(255, 255, 255)):
            f = self.fuente(px_)
            d.text(p, txt, font=f, anchor='mm', fill=col, stroke_width=max(2, int(px_ / 7)), stroke_fill=fb)
        lad = c.get('lados', {})
        vals = {'a': a, 'b': b, 'c': (int(round(hip)) if entero else round(hip, 1))}
        pos = {'a': (a / 2, -0.5), 'b': (0.5, -b / 2), 'c': (a / 2 - 0.55 * (a / hip) * 0 - 0.5 * (b / hip) * .0 + 0.45 * (b / hip), -b / 2 + 0.45 * (a / hip))}
        for key, tt in lad.items():
            if t >= tt:
                u_ = min(1, (t - tt) / .2); poner(str(vals[key]), P(pos[key]), int(1.0 * u * (0.5 + 0.5 * EASES["rebote"](u_))), (255, 225, 74))
        for key, tt in c.get('numeros', {}).items():
            if t >= tt:
                v0, v1, ex, lado, col = cuads[key]
                cen = ((v0[0] + v1[0]) / 2 + ex[0] / 2, (v0[1] + v1[1]) / 2 + ex[1] / 2)
                u_ = min(1, (t - tt) / .25); area = int(round(lado * lado)) if (key != 'c' or entero) else round(hip * hip)
                poner(str(area), P(cen), int(1.5 * u * (0.4 + 0.6 * EASES['rebote'](u_))))

    def capa_particulas(self, L, c, t, dur):
        W, H = self.W, self.H
        n = c.get('cantidad', 40); tipo = c.get('estilo', 'polvo'); col = hex_rgb(c.get('color', '#ffd0e8' if tipo == 'petalos' else '#ffffff'))
        rnd = random.Random(c.get('semilla', 3)); d = ImageDraw.Draw(L, 'RGBA')
        vel = c.get('vel', 1.0)
        for i in range(n):
            x0, y0, ph, sz = rnd.random(), rnd.random(), rnd.random() * 6.28, rnd.uniform(.5, 1.5)
            if tipo == 'petalos': vx, vy = -0.05 * vel, 0.07 * vel
            elif tipo == 'nieve': vx, vy = -0.01 * vel, 0.06 * vel
            elif tipo == 'chispas': vx, vy = 0.01 * vel, -0.12 * vel
            else: vx, vy = 0.01 * vel, -0.01 * vel
            x = ((x0 + vx * t + 0.03 * math.sin(t * 1.5 + ph)) % 1) * W; y = ((y0 + vy * t) % 1) * H
            r = (c.get('tam', 7)) * self.s * sz
            al = int(c.get('opacidad', .8) * 255 * (0.6 + 0.4 * math.sin(t * 3 + ph)))
            if tipo == 'petalos':
                d.ellipse((x - r * 1.4, y - r * .7, x + r * 1.4, y + r * .7), fill=col + (al,))
            elif tipo == 'chispas':
                d.ellipse((x - r * .6, y - r * .6, x + r * .6, y + r * .6), fill=(255, 190, 60, al))
            else:
                d.ellipse((x - r, y - r, x + r, y + r), fill=col + (al,))

    def capa_rayos(self, L, c, t, dur):
        """Rayos de luz diagonales suaves (volumétricos)."""
        W, H = self.W, self.H; col = hex_rgb(c.get('color', '#ffe9b0'))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(c.get('cantidad', 4)):
            x = (c.get('x', .3) + i * .17) * W + math.sin(t * .5 + i) * 30 * self.s
            d.polygon([(x, 0), (x + 90 * self.s, 0), (x + 420 * self.s, H), (x + 160 * self.s, H)], fill=col + (int(c.get('opacidad', .12) * 255),))
        L.alpha_composite(ov.filter(ImageFilter.GaussianBlur(22 * self.s)))

    # ----- composición de una escena -----
    def cam_cfg(self, e):
        cm = dict(e.get('camara', {}))
        base = dict(PRESETS_CAMARA.get(cm.pop('preset', None), {}))
        base.update(cm); return base

    def params_camara(self, cm, e, t, dur, t_muestra):
        """Todos los parámetros de cámara en el instante t (segundos de la escena)."""
        zoom = valor(cm.get('zoom'), t, dur, 1.0)
        if cm.get('pulso'): zoom *= 1 + cm['pulso'].get('amp', .02) * math.sin(2 * math.pi * cm['pulso'].get('hz', 2) * t)
        ab = cm.get('aberracion', 0.0); sh = cm.get('shake', 0.0)
        for g in e.get('golpes', []):
            d = g.get('dur', .22)
            if g['t'] <= t <= g['t'] + d: zoom *= 1 + g.get('fuerza', .08) * (1 - (t - g['t']) / d) ** 2
            if g['t'] <= t <= g['t'] + .35:
                u = (t - g['t']) / .35; sh = max(sh, g.get('shake', 0.012) * (1 - u)); ab = max(ab, g.get('aberracion', 9) * (1 - u))
        rot = valor(cm.get('rot'), t, dur, 0.0)
        fx, fy = foco_en(cm.get('foco'), t, dur)
        ox = oy = 0.0
        if sh:
            r = random.Random(int(t_muestra * 1000)); ox = r.uniform(-1, 1) * sh * self.W; oy = r.uniform(-1, 1) * sh * self.H
        m = cm.get('mano', 0.0)
        if m:  # pulso de cámara en mano: ruido suave y continuo (no aleatorio por fotograma)
            ox += m * self.W * (.6 * math.sin(1.7 * t + 1.1) + .4 * math.sin(3.9 * t + 2.3))
            oy += m * self.H * (.6 * math.sin(1.3 * t + 0.4) + .4 * math.sin(3.1 * t + 4.1))
            rot += m * 90 * math.sin(1.1 * t + 3.0)
        return zoom, rot, fx, fy, ox, oy, ab

    def escena(self, i, t_abs):
        self._t_abs = t_abs
        e = self.sb['escenas'][i]; t = t_abs - e['_ini']; dur = e['_fin'] - e['_ini']
        cm = self.cam_cfg(e)
        cam = (valor(cm.get('x'), t, dur, 0.0), valor(cm.get('y'), t, dur, 0.0))
        p0 = self.params_camara(cm, e, t, dur, t_abs)
        self.zoom_ahora = p0[0] if cm.get('vertigo') else None      # vértigo (dolly zoom): el sujeto no crece, el fondo sí
        self.prof = cm.get('profundidad', 0.0)                       # profundidad de campo automática
        L = self.cielo(e.get('cielo', ['#140a35', '#3b1a6b', '#c0507a']))
        for c in e.get('capas', []):
            tp = c.get('tipo', 'imagen')
            try:
                if tp == 'imagen': self.capa_imagen(L, c, t, dur, cam)
                elif tp == 'personaje': self.capa_personaje(L, c, t, dur, cam)
                elif tp == 'particulas': self.capa_particulas(L, c, t, dur)
                elif tp == 'rayos': self.capa_rayos(L, c, t, dur)
                elif tp == 'suelo': self.capa_suelo(L, c, t, dur, cam)
                elif tp == 'niebla': self.capa_niebla(L, c, t, dur)
                elif tp == 'pitagoras': self.capa_pitagoras(L, c, t, dur)
                elif tp == 'texto' and not c.get('fijo'): self.texto_pop(L, c, t, dur)
                elif tp in CAPAS_MATES: CAPAS_MATES[tp](self, L, c, t, dur)
                elif tp in CAPAS_A and not c.get('fijo'): CAPAS_A[tp](self, L, c, t, dur)
                elif tp in CAPAS_PRO and not c.get('fijo'): CAPAS_PRO[tp](self, L, c, t, dur)
            except FileNotFoundError as ex:
                print('⚠', ex)
        rgb = L.convert('RGB')
        mb = cm.get('motion_blur', 0.0)
        if mb > 0:   # desenfoque de movimiento: promedia la cámara en 4 instantes dentro del «obturador»
            n = 4; obt = mb * 1.2 / self.fps; muestras = []
            for k in range(n):
                tt = t + (k - (n - 1) / 2) * obt / (n - 1)
                p = self.params_camara(cm, e, tt, dur, t_abs)
                muestras.append(self.camara(rgb, *p[:6]))
            im = Image.blend(Image.blend(muestras[0], muestras[1], .5), Image.blend(muestras[2], muestras[3], .5), .5)
        else:
            im = self.camara(rgb, *p0[:6])
        for c in e.get('capas', []):   # textos «fijos»: no los afecta la cámara (rótulos, títulos de pantalla)
            if c.get('tipo') == 'texto' and c.get('fijo'): self.texto_pop(im, c, t, dur)
            elif c.get('tipo') in CAPAS_PRO and c.get('fijo'): CAPAS_PRO[c['tipo']](self, im, c, t, dur)
            elif c.get('tipo') in CAPAS_A and c.get('fijo'): CAPAS_A[c['tipo']](self, im, c, t, dur)
        return im, e, p0[6]

    def camara(self, im, zoom, rot, fx, fy, ox, oy):
        """Cámara: recorte + zoom + giro en UNA sola pasada (transformación afín), mucho más rápido que recortar y luego rotar."""
        if abs(zoom - 1) < 1e-4 and not rot and not ox and not oy: return im
        W, H = self.W, self.H; z = max(1.0, zoom) * (1.04 if rot else 1.0)
        cw, ch = W / z, H / z
        cx = min(max(fx * W + ox, cw / 2), W - cw / 2); cy = min(max(fy * H + oy, ch / 2), H - ch / 2)
        if not rot:
            out = im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2)))
            return out.resize((W, H), Image.BICUBIC if z > 1.12 else Image.BILINEAR)
        th = math.radians(rot); co, si = math.cos(th), math.sin(th); sc = 1.0 / z
        a, b = sc * co, sc * si; d_, e_ = -sc * si, sc * co
        return im.transform((W, H), Image.AFFINE, (a, b, cx - (a * W / 2 + b * H / 2), d_, e_, cy - (d_ * W / 2 + e_ * H / 2)), resample=Image.BILINEAR)

    def aberracion(self, im, px):
        """Separación de canales RGB (lente imperfecta): sube en impactos y se desvanece."""
        k = int(round(px * self.s))
        if k < 1: return im
        r, g, b = im.split()
        return Image.merge('RGB', (ImageChops.offset(r, k, 0), g, ImageChops.offset(b, -k, 0)))

    # ----- texto -----
    def texto_pop(self, L, c, t, dur):
        """Texto grande que entra con rebote (años, cifras, la palabra clave del giro). Se ajusta solo al ancho.
        Admite "entrada"/"salida" (ver edicion_pro.anim_capa) además del rebote por defecto."""
        ini, fin = c.get('ini', 0), c.get('fin', dur)
        if not (ini <= t <= fin): return
        A = anim_capa({k: v for k, v in c.items() if k in ('entrada', 'salida')}, t - ini, fin - ini)
        if A['esc'] < .02 or A['op'] <= 0: return
        u = min(1, (t - ini) / .22); k = EASES['rebote'](u) if (c.get('rebote', True) and 'entrada' not in c) else 1
        txt = c['t'].upper() if c.get('mayus', True) else c['t']
        px = c.get('tam', 150) * self.s * A['esc']
        ov = Image.new('RGBA', L.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); maxw = self.W * c.get('ancho_max', .86)
        palabras = txt.split(); lineas = [txt]
        while d.textlength(max(lineas, key=len), font=self.fuente(px)) > maxw and px > 40 * self.s:
            if len(palabras) > 1 and len(lineas) == 1:
                m = (len(palabras) + 1) // 2; lineas = [' '.join(palabras[:m]), ' '.join(palabras[m:])]
            else: px *= 0.92
        px *= (0.4 + 0.6 * k); f = self.fuente(px)
        x, y = (c.get('x', .5) + A['dx']) * self.W, (c.get('y', .3) + A['dy']) * self.H
        for li, l in enumerate(lineas):
            yy = y + (li - (len(lineas) - 1) / 2) * px * 1.05
            d.text((x, yy), l, font=f, anchor='mm', fill=hex_rgb(c.get('color', '#ffe14a')) + (255,),
                   stroke_width=int(c.get('borde', 12) * self.s), stroke_fill=hex_rgb(c.get('color_borde', '#1a0b2e')) + (255,))
        if A['rot']: ov = ov.rotate(A['rot'], resample=Image.BICUBIC, center=(x, y))
        if A['op'] < 1: ov.putalpha(ov.getchannel('A').point(lambda v: int(v * A['op'])))
        componer(L, ov)

    def subtitulos(self, im, t):
        cfg = self.sb.get('subtitulos', {})
        if cfg.get('activo', True) is False or not self.palabras: return im
        return subtitulos_pro(self, im, t, cfg)   # todos los estilos (incluido «clasico») pasan por el diseñador con ajuste automático al ancho
        # --- código heredado (inalcanzable; se conserva como referencia del estilo original) ---
        n = cfg.get('palabras_por_grupo', 3); pal = self.palabras
        # grupos que respetan la puntuación
        grupos = []; g = []
        for i, w in enumerate(pal):
            g.append(i)
            if len(g) >= n or w['t'].rstrip()[-1:] in '.!?…,;:':
                grupos.append(g); g = []
        if g: grupos.append(g)
        cur = None
        for gi, g in enumerate(grupos):
            ini = pal[g[0]]['ini']; fin = pal[grupos[gi + 1][0]]['ini'] if gi + 1 < len(grupos) else pal[g[-1]]['fin'] + .3
            fin = min(fin, pal[g[-1]]['fin'] + 0.6)
            if ini - 0.02 <= t < fin: cur = (g, ini); break
        if not cur: return im
        g, ini = cur
        u = min(1, (t - ini) / .12); esc = 0.85 + 0.15 * EASES['golpe'](u)
        px = cfg.get('tam', 104) * self.s * esc
        f = self.fuente(px); d = ImageDraw.Draw(im)
        mayus = cfg.get('mayusculas', True)
        textos = [(pal[i]['t'].upper() if mayus else pal[i]['t']) for i in g]
        espacio = d.textlength(' ', font=f)
        anchos = [d.textlength(w, font=f) for w in textos]
        total = sum(anchos) + espacio * (len(textos) - 1)
        maxw = self.W * .88
        # si no cabe, dos líneas
        lineas = [list(range(len(textos)))]
        if total > maxw and len(textos) > 1:
            m = len(textos) // 2 + len(textos) % 2; lineas = [list(range(m)), list(range(m, len(textos)))]
        y0 = cfg.get('y', .70) * self.H
        alto = px * 1.05
        for li, idxs in enumerate(lineas):
            tw = sum(anchos[k] for k in idxs) + espacio * (len(idxs) - 1)
            x = (self.W - tw) / 2; y = y0 + li * alto - (len(lineas) - 1) * alto / 2
            for k in idxs:
                w = pal[g[k]]; activa = w['ini'] <= t <= w['fin'] + 0.05
                col = hex_rgb(cfg.get('color_activa', '#ffe14a')) if activa else hex_rgb(cfg.get('color', '#ffffff'))
                bw = int(cfg.get('borde', 10) * self.s)
                d.text((x + 4 * self.s, y + 6 * self.s), textos[k], font=f, anchor='lm', fill=(0, 0, 0), stroke_width=bw, stroke_fill=(0, 0, 0))
                d.text((x, y), textos[k], font=f, anchor='lm', fill=col, stroke_width=bw, stroke_fill=hex_rgb(cfg.get('color_borde', '#1a0b2e')))
                x += anchos[k] + espacio
        return im

    # ----- acabado (look) -----
    def look(self, im, e, t_abs):
        lk = {**self.sb.get('look', {}), **e.get('look', {})}
        if lk.get('contraste', 1.06) != 1: im = ImageEnhance.Contrast(im).enhance(lk.get('contraste', 1.06))
        if lk.get('saturacion', 1.12) != 1: im = ImageEnhance.Color(im).enhance(lk.get('saturacion', 1.12))
        if lk.get('brillo_bloom', 0.22) > 0:
            inten = lk.get('brillo_bloom', .22)
            peq = im.resize((self.W // 5, self.H // 5), Image.BILINEAR)
            peq = peq.point(lambda v: int(min(255, max(0, v - 150) * 3 * inten))).filter(ImageFilter.GaussianBlur(6))   # intensidad aplicada en pequeño (más rápido)
            im = ImageChops.screen(im, peq.resize((self.W, self.H), Image.BILINEAR))
        if lk.get('tinte'):
            im = Image.blend(im, Image.new('RGB', im.size, hex_rgb(lk['tinte'])), lk.get('tinte_fuerza', .08))
        im = look_pro(self, im, lk, t_abs)
        v = lk.get('vineta', 0.38)
        if v > 0:
            if self.vineta is None or self.vineta[0] != v:
                yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
                d = np.sqrt(((xx - self.W / 2) / (self.W / 2)) ** 2 + ((yy - self.H / 2) / (self.H / 2)) ** 2) / 1.35
                m = (255 * (1 - v * np.clip(d, 0, 1) ** 2.2)).astype(np.uint8)
                self.vineta = (v, Image.fromarray(m).convert('RGB'))
            im = ImageChops.multiply(im, self.vineta[1])
        g = lk.get('grano', 0.035)
        if g > 0:
            ruido = self.grano[int(t_abs * self.fps) % len(self.grano)]
            im = ImageChops.add(im, ruido.point(lambda v: int(max(0, v - 128) * g * 2)))
        return im

    # ----- fotograma final con transiciones -----
    def guias(self, im):
        """Guías de revisión (NO para el video final): zonas seguras de Shorts/Reels/TikTok y regla de tercios."""
        W, H = self.W, self.H; ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle((0, 0, W, int(H * .10)), fill=(255, 0, 60, 70)); d.rectangle((0, int(H * .80), W, H), fill=(255, 0, 60, 70)); d.rectangle((0, 0, int(W * .06), H), fill=(255, 0, 60, 45)); d.rectangle((int(W * .94), 0, W, H), fill=(255, 0, 60, 45))
        for k in (1, 2): d.line([(W * k / 3, 0), (W * k / 3, H)], fill=(255, 255, 255, 110), width=2); d.line([(0, H * k / 3), (W, H * k / 3)], fill=(255, 255, 255, 110), width=2)
        d.line([(W / 2, 0), (W / 2, H)], fill=(0, 255, 200, 90), width=1); d.text((10, int(H * .102)), 'zona segura (títulos/subtítulos/caras dentro)', fill=(255, 255, 255, 220))
        o = im.convert('RGBA'); o.alpha_composite(ov); return o.convert('RGB')

    def fotograma(self, t):
        i = self.escena_en(t); e = self.sb['escenas'][i]
        im, _, ab = self.escena(i, t)
        tr = e.get('transicion', {}) if i > 0 else {}
        td = tr.get('dur', 0.0); tipo = tr.get('tipo', 'corte')
        if tipo != 'corte' and td > 0 and t - e['_ini'] < td:
            u = (t - e['_ini']) / td
            if tipo == 'fundido':
                prev, _, _ = self.escena(i - 1, min(t, self.sb['escenas'][i - 1]['_fin'] - 1e-3))
                im = Image.blend(prev, im, EASES['suave'](u))
            elif tipo == 'flash':
                im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), (1 - u) ** 2 * 0.95); ab = max(ab, 7 * (1 - u))
            elif tipo == 'latigazo':
                k = int((1 - u) ** 2 * self.W * .35)
                im = desenfoque_direccional(ImageChops.offset(im, k, 0), k // 2); ab = max(ab, 9 * (1 - u))
            elif tipo == 'zoom':
                z = 1 + (1 - u) ** 2 * .35; im = self.camara(im, z, 0, .5, .5, 0, 0); ab = max(ab, 6 * (1 - u))
            elif tipo in TRANS_EXTRA:   # cortina, deslizar, subir, iris, persiana, pixelar, pop (transiciones.py)
                prev, _, _ = self.escena(i - 1, min(t, self.sb['escenas'][i - 1]['_fin'] - 1e-3))
                im = TRANS_EXTRA_FN(tipo, prev, im, u, tuple(int(tr.get('color', '#ffe14a').lstrip('#')[k:k + 2], 16) for k in (0, 2, 4)))
        if e.get('efectos'): im = aplicar_efectos(self, im, e['efectos'], t - e['_ini'], e['_fin'] - e['_ini'])
        lk = {**self.sb.get('look', {}), **e.get('look', {})}
        ab = max(ab, lk.get('aberracion', 0.0))
        if ab: im = self.aberracion(im, ab)
        im = self.look(im, e, t)
        im = self.subtitulos(im, t)
        if self.sb.get('guias'): im = self.guias(im)
        bp = self.sb.get('barra_progreso')
        if bp:   # barrita de avance arriba (ayuda a los niños a ver cuánto falta)
            d = ImageDraw.Draw(im); h = max(6, int(self.H * .007)); y = int(self.H * (bp.get('y', .045) if isinstance(bp, dict) else .045))
            d.rounded_rectangle((self.W * .06, y, self.W * .94, y + h), radius=h // 2, fill=(60, 50, 90))
            d.rounded_rectangle((self.W * .06, y, self.W * (.06 + .88 * min(1, t / max(.1, self.dur))), y + h), radius=h // 2, fill=(255, 225, 74))
        return im


def ImageOps_mirror(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def tintar(im, col, fuerza):
    capa = Image.new('RGBA', im.size, col + (255,)); mezcla = Image.blend(im.convert('RGBA'), capa, fuerza)
    mezcla.putalpha(im.getchannel('A')); return mezcla


# ───────────────────────── audio ─────────────────────────
SR = 44100


def decodificar(ruta):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def mezclar_audio(sb, R, voz, salida_wav):
    n = int(R.dur * SR) + SR
    mix = np.zeros(n, np.float32)
    v = None
    if voz and os.path.exists(voz):
        v = decodificar(voz); mix[:len(v)] += v[:n] * 1.0
    # música con ducking bajo la voz
    mus = sb.get('musica')
    if mus and os.path.exists(mus):
        m = decodificar(mus)
        if len(m) < n: m = np.tile(m, int(n / max(1, len(m))) + 1)
        m = m[:n].copy() * sb.get('volumen_musica', 0.30)
        cfg_a = sb.get('audio') or {}
        if v is not None and cfg_a.get('ducking') and R.palabras:      # ducking profesional guiado por las palabras (audio_pro.py)
            m *= audio_pro.ganancia_ducking(R.palabras, n, SR, cfg_a.get('bajada_db', -12), cfg_a.get('ataque', .07), cfg_a.get('suelta', .45))
        elif v is not None:
            env = np.abs(np.pad(v, (0, max(0, n - len(v))))[:n]); k = int(SR * .25)
            env = np.convolve(env, np.ones(k) / k, mode='same'); env = np.clip(env / (env.max() + 1e-6) * 3, 0, 1)
            m *= (1 - 0.65 * env)
        fade = np.minimum(1, np.arange(n) / (SR * 1.0)); fade *= np.minimum(1, (n - np.arange(n)) / (SR * 1.5)); m *= fade
        mix += m
    # efectos
    carpeta = sb.get('carpeta_sfx', 'public/sfx')
    ev = []
    for i, e in enumerate(sb['escenas']):
        for s in e.get('sfx', []):
            ev.append((e['_ini'] + s.get('t', 0), s['tipo'], s.get('vol', .8)))
        tr = e.get('transicion', {}) if i > 0 else {}
        if tr.get('sfx') is not False and tr.get('tipo') in ('latigazo', 'flash', 'zoom'):
            ev.append((e['_ini'] - 0.05, 'whoosh' if tr['tipo'] != 'flash' else 'impacto', .55))
        for g in e.get('golpes', []):
            ev.append((e['_ini'] + g['t'], g.get('sfx', 'impacto'), .7))
    if (sb.get('audio') or {}).get('sfx_auto'): ev += audio_pro.eventos_sfx_auto(sb, ev)      # un sonido por acción
    for t, tipo, vol in ev:
        ruta = tipo if os.path.exists(tipo) else os.path.join(carpeta, tipo + '.wav')
        if not os.path.exists(ruta):
            print('⚠ falta sonido', ruta, '(genera con scripts/generar_sfx.py --todos)'); continue
        s = decodificar(ruta) * vol; i0 = max(0, int(t * SR))
        mix[i0:i0 + len(s)] += s[:max(0, n - i0)]
    pico = np.max(np.abs(mix)) or 1
    if pico > 0.95: mix *= 0.95 / pico
    with wave.open(salida_wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())


# ───────────────────────── principal ─────────────────────────
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--storyboard', required=True)
    ap.add_argument('--voz'); ap.add_argument('--tiempos'); ap.add_argument('--guias', action='store_true', help='dibuja zonas seguras y tercios (solo para revisar)')
    ap.add_argument('--salida', default='salida/short.mp4')
    ap.add_argument('--borrador', action='store_true')
    ap.add_argument('--solo-fotograma', type=float)
    ap.add_argument('--sin-audio', action='store_true')
    ap.add_argument('--procesos', default='1', help='renderiza en paralelo con N procesos (o «auto» = núcleos del equipo): la mejor forma de ir más rápido')
    ap.add_argument('--tramo', type=float, nargs=2, metavar=('INI', 'FIN'), help='renderiza solo ese tramo (segundos) SIN audio; luego únelos con --unir-tramos')
    ap.add_argument('--unir-tramos', nargs='+', metavar='MP4', help='une los tramos (en orden) y les pone el audio mezclado')
    a = ap.parse_args()
    sb = json.load(open(a.storyboard, encoding='utf-8'))
    tiempos = json.load(open(a.tiempos, encoding='utf-8')) if a.tiempos and os.path.exists(a.tiempos) else None
    W0, H0 = sb.get('ancho', 1080), sb.get('alto', 1920)
    esc = 0.5 if a.borrador else 1.0
    W, H = int(W0 * esc) // 2 * 2, int(H0 * esc) // 2 * 2
    if a.guias: sb['guias'] = True
    R = Render(sb, W, H, tiempos, a.borrador)
    fps = 24 if a.borrador else sb.get('fps', 30); R.fps = fps
    R.img = img; R.env = None
    _vz = a.voz or sb.get('voz')
    if _vz and os.path.exists(_vz):
        from capas_mates import cargar_envolvente; R.env = cargar_envolvente(_vz)   # volumen de la voz → boca de la presentadora
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    if a.solo_fotograma is not None:
        R.fotograma(a.solo_fotograma).save(a.salida); print('fotograma →', a.salida); return
    n = int(math.ceil(R.dur * fps))
    f_ini, f_fin = 0, n
    if a.tramo:
        f_ini = max(0, int(round(a.tramo[0] * fps))); f_fin = n if a.tramo[1] >= R.dur else min(n, int(round(a.tramo[1] * fps)))
        a.sin_audio = True
    if str(a.procesos) != '1' and not a.tramo and not a.unir_tramos:
        import multiprocessing, shutil as _sh
        N = multiprocessing.cpu_count() if a.procesos == 'auto' else max(1, int(a.procesos)); N = max(1, min(N, n // 90))
        if N > 1:
            carpeta = os.path.splitext(a.salida)[0] + '_tramos'; os.makedirs(carpeta, exist_ok=True)
            lim = [round(i * n / N) for i in range(N + 1)]; procs = []; partes = []
            for i in range(N):
                p_out = os.path.join(carpeta, f'parte{i}.mp4'); partes.append(p_out)
                cmd_p = [sys.executable, os.path.abspath(__file__), '--storyboard', a.storyboard, '--tramo', str(lim[i] / fps), str(9999 if i == N - 1 else lim[i + 1] / fps), '--salida', p_out]
                if a.tiempos: cmd_p += ['--tiempos', a.tiempos]
                if a.borrador: cmd_p += ['--borrador']
                procs.append(subprocess.Popen(cmd_p, stdout=subprocess.DEVNULL))
            print(f'Renderizando en {N} procesos en paralelo…', flush=True)
            for p_ in procs: p_.wait()
            if any(p_.returncode for p_ in procs): sys.exit('Falló algún proceso del render paralelo (prueba --procesos 1).')
            a.unir_tramos = partes; a._limpiar = carpeta
    if a.unir_tramos:
        tmp_wav = os.path.splitext(a.salida)[0] + '_audio.wav'
        mezclar_audio(sb, R, a.voz or sb.get('voz'), tmp_wav)
        lista = os.path.splitext(a.salida)[0] + '_lista.txt'
        open(lista, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in a.unir_tramos))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-i', tmp_wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-af', f"loudnorm=I={(sb.get('audio') or {}).get('objetivo_lufs', -14)}:TP=-1.5:LRA=11,alimiter=limit=0.89:level=disabled", '-movflags', '+faststart', '-shortest', a.salida], check=True)
        os.remove(lista); os.remove(tmp_wav)
        if getattr(a, '_limpiar', None): shutil.rmtree(a._limpiar, ignore_errors=True)
        print('✔ unido →', a.salida); return
    print(f'{len(sb["escenas"])} escenas · {R.dur:.1f}s · fotogramas {f_ini}-{f_fin} de {n} · {W}x{H} @ {fps}fps')
    tmp_wav = os.path.splitext(a.salida)[0] + '_audio.wav'
    voz = a.voz or sb.get('voz')
    con_audio = not a.sin_audio
    if con_audio: mezclar_audio(sb, R, voz, tmp_wav)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-']
    if con_audio: cmd += ['-i', tmp_wav]
    # Codificación «de plataforma»: matriz de color BT.709 (si no, los colores se desvían), H.264 High, fotograma clave cada 2 s, 48 kHz
    cmd += ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-level', '4.2',
            '-crf', '17' if not a.borrador else '26', '-g', str(int(fps * 2)), '-bf', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-color_range', 'tv', '-movflags', '+faststart']
    if con_audio: cmd += ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', f"loudnorm=I={(sb.get('audio') or {}).get('objetivo_lufs', -14)}:TP=-1.5:LRA=11,alimiter=limit=0.89:level=disabled", '-shortest']
    cmd += [a.salida]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    import time; t0 = time.time()
    for f in range(f_ini, f_fin):
        p.stdin.write(R.fotograma(f / fps).tobytes())
        if (f - f_ini) % 60 == 0:
            el = time.time() - t0; hechos = f - f_ini; print(f'  {f}/{f_fin}  ({el:.0f}s, faltan ~{el / max(1, hechos) * (f_fin - f):.0f}s)', flush=True)
    p.stdin.close(); p.wait()
    if con_audio and os.path.exists(tmp_wav): os.remove(tmp_wav)
    print('✔ listo →', a.salida)


if __name__ == '__main__':
    main()
