# -*- coding: utf-8 -*-
"""Utilidades comunes: encontrar imágenes del banco de arte NINJA X y leer anclas de personajes.

Orden de búsqueda de una ruta del repo (ej. 'assets/characters/sakura/run_00.png'):
  1) carpeta indicada en la variable de entorno NINJAX_REPO
  2) repo clonado por sincronizar_repo.py  -> <skill>/referencias_repo/Luis
  3) paquete incluido en la skill          -> <skill>/referencias   (webp comprimido)
Siempre prueba la extensión pedida, .png y .webp.
"""
import os, json, re

RAIZ_SKILL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def raices():
    """Carpetas donde buscar imágenes `assets/...` (en este orden, la primera que tenga el archivo gana)."""
    r = []
    env = os.environ.get('NINJAX_REPO')
    if env:
        r.append(env)
    r.append(os.path.join(os.getcwd(), 'assets_propios'))   # tu arte nuevo del proyecto (rutas assets/...)
    r.append(os.path.join(RAIZ_SKILL, 'referencias_repo', 'Luis'))   # repo clonado: calidad original
    r.append(os.path.join(RAIZ_SKILL, 'referencias'))               # paquete incluido en la skill (webp)
    r.append(RAIZ_SKILL)                                            # por si alguien dejó assets/ en la raíz de la skill
    return [x for x in r if os.path.isdir(x)]


def _variantes(ruta):
    """La misma imagen puede estar con o sin la carpeta 'environment/' (dos organizaciones del repo)."""
    v = [ruta]
    if '/environment/' in ruta: v.append(ruta.replace('/environment/', '/', 1))
    elif ruta.startswith('assets/') and not ruta.startswith('assets/environment/'):
        v.append('assets/environment/' + ruta[len('assets/'):])
    return v


def resolver(ruta):
    """Devuelve la ruta real en disco de una ruta del repo, o None."""
    if os.path.isabs(ruta) and os.path.exists(ruta): return ruta
    if os.path.exists(ruta) and not ruta.startswith('assets/'): return ruta   # archivo suelto del proyecto
    ruta = ruta.replace('\\', '/').lstrip('/')
    for var in _variantes(ruta):
        base, ext = os.path.splitext(var)
        exts = [ext] + [e for e in ('.png', '.webp') if e != ext]
        for raiz in raices():
            for e in exts:
                p = os.path.join(raiz, base + e)
                if os.path.exists(p):
                    return p
    return None


def cargar_indice():
    with open(os.path.join(RAIZ_SKILL, 'data', 'banco-referencias.json'), encoding='utf-8') as f:
        return json.load(f)['items']


def leer_manifest(personaje):
    """Lee referencias/assets/characters/<personaje>/manifest.js -> dict {anim: [ {file,ax,ay,w,h} ]}"""
    for raiz in raices():
        p = os.path.join(raiz, 'assets', 'characters', personaje, 'manifest.js')
        if os.path.exists(p):
            t = open(p, encoding='utf-8').read()
            try:
                return json.loads(t[t.index('{'):t.rindex('}') + 1])
            except Exception:
                return {}
    return {}


def normalizar(txt):
    import unicodedata
    t = unicodedata.normalize('NFD', txt.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ ]+', ' ', t).split()
