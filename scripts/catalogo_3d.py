# -*- coding: utf-8 -*-
"""Catálogo visual de los salones 3D: una fila por salón y una columna por vista de cámara fija.
  python3 scripts/catalogo_3d.py [--salida catalogo.jpg] [--luz dia_calido] [--ancho 216]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import escenario3d as E3, pizarra
from camara3d import _mirar, VISTAS_ANG

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--salida', default='catalogo-aulas-3d.jpg'); ap.add_argument('--luz', default='dia_calido'); ap.add_argument('--ancho', type=int, default=216)
    a = ap.parse_args(); W = a.ancho; H = int(W * 16 / 9); nombres = [n for n in E3.ESCENARIOS if E3.escenario(n).get('vistas')]
    hoja = Image.new('RGB', (W * len(VISTAS_ANG) + 120, (H + 22) * len(nombres)), (20, 20, 28)); d = ImageDraw.Draw(hoja)
    for r, n in enumerate(nombres):
        E = E3.escenario(n); tex = pizarra.dibujar(pizarra.plantilla('decimales_recta', numero='2,35'), 8, (1280, int(1280 * (E['pizarra']['v'][1] - E['pizarra']['v'][0]) / (E['pizarra']['u'][1] - E['pizarra']['u'][0]))), E['pizarra']['tipo'])
        d.text((6, r * (H + 22) + H // 2), n, fill=(255, 255, 255))
        for c, v in enumerate(VISTAS_ANG):
            V = E['vistas'][v]; yaw, pitch = _mirar(V['pos'], V['target']); cam = dict(pos=V['pos'], yaw=yaw, pitch=pitch, roll=0, fov=V['fov'])
            im, _ = E3.render(n, cam, W, H, luz=a.luz, tex_pizarra=tex); hoja.paste(im, (120 + c * W, r * (H + 22) + 22))
            if r == 0: d.text((120 + c * W + 4, 4), v, fill=(255, 220, 90))
    hoja.save(a.salida, quality=88); print('✔', a.salida, hoja.size)

if __name__ == '__main__': main()
