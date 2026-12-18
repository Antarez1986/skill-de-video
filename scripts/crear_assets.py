#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FÁBRICA DE IMÁGENES PROPIAS — dibuja con código los objetos que no existían en el banco (útiles/props didácticos, informática, premios).

  python3 scripts/crear_assets.py                 # genera todo en referencias/assets/props_didacticos/ y lo registra (índice + palabras→imagen)
  python3 scripts/crear_assets.py --solo regla,reloj --tam 768
Estilo: contorno oscuro grueso, colores saturados, brillo suave (coherente con las tarjetas y capas de la skill). PNG→WebP con transparencia.
Para añadir uno nuevo, escribe una función dibujar_<nombre>(d, S) (S = lado del lienzo) y agrégala a OBJETOS.
"""
import argparse, json, math, os, re
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..')); DEST = 'assets/props_didacticos/'
OUT = (26, 11, 46)


def lw(S): return max(6, int(S * .018))
def rr(d, S, box, r, fill, w=None): d.rounded_rectangle([v * S for v in box], radius=r * S, fill=fill, outline=OUT, width=w or lw(S))
def el(d, S, box, fill, w=None): d.ellipse([v * S for v in box], fill=fill, outline=OUT, width=w or lw(S))
def po(d, S, pts, fill, w=None): d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=OUT, width=w or lw(S))
def ln(d, S, pts, fill, w): d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(w * S), joint='curve')
def brillo(d, S, box, r=.03): d.rounded_rectangle([v * S for v in box], radius=r * S, fill=(255, 255, 255, 120))


def estrella_pts(cx, cy, r, p=5):
    return [(cx + (r if i % 2 == 0 else r * .46) * math.cos(-math.pi / 2 + i * math.pi / p), cy + (r if i % 2 == 0 else r * .46) * math.sin(-math.pi / 2 + i * math.pi / p)) for i in range(p * 2)]


def d_regla(d, S):
    po(d, S, [(.08, .62), (.78, .12), (.92, .30), (.22, .80)], (255, 205, 60))
    for i in range(1, 12):
        t = i / 12; x0, y0 = .08 + .70 * t, .62 - .50 * t; x1, y1 = x0 + .035 * (3 if i % 5 == 0 else 2) * .6, y0 + .035 * (3 if i % 5 == 0 else 2) * .8
        ln(d, S, [(x0 + .02, y0 + .03), (x1 + .02, y1 + .03)], OUT, .011)
def d_lapiz(d, S):
    po(d, S, [(.14, .78), (.64, .28), (.76, .40), (.26, .90)], (255, 200, 40)); po(d, S, [(.14, .78), (.26, .90), (.08, .94)], (245, 205, 165)); po(d, S, [(.108, .882), (.14, .78), (.26, .90)], OUT)
    po(d, S, [(.64, .28), (.72, .20), (.84, .32), (.76, .40)], (255, 110, 150)); po(d, S, [(.72, .20), (.80, .12), (.92, .24), (.84, .32)], (200, 200, 215))
def d_borrador(d, S):
    rr(d, S, (.14, .34, .86, .70), .08, (255, 130, 160)); rr(d, S, (.14, .34, .50, .70), .08, (90, 160, 255)); brillo(d, S, (.20, .39, .46, .46))
def d_cuaderno(d, S):
    rr(d, S, (.16, .10, .84, .90), .05, (70, 180, 255)); rr(d, S, (.24, .16, .80, .86), .03, (255, 255, 250))
    for i in range(6): ln(d, S, [(.30, .30 + i * .09), (.74, .30 + i * .09)], (150, 190, 240), .012)
    for i in range(7): el(d, S, (.12, .14 + i * .105, .22, .21 + i * .105), (230, 230, 240), w=lw(S) // 2)
    ln(d, S, [(.32, .16), (.32, .86)], (255, 110, 130), .01)
def d_calculadora(d, S):
    rr(d, S, (.2, .08, .8, .92), .07, (80, 90, 120)); rr(d, S, (.27, .15, .73, .33), .03, (170, 240, 190))
    for r in range(4):
        for c in range(3): rr(d, S, (.27 + c * .16, .40 + r * .12, .27 + c * .16 + .13, .40 + r * .12 + .09), .02, (255, 200, 60) if c == 2 else (235, 235, 245), w=lw(S) // 2)
def d_reloj(d, S):
    el(d, S, (.1, .1, .9, .9), (255, 90, 120)); el(d, S, (.2, .2, .8, .8), (255, 255, 250))
    for i in range(12):
        a = i * math.pi / 6; ln(d, S, [(.5 + .27 * math.sin(a), .5 - .27 * math.cos(a)), (.5 + .31 * math.sin(a), .5 - .31 * math.cos(a))], OUT, .012)
    ln(d, S, [(.5, .5), (.5, .30)], OUT, .025); ln(d, S, [(.5, .5), (.64, .56)], OUT, .025); el(d, S, (.46, .46, .54, .54), OUT)
def d_bombilla(d, S):
    el(d, S, (.22, .08, .78, .64), (255, 225, 80)); po(d, S, [(.36, .52), (.64, .52), (.58, .74), (.42, .74)], (255, 225, 80)); rr(d, S, (.40, .72, .60, .80), .02, (190, 190, 205)); rr(d, S, (.42, .80, .58, .88), .02, (150, 150, 170))
    ln(d, S, [(.42, .50), (.5, .38), (.58, .50)], OUT, .014); brillo(d, S, (.30, .16, .40, .34), .05)
    for a in (-60, -30, 0, 30, 60): r = math.radians(a); ln(d, S, [(.5 + .42 * math.sin(r), .36 - .42 * math.cos(r)), (.5 + .50 * math.sin(r), .36 - .50 * math.cos(r))], (255, 200, 40), .018)
def d_cohete(d, S):
    po(d, S, [(.5, .06), (.68, .30), (.68, .66), (.32, .66), (.32, .30)], (240, 240, 250)); po(d, S, [(.5, .06), (.64, .24), (.36, .24)], (255, 80, 100))
    el(d, S, (.40, .34, .60, .54), (110, 200, 255)); po(d, S, [(.32, .50), (.16, .72), (.32, .68)], (255, 80, 100)); po(d, S, [(.68, .50), (.84, .72), (.68, .68)], (255, 80, 100))
    po(d, S, [(.38, .66), (.62, .66), (.5, .94)], (255, 170, 40)); po(d, S, [(.44, .66), (.56, .66), (.5, .82)], (255, 235, 100))
def d_trofeo(d, S):
    el(d, S, (.10, .18, .34, .46), (255, 200, 50), w=lw(S)); el(d, S, (.66, .18, .90, .46), (255, 200, 50)); po(d, S, [(.24, .10), (.76, .10), (.70, .52), (.58, .64), (.42, .64), (.30, .52)], (255, 215, 60))
    rr(d, S, (.44, .62, .56, .76), .01, (255, 190, 40)); rr(d, S, (.28, .76, .72, .90), .03, (120, 80, 200)); po(d, S, estrella_pts(.5, .34, .13), (255, 250, 200), w=lw(S) // 2)
def d_medalla(d, S):
    po(d, S, [(.30, .06), (.46, .06), (.56, .48), (.40, .48)], (255, 80, 100)); po(d, S, [(.70, .06), (.54, .06), (.44, .48), (.60, .48)], (70, 140, 255))
    el(d, S, (.2, .40, .8, .96), (255, 205, 60)); el(d, S, (.28, .48, .72, .88), (255, 225, 110)); po(d, S, estrella_pts(.5, .68, .15), (255, 150, 40), w=lw(S) // 2)
def d_libro(d, S):
    rr(d, S, (.12, .24, .88, .84), .04, (90, 150, 255)); po(d, S, [(.14, .30), (.50, .24), (.50, .78), (.14, .82)], (255, 255, 248)); po(d, S, [(.86, .30), (.50, .24), (.50, .78), (.86, .82)], (245, 245, 235))
    for i in range(4): ln(d, S, [(.20, .40 + i * .09), (.44, .38 + i * .09)], (150, 170, 210), .010); ln(d, S, [(.56, .38 + i * .09), (.80, .40 + i * .09)], (150, 170, 210), .010)
    ln(d, S, [(.5, .24), (.5, .78)], OUT, .012)
def d_laptop(d, S):
    rr(d, S, (.16, .16, .84, .62), .04, (70, 80, 110)); rr(d, S, (.21, .21, .79, .57), .02, (110, 210, 255)); ln(d, S, [(.30, .32), (.52, .32)], (255, 255, 255), .014); ln(d, S, [(.30, .42), (.66, .42)], (255, 255, 255), .014)
    po(d, S, [(.08, .66), (.92, .66), (.98, .80), (.02, .80)], (190, 195, 215)); rr(d, S, (.40, .70, .60, .75), .01, (140, 145, 170), w=lw(S) // 2)
def d_monitor_pc(d, S):
    rr(d, S, (.10, .12, .90, .66), .04, (70, 80, 110)); rr(d, S, (.15, .17, .85, .61), .02, (120, 220, 190)); ln(d, S, [(.22, .28), (.50, .28)], (255, 255, 255), .014); ln(d, S, [(.22, .38), (.70, .38)], (255, 255, 255), .014)
    po(d, S, [(.42, .66), (.58, .66), (.62, .80), (.38, .80)], (150, 155, 180)); rr(d, S, (.28, .80, .72, .86), .02, (130, 135, 160)); rr(d, S, (.12, .88, .66, .97), .02, (225, 228, 240))
    el(d, S, (.74, .87, .88, .98), (235, 235, 245))
def d_mouse(d, S):
    rr(d, S, (.28, .12, .72, .88), .22, (235, 235, 245)); ln(d, S, [(.5, .12), (.5, .44)], OUT, .014); ln(d, S, [(.28, .44), (.72, .44)], OUT, .014); rr(d, S, (.46, .22, .54, .34), .03, (255, 110, 130), w=lw(S) // 2)
def d_candado(d, S):
    ln(d, S, [(.34, .46), (.34, .30), (.42, .18), (.58, .18), (.66, .30), (.66, .46)], OUT, .09); ln(d, S, [(.34, .46), (.34, .30), (.42, .18), (.58, .18), (.66, .30), (.66, .46)], (190, 195, 215), .05)
    rr(d, S, (.2, .44, .8, .90), .07, (255, 200, 50)); el(d, S, (.44, .56, .56, .68), OUT); po(d, S, [(.47, .64), (.53, .64), (.54, .80), (.46, .80)], OUT, w=2)
def d_wifi(d, S):
    for r, c in ((.42, (80, 160, 255)), (.30, (80, 160, 255)), (.18, (80, 160, 255))):
        ln(d, S, [(.5 + r * math.cos(math.radians(a)), .78 - r * math.sin(math.radians(a))) for a in range(40, 141, 5)], OUT, .10); ln(d, S, [(.5 + r * math.cos(math.radians(a)), .78 - r * math.sin(math.radians(a))) for a in range(40, 141, 5)], c, .06)
    el(d, S, (.42, .70, .58, .86), (80, 160, 255))
def d_manzana(d, S):
    el(d, S, (.14, .26, .56, .90), (255, 70, 80)); el(d, S, (.44, .26, .86, .90), (255, 70, 80)); ln(d, S, [(.5, .30), (.5, .14), (.58, .08)], (110, 70, 30), .035); po(d, S, [(.56, .16), (.78, .08), (.72, .26)], (100, 200, 90)); brillo(d, S, (.22, .36, .30, .56), .04)
def d_estrella(d, S): po(d, S, estrella_pts(.5, .54, .44), (255, 215, 60), w=lw(S) + 2); po(d, S, estrella_pts(.5, .54, .24), (255, 240, 150), w=lw(S) // 2)
def d_corazon(d, S):
    pts = [(.5 + .031 * 16 * math.sin(t) ** 3, .46 - .031 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [i * math.pi / 60 for i in range(121)]]
    po(d, S, pts, (255, 90, 130)); brillo(d, S, (.22, .22, .32, .36), .04)
def d_globo_ideas(d, S):
    el(d, S, (.08, .10, .92, .70), (255, 255, 255)); po(d, S, [(.30, .60), (.22, .90), (.50, .66)], (255, 255, 255)); ln(d, S, [(.22, .90), (.50, .66)], OUT, .018); ln(d, S, [(.30, .60), (.22, .90)], OUT, .018)
    el(d, S, (.08, .10, .92, .70), None); ln(d, S, [(.30, .32), (.70, .32)], (150, 150, 190), .03); ln(d, S, [(.30, .46), (.62, .46)], (150, 150, 190), .03)
def d_pizza(d, S):
    el(d, S, (.06, .06, .94, .94), (240, 170, 70)); el(d, S, (.14, .14, .86, .86), (255, 210, 110))
    for a, rr_ in ((20, .26), (90, .22), (160, .27), (230, .24), (300, .25)):
        el(d, S, (.5 + rr_ * math.cos(math.radians(a)) - .06, .5 + rr_ * math.sin(math.radians(a)) - .06, .5 + rr_ * math.cos(math.radians(a)) + .06, .5 + rr_ * math.sin(math.radians(a)) + .06), (230, 70, 70), w=lw(S) // 2)
    for a in range(0, 180, 45): ln(d, S, [(.5 + .44 * math.cos(math.radians(a)), .5 + .44 * math.sin(math.radians(a))), (.5 - .44 * math.cos(math.radians(a)), .5 - .44 * math.sin(math.radians(a)))], OUT, .012)

OBJETOS = {'regla': d_regla, 'lapiz': d_lapiz, 'borrador': d_borrador, 'cuaderno': d_cuaderno, 'calculadora': d_calculadora, 'reloj': d_reloj, 'bombilla': d_bombilla, 'cohete': d_cohete,
           'trofeo': d_trofeo, 'medalla': d_medalla, 'libro': d_libro, 'laptop': d_laptop, 'monitor_pc': d_monitor_pc, 'mouse': d_mouse, 'candado': d_candado, 'wifi': d_wifi,
           'manzana': d_manzana, 'estrella_grande': d_estrella, 'corazon': d_corazon, 'globo_ideas': d_globo_ideas, 'pizza': d_pizza}
DESC = {'regla': 'Regla amarilla para medir', 'lapiz': 'Lápiz amarillo con borrador', 'borrador': 'Borrador rosa y azul', 'cuaderno': 'Cuaderno azul de espiral', 'calculadora': 'Calculadora con pantalla verde',
        'reloj': 'Reloj analógico rojo', 'bombilla': 'Bombilla de idea encendida', 'cohete': 'Cohete rojo despegando', 'trofeo': 'Trofeo dorado de campeón', 'medalla': 'Medalla dorada con estrella y cinta',
        'libro': 'Libro azul abierto', 'laptop': 'Computador portátil con pantalla azul', 'monitor_pc': 'Computador de escritorio con teclado y mouse', 'mouse': 'Mouse de computador', 'candado': 'Candado dorado (seguridad)',
        'wifi': 'Símbolo de wifi azul (internet)', 'manzana': 'Manzana roja con hoja', 'estrella_grande': 'Estrella dorada grande', 'corazon': 'Corazón rojo', 'globo_ideas': 'Globo de texto en blanco', 'pizza': 'Pizza redonda (fracciones)'}
TAGS = {'regla': 'medir,longitud,útiles', 'lapiz': 'escribir,útiles,lápiz', 'borrador': 'borrar,error,útiles', 'cuaderno': 'cuaderno,escribir,tarea,libreta', 'calculadora': 'calcular,operación,números,matemáticas',
        'reloj': 'tiempo,hora,reloj,minutos', 'bombilla': 'idea,truco,descubrir,bombilla', 'cohete': 'lanzar,cohete,espacio,despegar,progreso', 'trofeo': 'premio,ganar,trofeo,campeón,logro', 'medalla': 'premio,medalla,logro,felicitar',
        'libro': 'libro,leer,estudiar,lectura', 'laptop': 'computador,portátil,laptop,informática,tecnología', 'monitor_pc': 'computador,pc,pantalla,teclado,informática', 'mouse': 'mouse,ratón,computador,clic',
        'candado': 'seguridad,candado,contraseña,internet,privado', 'wifi': 'wifi,internet,red,conexión', 'manzana': 'manzana,fruta,contar,reparto', 'estrella_grande': 'estrella,premio,bien', 'corazon': 'corazón,amor,vida',
        'globo_ideas': 'globo,texto,diálogo', 'pizza': 'pizza,fracción,partes,repartir'}
PALABRAS = {'regla': 'regla', 'lapiz': 'lápiz', 'borrador': 'borrador', 'cuaderno': 'cuaderno', 'calculadora': 'calculadora', 'reloj': 'reloj', 'bombilla': 'bombilla', 'cohete': 'cohete', 'trofeo': 'trofeo',
            'medalla': 'medalla', 'libro': 'libro', 'laptop': 'portátil', 'monitor_pc': 'computador', 'mouse': 'mouse', 'candado': 'candado', 'wifi': 'wifi', 'manzana': 'manzana', 'pizza': 'pizza'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--solo'); ap.add_argument('--tam', type=int, default=640); a = ap.parse_args()
    nombres = a.solo.split(',') if a.solo else list(OBJETOS)
    base = os.path.join(RAIZ, 'referencias', DEST); os.makedirs(base, exist_ok=True)
    bp = os.path.join(RAIZ, 'data', 'banco-referencias.json'); data = json.load(open(bp, encoding='utf-8')); items = [i for i in data['items'] if not i['ruta'].startswith(DEST) or i['ruta'].split('/')[-1].split('.')[0] not in nombres]
    pp = os.path.join(RAIZ, 'data', 'palabras-imagen.json'); pal = json.load(open(pp, encoding='utf-8'))
    for n in nombres:
        S = a.tam * 2; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        OBJETOS[n](d, S); im = im.resize((a.tam, a.tam), Image.LANCZOS); bb = im.getbbox(); im = im.crop(bb) if bb else im
        ruta = f'{DEST}{n}.webp'; im.save(os.path.join(RAIZ, 'referencias', ruta), 'WEBP', quality=92, method=4, alpha_quality=100)
        items.append({'id': 'props-' + n, 'ruta': ruta, 'cat': 'objetos-items', 'nivel': 'props', 'nombre': DESC[n], 'desc': DESC[n] + ' (ilustración propia de la skill).', 'tags': sorted(set(TAGS[n].split(',') + ['prop', 'didáctico'])),
                      'w': im.width, 'h': im.height, 'tipo': 'imagen', 'en_paquete': True})
        if n in PALABRAS: pal['palabras'][PALABRAS[n]] = ['assets/' + ruta.split('assets/', 1)[1], .42, .8]
    data['items'] = items; json.dump(data, open(bp, 'w', encoding='utf-8'), ensure_ascii=False); json.dump(pal, open(pp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'✔ {len(nombres)} imágenes en referencias/{DEST} (registradas en el índice y en palabras→imagen)')


if __name__ == '__main__':
    main()
