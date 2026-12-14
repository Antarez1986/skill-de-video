# -*- coding: utf-8 -*-
"""Análisis visual de un video terminado (lo usa revisar_short.py): curva de «energía visual», cortes y zonas muertas."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw


def energia(video, fps=6, w=72, h=128):
    """Diferencia media entre fotogramas consecutivos (0-255) a `fps` muestras/s. Mide cuánto «pasa» en pantalla."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps={fps},scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.uint8); n = len(a) // (w * h)
    if n < 3: return np.zeros(0), fps
    f = a[:n * w * h].reshape(n, h, w).astype(np.float32)
    return np.abs(np.diff(f, axis=0)).mean(axis=(1, 2)), fps


def analizar(video):
    e, fps = energia(video)
    if len(e) == 0: return None
    # un corte es un pico claramente por encima de la «línea base» local (así detecta también flashes, cortinas y fundidos rápidos)
    base = np.array([np.median(e[max(0, k - 5):k + 6]) for k in range(len(e))])
    cand = [k for k in range(len(e)) if e[k] > max(9.0, 2.2 * base[k]) and e[k] >= e[max(0, k - 1)] and e[k] >= e[min(len(e) - 1, k + 1)]]
    cortes = []
    for k in cand:
        if not cortes or k / fps - cortes[-1] > .8: cortes.append(k / fps)
    suave = np.convolve(e, np.ones(int(fps * 1.2)) / int(fps * 1.2), mode='same')
    umbral = max(.35, np.percentile(e, 20) * .8)
    zonas = []; ini = None
    for i, v in enumerate(suave):
        if v < umbral and ini is None: ini = i
        if (v >= umbral or i == len(suave) - 1) and ini is not None:
            if (i - ini) / fps >= 1.8: zonas.append((ini / fps, i / fps))
            ini = None
    dur = len(e) / fps
    return dict(energia=e, fps=fps, cortes=cortes, zonas_muertas=zonas, dur=dur, media=float(e.mean()), planos_por_min=len(cortes) / max(dur, 1) * 60)


def grafica(res, ruta, ancho=900, alto=240):
    e, fps = res['energia'], res['fps']; im = Image.new('RGB', (ancho, alto), (24, 18, 48)); d = ImageDraw.Draw(im)
    mx = max(float(e.max()), 6.0)
    for (a, b) in res['zonas_muertas']: d.rectangle((a / res['dur'] * ancho, 0, b / res['dur'] * ancho, alto), fill=(80, 20, 40))
    pts = [(i / len(e) * ancho, alto - 14 - min(1, v / mx) * (alto - 34)) for i, v in enumerate(e)]
    d.line(pts, fill=(255, 225, 74), width=2)
    for c in res['cortes']: d.line([(c / res['dur'] * ancho, 6), (c / res['dur'] * ancho, alto - 14)], fill=(125, 255, 107), width=1)
    d.text((6, 4), f'energía visual · {len(res["cortes"])} cambios bruscos (verde) · zonas muertas en rojo', fill=(220, 220, 255))
    for s in range(0, int(res['dur']) + 1, 5): d.text((s / res['dur'] * ancho + 2, alto - 12), f'{s}s', fill=(160, 160, 200))
    im.save(ruta)
