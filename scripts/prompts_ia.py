# -*- coding: utf-8 -*-
"""GENERADOR DE PROMPTS para tus imágenes y clips de IA (Gemini/Imagen, Midjourney, Kling, Higgsfield, Veo, Sora…) + importador de tomas.

El flujo de los videos de referencia: 1) hoja de personaje 2) hoja de lugares SIN personajes 3) una imagen por toma 4) un clip por toma
(con movimiento de cámara) 5) el montaje (voz, música, subtítulos, color) lo hace el skill.

  python3 scripts/prompts_ia.py --storyboard sb.json [--tiempos t.json] --estilo estilo.json --salida prompts_ia/
      → prompts_ia/00_LEEME.md · 01_hoja_personaje.md · 02_hoja_lugares.md · 03_tomas.md · tomas.json  (+ carpeta tomas/ vacía con los nombres que debes usar)
  python3 scripts/prompts_ia.py --storyboard sb.json --importar tomas/ --salida sb_con_tomas.json
      → por cada tomas/toma_07.png|.jpg|.mp4 que exista, la escena 7 recibe esa toma como fondo (imagen con paralaje, o clip) bajo sus gráficos.

estilo.json (todo opcional):
  {"personaje":"muñeco de palitos de cabeza redonda y blanca, contorno negro grueso, camiseta azul, gafas redondas",
   "estilo":"ilustración 2D estilo caricatura limpia, colores vivos, luz cálida", "lugares":["salón de clases luminoso","patio de colegio"],
   "negativo":"sin texto, sin letras, sin marcas de agua, sin personas reales", "formato":"9:16 vertical"}
"""
import argparse, json, os, sys

PLANO_TXT = {
    'general':      ('plano general abierto', 'se ve todo el escenario y el personaje pequeño en el encuadre'),
    'medio':        ('plano medio', 'personaje de cintura para arriba con el objeto importante a su lado'),
    'primer_plano': ('primer plano', 'la cara del personaje llena el encuadre, expresión clara'),
    'detalle':      ('plano detalle / inserto', 'el objeto o la cifra importante llena la pantalla, fondo desenfocado'),
}
MOV_TXT = {
    'empuje': 'la cámara avanza despacio hacia el sujeto (dolly in suave)', 'retirada': 'la cámara se aleja despacio (dolly out)',
    'paneo_izq': 'paneo lento hacia la izquierda', 'paneo_der': 'paneo lento hacia la derecha',
    'mano': 'cámara en mano muy sutil, respiración leve', 'deriva': 'cámara casi quieta con deriva muy lenta',
}
LUZ_TXT = {
    'gancho': 'luz de misterio, violeta y azul, contraste suave', 'explica': 'luz cálida de día, clara y amable', 'reto': 'luz tensa, más oscura, foco sobre el sujeto',
    'giro': 'luz dorada brillante, momento de descubrimiento', 'celebra': 'luz dorada alegre, ambiente festivo', 'calma': 'luz dorada suave de tarde', 'cierre': 'luz de atardecer cálida',
}
EXPR_TXT = {'gancho': 'curiosidad', 'explica': 'amable y atento', 'reto': 'pensativo, concentrado', 'giro': 'sorpresa y alegría', 'celebra': 'muy feliz', 'calma': 'tranquilo y satisfecho', 'cierre': 'sonriente'}
EXPRESIONES = ['neutral', 'feliz', 'triste', 'enojado', 'sorprendido', 'pensando', 'orgulloso (sonrisa de lado)', 'cansado']


def hojas(est):
    pj = est.get('personaje', 'personaje de palitos: cabeza redonda blanca, contorno negro grueso, cuerpo sencillo, ropa de un solo color')
    sty = est.get('estilo', 'ilustración 2D limpia, colores vivos y planos, contorno negro'); neg = est.get('negativo', 'sin texto, sin letras, sin marcas de agua, sin personas reales'); fmt = est.get('formato', '9:16 vertical')
    h1 = f"""# 1 · Hoja de personaje (genérala PRIMERO y guarda la imagen: es tu «ancla» de coherencia)

**Prompt de imagen ({fmt} o 16:9):**
> Hoja de personaje (character sheet) de {pj}. {sty}. Tres vistas en fila sobre fondo liso claro: de frente, de perfil y de espalda, misma altura.
> Debajo, una fila de 8 expresiones de la cara: {', '.join(EXPRESIONES)}. Proporciones idénticas en todas las vistas. {neg}.

**Reglas:** sube esta imagen como REFERENCIA en cada generación posterior («usa este mismo personaje»). Si la herramienta tiene «character reference» o «ingredients», actívalo.
**Para esta skill:** el personaje de palitos que dibuja el motor (`palitos`) ya es coherente por sí mismo; usa la hoja solo si vas a generar tomas con IA.
"""
    lug = est.get('lugares', ['salón de clases luminoso', 'patio del colegio al atardecer', 'escritorio con cuaderno y lámpara'])
    h2 = "# 2 · Hoja de lugares (SIN personajes)\n\nGenera cada lugar vacío, para poder colocar al personaje después.\n\n" + ''.join(
        f"**Lugar {i + 1}: {l}**\n> Escenario de {l}, vista amplia y despejada, SIN personajes ni personas. {sty}. Varias partes del lugar vistas desde ángulos distintos (amplio, esquina, detalle de un objeto). {neg}. {fmt}.\n\n"
        for i, l in enumerate(lug))
    return h1, h2


def tomas(sb, est):
    sty = est.get('estilo', 'ilustración 2D limpia, colores vivos'); neg = est.get('negativo', 'sin texto, sin letras'); fmt = est.get('formato', '9:16 vertical')
    pj = est.get('personaje', 'el personaje de la hoja de personaje')
    md = ['# 3 · Tomas (una imagen y un clip por escena)\n', f'Guarda las imágenes como `tomas/toma_01.png`, `toma_02.png`… y los clips como `toma_01.mp4`… (el número = la escena). Formato {fmt}, clips de 4–6 s. {neg}.\n']
    datos = []
    for i, e in enumerate(sb['escenas'], 1):
        pl = e.get('plano', 'medio'); mv = e.get('movimiento', 'empuje'); mom = e.get('momento', 'explica'); d = round(e.get('_fin', 0) - e.get('_ini', 0), 1) if '_ini' in e else e.get('dur', 4)
        pn, pd = PLANO_TXT.get(pl, PLANO_TXT['medio']); texto = e.get('texto', '').strip()
        img = f'{pn}: {pd}. {pj}, expresión {EXPR_TXT.get(mom, "amable")}. Idea de la escena (solo contexto, NO escribas esta frase en la imagen): «{texto}». {LUZ_TXT.get(mom, "luz cálida")}. {sty}. {neg}. {fmt}.'
        vid = f'Anima la imagen {d if d else 4} s: {MOV_TXT.get(mv, "cámara suave")}. Movimiento natural del personaje (parpadeo, respiración, un gesto). {LUZ_TXT.get(mom, "")}. Sin cambios bruscos, sin texto en pantalla.'
        md.append(f'## Escena {i} · {pn} · {mv} · luz «{mom}»\n_Texto:_ {texto}\n\n**Imagen** → `tomas/toma_{i:02d}.png`\n> {img}\n\n**Clip** → `tomas/toma_{i:02d}.mp4`\n> {vid}\n')
        datos.append(dict(escena=i, plano=pl, movimiento=mv, momento=mom, duracion=d, prompt_imagen=img, prompt_clip=vid, archivo_imagen=f'tomas/toma_{i:02d}.png', archivo_clip=f'tomas/toma_{i:02d}.mp4'))
    return '\n'.join(md), datos


def leeme(n):
    return f"""# Prompts para IA · cómo usarlos

1. **Hoja de personaje** (`01_hoja_personaje.md`) → genera la imagen, guárdala y úsala como referencia en todo lo demás.
2. **Hoja de lugares** (`02_hoja_lugares.md`) → fondos sin personajes.
3. **Tomas** (`03_tomas.md`) → {n} escenas: una imagen por escena y, si tu herramienta anima, un clip. Nómbralas `tomas/toma_NN.png|mp4`.
4. **Montaje**: `python3 scripts/prompts_ia.py --storyboard sb.json --importar tomas/ --salida sb_con_tomas.json` mete cada toma bajo los gráficos de su escena
   (imagen → paralaje suave; clip → fondo en bucle). Luego director.py, luz_escena.py y render_short.py como siempre.
Consejos: sin texto dentro de la imagen (los textos los pone la skill), misma paleta en todas, y revisa los derechos de uso y la política de contenido sintético de la plataforma (references/07-politica-youtube.md).
"""


def importar(sb, carpeta):
    n = 0
    for i, e in enumerate(sb['escenas'], 1):
        base = os.path.join(carpeta, f'toma_{i:02d}')
        ruta = next((base + x for x in ('.mp4', '.mov', '.webm', '.png', '.jpg', '.jpeg', '.webp') if os.path.exists(base + x)), None)
        if not ruta: continue
        e['capas'] = [c for c in e.get('capas', []) if not c.get('_toma')]
        if ruta.endswith(('.mp4', '.mov', '.webm')): capa = dict(tipo='clip', ruta=ruta.replace('\\', '/'), ajuste='cubrir', bucle=True, marco=False, entrada=False, _toma=True)
        else: capa = dict(tipo='imagen', ruta=ruta.replace('\\', '/'), ancho=1.22, x=.5, y=.5, ancla='centro', parallax=.2, _toma=True)
        e['capas'].insert(0, capa); n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description='Prompts para IA + importar tomas generadas.')
    ap.add_argument('--storyboard', '-s', required=True); ap.add_argument('--tiempos', '-t'); ap.add_argument('--estilo'); ap.add_argument('--salida', '-o', default='prompts_ia')
    ap.add_argument('--importar', metavar='CARPETA')
    a = ap.parse_args(); sb = json.load(open(a.storyboard, encoding='utf-8'))
    if a.importar:
        n = importar(sb, a.importar); out = a.salida if a.salida.endswith('.json') else 'sb_con_tomas.json'
        json.dump(sb, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(f'✔ {n} tomas importadas →', out); return
    est = json.load(open(a.estilo, encoding='utf-8')) if a.estilo else {}
    if a.tiempos:
        pal = json.load(open(a.tiempos, encoding='utf-8'))['palabras']; i = 0; ant = sb.get('anticipo', .06); ini = []
        for e in sb['escenas']: ini.append(0.0 if i == 0 else max(0.0, pal[min(i, len(pal) - 1)]['ini'] - ant)); i += len(e['texto'].split())
        tot = pal[-1]['fin'] + sb.get('cola', .9)
        for k, e in enumerate(sb['escenas']): e['_ini'] = ini[k]; e['_fin'] = ini[k + 1] if k + 1 < len(ini) else tot
    os.makedirs(a.salida, exist_ok=True); os.makedirs(os.path.join(a.salida, 'tomas'), exist_ok=True)
    h1, h2 = hojas(est); md, datos = tomas(sb, est)
    for nom, txt in (('00_LEEME.md', leeme(len(sb['escenas']))), ('01_hoja_personaje.md', h1), ('02_hoja_lugares.md', h2), ('03_tomas.md', md)):
        open(os.path.join(a.salida, nom), 'w', encoding='utf-8').write(txt)
    json.dump(datos, open(os.path.join(a.salida, 'tomas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'✔ {len(datos)} tomas + hojas → {a.salida}/')


if __name__ == '__main__':
    main()
