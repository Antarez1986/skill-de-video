# -*- coding: utf-8 -*-
"""Presentadora animada: capas «pose» y «cara» (con sincronización de labios) para render_short.py. Ver references/21.

  {"tipo":"pose","personaje":"sakura","secuencia":[{"t":0,"pose":"saludar"},{"t":1.4,"pose":"explicar"}],"x":.5,"y":.93,"altura":.5}
      Poses de cuerpo entero (data/poses-heroes.json). "pose" = id completo, parte final del id o una ETIQUETA (explicar, señalar, pensar, idea, celebrar…).
      Se mueve sola: balanceo suave, respiración y rebote al cambiar de gesto ("balanceo": 0 la deja quieta, 2 más marcada).
  {"tipo":"cara","personaje":"sakura","emocion":"neutral","habla":true,"x":.5,"y":.98,"altura":.62}
      Primer plano del rostro. Con "habla": la boca se abre y cierra según la VOZ (volumen del voz.wav; sin voz usa los tiempos de palabras).
      "emocion": neutral · feliz · sorpresa · enojo · triste · llorar · miedo · pensar · duda · guiño · serena · vergüenza · celebrar · seria · señalar
"""
import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib_referencias import RAIZ_SKILL

_CAT = None
SR_ENV = 100        # muestras de envolvente por segundo


def catalogo():
    global _CAT
    if _CAT is None:
        with open(os.path.join(RAIZ_SKILL, 'data', 'poses-heroes.json'), encoding='utf-8') as f: _CAT = json.load(f)['personajes']
    return _CAT


def elegir(personaje, clave, semilla=0, caras=False):
    P = catalogo().get(personaje)
    if not P: raise FileNotFoundError(f'Personaje sin poses: {personaje}. Disponibles: {", ".join(catalogo())}')
    pool = P['caras'] if caras else P['poses']
    if clave in pool: return pool[clave]['ruta']
    if clave.startswith('assets/'): return clave
    cand = [v for k, v in pool.items() if k.endswith('.' + clave)] or [v for v in pool.values() if clave in v['tags']]
    if not cand: raise FileNotFoundError(f'No hay pose «{clave}» para {personaje}. Etiquetas: buscar_referencias.py "{clave}" --cat personajes')
    # prefiere poses de las hojas "frente" (comunicación / presentadora) y varía con la semilla
    pref = [v for v in cand if v['hoja'] in ('comunicacion', 'presentadora', 'katanas', 'poses')] or cand
    return pref[semilla % len(pref)]['ruta']


# ───────────────────────── voz → nivel de boca ─────────────────────────
def cargar_envolvente(ruta):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True)
    x = np.abs(np.frombuffer(r.stdout, dtype=np.float32))
    if len(x) < 400: return None
    n = len(x) // 160; e = x[:n * 160].reshape(n, 160).mean(1)
    e = np.convolve(e, np.hanning(5) / np.hanning(5).sum(), 'same')
    ref = np.percentile(e, 92) or 1e-6
    return np.clip(e / ref, 0, 1.2)


def nivel(R, t_abs):
    env = getattr(R, 'env', None)
    if env is not None:
        i = int(t_abs * SR_ENV)
        return float(min(1.0, env[i])) if 0 <= i < len(env) else 0.0
    pal = ((getattr(R, 'tiempos', None) or {}).get('palabras')) or []
    for p in pal:   # sin voz: abre y cierra dentro de cada palabra
        if p['ini'] <= t_abs <= p['fin']: return .35 + .6 * abs(math.sin((t_abs - p['ini']) * 17))
    return 0.0


# ───────────────────────── dibujo ─────────────────────────
_BORDES = {}; _RECORTES = {}


def _con_borde(im, color):
    """Imagen con borde tipo sticker, calculada UNA vez por imagen y color (el filtro es lento)."""
    k = (id(im), color)
    if k not in _BORDES:
        g = max(3, int(im.height * .013)); al = im.getchannel('A').filter(ImageFilter.MaxFilter(2 * g + 1))
        ob = Image.new('RGBA', im.size, color + (255,)); ob.putalpha(al.point(lambda v: min(255, v * 2))); ob.alpha_composite(im)
        _BORDES[k] = (ob, im)          # guarda im para que su id no se reutilice
    return _BORDES[k][0]


def _pegar(R, L, im, cx, base_y, altura_px, rot=0.0, squash=1.0, pop=1.0, espejo=False, sombra=True, opac=1.0, contorno=True):
    if contorno:
        im = _con_borde(im, tuple(int(contorno.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(contorno, str) else (255, 255, 255))
    h = max(2, int(altura_px * pop * squash)); w = max(2, int(im.width * h / im.height * pop / squash))
    s = im.resize((w, h), Image.BILINEAR if h < im.height else Image.LANCZOS)
    if espejo: s = s.transpose(Image.FLIP_LEFT_RIGHT)
    if sombra:
        d = ImageDraw.Draw(L); d.ellipse((cx - w * .38, base_y - h * .025, cx + w * .38, base_y + h * .035), fill=(0, 0, 0, 80))
    if abs(rot) > .02:
        pad = int(max(w, h) * .3); tmp = Image.new('RGBA', (w + 2 * pad, h + pad), (0, 0, 0, 0)); tmp.paste(s, (pad, pad), s)
        s = tmp.rotate(rot, center=(tmp.width / 2, tmp.height - 1), resample=Image.BILINEAR)
        L.paste(s, (int(cx - s.width / 2), int(base_y - s.height)), s)
    else:
        if opac < 1: s.putalpha(s.getchannel('A').point(lambda v: int(v * opac)))
        L.paste(s, (int(cx - w / 2), int(base_y - h)), s)


def _valor(v, t, dur, d):
    if isinstance(v, (list, tuple)): return v[0] + (v[1] - v[0]) * min(1, max(0, t / max(dur, 1e-6)))
    return d if v is None else v


def pose(R, L, c, t, dur):
    seq = c.get('secuencia') or [{'t': 0, 'pose': c.get('pose', 'neutral')}]
    seq = sorted(seq, key=lambda s: s['t']); idx = 0
    for k, s in enumerate(seq):
        if s['t'] <= t: idx = k
    act = seq[idx]
    ruta = elegir(c.get('personaje', 'sakura'), act['pose'], c.get('semilla', 0) + idx)
    im = R.img(ruta)
    ta = getattr(R, '_t_abs', t); amp = c.get('balanceo', 1.0)
    rot = amp * 1.3 * math.sin(2 * math.pi * .42 * ta); sq = 1 + amp * .011 * math.sin(2 * math.pi * .85 * ta)
    u = (t - act['t']) / .20; pop = 1 + .07 * (1 - u) ** 2 if 0 <= u < 1 else 1.0
    x = _valor(c.get('x'), t, dur, .5)
    ent = c.get('entrada')                                   # "izquierda" | "derecha": entra deslizando
    if ent and t < .4: x += (-1 if ent == 'izquierda' else 1) * (1 - t / .4) ** 2 * .5
    y = _valor(c.get('y'), t, dur, .93) * R.H - amp * abs(math.sin(2 * math.pi * .42 * ta)) * .004 * R.H
    _pegar(R, L, im, x * R.W, y, c.get('altura', .5) * R.H, rot, sq, pop, c.get('espejo', False), c.get('sombra', True), contorno=c.get('contorno', True))


VISEMAS = {'cerrada': 'boca_cerrada_sonrisa', 'pequena': 'boca_o_pequena', 'media': 'habla_media_a', 'grande': 'habla_amplia_a'}
EMOCION = {'neutral': 'boca_cerrada_sonrisa', 'feliz': 'risa_puno', 'sorpresa': 'sorpresa_marcas', 'enojo': 'enojada_simbolo', 'triste': 'triste_lagrima',
           'llorar': 'llorando_fuerte', 'miedo': 'asustada', 'pensar': 'pensando_pregunta', 'duda': 'duda_boca_pequena', 'guiño': 'guino',
           'guino': 'guino', 'serena': 'ojos_cerrados_serena', 'vergüenza': 'ruborizada', 'verguenza': 'ruborizada', 'celebrar': 'si_puno',
           'seria': 'seria_ceno', 'señalar': 'senala_dedo', 'estrellas': 'contenta_estrellas'}


def _cara_ruta(pers, slug):
    for k, v in catalogo()[pers]['caras'].items():
        if k.endswith('.' + slug): return v['ruta']
    raise FileNotFoundError(f'cara {slug}')


def cara(R, L, c, t, dur):
    pers = c.get('personaje', 'sakura'); ta = getattr(R, '_t_abs', t)
    emo = (c.get('emocion') or 'neutral'); habla = c.get('habla', True)
    nv = nivel(R, ta) if habla else 0.0
    P = catalogo().get(pers, {})
    if P.get('caras'):
        if habla and emo in ('neutral', 'habla'):
            clase = 'cerrada' if nv < .12 else 'pequena' if nv < .32 else 'media' if nv < .62 else 'grande'
            ruta = _cara_ruta(pers, VISEMAS[clase])
        elif habla and emo == 'feliz' and nv > .12: ruta = _cara_ruta(pers, 'feliz_mano' if nv < .5 else 'risa_puno')
        else: ruta = _cara_ruta(pers, EMOCION.get(emo, 'boca_cerrada_sonrisa'))
        im = R.img(ruta)
    else:   # héroes sin hoja de caras: recorte del busto de una pose (la boca no se mueve, rebota al hablar)
        full = R.img(elegir(pers, c.get('pose_base', 'explicar'), 0))
        im = _RECORTES.setdefault(id(full), (full.crop((0, 0, full.width, int(full.height * .55))), full))[0]
    pop = 1 + .018 * nv; x = _valor(c.get('x'), t, dur, .5); y = _valor(c.get('y'), t, dur, .98)
    rot = c.get('balanceo', 1.0) * .8 * math.sin(2 * math.pi * .5 * ta)
    _pegar(R, L, im, x * R.W, y * R.H, c.get('altura', .62) * R.H, rot, 1 + .01 * math.sin(2 * math.pi * 1.1 * ta), pop, c.get('espejo', False), c.get('sombra', False), contorno=c.get('contorno', True))


CAPAS = {'pose': pose, 'cara': cara}
