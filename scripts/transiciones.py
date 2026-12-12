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
from PIL import Image

TIPOS = ('cortina', 'deslizar', 'subir', 'iris', 'persiana', 'pixelar', 'pop')


def _suave(u): return u * u * (3 - 2 * u)


def _rebote(u):
    return 1 - abs(math.cos(u * math.pi * 2.5)) * (1 - u) ** 1.5 if u < 1 else 1.0


def aplicar(tipo, prev, nueva, u, color_aro=(255, 225, 74)):
    """prev y nueva: imágenes RGB del mismo tamaño. u en [0,1]. Devuelve RGB."""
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
