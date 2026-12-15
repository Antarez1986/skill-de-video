#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prepara un clip de video (Veo, Sora, grabación de pantalla, celular) para usarlo en la capa «clip».

  python3 scripts/preparar_clip.py entrada.mp4 --salida shorts/x/public/clips/maqueta.mp4 [--desde 2 --hasta 8] [--fondo-borroso]
Hace: recorte de tiempo, formato vertical 9:16 (corta el centro; con --fondo-borroso conserva todo el cuadro sobre un fondo desenfocado),
30 fps, H.264 yuv420p y SIN audio (el audio del clip no se mezcla; la voz es la del video).
"""
import argparse, os, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument('entrada'); ap.add_argument('--salida', required=True); ap.add_argument('--desde', type=float, default=0); ap.add_argument('--hasta', type=float)
ap.add_argument('--ancho', type=int, default=1080); ap.add_argument('--alto', type=int, default=1920); ap.add_argument('--fondo-borroso', action='store_true'); a = ap.parse_args()
os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
W, H = a.ancho, a.alto
if a.fondo_borroso:
    vf = f'split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5[f];[b]scale={W}:{H}:force_original_aspect_ratio=decrease[c];[f][c]overlay=(W-w)/2:(H-h)/2,fps=30,format=yuv420p'
else:
    vf = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,format=yuv420p'
cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(a.desde), '-i', a.entrada] + (['-to', str(a.hasta - a.desde)] if a.hasta else []) + ['-vf', vf, '-an', '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', a.salida]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode: sys.exit('ffmpeg falló: ' + r.stderr[-400:])
print(f'✔ {a.salida}  ({os.path.getsize(a.salida) / 1e6:.1f} MB)')
