# -*- coding: utf-8 -*-
"""Transiciones extra para render_short.py (se usan en "transicion": {"tipo": "...", "dur": 0.4}).

  cortina   barrido suave de izquierda a derecha        iris      círculo que se abre desde el centro (con aro)
  deslizar  la escena nueva empuja a la anterior →      persiana  tiras horizontales que se abren (como cortina de ventana)
  subir     la escena nueva sube empujando hacia arriba pixelar   la imagen se vuelve cuadritos y reaparece nítida
  pop       la escena nueva «salta» desde el centro con rebote
Las clásicas (corte, fundido, flash, latigazo, zoom) siguen en render_short.py.
"""
import math
import numpy as np
from PIL import Image, ImageFilter

TIPOS = ('cortina', 'deslizar', 'subir', 'iris', 'persiana', 'pixelar', 'pop', 'cruce_zoom', 'reloj', 'diagonal', 'luz', 'tinta', 'glitch', 'estrellas', 'voltear')


def _suave(u): return u * u * (3 - 2 * u)


def _rebote(u):
    return 1 - abs(math.cos(u * math.pi * 2.5)) * (1 - u) ** 1.5 if u < 1 else 1.0


_NOISE = {}


def _ruido(W, H):
    k = (W, H)
    if k not in _NOISE:
        rng = np.random.default_rng(11); acc = np.zeros((H, W), np.float32)
        for oct_, amp in ((6, 1.0), (14, .5), (30, .25)):
            g = rng.random((oct_, max(2, int(oct_ * W / H)))).astype(np.float32)
            acc += amp * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6); _NOISE[k] = acc
    return _NOISE[k]


def _mezcla(a, b, m): return Image.fromarray((a * (1 - m) + b * m).clip(0, 255).astype(np.uint8))


def extra(tipo, prev, nueva, u, color_aro=(255, 225, 74)):
    W, H = nueva.size; e = _suave(min(1, max(0, u))); a = np.asarray(prev, dtype=np.float32); b = np.asarray(nueva, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if tipo == 'cruce_zoom':
        def zoom(im, z, r):
            w2, h2 = int(W * z), int(H * z); t = im.resize((w2, h2), Image.BILINEAR).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
            return t.filter(ImageFilter.GaussianBlur(r)) if r > .5 else t
        r = math.sin(math.pi * e) * W * .012
        pa = np.asarray(zoom(prev, 1 + e * .9, r), np.float32); nb = np.asarray(zoom(nueva, 1.9 - e * .9, r), np.float32)
        return _mezcla(pa, nb, e)
    if tipo == 'reloj':
        ang = (np.arctan2(xx - W / 2, -(yy - H / 2)) % (2 * math.pi)) / (2 * math.pi); m = np.clip((e * 1.02 - ang) * 40, 0, 1)[..., None]; return _mezcla(a, b, m)
    if tipo == 'diagonal':
        d = (xx / W + yy / H) / 2; borde = e * 1.15 - .08; m = np.clip((borde - d) / .08, 0, 1)[..., None]; return _mezcla(a, b, m)
    if tipo == 'luz':
        m = e; out = a * (1 - m) + b * m; yc = np.sqrt((xx - W * .9) ** 2 + (yy - H * .12) ** 2) / math.hypot(W, H)
        glow = np.exp(-(yc / .4) ** 2) * math.sin(math.pi * e) ** 1.2 * .8; col = np.array([255, 190, 110], np.float32)
        return Image.fromarray((out + glow[..., None] * col * .9).clip(0, 255).astype(np.uint8))
    if tipo == 'tinta':
        n = _ruido(W, H); thr = e * 1.25 - .12; m = np.clip((thr - n) * 18, 0, 1); rim = np.clip(1 - np.abs(thr - n) * 18, 0, 1) * (1 - e) * .8
        out = a * (1 - m[..., None]) + b * m[..., None]; return Image.fromarray((out * (1 - rim[..., None] * .8)).clip(0, 255).astype(np.uint8))
    if tipo == 'glitch':
        src = a if e < .5 else b; k = math.sin(math.pi * e); rng = np.random.default_rng(int(u * 24) + 3); out = src.copy()
        for _ in range(int(10 * k) + 1):
            y0 = int(rng.random() * H); hh = int(rng.uniform(.01, .08) * H); out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], int(rng.uniform(-.15, .15) * W * k), axis=1)
        s = int(W * .03 * k) + 1; out[..., 0] = np.roll(out[..., 0], s, axis=1); out[..., 2] = np.roll(out[..., 2], -s, axis=1); return Image.fromarray(out.astype(np.uint8))
    if tipo == 'estrellas':
        th = np.arctan2(yy - H / 2, xx - W / 2); d = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2); R = e * math.hypot(W, H) * .78
        lim = R * (.62 + .38 * np.cos(5 * th)); m = np.clip((lim - d) / 3, 0, 1)[..., None]; out = a * (1 - m) + b * m
        if 0 < u < 1: ring = np.clip(1 - np.abs(d - lim) / (W * .01), 0, 1)[..., None]; out = out * (1 - ring) + np.array(color_aro, np.float32) * ring
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    if tipo == 'voltear':
        base = Image.new('RGB', (W, H), (10, 6, 24)); src = prev if e < .5 else nueva; k = abs(math.cos(math.pi * e)); w2 = max(2, int(W * k))
        base.paste(src.resize((w2, H), Image.BILINEAR), ((W - w2) // 2, 0)); return base
    return nueva


def aplicar(tipo, prev, nueva, u, color_aro=(255, 225, 74)):
    """prev y nueva: imágenes RGB del mismo tamaño. u en [0,1]. Devuelve RGB."""
    if tipo in ('cruce_zoom', 'reloj', 'diagonal', 'luz', 'tinta', 'glitch', 'estrellas', 'voltear'): return extra(tipo, prev, nueva, u, color_aro)
    W, H = nueva.size; e = _suave(min(1, max(0, u)))
    if tipo == 'deslizar':
        o = Image.new('RGB', (W, H)); dx = int(e * W)
        o.paste(prev, (-dx, 0)); o.paste(nueva, (W - dx, 0)); return o
    if tipo == 'subir':
        o = Image.new('RGB', (W, H)); dy = int(e * H)
        o.paste(prev, (0, -dy)); o.paste(nueva, (0, H - dy)); return o
    a = np.asarray(prev, dtype=np.float32); b = np.asarray(nueva, dtype=np.float32)
    if tipo == 'cortina':
        suave = W * .12; borde = e * (W + suave)
        x = np.arange(W, dtype=np.float32)[None, :, None]
        m = np.clip((borde - x) / suave, 0, 1)
        return Image.fromarray((a * (1 - m) + b * m).astype(np.uint8))
    if tipo == 'iris':
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2); R = e * math.hypot(W / 2, H / 2)
        m = np.clip((R - d) / 3, 0, 1)[..., None]
        out = a * (1 - m) + b * m
        if 0 < u < 1:
            ring = np.clip(1 - np.abs(d - R) / (W * .012), 0, 1)[..., None]
            out = out * (1 - ring) + np.array(color_aro, np.float32) * ring
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    if tipo == 'persiana':
        n = 10; hs = H / n; y = np.arange(H, dtype=np.float32)
        dentro = (y % hs) / hs
        m = (dentro < e * 1.08)[:, None, None].astype(np.float32)
        return Image.fromarray((a * (1 - m) + b * m).astype(np.uint8))
    if tipo == 'pixelar':
        fase = u * 2 if u < .5 else (1 - u) * 2          # 0→1→0
        base = prev if u < .5 else nueva
        bloque = max(1, int(4 + fase * 60))
        peq = base.resize((max(1, W // bloque), max(1, H // bloque)), Image.BILINEAR)
        return peq.resize((W, H), Image.NEAREST)
    if tipo == 'pop':
        k = 0.25 + 0.75 * _rebote(min(1, max(0, u)))
        nw, nh = max(2, int(W * k)), max(2, int(H * k))
        o = Image.fromarray((a * .55).astype(np.uint8)); o.paste(nueva.resize((nw, nh), Image.BILINEAR), ((W - nw) // 2, (H - nh) // 2)); return o
    return nueva
