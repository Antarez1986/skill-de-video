# -*- coding: utf-8 -*-
"""DIRECTOR DE PLANOS: decide el tamaño de plano y el movimiento de cámara de cada escena y OBLIGA a variar.

  python3 scripts/director.py --storyboard sb.json [--tiempos tiempos.json] [--plan plan.json] --salida sb_dirigido.json
  python3 scripts/director.py --storyboard sb.json --validar          # solo revisa (sin escribir)

Planos:      general (todo el escenario) · medio (personaje + contenido) · primer_plano (cara / idea clave) · detalle (la cifra, el objeto)
Movimientos: empuje (se acerca) · retirada (se aleja) · paneo_izq · paneo_der · mano (cámara en mano, sutil) · deriva (casi quieta)
Reglas que se cumplen siempre (y que `--validar` comprueba):
  1. El primer plano del video es GENERAL (se ve dónde estamos); el último es MEDIO o GENERAL.
  2. Nunca el mismo plano en dos escenas seguidas; ningún plano pasa del 40 % de las escenas.
  3. Con 6 escenas o más aparecen los cuatro tamaños de plano.
  4. Escenas cortas (< 2 s) van en plano cerrado (golpe de ritmo); las celebraciones en plano general.
  5. El movimiento no se repite dos veces seguidas; las escenas largas (> 4 s) siempre llevan movimiento.
  6. El foco de cámara apunta al contenido (cifras, matriz…) en «detalle» y a la cabeza del personaje en «primer plano».
Un plan manual:  --plan plan.json  →  ["general","medio",…]  o  {"3":"detalle","7":"primer_plano"}  (numeración desde 1).
Una escena con "camara_manual": true no se toca.
"""
import argparse, json, os, sys
from collections import Counter

PLANOS = {   # (zoom inicial, zoom final) base; la escala aumenta con el plano
    'general':      (1.00, 1.04),
    'medio':        (1.14, 1.22),
    'primer_plano': (1.32, 1.44),
    'detalle':      (1.50, 1.64),
}
NIVEL = {'general': 0, 'medio': 1, 'primer_plano': 2, 'detalle': 3}
MOVS = ['empuje', 'retirada', 'paneo_izq', 'paneo_der', 'mano', 'deriva']   # «deriva» = casi deriva, pero la cámara NUNCA se detiene del todo
MATE = ('operacion', 'matriz', 'fraccion', 'recta', 'contador', 'tarjeta', 'quiz', 'pizarra', 'comparar', 'cuenta_regresiva')
PERS = ('palitos', 'pose', 'personaje', 'cara')


def _dur(e):
    if '_ini' in e and '_fin' in e: return e['_fin'] - e['_ini']
    if 'dur' in e: return e['dur']
    return max(1.0, len(e.get('texto', '').split()) * .38)


def _capas(e, tipos): return [c for c in e.get('capas', []) if c.get('tipo') in tipos]


def contenido(e):
    tipos = {c.get('tipo') for c in e.get('capas', [])}
    if tipos & {'confeti', 'cierre'}: return 'celebra'
    if tipos & {'titulo_cine', 'titulo'}: return 'titulo'
    if tipos & set(MATE): return 'mate'
    if tipos & set(PERS): return 'personaje'
    return 'otro'


# ───────────────────────── el zoom nunca debe cortar el contenido ─────────────────────────
ZONA_SUBTITULOS = .80   # los subtítulos (una palabra) van abajo, sobre los pies del personaje; el contenido ampliado debe quedar por encima


def _caja(c):
    """Caja aproximada (x0, y0, x1, y1) en fracciones de pantalla de una capa de contenido."""
    t = c.get('tipo'); x, y = c.get('x', .5), c.get('y', .4)
    if t == 'operacion':
        tam = c.get('tam', 120); w = sum((max(1, len(str(k))) * .5 + .45) * tam / 1080 for k in c.get('tokens', ['0'])) + .05
        h = tam * 1.15 / 1920 + (.035 if c.get('etiquetas') else 0); return (x - w / 2, y - h / 2, x + w / 2, y + h / 2 + (.03 if c.get('etiquetas') else 0))
    if t == 'tarjeta':
        w = c.get('ancho', .84); n = len(c.get('lineas', [])) + (1 if c.get('titulo') else 0); h = n * c.get('tam', 64) * 1.45 / 1920 + .03; return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    if t == 'fraccion':
        r = c.get('radio', .22)
        if c.get('estilo') == 'barra': return (x - r * 1.35, y - .03, x + r * 1.35, y + .19)
        return (x - r, y - r * .6, x + r, y + r * .6 + .05)
    if t == 'matriz': w = c.get('ancho', .8); h = c.get('alto', .3); return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    if t == 'recta': w = c.get('ancho', .86); return (x - w / 2, y - .05, x + w / 2, y + .07)
    if t == 'quiz': return (x - .44, y - .05, x + .44, y + .30)
    if t == 'contador': return (x - .25, y - .06, x + .25, y + .06)
    return (x - .4, y - .08, x + .4, y + .08)


def caja_contenido(e):
    cs = [c for c in _capas(e, MATE) if not c.get('fijo')]
    if not cs: return None
    b = [_caja(c) for c in cs]; return (min(v[0] for v in b), min(v[1] for v in b), max(v[2] for v in b), max(v[3] for v in b))


def limite_zoom(e):
    """Zoom máximo con el que TODO el contenido sigue a la vista y por encima de los subtítulos."""
    b = caja_contenido(e)
    if not b: return 1.7
    if any(c.get('tipo') in ('titulo_cine', 'cierre') and not c.get('fijo') for c in e.get('capas', [])): return 1.0
    w = max(.2, b[2] - b[0]); capw = .95 / w; capv = ZONA_SUBTITULOS / max(.2, b[3])
    return round(max(1.0, min(capw, capv, 1.7)), 3)


def _foco_contenido(e):
    cs = _capas(e, MATE)
    return (cs[0].get('x', .5), cs[0].get('y', .4)) if cs else None


def _foco_cabeza(e):
    cs = _capas(e, PERS)
    if not cs: return None
    c = cs[0]; return (c.get('x', .5), max(.1, c.get('y', .9) - c.get('altura', .3) * .78))


def _acota(p): return (round(min(.82, max(.18, p[0])), 3), round(min(.86, max(.14, p[1])), 3))


def foco_para(plano, e, z=1.3):
    ct, ca = _foco_contenido(e), _foco_cabeza(e); b = caja_contenido(e)
    if plano == 'general': return (.5, .5)
    if b:   # con contenido: el foco va al contenido y la ventana se «pega» arriba para que no choque con los subtítulos
        fx = (b[0] + b[2]) / 2; fy = min((b[1] + b[3]) / 2, .5 / max(1.0, z))
        if plano == 'medio' and ca: fy = min(fy + .06, .5 / max(1.0, z) + .06)
        return _acota((fx, fy))
    if plano == 'medio': return _acota(((ct or ca or (.5, .5))[0], ((ct or ca or (.5, .5))[1])))
    if plano == 'primer_plano': return _acota(ca or ct or (.5, .45))
    return _acota(ct or ca or (.5, .4))


FRAC = {'general': 0.0, 'medio': .38, 'primer_plano': .62, 'detalle': .88}   # fracción del recorrido de zoom permitido


def camara_para(plano, mov, foco, dur, cap=1.7):
    cap = max(1.0, min(cap, 1.7)); rango = cap - 1.0
    if plano == 'general': z0, z1 = 1.0, 1.0 + min(.05, rango)
    else:
        base = min(PLANOS[plano][0], 1.0 + rango * FRAC[plano] * (1 if cap >= 1.5 else 1.0)) if rango < .55 else PLANOS[plano][0]
        z0 = 1.0 + rango * FRAC[plano] if rango < .55 else PLANOS[plano][0]; z1 = min(cap, z0 + min(.07, rango * .25))
        z0 = min(z0, cap)
    cm = {'foco': list(foco)}
    if mov in ('paneo_izq', 'paneo_der') and rango < .12: mov = 'empuje'
    if mov == 'empuje': cm['zoom'] = [round(z0, 3), round(max(z1, z0 + .02 if cap > z0 + .02 else z0), 3)]
    elif mov == 'retirada': cm['zoom'] = [round(max(z1, z0), 3), round(z0, 3)]
    elif mov in ('paneo_izq', 'paneo_der'):
        d = .025 if mov == 'paneo_der' else -.025
        cm['zoom'] = round(min(cap, (z0 + z1) / 2 + .03), 3); cm['x'] = [-d, d]
    elif mov == 'mano': cm['zoom'] = [round(z0, 3), round(z1, 3)]; cm['mano'] = .0028
    else: cm['zoom'] = [round(z0, 3), round(min(cap, z0 + .03), 3)]; cm['mano'] = .0018
    return cm


def _candidatos(i, n, e, d):
    ct = contenido(e)
    if i == 0: return ['general']
    if i == n - 1: return ['medio', 'general']
    if ct == 'celebra': return ['general', 'medio']
    if ct == 'titulo': return ['general', 'medio']
    if d < 2.0: return ['primer_plano', 'detalle', 'medio'] if limite_zoom(e) >= 1.2 else ['medio', 'general']
    if ct == 'mate': return ['detalle', 'medio', 'primer_plano', 'general']
    if ct == 'personaje': return ['medio', 'primer_plano', 'general']
    return ['medio', 'general', 'primer_plano']


def planificar(sb, plan_manual=None):
    esc = sb['escenas']; n = len(esc); planos = []; cuenta = Counter(); tope = max(2, int(n * .4 + .999))
    for i, e in enumerate(esc):
        forzado = None
        if isinstance(plan_manual, list) and i < len(plan_manual): forzado = plan_manual[i]
        elif isinstance(plan_manual, dict): forzado = plan_manual.get(str(i + 1))
        if forzado in PLANOS: planos.append(forzado); cuenta[forzado] += 1; continue
        cand = _candidatos(i, n, e, _dur(e)); obligado = i in (0, n - 1)
        puntos = {}
        for k, p in enumerate(cand):
            if planos and p == planos[-1]: continue            # regla 2: nunca el mismo plano seguido
            sc = k
            if len(planos) > 1 and p == planos[-2]: sc += 1.4   # evita el vaivén A-B-A-B
            if cuenta[p] >= tope and not obligado: sc += 3       # ningún plano domina
            puntos[p] = sc
        if not puntos:
            puntos = {p: cuenta[p] for p in PLANOS if not planos or p != planos[-1]}
        elegido = min(puntos, key=puntos.get)
        planos.append(elegido); cuenta[elegido] += 1
    # variedad: con ≥ 6 escenas deben aparecer los 4 tamaños
    if n >= 6 and not isinstance(plan_manual, list):
        for falta in [p for p in PLANOS if cuenta[p] == 0]:
            for i in range(1, n - 1):
                if (plan_manual or {}).get(str(i + 1)): continue
                izq, der = planos[i - 1], planos[i + 1]
                if planos[i] != falta and cuenta[planos[i]] > 1 and izq != falta and der != falta:
                    cuenta[planos[i]] -= 1; planos[i] = falta; cuenta[falta] += 1; break
    return planos


def elegir_movimientos(sb, planos):
    movs = []; rot = 0; esc = sb['escenas']
    for i, e in enumerate(esc):
        d = _dur(e); pl = planos[i]
        pref = {'general': ['empuje', 'paneo_der', 'mano'], 'medio': ['paneo_izq', 'empuje', 'mano', 'paneo_der'],
                'primer_plano': ['empuje', 'mano', 'retirada'], 'detalle': ['empuje', 'deriva', 'mano']}[pl]
        if i == 0: pref = ['empuje']
        if i == len(esc) - 1: pref = ['retirada', 'deriva']
        cand = [m for m in pref if not movs or m != movs[-1]]
        if not cand: cand = [m for m in MOVS if m != movs[-1]]
        if d > 4.0: cand = [m for m in cand if m != 'deriva'] or ['empuje']      # regla 5: escena larga = con movimiento
        if len(movs) > 1: cand = sorted(cand, key=lambda m: 1 if m == movs[-2] else 0)   # evita A-B-A-B
        m = cand[0] if len(movs) % 2 == 0 or len(cand) == 1 else cand[min(1, len(cand) - 1)]; movs.append(m)
    return movs


def dirigir(sb, plan_manual=None):
    esc = sb['escenas']; planos = planificar(sb, plan_manual); movs = elegir_movimientos(sb, planos); informe = []
    prev = None
    idx3 = [i for i, e in enumerate(esc) if _capas(e, ('mundo3d',))]
    angs3 = {}
    if idx3:
        from camara3d import elegir_angulos
        for i, a in zip(idx3, elegir_angulos([planos[i] for i in idx3], [_capas(esc[i], ('mundo3d',))[0].get('escenario', 'aula') for i in idx3])): angs3[i] = a
    for i, e in enumerate(esc):
        e['plano'] = planos[i]; e['movimiento'] = movs[i]
        if i in angs3 and not e.get('camara_manual'):
            _dirigir_3d(e, planos[i], movs[i], angs3[i], 1 if idx3.index(i) % 2 == 0 else -1); e['camara'] = {'zoom': [1.0, 1.0]}
            informe.append((i + 1, planos[i], movs[i], round(_dur(e), 1), 'mundo3d · ángulo ' + angs3[i])); continue
        if not e.get('camara_manual'):
            cap = limite_zoom(e); z_t = min(cap, PLANOS[planos[i]][1])
            foco = foco_para(planos[i], e, z_t); cam = camara_para(planos[i], movs[i], foco, _dur(e), cap)
            # la cámara «viaja» desde donde miraba la escena anterior hacia lo que se está diciendo (casi sin saltos de mirada)
            if prev and movs[i] not in ('paneo_izq', 'paneo_der') and abs(prev[0] - foco[0]) + abs(prev[1] - foco[1]) > .08:
                cam['foco'] = {'de': [round(prev[0], 3), round(prev[1], 3)], 'a': list(foco), 'ease': 'suave'}
            e['camara'] = cam; prev = foco
            zm = max(cam['zoom']) if isinstance(cam['zoom'], list) else cam['zoom']
            for c in _capas(e, ('palitos',)):      # en planos muy cerrados sobre el contenido la cabeza quedaría cortada: el personaje sale de cuadro
                if caja_contenido(e) and zm > 1.22: c['ocultar'] = True
                else: c.pop('ocultar', None)
        informe.append((i + 1, planos[i], movs[i], round(_dur(e), 1), contenido(e) + f' · zoom máx {limite_zoom(e):.2f}'))
    return informe


def _dirigir_3d(e, plano, mov, angulo, lado):
    """Escena con fondo 3D: elige objetivo y escribe la cámara 3D (ángulo + movimiento) y el enfoque."""
    from camara3d import camara3d_para
    from escenario3d import escenario
    m3 = _capas(e, ('mundo3d',))[0]; E = escenario(m3.get('escenario', 'aula')); alt = 1.1 if plano in ('primer_plano', 'detalle') else .9
    obj = m3.get('detalle_a') if plano == 'detalle' and m3.get('detalle_a') else m3.get('mira_a'); sujeto = None
    if obj is None and m3.get('pizarra') and E.get('puntos', {}).get('pizarra'):      # hay una explicación escrita: la cámara mira el tablero (y, si está, un poco hacia el personaje)
        bp = E['puntos']['pizarra']; obj = bp; sujeto = bp; pj0 = [c for c in _capas(e, ('palitos',)) if c.get('mundo')]
        if pj0:
            w0 = pj0[0]['mundo']; w0 = E['spots'][w0][::2] if isinstance(w0, str) else (E['spots'][w0['spot']][::2] if isinstance(w0, dict) else w0)
            obj = (bp[0] * .6 + w0[0] * .4, bp[1], bp[2] * .6 + w0[1] * .4)
    if obj is None:
        pj = [c for c in _capas(e, ('palitos',)) if c.get('mundo')]
        if pj:
            w = pj[0]['mundo']; w = E['spots'][w] [::2] if isinstance(w, str) else (E['spots'][w['spot']][::2] if isinstance(w, dict) else w); obj = (w[0], alt, w[1]); sujeto = (w[0], 1.0, w[1])
    if isinstance(obj, str): obj = E['puntos'][obj]
    if obj is None: obj = E['puntos']['centro']
    if caja_contenido(e) and not m3.get('mira_a') and not m3.get('pizarra'):      # hay gráficos arriba: apunta más alto para que el personaje quede en la parte baja del cuadro
        obj = (obj[0], obj[1] + {'general': .35, 'medio': .55, 'primer_plano': .75, 'detalle': .75}[plano], obj[2])
    mv3 = {'paneo_izq': 'orbita', 'paneo_der': 'paneo', 'retirada': 'grua' if plano in ('general', 'medio') else 'retirada'}.get(mov, mov)
    if e.get('efecto') == 'vertigo' or e.get('momento') == 'giro': mv3 = 'vertigo'      # momento de descubrimiento → dolly zoom
    m3['camara3d'] = camara3d_para(m3.get('escenario', 'aula'), obj, plano, mv3, angulo, lado, sujeto); m3['angulo'] = angulo


def validar(sb):
    """Devuelve la lista de problemas (vacía = bien). Lee e['plano'] y e['movimiento'] si existen."""
    esc = sb['escenas']; n = len(esc); pr = []
    planos = [e.get('plano') for e in esc]; movs = [e.get('movimiento') for e in esc]
    if any(p is None for p in planos): return ['faltan planos: ejecuta director.py primero']
    if planos[0] != 'general': pr.append(f'la escena 1 debería ser plano general (es «{planos[0]}»)')
    if planos[-1] not in ('medio', 'general'): pr.append(f'la última escena debería ser medio o general (es «{planos[-1]}»)')
    for i in range(1, n):
        if planos[i] == planos[i - 1]: pr.append(f'escenas {i} y {i + 1}: mismo plano «{planos[i]}» seguido')
        if movs[i] and movs[i] == movs[i - 1] and movs[i] != 'deriva': pr.append(f'escenas {i} y {i + 1}: mismo movimiento «{movs[i]}» seguido')
    c = Counter(planos)
    for p, k in c.items():
        if k > max(2, int(n * .4 + .999)): pr.append(f'el plano «{p}» ocupa {k} de {n} escenas (máx. 40 %)')
    if n >= 6:
        for p in PLANOS:
            if c[p] == 0: pr.append(f'falta el plano «{p}» (con 6+ escenas deben aparecer los cuatro)')
    for i, e in enumerate(esc):
        if _dur(e) > 4.0 and e.get('movimiento') == 'deriva': pr.append(f'escena {i + 1} dura {_dur(e):.1f} s y está deriva: añade movimiento')
        if _dur(e) < 2.0 and e['plano'] == 'general' and 0 < i < n - 1 and contenido(e) != 'celebra': pr.append(f'escena {i + 1} es corta (<2 s) y de plano general: mejor plano cerrado')
    return pr


def main():
    ap = argparse.ArgumentParser(description='Director de planos: tamaño de plano + movimiento de cámara con variación obligatoria.')
    ap.add_argument('--storyboard', '-s', required=True); ap.add_argument('--tiempos', '-t'); ap.add_argument('--plan'); ap.add_argument('--salida', '-o')
    ap.add_argument('--validar', action='store_true')
    a = ap.parse_args()
    sb = json.load(open(a.storyboard, encoding='utf-8'))
    if a.tiempos:
        pal = json.load(open(a.tiempos, encoding='utf-8'))['palabras']; i = 0; ant = sb.get('anticipo', .06)
        ini = []
        for e in sb['escenas']:
            ini.append(0.0 if i == 0 else max(0.0, pal[min(i, len(pal) - 1)]['ini'] - ant)); i += len(e['texto'].split())
        tot = pal[-1]['fin'] + sb.get('cola', .9)
        for k, e in enumerate(sb['escenas']): e['_ini'] = ini[k]; e['_fin'] = ini[k + 1] if k + 1 < len(ini) else tot
    if a.validar:
        pr = validar(sb)
        print('✔ el plan de cámara cumple las reglas' if not pr else '\n'.join('❌ ' + p for p in pr)); sys.exit(1 if pr else 0)
    plan = json.load(open(a.plan, encoding='utf-8')) if a.plan else None
    inf = dirigir(sb, plan)
    print(f'{"esc":>3}  {"plano":<13} {"movimiento":<10} {"dur":>5}  contenido')
    for i, p, m, d, ct in inf: print(f'{i:>3}  {p:<13} {m:<10} {d:>5}  {ct}')
    pr = validar(sb); print('\n✔ reglas cumplidas' if not pr else '\n'.join('⚠ ' + p for p in pr))
    for e in sb['escenas']: e.pop('_ini', None); e.pop('_fin', None)
    out = a.salida or a.storyboard.replace('.json', '_dirigido.json')
    json.dump(sb, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('→', out)


if __name__ == '__main__':
    main()
