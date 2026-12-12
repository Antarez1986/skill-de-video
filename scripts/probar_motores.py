#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueba rápida de instalación: tema → historia → storyboard → un fotograma. Deja todo en una carpeta temporal.
  python3 scripts/probar_motores.py
"""
import os, subprocess, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable


def run(*a):
    r = subprocess.run([PY, *a], capture_output=True, text=True)
    if r.returncode != 0: sys.exit('✘ falló: ' + ' '.join(os.path.basename(x) for x in a[:2]) + '\n' + (r.stdout + r.stderr)[-1200:])
    return r.stdout


if __name__ == '__main__':
    d = tempfile.mkdtemp(prefix='estudio-prueba-')
    run(os.path.join(AQUI, 'motor_historias.py'), '--tema', 'prueba', '--arco', 'villano_ridiculo', '--escenario', 'noche', '--lugar', 'el puente',
        '--pregunta', '¿Quién vigila el puente?', '--problema', 'cruzar el puente', '--regla', 'el villano temía a las alturas',
        '--hechos', 'Sakura cruzó con los ojos cerrados|El villano temblaba', '--remate', 'El miedo se achica al mirarlo.', '--salida', d)
    g = os.path.join(d, 'guion-borrador.txt'); os.replace(g, os.path.join(d, 'guion.txt'))
    out = run(os.path.join(AQUI, 'generar_storyboard.py'), '--guion', os.path.join(d, 'guion.txt'), '--historia', os.path.join(d, 'historia.json'),
              '--beats', os.path.join(d, 'beats.json'), '--salida', os.path.join(d, 'storyboard.json'))
    print(out.splitlines()[0])
    run(os.path.join(AQUI, 'voz.py'), '--guion', os.path.join(d, 'guion.txt'), '--motor', 'prueba', '--beats', os.path.join(d, 'beats.json'), '--salida', os.path.join(d, 'voz.wav'), '--tiempos', os.path.join(d, 'tiempos.json'))
    run(os.path.join(AQUI, 'render_short.py'), '--storyboard', os.path.join(d, 'storyboard.json'), '--borrador', '--solo-fotograma', '2', '--salida', os.path.join(d, 'f.png'))
    print('✔ todo funciona. Resultado en', d)
