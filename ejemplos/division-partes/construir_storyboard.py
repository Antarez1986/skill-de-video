#!/usr/bin/env python3
"""Storyboard hecho a mano del ejemplo «Partes de la división» (4.º de primaria). Ejecuta:  python3 construir_storyboard.py"""
import json, os, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
base = json.load(open(os.path.join(RAIZ, 'plantillas', 'historia-ejemplo.json'), encoding='utf-8'))
esc = json.load(open(os.path.join(RAIZ, 'data', 'escenarios.json'), encoding='utf-8'))['escenarios']['aldea']
PAL5 = ['#ff5a7a', '#ffb02e', '#5be37d', '#3fc1ff', '#9b7bff']


def fondo(oscuro=False):
    c = [dict(tipo='imagen', ruta=esc['fondo'], ancho=2.6, x=.5, y=.66, ancla='abajo', parallax=.15),
         dict(tipo='niebla', y=.62, alto=.18, opacidad=.3, color=esc['niebla']),
         dict(tipo='suelo', y=.80, alto=.20, **esc['suelo'])]
    return c


PRES = '--presentadora' in sys.argv
MAPA = {'frente': ['explicar', 'señalar'], '3_4_frente_der': ['señalar', 'explicar'], 'correr_lado': ['presentar', 'explicar'], 'victoria': ['celebrar', 'gracias']}


def sakura(anim='frente', **kw):
    if PRES:
        a, b = MAPA.get(anim, ['explicar', 'señalar'])
        return dict(tipo='pose', personaje='sakura', secuencia=[{'t': 0, 'pose': a}, {'t': 1.8, 'pose': b}], x=.5, y=.96, altura=.34, semilla=len(S))
    return dict(tipo='personaje', personaje='sakura_hd', anim=anim, x=kw.get('x', .5), y=.95, altura=kw.get('altura', .25), sombra=True, **({'aura': '#ffe14a', 'aura_fuerza': .35} if kw.get('aura') else {}))


OP = ['17', '÷', '5', '=', '3']
D, V, C, R = 'DIVIDENDO', 'DIVISOR', 'COCIENTE', 'RESIDUO'


def op(etq=None, res=4, resalt=None, toks=OP, y=.25, ini=0.1, paso=.06):
    return dict(tipo='operacion', tokens=toks, x=.5, y=y, tam=112, ini=ini, paso=paso, resultado=res, etiquetas=etq or [], resaltar=resalt)


def tarjeta(texto, y=.47, titulo=None, lineas=None):
    return dict(tipo='tarjeta', titulo=titulo, lineas=lineas or [texto], x=.5, y=y, ancho=.82, tam=70, ini=.2, paso=.7)


cam = {'zoom': [1.0, 1.03], 'foco': [.5, .5]}
S = []
def E(texto, capas, tr=None, cielo=None, sfx=None):
    e = dict(texto=texto, cielo=cielo or esc['cielo'], capas=fondo() + capas + [dict(tipo='particulas', estilo='petalos', cantidad=18, color='#ffd0e8', semilla=len(S) + 3)], camara=cam)
    if tr: e['transicion'] = dict(tipo=tr, dur=.45, sfx=True)
    if sfx: e['sfx'] = sfx
    S.append(e)

E('¿Sabes cómo se llaman las partes de una división?', [op(res=4, ini=.4, paso=.45), sakura('frente')], sfx=[dict(t=.2, tipo='riser', vol=.35)])
E('Sakura tenía 17 estrellas ninja para repartir entre 5 aprendices.',
  [dict(tipo='matriz', filas=3, columnas=6, total=17, x=.5, y=.26, ancho=.7, alto=.2, forma='estrella', ini=.3, paso=.07, colores=['#ffe14a', '#ffb02e'], color_por='suma'),
   dict(tipo='matriz', filas=1, columnas=5, x=.5, y=.5, ancho=.62, alto=.1, forma='circulo', ini=1.8, paso=.18, colores=PAL5, color_por='columna'), sakura('3_4_frente_der')], 'iris')
E('Ese 17 es el dividendo: lo que se reparte.', [op([D], resalt=0), tarjeta('Lo que se reparte'), sakura('frente')], sfx=[dict(t=.15, tipo='ding', vol=.4)])
E('El 5 es el divisor: entre cuántos se reparte.', [op([D, None, V], resalt=2), tarjeta('Entre cuántos se reparte'), sakura('3_4_frente_der')], sfx=[dict(t=.15, tipo='ding', vol=.4)])
E('Sakura dio una estrella a cada uno, y otra, y otra.',
  [dict(tipo='matriz', filas=3, columnas=5, x=.5, y=.3, ancho=.7, alto=.24, forma='estrella', ini=.2, paso=.28, colores=PAL5, color_por='columna'),
   dict(tipo='matriz', filas=1, columnas=5, x=.5, y=.52, ancho=.7, alto=.1, forma='circulo', ini=.0, paso=.01, colores=PAL5, color_por='columna'), sakura('correr_lado')], 'deslizar')
E('Cada aprendiz recibió 3. Ese 3 es el cociente: lo que le toca a cada uno.', [op([D, None, V, None, C], resalt=4), tarjeta('Lo que le toca a cada uno'), sakura('victoria', aura=True)], sfx=[dict(t=.2, tipo='ding', vol=.45)])
E('Pero sobraron 2 estrellas.',
  [dict(tipo='matriz', filas=3, columnas=5, x=.5, y=.26, ancho=.7, alto=.2, forma='estrella', ini=0, paso=.01, colores=PAL5, color_por='columna'),
   dict(tipo='matriz', filas=1, columnas=2, x=.5, y=.47, ancho=.3, alto=.1, forma='estrella', ini=.5, paso=.3, colores=['#ff3b3b']), sakura('3_4_frente_der')], 'persiana', sfx=[dict(t=.4, tipo='pop', vol=.4)])
E('Ese 2 es el residuo: lo que sobra y no alcanza para otra vuelta.', [op([D, None, V, None, C, None, R], toks=['17', '÷', '5', '=', '3', 'R', '2'], res=4, resalt=6, ini=0, paso=.05, y=.25), tarjeta('Lo que sobra'), sakura('frente')], sfx=[dict(t=.2, tipo='ding', vol=.45)])
E('Para comprobar, multiplica: 5 por 3 es 15, y 15 más 2 es 17. ¡Cuadra!',
  [op(toks=['5', '×', '3', '+', '2', '=', '17'], res=6, y=.24, ini=.2, paso=.55), tarjeta(None, y=.47, lineas=['5 × 3 = 15', '15 + 2 = 17']), sakura('victoria_frente' if False else 'victoria')], 'pop')
E('Dividendo, divisor, cociente y residuo. ¡Ya conoces las cuatro partes!',
  [dict(tipo='tarjeta', titulo='LAS 4 PARTES', lineas=['Dividendo', 'Divisor', 'Cociente', 'Residuo'], x=.5, y=.34, ancho=.8, tam=78, ini=.2, paso=.55), dict(tipo='confeti', cantidad=70, ini=1.8), sakura('victoria', aura=True)], 'iris',
  sfx=[dict(t=3.0, tipo='campana', vol=.4)])

sb = {k: base[k] for k in base if k != 'escenas'}
sb.update(titulo='Las partes de la división (4.º primaria)', musica='public/musica_alegre.wav', volumen_musica=.22, barra_progreso=True, escenas=S)
sb['subtitulos'] = {'palabras_por_grupo': 3, 'y': .70}
if PRES: sb['subtitulos'] = {'palabras_por_grupo': 3, 'y': .80}; sb['titulo'] += ' · presentadora'
json.dump(sb, open(os.path.join(os.path.dirname(__file__), 'storyboard_presentadora.json' if PRES else 'storyboard.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('✔ storyboard.json', len(S), 'escenas')
