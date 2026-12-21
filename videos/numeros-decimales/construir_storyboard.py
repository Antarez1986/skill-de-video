#!/usr/bin/env python3
"""Storyboard «Números decimales» (4.º de primaria). Ejecuta: python3 construir_storyboard.py  (desde esta carpeta)."""
import json, os
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
base = json.load(open(os.path.join(RAIZ, 'plantillas', 'historia-ejemplo.json'), encoding='utf-8'))
esc = json.load(open(os.path.join(RAIZ, 'data', 'escenarios.json'), encoding='utf-8'))['escenarios']['aldea']
PAL = ['#ff5a7a', '#ffb02e', '#5be37d', '#3fc1ff', '#9b7bff']
S = []

def fondo():
    return [dict(tipo='imagen', ruta=esc['fondo'], ancho=2.6, x=.5, y=.66, ancla='abajo', parallax=.15),
            dict(tipo='niebla', y=.62, alto=.18, opacidad=.3, color=esc['niebla']),
            dict(tipo='suelo', y=.80, alto=.20, **esc['suelo'])]

def sakura(a, b=None, altura=.30, x=.5):
    seq = [{'t': 0, 'pose': a}] + ([{'t': 1.8, 'pose': b}] if b else [])
    return dict(tipo='pose', personaje='sakura', secuencia=seq, x=x, y=.97, altura=altura, semilla=len(S))

def op(tokens, etq=None, resalt=None, y=.24, tam=120, ini=.2, paso=.35, res=None):
    return dict(tipo='operacion', tokens=tokens, x=.5, y=y, tam=tam, ini=ini, paso=paso, resultado=res if res is not None else len(tokens) - 1, etiquetas=etq or [], resaltar=resalt)

def tarjeta(lineas, titulo=None, y=.42, tam=70, paso=.6, ini=.2):
    return dict(tipo='tarjeta', titulo=titulo, lineas=lineas, x=.5, y=y, ancho=.84, tam=tam, ini=ini, paso=paso)

def barra(num, ini=.2, paso=.18, y=.34, radio=.30):
    return dict(tipo='fraccion', num=num, den=10, estilo='barra', x=.5, y=y, radio=radio, ini=ini, paso=paso, color='#8b4a2b', color_vacio='#ffe2b8', tam=120)

def E(texto, capas, tr=None, sfx=None, cam=None):
    e = dict(texto=texto, cielo=esc['cielo'], capas=fondo() + capas + [dict(tipo='particulas', estilo='petalos', cantidad=16, color='#ffd0e8', semilla=len(S) + 3)],
             camara=cam or {'zoom': [1.0, 1.03], 'foco': [.5, .5]})
    if tr: e['transicion'] = dict(tipo=tr, dur=.45, sfx=True)
    if sfx: e['sfx'] = sfx
    S.append(e)

DING = [dict(t=.2, tipo='ding', vol=.4)]
E('¿Sabías que hay números que viven entre los números enteros?',
  [tarjeta(['0   1   2   3', '¿y lo que hay en medio?'], titulo='NÚMEROS ENTEROS', y=.36, tam=64, paso=.5, ini=2.0), dict(tipo='titulo', titulo='Los números decimales', subtitulo='Matemáticas · 4.º de primaria', ini=.1, fin=2.1), dict(tipo='rotulo', nombre='Profe Sakura', detalle='Decimales · 4.º', ini=2.2, fin=3.3, y=.56), sakura('pregunta', 'explicar')], sfx=[dict(t=.2, tipo='riser', vol=.35)])
E('Sakura midió su cinta ninja: ¡mide más de 2 metros, pero menos de 3!',
  [dict(tipo='recta', coma=True, desde=2, hasta=3, paso_marca=.1, y=.40, ancho=.86, ini=.3, marcar=[2.35], tam=48), dict(tipo='etiqueta', t='2,35 m', x=.37, y=.27, apunta=[.37, .385], ini=2.2), sakura('señalar', 'sorpresa')], 'cruce_zoom')
E('Para medir ese pedacito necesitamos los números decimales.',
  [tarjeta(['Entre un entero', 'y el siguiente'], titulo='NÚMEROS DECIMALES', y=.38, tam=68, paso=.9), sakura('idea', 'explicar')], 'diagonal', sfx=DING)
E('Un número decimal tiene una coma que separa dos partes.',
  [op(['2', ',', '35'], tam=150, paso=.5, res=2), sakura('explicar', 'señalar')], 'pop', sfx=DING)
E('A la izquierda está la parte entera: 2 metros completos.',
  [op(['2', ',', '35'], etq=['ENTERA'], resalt=0, tam=150, ini=0, paso=.05, res=2), tarjeta(['2 metros completos'], y=.46, tam=66, paso=.5), sakura('señalar', 'explicar')], sfx=DING)
E('A la derecha está la parte decimal: un pedacito de metro.',
  [op(['2', ',', '35'], etq=[None, None, 'DECIMAL'], resalt=2, tam=150, ini=0, paso=.05, res=2), tarjeta(['Un pedacito de metro'], y=.46, tam=66, paso=.5), sakura('explicar', 'señalar')], sfx=DING)
E('Imagina una barra de chocolate partida en diez trozos iguales.',
  [barra(10, ini=.3, paso=.28, y=.30), dict(tipo='tarjeta', titulo=None, lineas=['10 trozos iguales'], x=.5, y=.60, ancho=.8, tam=66, ini=1.5, paso=.5), sakura('presenta_libro', 'explicar')], 'tinta')
E('Cada trozo es un décimo.',
  [barra(1, ini=0, paso=.02, y=.30), op(['1/10', '=', '0,1'], tam=110, y=.60, ini=.3, paso=.5), sakura('señalar', 'pensar')], sfx=DING)
E('Si comes cinco trozos, comiste cinco décimos, que se escribe cero coma cinco.',
  [barra(5, ini=0, paso=.02, y=.28), op(['5/10', '=', '0,5'], tam=130, y=.60, ini=1.0, paso=.6), sakura('pulgar_estrella', 'explicar')], 'deslizar', sfx=[dict(t=2.2, tipo='ding', vol=.45)])
E('¡Es justo la mitad de la barra!',
  [barra(5, ini=0, paso=.02, y=.30), tarjeta(['0,5 = la mitad'], titulo='¡MITAD!', y=.62, tam=76, paso=.6), dict(tipo='sello', simbolo='estrella', x=.84, y=.14, tam=110, ini=.5), sakura('celebra_salto', 'sorpresa')], 'pop', sfx=[dict(t=.2, tipo='pop', vol=.4)])
E('Ahora parte un solo trozo en diez pedacitos más pequeños.',
  [dict(tipo='matriz', filas=1, columnas=10, x=.5, y=.26, ancho=.86, alto=.07, forma='cuadrado', ini=0, paso=.02, colores=['#ffe2b8'], color_por='fila'),
   dict(tipo='matriz', filas=10, columnas=10, x=.5, y=.46, ancho=.46, alto=.30, forma='cuadrado', ini=.8, paso=.03, colores=['#8b4a2b', '#c0763f'], color_por='suma'),
   sakura('pensar', 'señalar')], 'reloj')
E('Cada pedacito es un centésimo, porque la barra entera quedó en cien partes.',
  [dict(tipo='matriz', filas=10, columnas=10, x=.5, y=.34, ancho=.62, alto=.40, forma='cuadrado', ini=0, paso=.005, colores=['#8b4a2b', '#c0763f'], color_por='suma'),
   op(['1/100', '=', '0,01'], tam=100, y=.60, ini=1.2, paso=.5), sakura('explicar', 'señalar')], sfx=DING)
E('Veinticinco centésimos se escribe cero coma veinticinco.',
  [dict(tipo='matriz', filas=10, columnas=10, x=.5, y=.30, ancho=.62, alto=.40, forma='cuadrado', ini=0, paso=.004, colores=['#ffe2b8']),
   dict(tipo='matriz', filas=10, columnas=10, total=25, x=.5, y=.30, ancho=.62, alto=.40, forma='cuadrado', ini=.4, paso=.05, colores=['#ff5a7a']),
   op(['25/100', '=', '0,25'], tam=104, y=.56, ini=1.6, paso=.6), dict(tipo='marcador', forma='circulo', x=.5, y=.13, ancho=.68, alto=.15, color='#ffe14a', ini=1.0), sakura('grafico', 'pulgar_estrella')], 'estrellas', sfx=[dict(t=2.5, tipo='ding', vol=.45)])
E('Volvamos a la cinta: mide dos coma treinta y cinco metros.',
  [op(['2', ',', '35', 'm'], tam=140, paso=.45, res=2), sakura('presenta_libro', 'señalar')], 'latigazo')
E('Son 2 metros enteros y treinta y cinco centésimos.',
  [op(['2', ',', '35'], etq=['ENTEROS', None, 'CENTÉSIMOS'], tam=130, ini=0, paso=.05, res=2),
   tarjeta(['2 metros', '35 centésimos de metro'], y=.48, tam=62, paso=.7), sakura('explicar', 'aprobar')], sfx=DING)
E('Recuerda: la coma separa lo entero de lo que sobra.',
  [tarjeta(['La coma separa', 'lo ENTERO', 'de lo que SOBRA'], titulo='RECUERDA', y=.34, tam=66, paso=.7), sakura('lee_puntero', 'señalar')], 'fundido')
E('El primer lugar después de la coma son los décimos, y el segundo, los centésimos.',
  [op(['0', ',', '3', '7'], etq=[None, None, 'DÉCIMOS', 'CENTÉSIMOS'], tam=130, y=.26, ini=.2, paso=.4, res=3),
   tarjeta(['1.º lugar: décimos', '2.º lugar: centésimos'], y=.50, tam=60, ini=2.0, paso=1.2), sakura('pizarra_puntero', 'explicar')], 'deslizar', sfx=DING)
E('Ahora tú: ¿cómo se escribe siete décimos?',
  [dict(tipo='quiz', pregunta='¿Cómo se escribe siete décimos?', opciones=['0,07', '0,7', '7,0'], correcta=1, revelar=99, x=.5, y=.30, ini=.1), sakura('pregunta', 'pensar')], 'iris', sfx=[dict(t=.2, tipo='riser', vol=.35)])
E('¡Cero coma siete!',
  [dict(tipo='quiz', pregunta='¿Cómo se escribe siete décimos?', opciones=['0,07', '0,7', '7,0'], correcta=1, revelar=.35, x=.5, y=.30, ini=-3), dict(tipo='confeti', cantidad=50, ini=.5), sakura('feliz', 'celebra_salto')], 'pop', sfx=[dict(t=.4, tipo='ding', vol=.5)])
E('¡Ya eres un detective de decimales!',
  [tarjeta(['Entero , décimos', 'centésimos'], titulo='DECIMALES', y=.24, tam=70, paso=.6), dict(tipo='cierre', pregunta='¿Cómo se escribe tres décimos?', pie='¡Escríbelo en tu cuaderno!', desde_fin=3.0), dict(tipo='confeti', cantidad=90, ini=.4), sakura('celebra_salto', 'pulgar_estrella')], 'iris', sfx=[dict(t=.8, tipo='campana', vol=.4)])

sb = {k: base[k] for k in base if k != 'escenas'}
sb.update(titulo='Los números decimales (4.º primaria)', musica='public/musica.wav', volumen_musica=.2, barra_progreso=True, escenas=S)
sb['subtitulos'] = {'palabras_por_grupo': 3, 'y': .80}
sb['cola'] = 3.4
json.dump(sb, open(os.path.join(RAIZ, 'shorts', 'decimales', 'storyboard.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('✔ storyboard.json', len(S), 'escenas')
