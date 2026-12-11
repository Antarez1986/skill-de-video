#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Instala esta skill en Antigravity.

  python3 scripts/instalar_skill.py --proyecto /ruta/a/tu/proyecto   # solo ese proyecto  → <proyecto>/.agents/skills/estudio-shorts
  python3 scripts/instalar_skill.py --global                         # todos tus proyectos → ~/.gemini/config/skills/estudio-shorts
(Si alguna vez la skill no aparece, mira INSTALAR.md: según tu versión puede ser .agent/skills o ~/.gemini/antigravity/skills.)
"""
import argparse, os, shutil
AQUI = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
g.add_argument('--proyecto'); g.add_argument('--global', dest='glob', action='store_true')
a = ap.parse_args()
dest = os.path.join(a.proyecto, '.agents', 'skills', 'estudio-shorts') if a.proyecto else os.path.join(os.path.expanduser('~'), '.gemini', 'config', 'skills', 'estudio-shorts')
if os.path.abspath(dest) == AQUI: raise SystemExit('Ya estás dentro de la carpeta de instalación.')
os.makedirs(os.path.dirname(dest), exist_ok=True)
shutil.copytree(AQUI, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', 'referencias_repo', '*.pyc'))
print('✔ Instalada en', dest, '\nReinicia Antigravity o abre el panel Customizations para verla. Invócala con /estudio-shorts')
