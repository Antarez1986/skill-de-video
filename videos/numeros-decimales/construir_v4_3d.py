#!/usr/bin/env python3
"""Video «Números decimales» v4 — la v3 (nivel A) llevada a MUNDOS 3D: aula, patio y biblioteca con cámara real, luz por momento y el Profe Palitos dentro del mundo.
Uso (desde esta carpeta):  python3 construir_v4_3d.py   → shorts/decimales/storyboard_v4.json (dirigido y con luz).  Requiere haber corrido construir_v3.py antes."""
import json, os, subprocess, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); SB = os.path.join(RAIZ, 'shorts', 'decimales')
sb = json.load(open(os.path.join(SB, 'storyboard_v3.json'), encoding='utf-8'))
# escenario por escena (índice 0): aula como casa, patio para medir la cinta al aire libre, biblioteca para repasar
ESC = ['aula', 'patio', 'aula', 'aula', 'aula', 'aula', 'aula', 'aula', 'aula', 'aula', 'aula', 'aula', 'aula', 'patio', 'patio', 'biblioteca', 'biblioteca', 'aula', 'aula', 'aula']
SPOT = {'aula': ['frente', 'pasillo', 'ventana'], 'patio': ['frente', 'camino', 'banca'], 'biblioteca': ['frente', 'mesa', 'pasillo']}
for i, e in enumerate(sb['escenas']):
    esc = ESC[i]; capas = [c for c in e['capas'] if c.get('tipo') not in ('ambiente', 'suelo', 'luz_ambiente', 'foco_luz')]
    for c in capas:
        if c.get('tipo') == 'palitos':
            x = c.pop('x', .5); [c.pop(k, None) for k in ('y', 'altura', 'ocultar')]
            c['mundo'] = SPOT[esc][i % 3] if x != .5 else SPOT[esc][0]; c['alto_m'] = 1.3; c['mira'] = 'izq' if x > .5 else 'der'
    m3 = dict(tipo='mundo3d', escenario=esc, luz='dia_calido', res=.33, grano=.025, aberracion=.8)
    e['capas'] = [m3] + capas
    for k in ('camara', 'plano', 'movimiento', 'momento', 'look'): e.pop(k, None)
for k in (9, 12): sb['escenas'][k]['efecto'] = 'vertigo'      # «¡es justo la mitad!» y «veinticinco centésimos»: momentos de descubrimiento → dolly zoom
sb['titulo'] = 'Los números decimales (4.º primaria) · v4 mundos 3D'
ruta = os.path.join(SB, 'storyboard_v4.json'); json.dump(sb, open(ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
t = os.path.join(SB, 'tiempos.json'); py = sys.executable
subprocess.run([py, os.path.join(RAIZ, 'scripts', 'director.py'), '-s', ruta, '-t', t, '-o', ruta], check=True, stdout=subprocess.DEVNULL)
subprocess.run([py, os.path.join(RAIZ, 'scripts', 'luz_escena.py'), '-s', ruta, '-t', t, '--arco', 'leccion', '-o', ruta], check=True, stdout=subprocess.DEVNULL)
print('✔', ruta, len(sb['escenas']), 'escenas (3D + dirigido + luz)')
