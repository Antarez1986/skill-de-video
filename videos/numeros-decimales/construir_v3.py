#!/usr/bin/env python3
"""Video «Números decimales» v3 — hecho con el NIVEL A: personaje de palitos, director de planos, guion de luz, gráficos de producción y audio profesional.
Uso (desde esta carpeta):  python3 construir_v3.py   → escribe shorts/decimales/storyboard_v3.json (ya dirigido y con luz)."""
import json, os, subprocess, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); SB = os.path.join(RAIZ, 'shorts', 'decimales')
TEXTOS = [e['texto'] for e in json.load(open(os.path.join(os.path.dirname(__file__), 'storyboard.json'), encoding='utf-8'))['escenas']]
base = json.load(open(os.path.join(RAIZ, 'plantillas', 'historia-ejemplo.json'), encoding='utf-8'))
CIELO = ['#bfe6ff', '#e6f5ff', '#fff3d6']; S = []
PASOS = ['Entera', 'Coma', 'Décimos', 'Centésimos']

def fondo():
    return [dict(tipo='ambiente', estilo='bokeh', cantidad=14, opacidad=.35, semilla=len(S) + 2),
            dict(tipo='suelo', y=.80, alto=.20, color='#8fcf84', color_borde='#5aa860', estilo='plano')]

def prof(a, ea, b=None, eb=None, x=.5, props=None, mira='der', habla=True, alt=.30):
    seq = [{'t': 0, 'pose': a, 'expresion': ea}] + ([{'t': 1.7, 'pose': b, 'expresion': eb or ea}] if b else [])
    return dict(tipo='palitos', x=x, y=.985, altura=alt, secuencia=seq, props=props or [], accesorios=['gafas', 'birrete'], camisa='#3fc1ff', pantalon='#3b3f58', capa='#e0524a', mira=mira, habla=habla)

def op(tokens, y=.27, tam=118, ini=.2, paso=.35, etq=None, resalt=None, res=None):
    return dict(tipo='operacion', tokens=tokens, x=.5, y=y, tam=tam, ini=ini, paso=paso, resultado=res if res is not None else len(tokens) - 1, etiquetas=etq or [], resaltar=resalt)

def tarj(lineas, titulo=None, y=.32, tam=64, paso=.6, ini=.2): return dict(tipo='tarjeta', titulo=titulo, lineas=lineas, x=.5, y=y, ancho=.64, tam=tam, ini=ini, paso=paso)
def barra(num, y=.22, ini=.2, paso=.18, color='#8b4a2b'): return dict(tipo='fraccion', num=num, den=10, estilo='barra', x=.5, y=y, radio=.21, ini=ini, paso=paso, color=color, color_vacio='#ffe2b8', tam=110)
def grid(total=None, y=.27, ini=0, paso=.01, cols=('#8b4a2b', '#c0763f')): 
    d = dict(tipo='matriz', filas=10, columnas=10, x=.5, y=y, ancho=.5, alto=.30, forma='cuadrado', ini=ini, paso=paso)
    if total: d.update(total=total, colores=['#ff5a7a'])
    else: d.update(colores=list(cols), color_por='suma')
    return d
def pasos(act): return dict(tipo='pasos', pasos=PASOS, activo=act, y=.075, ancho=.72, fijo=True)

def E(i, capas, tr=None, sfx=None):
    e = dict(texto=TEXTOS[i], cielo=CIELO, capas=fondo() + capas)
    if tr: e['transicion'] = dict(tipo=tr, dur=.45, sfx=True)
    if sfx: e['sfx'] = sfx
    S.append(e)

E(0, [dict(tipo='titulo_cine', antetitulo='MATEMÁTICAS · 4.º', titulo='Los números decimales', subtitulo='con el Profe Palitos', y=.30, ini=.1, fin=2.3, alto=.24, fijo=True),
      tarj(['0   1   2   3', '¿y lo que hay en medio?'], titulo='NÚMEROS ENTEROS', y=.30, tam=62, paso=.5, ini=2.3), prof('saludar', 'feliz', 'pensar', 'pensando', x=.30)], sfx=[dict(t=.2, tipo='riser', vol=.35)])
E(1, [dict(tipo='recta', coma=True, desde=2, hasta=3, paso_marca=.1, y=.34, ancho=.86, ini=.3, marcar=[2.35], tam=46), dict(tipo='etiqueta', t='2,35 m', x=.37, y=.22, apunta=[.37, .325], ini=2.2),
      prof('señalar', 'sorpresa', 'explicar', 'feliz', x=.72, props=['cinta_metrica'], mira='izq')], 'cruce_zoom')
E(2, [pasos([[0, 0]]), tarj(['Entre un entero', 'y el siguiente'], titulo='NÚMEROS DECIMALES', y=.32, tam=64, paso=.9), prof('explicar', 'feliz', 'senalar_arriba', 'orgulloso', x=.30, props=['puntero'])], 'diagonal', DING := [dict(t=.2, tipo='ding', vol=.4)])
E(3, [pasos([[0, 1]]), op(['2', ',', '35'], tam=132, paso=.5, res=2), prof('señalar', 'feliz', 'explicar', 'neutral', x=.72, props=['puntero'], mira='izq')], 'pop', DING)
E(4, [pasos([[0, 0]]), op(['2', ',', '35'], etq=['ENTERA'], resalt=0, tam=132, ini=0, paso=.05, res=2), tarj(['2 metros completos'], y=.40, tam=60, paso=.5), prof('señalar', 'feliz', x=.30, props=['lapiz'])], sfx=DING)
E(5, [pasos([[0, 1]]), op(['2', ',', '35'], etq=[None, None, 'DECIMAL'], resalt=2, tam=132, ini=0, paso=.05, res=2), tarj(['Un pedacito de metro'], y=.40, tam=60, paso=.5), prof('explicar', 'pensando', 'señalar', 'feliz', x=.72, mira='izq', props=['lapiz'])], sfx=DING)
E(6, [pasos([[0, 2]]), barra(10, y=.24, ini=.3, paso=.26), dict(tipo='tarjeta', titulo=None, lineas=['10 trozos iguales'], x=.5, y=.40, ancho=.6, tam=62, ini=1.5, paso=.5), prof('presenta' if False else 'explicar', 'feliz', x=.30)], 'tinta')
E(7, [pasos([[0, 2]]), barra(1, y=.24, ini=0, paso=.02), op(['1/10', '=', '0,1'], tam=104, y=.48, ini=.3, paso=.5), prof('señalar', 'pensando', 'pensar', 'pensando', x=.72, mira='izq')], sfx=DING)
E(8, [pasos([[0, 2]]), barra(5, y=.22, ini=0, paso=.02), op(['5/10', '=', '0,5'], tam=118, y=.48, ini=1.0, paso=.6), prof('celebrar', 'feliz', 'explicar', 'feliz', x=.30, props=['lapiz'])], 'diagonal', [dict(t=2.2, tipo='ding', vol=.45)])
E(9, [pasos([[0, 2]]), barra(5, y=.22, ini=0, paso=.02), tarj(['0,5 = la mitad'], titulo='¡MITAD!', y=.50, tam=72, paso=.6), dict(tipo='sello', simbolo='estrella', x=.86, y=.15, tam=110, ini=.5), prof('celebrar', 'risa', x=.72, mira='izq')], 'pop', [dict(t=.2, tipo='pop', vol=.4)])
E(10, [pasos([[0, 3]]), dict(tipo='matriz', filas=1, columnas=10, x=.5, y=.20, ancho=.86, alto=.06, forma='cuadrado', ini=0, paso=.02, colores=['#ffe2b8'], color_por='fila'), grid(y=.36, ini=.8, paso=.03), prof('pensar', 'pensando', 'señalar', 'sorpresa', x=.30, props=['lupa'])], 'reloj')
E(11, [pasos([[0, 3]]), grid(y=.27, ini=0, paso=.005), op(['1/100', '=', '0,01'], tam=96, y=.50, ini=1.2, paso=.5), prof('explicar', 'feliz', 'señalar', 'orgulloso', x=.72, mira='izq')], sfx=DING)
E(12, [pasos([[0, 3]]), dict(tipo='matriz', filas=10, columnas=10, x=.5, y=.27, ancho=.5, alto=.30, forma='cuadrado', ini=0, paso=.004, colores=['#ffe2b8']), grid(total=25, y=.27, ini=.4, paso=.05),
       dict(tipo='marcador', forma='circulo', x=.5, y=.17, ancho=.56, alto=.10, color='#ff9a1f', ini=1.0), op(['25/100', '=', '0,25'], tam=96, y=.50, ini=1.6, paso=.6), prof('celebrar', 'feliz', x=.30)], 'estrellas', [dict(t=2.5, tipo='ding', vol=.45)])
E(13, [op(['2', ',', '35', 'm'], tam=140, paso=.45, res=2), prof('caminar' if False else 'señalar', 'feliz', 'explicar', 'feliz', x=.72, mira='izq', props=['cinta_metrica'])], 'latigazo')
E(14, [op(['2', ',', '35'], etq=['ENTEROS', None, 'CENTÉSIMOS'], tam=130, ini=0, paso=.05, res=2), tarj(['2 metros', '35 centésimos de metro'], y=.40, tam=54, paso=.7), prof('explicar', 'feliz', 'cruzado', 'orgulloso', x=.30)], sfx=DING)
E(15, [dict(tipo='tarjeta_paso', numero=1, titulo='La coma separa', detalle='lo entero de lo que sobra', y=.20, ini=.2, linea=False),
       dict(tipo='tarjeta_paso', numero=2, titulo='1.º lugar: décimos', detalle='primer número tras la coma', y=.36, ini=2.0, linea=False), prof('señalar', 'feliz', 'explicar', 'feliz', x=.72, mira='izq', props=['puntero'])], 'fundido')
E(16, [op(['0', ',', '3', '7'], etq=[None, None, '1.º', '2.º'], tam=130, y=.26, ini=.2, paso=.4, res=3), tarj(['1.º lugar: décimos', '2.º lugar: centésimos'], y=.42, tam=52, ini=2.0, paso=1.2), prof('explicar', 'feliz', 'señalar', 'feliz', x=.30, props=['regla'])], 'diagonal', DING)
E(17, [dict(tipo='quiz', pregunta='¿Cómo se escribe siete décimos?', opciones=['0,07', '0,7', '7,0'], correcta=1, revelar=99, x=.5, y=.27, ini=.1), prof('pensar', 'pensando', x=.72, mira='izq')], 'estrellas', [dict(t=.2, tipo='riser', vol=.35)])
E(18, [dict(tipo='quiz', pregunta='¿Cómo se escribe siete décimos?', opciones=['0,07', '0,7', '7,0'], correcta=1, revelar=.35, x=.5, y=.27, ini=-3), dict(tipo='confeti', cantidad=50, ini=.5), prof('celebrar', 'risa', x=.30)], 'pop', [dict(t=.4, tipo='ding', vol=.5)])
E(19, [tarj(['Entero , décimos', 'centésimos'], titulo='DECIMALES', y=.22, tam=66, paso=.6), dict(tipo='cierre', pregunta='¿Cómo se escribe tres décimos?', pie='¡Escríbelo en tu cuaderno!', desde_fin=3.0), dict(tipo='confeti', cantidad=90, ini=.4),
        prof('celebrar', 'feliz', 'saludar', 'feliz', x=.5, alt=.34)], 'estrellas', [dict(t=.8, tipo='campana', vol=.4)])

sb = {k: base[k] for k in base if k != 'escenas'}
sb.update(titulo='Los números decimales (4.º primaria) · v3 nivel A', musica='public/musica.wav', volumen_musica=.24, barra_progreso=True, cola=3.4, escenas=S,
          subtitulos={'preset': 'viral', 'y': .87, 'tam': 124}, audio={'ducking': True, 'bajada_db': -12, 'sfx_auto': True, 'objetivo_lufs': -14})
ruta = os.path.join(SB, 'storyboard_v3.json'); json.dump(sb, open(ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
t = os.path.join(SB, 'tiempos.json'); py = sys.executable
subprocess.run([py, os.path.join(RAIZ, 'scripts', 'director.py'), '-s', ruta, '-t', t, '-o', ruta], check=True, stdout=subprocess.DEVNULL)
subprocess.run([py, os.path.join(RAIZ, 'scripts', 'luz_escena.py'), '-s', ruta, '-t', t, '--arco', 'leccion', '-o', ruta], check=True, stdout=subprocess.DEVNULL)
print('✔', ruta, len(S), 'escenas (dirigido + luz)')
