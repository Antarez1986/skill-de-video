#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RECORTADOR DE HOJAS DE SPRITES — separa los sprites de una hoja PNG con fondo transparente y los guarda uno a uno (WebP con alfa).

  python3 scripts/recortar_hoja.py hoja.png --salida recortes/sakura_a            # automático (sprites bien separados)
  python3 scripts/recortar_hoja.py hoja.png --filas 5,5 --salida recortes/x       # hoja compacta: 2 filas de 5 (también 7,8,6,7…)
Genera 01.webp, 02.webp… en orden de lectura y «contacto.jpg» numerado para nombrarlos. Luego descríbelos en data/poses-heroes.json
(o pídele a Claude que los registre: nombre, descripción y etiquetas para que se puedan buscar con buscar_referencias.py).
Limpia solos restos del sprite vecino en hojas apretadas; revisa siempre «contacto.jpg» (casos raros: recorta a mano).
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

def componentes(a, d=12, minarea=2500):
    m = ndi.binary_dilation(a, iterations=d); lab, n = ndi.label(m)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.where((lab == i) & a)
        if len(ys) < minarea: continue
        out.append(((lab == i) & a, (xs.min(), ys.min(), xs.max(), ys.max())))
    return out

def valle(perfil, centro, ancho):
    lo = max(1, int(centro - ancho)); hi = min(len(perfil) - 1, int(centro + ancho))
    seg = perfil[lo:hi]; k = np.convolve(seg, np.ones(9) / 9, 'same')
    return lo + int(np.argmin(k))

def por_proyeccion(a, filas):
    H, W = a.shape; nf = len(filas); res = []
    py = a.sum(1).astype(float)
    cortes_y = [0] + [valle(py, H * i / nf, H / nf * .3) for i in range(1, nf)] + [H]
    for r, n in enumerate(filas):
        y0, y1 = cortes_y[r], cortes_y[r + 1]
        band = a[y0:y1]; px = band.sum(0).astype(float)
        cx = [0] + [valle(px, W * i / n, W / n * .32) for i in range(1, n)] + [W]
        for c in range(n):
            x0, x1 = cx[c], cx[c + 1]
            seg = np.zeros_like(a); seg[y0:y1, x0:x1] = a[y0:y1, x0:x1]
            comps = componentes(seg, 8, 400)
            if not comps: res.append((seg, None)); continue
            comps.sort(key=lambda t: -t[0].sum()); mask, bb = comps[0]; mask = mask.copy()
            ex = (bb[0] - 25, bb[1] - 25, bb[2] + 25, bb[3] + 25)
            for m2, b2 in comps[1:]:
                if b2[1] >= bb[3] - 0.1 * (bb[3] - bb[1]): continue      # trozo totalmente por debajo de los pies = sprite vecino
                if m2.sum() < 9000 and not (b2[2] < ex[0] or b2[0] > ex[2] or b2[3] < ex[1] or b2[1] > ex[3]): mask |= m2
            # quitar trocitos pequeños recortados por el borde de la celda (son restos del sprite vecino)
            lab2, n2 = ndi.label(mask); tot = mask.sum()
            for j in range(1, n2 + 1):
                m3 = lab2 == j; ys3, xs3 = np.where(m3)
                toca = xs3.min() <= x0 + 1 or xs3.max() >= x1 - 2 or ys3.min() <= y0 + 1 or ys3.max() >= y1 - 2
                if toca and m3.sum() < .6 * tot and m3.sum() < 0.8 * max(ndi.sum(mask, lab2, range(1, n2 + 1))): mask &= ~m3
            lab3, n3 = ndi.label(mask)
            if n3 > 1:
                ar = ndi.sum(mask, lab3, range(1, n3 + 1)); mj = int(np.argmax(ar)) + 1
                ysm, xsm = np.where(lab3 == mj); top, bot = ysm.min(), ysm.max(); alt = bot - top
                for j in range(1, n3 + 1):
                    if j == mj: continue
                    ysj, xsj = np.where(lab3 == j)
                    if ysj.min() >= bot - 0.07 * alt and ar[j - 1] > 250: mask &= ~(lab3 == j)          # por debajo de los pies = vecino
            ys, xs = np.where(mask); res.append((mask, (xs.min(), ys.min(), xs.max(), ys.max())))
    return res

def orden_lectura(comps):
    cs = sorted(comps, key=lambda t: (t[1][1] + t[1][3]) / 2); filas = []
    for c in cs:
        cy = (c[1][1] + c[1][3]) / 2
        if filas and abs(cy - filas[-1][0]) < 170: filas[-1][1].append(c)
        else: filas.append([cy, [c]])
    out = []
    for _, f in filas: out += sorted(f, key=lambda t: (t[1][0] + t[1][2]) / 2)
    return out

def recortar(rgba, mask, bb, margen=6):
    x0, y0, x1, y1 = bb; x0 = max(0, x0 - margen); y0 = max(0, y0 - margen); x1 = min(rgba.shape[1] - 1, x1 + margen); y1 = min(rgba.shape[0] - 1, y1 + margen)
    sub = rgba[y0:y1 + 1, x0:x1 + 1].copy()
    keep = ndi.binary_dilation(mask[y0:y1 + 1, x0:x1 + 1], iterations=4)
    sub[..., 3] = np.where(keep, sub[..., 3], 0)
    return Image.fromarray(sub)



def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('hoja'); ap.add_argument('--filas', help='sprites por fila, ej. 5,5 (si se omite: detección automática)'); ap.add_argument('--salida', default='recortes')
    ap.add_argument('--calidad', type=int, default=90)
    a = ap.parse_args()
    rgba = np.asarray(Image.open(a.hoja).convert('RGBA')); al = rgba[..., 3] > 24
    if al.all(): raise SystemExit('La hoja no tiene transparencia real (fondo sólido). Pide el PNG con fondo transparente.')
    comps = por_proyeccion(al, [int(x) for x in a.filas.split(',')]) if a.filas else orden_lectura(componentes(al, 12, 2500))
    os.makedirs(a.salida, exist_ok=True); ims = []
    for i, (m, bb) in enumerate(comps, 1):
        if bb is None: continue
        im = recortar(rgba, m, bb); im.save(os.path.join(a.salida, f'{i:02d}.webp'), 'WEBP', quality=a.calidad, method=4, alpha_quality=100); ims.append(im)
    th, cols = 230, 8; rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * 200, rows * (th + 16)), (205, 205, 215)); dr = ImageDraw.Draw(S)
    for i, im in enumerate(ims):
        t = im.copy(); t.thumbnail((190, th)); S.paste(t, ((i % cols) * 200 + 5, (i // cols) * (th + 16) + 14), t); dr.text(((i % cols) * 200 + 4, (i // cols) * (th + 16) + 1), str(i + 1), fill=(0, 0, 0))
    S.save(os.path.join(a.salida, 'contacto.jpg'), quality=82)
    print(f'✔ {len(ims)} sprites en {a.salida}/  (revisa contacto.jpg)')


if __name__ == '__main__':
    main()
