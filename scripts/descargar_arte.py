#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Descarga el arte (referencias/, ~110 MB) desde GitHub cuando instalaste la versión LIGERA de la skill.

  python3 scripts/descargar_arte.py                          # repo por defecto
  python3 scripts/descargar_arte.py --repo Antarez1986/skill-de-video --rama main
Usa el zip público de GitHub (codeload.github.com); no necesita token si el repo es público (para uno privado exporta GITHUB_TOKEN).
Solo extrae «referencias/» y «assets/» dentro de la carpeta de la skill.
"""
import argparse, io, os, sys, urllib.request, zipfile
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ap = argparse.ArgumentParser(); ap.add_argument('--repo', default='Antarez1986/skill-de-video'); ap.add_argument('--rama', default='main'); a = ap.parse_args()
if os.path.isdir(os.path.join(RAIZ, 'referencias', 'assets')) and len(os.listdir(os.path.join(RAIZ, 'referencias', 'assets'))) > 20: sys.exit('El arte ya está instalado (referencias/assets).')
url = f'https://codeload.github.com/{a.repo}/zip/refs/heads/{a.rama}'
req = urllib.request.Request(url); tok = os.environ.get('GITHUB_TOKEN')
if tok: req.add_header('Authorization', f'Bearer {tok}')
print('descargando', url, '(≈110 MB)…')
try: data = urllib.request.urlopen(req, timeout=240).read()
except Exception as e: sys.exit(f'No pude descargar ({e}). Revisa internet/permisos o clona el repo completo con git.')
z = zipfile.ZipFile(io.BytesIO(data)); n = 0
for m in z.namelist():
    rel = m.split('/', 1)[1] if '/' in m else ''
    if rel.startswith(('referencias/', 'assets/')) and not m.endswith('/'):
        dest = os.path.join(RAIZ, rel); os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, 'wb') as f: f.write(z.read(m)); n += 1
print(f'✔ {n} archivos de arte instalados en {RAIZ}')
