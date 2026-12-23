# -*- coding: utf-8 -*-
"""GUION DE LUZ Y COLOR por escena: cada momento emocional tiene su atmósfera (como en los videos de referencia: luz cálida de lámpara
contra azul de noche, foco sobre el héroe en el vacío, gris de tormenta…).

Capas (se registran desde nivel_a.py):
  foco_luz      {"tipo":"foco_luz","x":.5,"y":.5,"radio":.5,"color":"#ffe9a8","intensidad":.5,"oscuro":.55,"pulso":.04}
                foco de luz sobre el sujeto y el resto se oscurece (aísla al personaje, tipo «reflector»)
  luz_ambiente  {"tipo":"luz_ambiente","preset":"noche_azul","opacidad":.35}      lavado de color con degradado (+ brillo de lámpara opcional)
                presets: dia_calido · atardecer · noche_azul · tension · calma_dorada · misterio · eureka · tormenta · neutro

Asignador (CLI):
  python3 scripts/luz_escena.py --storyboard sb.json --arco leccion --salida sb_luz.json
  arcos: leccion (gancho → explica → reto → celebra) · descubrimiento · problema_solucion
  Cada escena puede forzar su momento con  "momento": "gancho|explica|reto|giro|celebra|calma|cierre".
"""
import argparse, json, math, os, sys
import numpy as np
from PIL import Image
from edicion_pro import _hex, componer, _activo

PRESETS_LUZ = {   # arriba, abajo, lámpara (esquina), look de color del motor, fuerza del look
    'dia_calido':   dict(top='#ffe9b0', bot='#ffb870', lamp=None, look='calido', fuerza=.55, op=.20),
    'atardecer':    dict(top='#ff9a5a', bot='#6a3a8a', lamp=None, look='calido', fuerza=.7, op=.28),
    'noche_azul':   dict(top='#0a1a4a', bot='#2a2a7a', lamp='#ffcf70', look='frio', fuerza=.7, op=.38),
    'tension':      dict(top='#3a0a1a', bot='#8a1a2a', lamp=None, look='noir', fuerza=.35, op=.34),
    'calma_dorada': dict(top='#ffe6a0', bot='#f3b560', lamp=None, look='sueno', fuerza=.5, op=.18),
    'misterio':     dict(top='#2a0a4a', bot='#0a2a5a', lamp='#8a6aff', look='cine', fuerza=.8, op=.34),
    'eureka':       dict(top='#fff6c0', bot='#ffd060', lamp='#fff2a0', look='brillante', fuerza=.6, op=.26),
    'tormenta':     dict(top='#2a3340', bot='#556070', lamp=None, look='noir', fuerza=.5, op=.30),
    'neutro':       dict(top='#ffffff', bot='#ffffff', lamp=None, look='cine', fuerza=.25, op=.0),
}

MOMENTOS = {   # momento emocional → preset de luz, foco (opcional), énfasis
    'gancho':  dict(luz='misterio', foco=False),
    'explica': dict(luz='dia_calido', foco=False),
    'reto':    dict(luz='tension', foco=True),
    'giro':    dict(luz='eureka', foco=True),
    'celebra': dict(luz='eureka', foco=False),
    'calma':   dict(luz='calma_dorada', foco=False),
    'cierre':  dict(luz='atardecer', foco=False),
}

ARCOS = {   # (fracción del video donde EMPIEZA, momento)
    'leccion':          [(0.0, 'gancho'), (.14, 'explica'), (.72, 'reto'), (.86, 'celebra'), (.94, 'cierre')],
    'descubrimiento':   [(0.0, 'gancho'), (.2, 'explica'), (.6, 'giro'), (.8, 'calma'), (.92, 'cierre')],
    'problema_solucion': [(0.0, 'reto'), (.25, 'explica'), (.65, 'giro'), (.85, 'celebra')],
}


def _degradado(w, h, c0, c1):
    a = np.array(_hex(c0), np.float32); b = np.array(_hex(c1), np.float32)
    v = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    return (a * (1 - v) + b * v).repeat(w, axis=1)


def capa_luz_ambiente(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    p = {**PRESETS_LUZ.get(c.get('preset', 'neutro'), PRESETS_LUZ['neutro']), **{k: v for k, v in c.items() if k in ('top', 'bot', 'lamp')}}
    op = c.get('opacidad', p['op'])
    if op <= 0: return
    W, H = R.W, R.H; s = 6; w, h = max(2, W // s), max(2, H // s)
    arr = _degradado(w, h, p['top'], p['bot'])
    if p.get('lamp'):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); cx, cy = (c.get('lamp_x', .12)) * w, (c.get('lamp_y', .28)) * h
        d = np.sqrt(((xx - cx) / w) ** 2 + ((yy - cy) / h) ** 2); br = np.clip(1 - d / .55, 0, 1) ** 2 * (.85 + .15 * math.sin(t * 5.3))
        lam = np.array(_hex(p['lamp']), np.float32); arr = arr * (1 - br[..., None] * .8) + lam * br[..., None] * .8
    al = np.full((h, w, 1), 255 * op, np.float32)
    ov = Image.fromarray(np.concatenate([arr, al], axis=2).clip(0, 255).astype(np.uint8), 'RGBA').resize((W, H), Image.BILINEAR)
    componer(L, ov)


def capa_foco_luz(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok: return
    W, H = R.W, R.H; s = 6; w, h = max(2, W // s), max(2, H // s)
    cx, cy = c.get('x', .5) * w, c.get('y', .5) * h; rad = c.get('radio', .5) * w
    rad *= 1 + c.get('pulso', .03) * math.sin(t * 2.2)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * .8) ** 2) / rad
    luz = np.clip(1 - d, 0, 1) ** 1.5
    col = np.array(_hex(c.get('color', '#ffe9a8')), np.float32); inten = c.get('intensidad', .5); osc = c.get('oscuro', .5)
    u = min(1.0, (t - ini) / .6)   # entra suave
    rgb = np.zeros((h, w, 3), np.float32) + col
    a_luz = luz * inten * 255 * u
    a_osc = np.clip(1 - luz * 1.25, 0, 1) ** 1.2 * osc * 255 * u
    # oscuro primero (negro azulado), luz encima
    osc_rgb = np.zeros((h, w, 3), np.float32) + np.array([6, 8, 20], np.float32)
    ov0 = Image.fromarray(np.concatenate([osc_rgb, a_osc[..., None]], axis=2).clip(0, 255).astype(np.uint8), 'RGBA').resize((W, H), Image.BILINEAR)
    ov1 = Image.fromarray(np.concatenate([rgb, a_luz[..., None]], axis=2).clip(0, 255).astype(np.uint8), 'RGBA').resize((W, H), Image.BILINEAR)
    componer(L, ov0); componer(L, ov1)


CAPAS = {'luz_ambiente': capa_luz_ambiente, 'foco_luz': capa_foco_luz}


# ───────────────────────── asignador de momentos ─────────────────────────
FONDOS = ('imagen', 'niebla', 'suelo', 'aula', 'ambiente', 'rayos', 'estrellas', 'mundo3d')


def _momento_de(i, n, ini_frac, arco, e):
    if e.get('momento'): return e['momento']
    if any(c.get('tipo') in ('confeti', 'cierre') for c in e.get('capas', [])): return 'celebra' if i < n - 1 else 'cierre'
    m = arco[0][1]
    for f, mom in arco:
        if ini_frac >= f - 1e-6: m = mom
    return m


def _sujeto(e):
    """Punto (x,y) donde conviene poner el foco: la capa de contenido o el personaje."""
    for c in e.get('capas', []):
        if c.get('tipo') in ('operacion', 'matriz', 'fraccion', 'recta', 'tarjeta', 'quiz', 'pizarra', 'contador'):
            return c.get('x', .5), c.get('y', .4)
    for c in e.get('capas', []):
        if c.get('tipo') in ('palitos', 'pose', 'personaje'): return c.get('x', .5), c.get('y', .9) - c.get('altura', .3) * .6
    return .5, .45


def asignar_luz(sb, arco='leccion', rango_fuerza=1.0, quitar_previas=True):
    esc = sb['escenas']; n = len(esc)
    dur = [max(.1, (e.get('_fin', 0) - e.get('_ini', 0)) or len(e.get('texto', '').split()) * .38) for e in esc]
    tot = sum(dur); acum = 0; informe = []
    plan = ARCOS.get(arco, ARCOS['leccion'])
    for i, e in enumerate(esc):
        mom = _momento_de(i, n, acum / tot, plan, e); acum += dur[i]
        cfg = MOMENTOS.get(mom, MOMENTOS['explica']); pr = PRESETS_LUZ[cfg['luz']]
        if quitar_previas: e['capas'] = [c for c in e.get('capas', []) if c.get('tipo') not in ('luz_ambiente', 'foco_luz')]
        e['momento'] = mom
        e['look'] = {**e.get('look', {}), 'preset': pr['look'], 'fuerza': round(pr['fuerza'] * rango_fuerza, 2)}
        # la luz va justo DESPUÉS del fondo y ANTES de personajes y gráficos: ilumina el escenario sin teñir textos ni caras
        k = 0
        while k < len(e['capas']) and e['capas'][k].get('tipo') in FONDOS: k += 1
        m3 = [c for c in e['capas'] if c.get('tipo') == 'mundo3d']
        if m3:      # el fondo 3D se ilumina de verdad (lámparas, sol, niebla): no hace falta lavado de color 2D
            m3[0]['luz'] = cfg['luz']; informe.append((i + 1, mom, cfg['luz'] + ' (3D)', False)); continue
        nuevas = [dict(tipo='luz_ambiente', preset=cfg['luz'])]
        if cfg['foco']:
            x, y = _sujeto(e); nuevas.append(dict(tipo='foco_luz', x=x, y=y, radio=.55, intensidad=.30, oscuro=.38, color=pr['top']))
        e['capas'][k:k] = nuevas
        informe.append((i + 1, mom, cfg['luz'], bool(cfg['foco'])))
    return informe


def main():
    ap = argparse.ArgumentParser(description='Asigna el guion de luz y color por escena.')
    ap.add_argument('--storyboard', '-s', required=True); ap.add_argument('--tiempos', '-t'); ap.add_argument('--arco', default='leccion', choices=sorted(ARCOS))
    ap.add_argument('--fuerza', type=float, default=1.0); ap.add_argument('--salida', '-o')
    a = ap.parse_args()
    sb = json.load(open(a.storyboard, encoding='utf-8'))
    if a.tiempos:
        pal = json.load(open(a.tiempos, encoding='utf-8'))['palabras']; i = 0
        for e in sb['escenas']:
            k = len(e['texto'].split()); e['_ini'] = pal[i]['ini']; e['_fin'] = pal[min(i + k, len(pal)) - 1]['fin']; i += k
    inf = asignar_luz(sb, a.arco, a.fuerza)
    for e in sb['escenas']: e.pop('_ini', None); e.pop('_fin', None)
    for i, m, l, f in inf: print(f'  escena {i:>2}: {m:<8} → luz «{l}»' + ('  + foco' if f else ''))
    out = a.salida or a.storyboard.replace('.json', '_luz.json')
    json.dump(sb, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('✔', out)


if __name__ == '__main__':
    main()
