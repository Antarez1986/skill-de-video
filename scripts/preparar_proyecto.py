#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crea la carpeta de trabajo de UN short y deja todo listo.

  python3 scripts/preparar_proyecto.py --nombre fregona --dir shorts

Crea:  shorts/<nombre>/{guion.txt, storyboard.json, public/{sfx/,voz.wav (tú la grabas)}, salida/, revision/, NOTAS.md}
y genera los sonidos propios (sfx) y una música de fondo. Comprueba además ffmpeg, Pillow y numpy.
"""
import argparse, os, shutil, subprocess, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..'))


def comprobar():
    falta = []
    if not shutil.which('ffmpeg'): falta.append('ffmpeg  → Mac: brew install ffmpeg · Windows: winget install ffmpeg · Linux: sudo apt install ffmpeg')
    for m in ('PIL', 'numpy'):
        try: __import__(m)
        except ImportError: falta.append(f'{m}  → pip install pillow numpy')
    return falta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--nombre', required=True); ap.add_argument('--dir', default='shorts')
    ap.add_argument('--clima', default='misterio', choices=['misterio', 'epico', 'calma', 'tension', 'alegre'])
    a = ap.parse_args()
    falta = comprobar()
    if falta:
        print('Faltan herramientas (instálalas y repite):'); [print(' -', f) for f in falta]; sys.exit(1)
    d = os.path.join(a.dir, a.nombre)
    for s in ('public/sfx', 'salida', 'revision'): os.makedirs(os.path.join(d, s), exist_ok=True)
    shutil.copy(os.path.join(RAIZ, 'plantillas', 'historia-ejemplo.json'), os.path.join(d, 'storyboard.json'))
    open(os.path.join(d, 'guion.txt'), 'w', encoding='utf-8').write('')
    open(os.path.join(d, 'NOTAS.md'), 'w', encoding='utf-8').write(
        f'# {a.nombre}\n\n- Idea / fuente:\n- Giro:\n- Frase final citable:\n- Fuentes verificadas:\n- Estado: [ ] guion  [ ] voz  [ ] storyboard  [ ] borrador  [ ] revisión  [ ] render final\n')
    json.dump({'backend': 'edge', 'voz': 'es-CO-GonzaloNeural', 'estilo': 'Di en español, con voz grave y cálida, ritmo vivo, como contando un secreto',
               'velocidad': 1.0, 'perfil': 'locucion', 'sala': 0.0}, open(os.path.join(d, 'voz.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(d, 'pronunciaciones.json'), 'w', encoding='utf-8').write('{\n}\n')
    subprocess.run([sys.executable, os.path.join(AQUI, 'generar_sfx.py'), '--todos', '--salida', os.path.join(d, 'public/sfx')], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, os.path.join(AQUI, 'generar_sfx.py'), '--musica', a.clima, '--dur', '60', '--salida', os.path.join(d, 'public/musica.wav')], check=True, stdout=subprocess.DEVNULL)
    sb = json.load(open(os.path.join(d, 'storyboard.json'), encoding='utf-8')); sb['musica'] = 'public/musica.wav'
    json.dump(sb, open(os.path.join(d, 'storyboard.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'✔ Proyecto listo en {d}/\n  1) escribe {d}/guion.txt (una frase por línea)\n'
          f'  2) voz: python3 scripts/generar_voz.py --guion {d}/guion.txt --config {d}/voz.json --salida {d}/public/voz.wav --tiempos {d}/tiempos.json\n'
          f'     (o graba tu voz en public/voz.wav, límpiala con mejorar_voz.py y saca tiempos con alinear_voz.py)\n'
          f'  3) ajusta {d}/storyboard.json   4) borrador → revisar_short.py → render final (references/06)')
