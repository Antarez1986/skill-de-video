# -*- coding: utf-8 -*-
"""CARTELES DIDÁCTICOS para las paredes de los salones 3D: dibujados con código (arte propio, sin derechos de autor).
  python3 scripts/crear_carteles.py            → assets_salon/carteles/*.png  +  assets_salon/carteles.json
Los salones (aulas3d.py) colocan automáticamente estos carteles en lugar de los rectángulos de color. Puedes AÑADIR los tuyos (de Canva, Picsart, Adobe, Forge…):
copia el PNG/JPG en assets_salon/carteles/ y agrégalo a assets_salon/carteles.json  → {"archivo": "carteles/mi_cartel.png", "titulo": "…", "tema": "…"}.
Formato recomendado: vertical 3:4 (p. ej. 900x1200), sin marcos, con poco texto y letras grandes."""
import json, os, math
from PIL import Image, ImageDraw, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(QUI); SAL = os.path.join(RAIZ, 'assets_salon', 'carteles'); FUENTE = os.path.join(RAIZ, 'fuentes', 'LilitaOne-Regular.ttf')
W, H = 900, 1200
PAL = [((255, 244, 214), (255, 176, 46)), ((222, 242, 255), (63, 193, 255)), ((226, 255, 232), (91, 227, 125)), ((255, 228, 240), (255, 90, 122)), ((240, 232, 255), (155, 123, 255))]


def f(px): return ImageFont.truetype(FUENTE, px)


def base(i, titulo):
    fondo, acento = PAL[i % len(PAL)]; im = Image.new('RGB', (W, H), fondo); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, W - 30, H - 30), 50, outline=acento, width=14); d.rounded_rectangle((70, 70, W - 70, 270), 40, fill=acento)
    lineas = titulo.split('\n'); y0 = 170 - (len(lineas) - 1) * 40
    for k, t in enumerate(lineas): d.text((W // 2, y0 + k * 80), t, font=f(88 if len(lineas) == 1 else 72), anchor='mm', fill=(255, 255, 255))
    return im, d, acento


def c_recta():
    im, d, ac = base(0, 'RECTA\nNUMÉRICA'); y = 640; d.line([(110, y), (W - 110, y)], fill=(40, 40, 60), width=10); d.polygon([(W - 90, y), (W - 140, y - 28), (W - 140, y + 28)], fill=(40, 40, 60))
    for n in range(11):
        x = 130 + n * 66; d.line([(x, y - 22), (x, y + 22)], fill=(40, 40, 60), width=7); d.text((x, y + 70), str(n), font=f(46), anchor='mm', fill=(40, 40, 60))
    d.ellipse((130 + 3 * 66 - 22, y - 80, 130 + 3 * 66 + 22, y - 36), fill=(255, 90, 122)); d.text((W // 2, 930), 'Cada paso suma 1', font=f(60), anchor='mm', fill=(80, 60, 20)); return im


def c_tabla():
    im, d, ac = base(1, 'TABLA\nDEL 7')
    for k in range(1, 11): d.text((W // 2, 280 + k * 82), f'7 × {k} = {7 * k}', font=f(58), anchor='mm', fill=(30, 60, 100) if k % 2 else (200, 60, 90))
    return im


def c_suma():
    im, d, ac = base(2, 'PARTES\nDE LA SUMA'); y = 520
    for x, t in ((190, '2'), (450, '3'), (710, '5')): d.rounded_rectangle((x - 80, y - 90, x + 80, y + 90), 30, fill=(255, 255, 255), outline=(30, 120, 60), width=8); d.text((x, y), t, font=f(130), anchor='mm', fill=(30, 120, 60))
    d.text((320, y), '+', font=f(120), anchor='mm', fill=(40, 40, 60)); d.text((580, y), '=', font=f(120), anchor='mm', fill=(40, 40, 60))
    for x, t in ((190, 'sumando'), (450, 'sumando'), (710, 'suma o total')): d.text((x, y + 150), t, font=f(44), anchor='mm', fill=(20, 80, 40))
    d.text((W // 2, 900), 'Sumar es juntar', font=f(72), anchor='mm', fill=(80, 60, 20)); return im


def c_decimales():
    im, d, ac = base(3, 'DECIMALES')
    for k, (a, b) in enumerate((('0,1', '1/10 = un décimo'), ('0,5', 'la mitad'), ('0,25', '25 centésimos'), ('2,35', '2 enteros y 35 centésimos'))): d.text((W // 2, 400 + k * 170), a, font=f(110), anchor='mm', fill=(200, 50, 90)); d.text((W // 2, 400 + k * 170 + 75), b, font=f(42), anchor='mm', fill=(60, 40, 60))
    return im


def c_figuras():
    im, d, ac = base(4, 'FIGURAS\nGEOMÉTRICAS')
    d.ellipse((120, 380, 400, 660), fill=(255, 176, 46), outline=(80, 60, 20), width=8); d.rectangle((500, 380, 780, 660), fill=(63, 193, 255), outline=(20, 70, 110), width=8)
    d.polygon([(260, 760), (120, 1030), (400, 1030)], fill=(91, 227, 125), outline=(20, 90, 40)); d.rectangle((500, 800, 800, 1010), fill=(255, 90, 122), outline=(120, 20, 50), width=8)
    for t, x, y in (('círculo', 260, 700), ('cuadrado', 640, 700), ('triángulo', 260, 1070), ('rectángulo', 650, 1070)): d.text((x, y - 10 if y > 900 else y), t, font=f(40), anchor='mm', fill=(40, 40, 60))
    return im


def c_sistema():
    im, d, ac = base(0, 'SISTEMA\nSOLAR'); d.ellipse((-160, 400, 220, 780), fill=(255, 196, 40))
    for k, (r, col) in enumerate(((22, (180, 170, 160)), (30, (240, 190, 120)), (34, (70, 140, 230)), (28, (220, 90, 60)), (62, (230, 180, 120)), (52, (230, 210, 150)), (40, 'x'), (38, (60, 90, 200)))):
        x = 290 + k * 75; y = 590 + (-1) ** k * 80 + k * 8
        if col == 'x': col = (150, 220, 230)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    d.text((W // 2, 1000), '8 planetas', font=f(70), anchor='mm', fill=(40, 40, 80)); return im


def c_normas():
    im, d, ac = base(1, 'NORMAS\nDEL SALÓN')
    for k, t in enumerate(('Respeto', 'Escuchar', 'Participar', 'Cuidar el aula')):
        y = 420 + k * 190; d.ellipse((110, y - 50, 210, y + 50), fill=(91, 227, 125)); d.line([(135, y), (158, y + 25), (190, y - 28)], fill=(255, 255, 255), width=12); d.text((250, y), t, font=f(78), anchor='lm', fill=(30, 60, 100))
    return im


def c_posicional():
    im, d, ac = base(2, 'VALOR DE\nPOSICIÓN')
    for k, (t, col) in enumerate((('C', (255, 90, 122)), ('D', (255, 176, 46)), ('U', (63, 193, 255)))): x = 190 + k * 260; d.rounded_rectangle((x - 105, 400, x + 105, 640), 28, fill=col); d.text((x, 520), t, font=f(150), anchor='mm', fill=(255, 255, 255)); d.text((x, 700), ('centenas', 'decenas', 'unidades')[k], font=f(42), anchor='mm', fill=(40, 40, 60))
    d.text((W // 2, 920), '3 5 2', font=f(130), anchor='mm', fill=(30, 60, 100)); d.text((W // 2, 1040), '300 + 50 + 2', font=f(56), anchor='mm', fill=(30, 60, 100)); return im


CARTELES = [('recta_numerica', 'Recta numérica', 'matematicas', c_recta), ('tabla_del_7', 'Tabla del 7', 'matematicas', c_tabla), ('partes_suma', 'Partes de la suma', 'matematicas', c_suma), ('decimales', 'Decimales', 'matematicas', c_decimales),
            ('figuras', 'Figuras geométricas', 'matematicas', c_figuras), ('sistema_solar', 'Sistema solar', 'ciencias', c_sistema), ('normas', 'Normas del salón', 'convivencia', c_normas), ('valor_posicional', 'Valor de posición', 'matematicas', c_posicional)]


def main():
    os.makedirs(SAL, exist_ok=True); lista = []
    for nom, tit, tema, fn in CARTELES: fn().save(os.path.join(SAL, nom + '.png')); lista.append(dict(archivo=f'carteles/{nom}.png', titulo=tit, tema=tema))
    ruta = os.path.join(os.path.dirname(SAL), 'carteles.json')
    if os.path.exists(ruta):      # conserva los carteles que hayas añadido tú
        for e in json.load(open(ruta, encoding='utf-8')):
            if not any(x['archivo'] == e['archivo'] for x in lista) and os.path.exists(os.path.join(os.path.dirname(SAL), e['archivo'])): lista.append(e)
    json.dump(lista, open(ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(f'✔ {len(lista)} carteles → assets_salon/')


if __name__ == '__main__': main()
