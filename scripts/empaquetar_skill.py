#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Empaqueta la skill para subirla a una plataforma.

  python3 scripts/empaquetar_skill.py --completa   # todo (con arte, ~100 MB): Claude Code, Codex, Gemini CLI, Antigravity
  python3 scripts/empaquetar_skill.py --ligera     # sin arte (unos MB): Claude.ai u otras plataformas con límite de tamaño; el arte se baja con scripts/descargar_arte.py
Genera dist/estudio-shorts-<tipo>.zip con la carpeta «estudio-shorts/» (SKILL.md en su raíz).
"""
import argparse, os, zipfile
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
g.add_argument('--completa', action='store_true'); g.add_argument('--ligera', action='store_true'); a = ap.parse_args()
EXCL = ('.git', '__pycache__', 'dist', 'shorts', 'node_modules'); LIG = ('referencias', 'assets', 'ejemplos')
os.makedirs(os.path.join(RAIZ, 'dist'), exist_ok=True); nombre = 'completa' if a.completa else 'ligera'
out = os.path.join(RAIZ, 'dist', f'estudio-shorts-{nombre}.zip'); n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for r, ds, fs in os.walk(RAIZ):
        rel = os.path.relpath(r, RAIZ); top = rel.split(os.sep)[0]
        ds[:] = [d for d in ds if d not in EXCL and not (a.ligera and rel == '.' and d in LIG)]
        for f in fs:
            if f.endswith('.pyc') or (rel == '.' and f.startswith('.git')): continue
            z.write(os.path.join(r, f), os.path.join('estudio-shorts', os.path.relpath(os.path.join(r, f), RAIZ))); n += 1
print(f'✔ {out}  ({n} archivos, {os.path.getsize(out) / 1e6:.1f} MB)')
