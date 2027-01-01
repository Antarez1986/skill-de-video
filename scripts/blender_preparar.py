# -*- coding: utf-8 -*-
"""PREPARAR LAS TOMAS PARA BLENDER: convierte las escenas con fondo 3D (capa mundo3d) del storyboard en archivos que Blender entiende
y genera el tablero animado como secuencia de imágenes. Blender renderiza con luz, sombras y materiales de verdad; el skill compone encima
(personajes, gráficos, subtítulos, voz, música).

  1) python3 scripts/blender_preparar.py -s storyboard.json -t tiempos.json -o tomas/ [--fps 30]
        → tomas/escena_NN.json (salón, luz, cámara, enfoque, duración)   tomas/toma_NN/pizarra/0001.png… (tablero que se escribe)
          tomas/render_blender.ps1 y .sh (renderizan todas las escenas)   tomas/lote.json
  2) Renderizar (Blender 5.1+; ver las órdenes en render_blender.ps1/.sh):
        blender -b -P scripts/blender_escena.py -- tomas/escena_03.json --salida tomas/toma_03 --res .5 --muestras 32
  3) python3 scripts/blender_preparar.py -s storyboard.json -t tiempos.json -o tomas/ --aplicar sb_blender.json
        → pone "fondo": "tomas/toma_NN" en cada capa mundo3d con render listo; después render_short.py como siempre.
Los personajes (palitos) NO se renderizan en Blender: el skill los coloca encima usando la MISMA cámara, así que encajan en la perspectiva.
"""
import argparse, copy, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np


def _json(o):
    if isinstance(o, (np.floating, np.integer)): return o.item()
    if isinstance(o, np.ndarray): return o.tolist()
    if isinstance(o, tuple): return list(o)
    raise TypeError(type(o))


def tiempos_escenas(sb, tiempos):
    pal = json.load(open(tiempos, encoding='utf-8'))['palabras']; i = 0; ant = sb.get('anticipo', .06); ini = []
    for e in sb['escenas']: ini.append(0.0 if i == 0 else max(0.0, pal[min(i, len(pal) - 1)]['ini'] - ant)); i += len(e['texto'].split())
    tot = pal[-1]['fin'] + sb.get('cola', .9)
    return [(ini[k], ini[k + 1] if k + 1 < len(ini) else tot) for k in range(len(ini))]


def preparar(sb, tiempos, salida, fps=30):
    import escenario3d as E3, pizarra
    os.makedirs(salida, exist_ok=True); lote = []
    tt = tiempos_escenas(sb, tiempos) if tiempos else None
    for i, e in enumerate(sb['escenas'], 1):
        m3 = next((c for c in e['capas'] if c.get('tipo') == 'mundo3d'), None)
        if not m3: continue
        a, b = tt[i - 1] if tt else (0.0, e.get('dur', 4.0)); dur = b - a; n = max(1, int(math.ceil(dur * fps)))
        E = copy.deepcopy(E3.escenario(m3.get('escenario', 'aula')))
        for P in E['planos']:       # las imágenes de los carteles viajan con ruta absoluta (Blender no conoce assets_salon/)
            for d_ in (P.get('deco', []) if isinstance(P, dict) else []):
                if d_['t'] == 'imagen': d_['ruta'] = os.path.abspath(d_['ruta'] if os.path.isabs(d_['ruta']) else os.path.join(E3.ASSETS, d_['ruta'])).replace('\\', '/')
        LZ = E3.LUCES.get(m3.get('luz', 'dia_calido'), E3.LUCES['dia_calido'])
        cm = m3.get('camara3d') or {}
        datos = dict(indice=i, fps=fps, frames=n, dur=dur, escenario=E, luz=LZ, luz_nombre=m3.get('luz', 'dia_calido'), camara3d=cm, enfoque=m3.get('enfoque'), desenfoque=m3.get('desenfoque', .5),
                     pizarra_frames=None)
        if m3.get('pizarra') and E.get('pizarra'):
            pz = E['pizarra']; asp = (pz['v'][1] - pz['v'][0]) / (pz['u'][1] - pz['u'][0]); tam = (1280, max(256, int(1280 * asp))); d = os.path.join(salida, f'toma_{i:02d}', 'pizarra'); os.makedirs(d, exist_ok=True)
            from PIL import Image
            for f in range(n):
                arr = pizarra.dibujar(m3['pizarra'], f / fps, tam, pz['tipo']); Image.fromarray((arr * 255).astype(np.uint8), 'RGBA').save(os.path.join(d, f'{f + 1:04d}.png'))
            datos['pizarra_frames'] = os.path.abspath(d).replace('\\', '/')
        json.dump(datos, open(os.path.join(salida, f'escena_{i:02d}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=_json); lote.append(i)
    json.dump(dict(escenas=lote, fps=fps), open(os.path.join(salida, 'lote.json'), 'w'))
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/'); salida_a = os.path.abspath(salida).replace('\\', '/')
    ps = ['# Renderiza todas las tomas con Blender. Ajusta $blender si tu ruta es distinta. Uso: powershell -File render_blender.ps1 [-Res 0.5] [-Muestras 32]', 'param([double]$Res = 0.5, [int]$Muestras = 32)',
          '$blender = (Get-ChildItem "$env:ProgramFiles\\Blender Foundation\\*\\blender.exe" | Sort-Object FullName -Descending | Select-Object -First 1).FullName']
    sh = ['#!/bin/sh', '# Uso: BLENDER=/ruta/blender ./render_blender.sh [res] [muestras]', 'B=${BLENDER:-blender}; R=${1:-0.5}; M=${2:-32}']
    for i in lote:
        ps.append(f'& $blender -b -P "{raiz}/scripts/blender_escena.py" -- "{salida_a}/escena_{i:02d}.json" --salida "{salida_a}/toma_{i:02d}" --res $Res --muestras $Muestras')
        sh.append(f'"$B" -b -P "{raiz}/scripts/blender_escena.py" -- "{salida_a}/escena_{i:02d}.json" --salida "{salida_a}/toma_{i:02d}" --res $R --muestras $M')
    open(os.path.join(salida, 'render_blender.ps1'), 'w', encoding='utf-8').write('\n'.join(ps) + '\n'); open(os.path.join(salida, 'render_blender.sh'), 'w', encoding='utf-8').write('\n'.join(sh) + '\n')
    return lote


def aplicar(sb, salida, destino):
    n = 0
    for i, e in enumerate(sb['escenas'], 1):
        d = os.path.join(salida, f'toma_{i:02d}')
        if os.path.isdir(d) and any(f.lower().endswith('.png') and f[0].isdigit() for f in os.listdir(d)):
            for c in e['capas']:
                if c.get('tipo') == 'mundo3d': c['fondo'] = d.replace('\\', '/'); n += 1
    json.dump(sb, open(destino, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return n


def main():
    ap = argparse.ArgumentParser(description='Prepara las escenas 3D del storyboard para renderizarlas en Blender.')
    ap.add_argument('-s', '--storyboard', required=True); ap.add_argument('-t', '--tiempos'); ap.add_argument('-o', '--salida', default='tomas'); ap.add_argument('--fps', type=int, default=30); ap.add_argument('--aplicar', metavar='SB_DESTINO')
    a = ap.parse_args(); sb = json.load(open(a.storyboard, encoding='utf-8'))
    if a.aplicar: print(f'✔ {aplicar(sb, a.salida, a.aplicar)} fondos de Blender aplicados →', a.aplicar); return
    lote = preparar(sb, a.tiempos, a.salida, a.fps); print(f'✔ {len(lote)} escenas preparadas en {a.salida}/  ·  siguiente: ejecuta render_blender.ps1 (Windows) o render_blender.sh')


if __name__ == '__main__':
    main()
