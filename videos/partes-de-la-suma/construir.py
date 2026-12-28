#!/usr/bin/env python3
"""Mini-video de 10 s «Las partes de la suma» (4.º primaria): sumandos, signo más y suma o total.
Hecho con el nivel A + mundo 3D: salón con tablero que se escribe, Profe Palitos, gráficos 2D, director de cámara, luz y audio profesional.
Uso (desde esta carpeta):  python3 construir.py   → shorts/suma-partes/storyboard.json (dirigido y con luz)"""
import json, os, subprocess, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); SB = os.path.join(RAIZ, 'shorts', 'suma-partes')
TEXTOS = ['Sumar es juntar cantidades.', 'Aquí, el dos y el tres son los sumandos.', 'El signo más los une,', 'y el cinco es la suma, o total.']
base = json.load(open(os.path.join(RAIZ, 'plantillas', 'historia-ejemplo.json'), encoding='utf-8')); S = []
AZUL, NAR, AMA = '#3fc1ff', '#ffb02e', '#ffd23f'

def pizarra(ops): return [dict(op='texto', vel=200, ini=0, **o) if o.get('op', 'texto') == 'texto' and 'ini' not in o else o for o in ops]
def tabla(*ops): return list(ops)

def prof(pose, expr, pose2=None, expr2=None, props=None):
    seq = [{'t': 0, 'pose': pose, 'expresion': expr}] + ([{'t': 1.0, 'pose': pose2, 'expresion': expr2 or expr}] if pose2 else [])
    return dict(tipo='palitos', mundo=[1.8, 6.5], secuencia=seq, props=props or [], accesorios=['gafas', 'birrete'], camisa=AZUL, capa='#e0524a', alto_m=1.3, habla=True, mira='izq')

def op(etq=None, resalt=None, ini=.2, paso=.28, y=.21, tam=150):
    return dict(tipo='operacion', tokens=['2', '+', '3', '=', '5'], x=.5, y=y, tam=tam, ini=ini, paso=paso, resultado=4, etiquetas=etq or [], resaltar=resalt)

def E(i, capas, pz, luz_momento='explica', tr=None, sfx=None):
    e = dict(texto=TEXTOS[i], cielo=['#bfe6ff', '#e6f5ff', '#fff3d6'], momento=luz_momento, capas=[dict(tipo='mundo3d', escenario='aula', luz='dia_calido', res=.4, grano=.022, aberracion=.8, pizarra=pz)] + capas)
    if tr: e['transicion'] = dict(tipo=tr, dur=.4, sfx=True)
    if sfx: e['sfx'] = sfx
    S.append(e)

# 1 · «Sumar es juntar cantidades»: dos grupos que se juntan
E(0, [dict(tipo='rotulo', nombre='Las partes de la suma', detalle='4.º de primaria', ini=.25, fin=2.0, y=.11),
      dict(tipo='matriz', filas=1, columnas=2, x=.27, y=.28, ancho=.30, alto=.085, forma='estrella', colores=[AMA], ini=.35, paso=.16),
      dict(tipo='matriz', filas=1, columnas=3, x=.71, y=.28, ancho=.40, alto=.085, forma='estrella', colores=[AZUL], ini=.75, paso=.16), prof('saludar', 'feliz', 'señalar', 'feliz', ['puntero'])],
  [dict(op='texto', t='Sumar = juntar', x=.5, y=.22, tam=.17, col='amarillo', ini=.15, vel=13, ancla='centro'), dict(op='circulo', x=.20, y=.62, rx=.045, ry=.12, col='naranja', ini=.7, dur=.3), dict(op='circulo', x=.30, y=.62, rx=.045, ry=.12, col='naranja', ini=.9, dur=.3),
   dict(op='circulo', x=.60, y=.62, rx=.045, ry=.12, col='azul', ini=1.1, dur=.3), dict(op='circulo', x=.70, y=.62, rx=.045, ry=.12, col='azul', ini=1.3, dur=.3), dict(op='circulo', x=.80, y=.62, rx=.045, ry=.12, col='azul', ini=1.5, dur=.3)],
  sfx=[dict(t=.15, tipo='riser', vol=.3)])
# 2 · «el dos y el tres son los sumandos»
E(1, [op(etq=['SUMANDO', None, 'SUMANDO'], resalt=None, ini=.25), prof('señalar', 'feliz', 'explicar', 'feliz', ['puntero'])],
  [dict(op='texto', t='sumando', x=.27, y=.5, tam=.2, col='amarillo', ini=.2, vel=14, ancla='centro'), dict(op='texto', t='+', x=.5, y=.5, tam=.26, col='blanco', ini=.9, vel=14, ancla='centro'), dict(op='texto', t='sumando', x=.74, y=.5, tam=.2, col='azul', ini=1.0, vel=14, ancla='centro')], tr='cruce_zoom')
# 3 · «El signo más los une»
E(2, [op(etq=[None, 'SIGNO MÁS', None], resalt=1, ini=0, paso=.02), prof('senalar_arriba', 'pensando', None, None, ['lapiz'])],
  [dict(op='texto', t='sumando', x=.27, y=.5, tam=.2, col='amarillo', ini=0, vel=200, ancla='centro'), dict(op='texto', t='+', x=.5, y=.5, tam=.26, col='blanco', ini=0, vel=200, ancla='centro'), dict(op='texto', t='sumando', x=.74, y=.5, tam=.2, col='azul', ini=0, vel=200, ancla='centro'),
   dict(op='circulo', x=.5, y=.5, rx=.07, ry=.22, col='rosa', ini=.15, dur=.45)], tr='diagonal')
# 4 · «y el cinco es la suma, o total»
E(3, [op(etq=[None, None, None, None, 'SUMA o TOTAL'], resalt=4, ini=0, paso=.02), dict(tipo='sello', simbolo='estrella', x=.86, y=.11, tam=110, ini=.8), dict(tipo='confeti', cantidad=60, ini=1.0), prof('celebrar', 'risa', 'explicar', 'feliz')],
  [dict(op='texto', t='suma = total', x=.5, y=.45, tam=.24, col='verde', ini=.2, vel=10, ancla='centro'), dict(op='subrayado', x0=.18, x1=.82, y=.62, col='verde', ini=1.3, dur=.5)], luz_momento='celebra', tr='estrellas', sfx=[dict(t=1.0, tipo='ding', vol=.5)])

sb = {k: base[k] for k in base if k != 'escenas'}
sb.update(titulo='Las partes de la suma (10 s)', musica='public/musica.wav', volumen_musica=.22, barra_progreso=False, cola=1.8, escenas=S,
          subtitulos={'preset': 'viral', 'y': .87, 'tam': 124}, audio={'ducking': True, 'bajada_db': -12, 'sfx_auto': True, 'objetivo_lufs': -14})
ruta = os.path.join(SB, 'storyboard.json'); json.dump(sb, open(ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
t = os.path.join(SB, 'tiempos.json'); py = sys.executable
plan = os.path.join(SB, 'plan.json'); json.dump({'2': 'medio', '3': 'detalle'}, open(plan, 'w'))      # la escena 2 en plano medio para que se vea al Profe señalando
subprocess.run([py, os.path.join(RAIZ, 'scripts', 'director.py'), '-s', ruta, '-t', t, '--plan', plan, '-o', ruta], check=True, stdout=subprocess.DEVNULL)
subprocess.run([py, os.path.join(RAIZ, 'scripts', 'luz_escena.py'), '-s', ruta, '-t', t, '--arco', 'leccion', '-o', ruta], check=True, stdout=subprocess.DEVNULL)
print('✔', ruta, len(S), 'escenas (3D + dirigido + luz)')
