#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Busca imágenes en el banco de arte de NINJA X (personajes, fondos, decorados, efectos...).

Ejemplos:
  python3 scripts/buscar_referencias.py farol
  python3 scripts/buscar_referencias.py montaña noche --cat fondos-escenario
  python3 scripts/buscar_referencias.py "" --cat enemigos --hoja revision/enemigos.jpg
  python3 scripts/buscar_referencias.py cristal --hoja revision/cristales.jpg --max 24
  python3 scripts/buscar_referencias.py --categorias        # lista de categorías y cuántas hay

--hoja crea una hoja de contacto (JPG) con miniaturas: ÁBRELA y MÍRALA antes de elegir.
"""
import argparse, sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from lib_referencias import cargar_indice, resolver, normalizar


def puntuar(it, toks):
    if not toks:
        return 1
    campos = {
        'nombre': (normalizar(it['nombre']), 5),
        'tags': (normalizar(' '.join(it['tags'])), 4),
        'desc': (normalizar(it['desc']), 2),
        'ruta': (normalizar(it['ruta']), 1),
    }
    total = 0
    for t in toks:
        mejor = 0
        for _, (palabras, peso) in campos.items():
            if t in palabras:
                mejor = max(mejor, peso)
            elif any(p.startswith(t) or (len(t) > 3 and t in p) for p in palabras):
                mejor = max(mejor, peso * 0.6)
        if mejor == 0:
            return 0  # todas las palabras deben aparecer
        total += mejor
    return total


def hoja_contacto(res, salida, cols=6, celda=220):
    from PIL import Image, ImageDraw
    filas = (len(res) + cols - 1) // cols
    hoja = Image.new('RGB', (cols * celda, filas * (celda + 34)), (36, 30, 62))
    d = ImageDraw.Draw(hoja)
    for i, it in enumerate(res):
        arch = it['archivos'][0] if it.get('archivos') else it['ruta']
        p = resolver(arch)
        x, y = (i % cols) * celda, (i // cols) * (celda + 34)
        if p:
            try:
                im = Image.open(p).convert('RGBA')
                im.thumbnail((celda - 10, celda - 10))
                hoja.paste(im, (x + 5 + (celda - 10 - im.width) // 2, y + 5 + (celda - 10 - im.height) // 2), im)
            except Exception:
                pass
        d.text((x + 4, y + celda), f"{i+1}. {it['nombre'][:30]}", fill=(255, 220, 90))
        d.text((x + 4, y + celda + 14), os.path.basename(it['ruta'])[:34], fill=(190, 190, 220))
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    hoja.save(salida, quality=88)
    return salida


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('palabras', nargs='*')
    ap.add_argument('--cat')
    ap.add_argument('--nivel')
    ap.add_argument('--solo-paquete', action='store_true', help='solo imágenes que ya viajan dentro de la skill')
    ap.add_argument('--max', type=int, default=20)
    ap.add_argument('--hoja', help='ruta de salida .jpg con miniaturas')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--categorias', action='store_true')
    a = ap.parse_args()
    items = cargar_indice()
    if a.categorias:
        from collections import Counter
        for k, v in Counter(i['cat'] for i in items).most_common():
            print(f'{k:24s} {v}')
        return
    toks = normalizar(' '.join(a.palabras))
    res = []
    for it in items:
        if a.cat and it['cat'] != a.cat:
            continue
        if a.nivel and it['nivel'] != a.nivel:
            continue
        if a.solo_paquete and not it['en_paquete']:
            continue
        s = puntuar(it, toks)
        if s:
            res.append((s, it))
    res.sort(key=lambda x: -x[0])
    res = [r[1] for r in res[:a.max]]
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1)); return
    for i, it in enumerate(res, 1):
        ser = f" · serie de {it['cuadros']} cuadros" if it.get('cuadros') else ''
        pq = '' if it['en_paquete'] else '  [solo en el repo: ejecuta sincronizar_repo.py]'
        print(f"{i:2d}. {it['ruta']}\n    {it['nombre']} ({it['w']}x{it['h']}{ser}) [{it['cat']}/{it['nivel']}]{pq}\n    {it['desc'][:150]}")
    if not res:
        print('Sin resultados. Prueba con menos palabras, sinónimos, o --categorias.')
    if a.hoja and res:
        print('Hoja de contacto:', hoja_contacto(res, a.hoja))


if __name__ == '__main__':
    main()
