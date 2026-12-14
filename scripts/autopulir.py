#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AUTOPULIDO: toma un storyboard (hecho a mano o por generar_storyboard.py) y le da el acabado de un editor profesional.
No destruye nada: escribe storyboard_pulido.json + pulido-informe.md con CADA cambio hecho.

  python3 scripts/autopulir.py --storyboard storyboard.json --tiempos tiempos.json
  python3 scripts/autopulir.py -s storyboard.json -t tiempos.json --beats beats-musica.json --color cine --subtitulos caja --cta "Sígueme para más"
  python3 scripts/autopulir.py -s storyboard.json --solo camara,golpes,entradas      # aplica solo algunas reglas

Reglas (todas activas por defecto; --solo / --sin para elegir):
  camara     varía los movimientos de cámara (nunca el mismo preset dos escenas seguidas); apertura con impacto, cierre con retirada
  golpes     micro-golpes de zoom en las palabras clave (cifras, énfasis) y en el gancho
  entradas   los personajes y objetos NO aparecen de golpe: pop / desliza / sube (alternando)
  subtitulos estilo caja + énfasis automático de cifras
  color      preset de color de cine, fuga de luz y barra de progreso
  atmosfera  bokeh/estrellas/lluvia sutil en escenas nocturnas sin partículas
  transiciones  variedad (latigazo, flash antes del giro, fundido al final); sin repetir
  ritmo      avisa de planos largos y estáticos
  beats      (si das --beats) acerca golpes y flashes al tiempo musical más cercano (±0,15 s)
  cta        (si das --cta) cinta final «Sígueme…» en el último plano
"""
import argparse, copy, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edicion_pro import es_enfasis

REGLAS = ['camara', 'golpes', 'entradas', 'subtitulos', 'color', 'atmosfera', 'transiciones', 'ritmo', 'beats', 'cta']
ROTACION = ['empuje', 'mano', 'retirada', 'suspenso', 'orbita', 'latido']
MATES = {'pitagoras', 'operacion', 'matriz', 'fraccion', 'recta', 'contador', 'tarjeta', 'confeti'}


def tiempos_escenas(sb, tiempos, anticipo=.06, cola=.9):
    """Replica la lógica del renderizador para saber cuándo empieza y acaba cada escena."""
    es = sb['escenas']; pal = (tiempos or {}).get('palabras') or []
    if pal and all('texto' in e for e in es):
        idx = 0; ini = []
        for e in es:
            ini.append(0.0 if idx == 0 else max(0.0, pal[min(idx, len(pal) - 1)]['ini'] - sb.get('anticipo', anticipo))); idx += len(e['texto'].split())
        fin = pal[-1]['fin'] + sb.get('cola', cola)
        return [(ini[i], ini[i + 1] if i + 1 < len(ini) else fin) for i in range(len(es))], pal
    out = []; t = 0.0
    for e in es:
        d = e.get('dur', 3.0); a = e.get('ini', t); out.append((a, a + d)); t = a + d
    return out, pal


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--storyboard', '-s', required=True); ap.add_argument('--tiempos', '-t'); ap.add_argument('--beats')
    ap.add_argument('--salida', '-o'); ap.add_argument('--solo'); ap.add_argument('--sin')
    ap.add_argument('--color', default='cine', help='cine|neon|calido|frio|sueno|comic|noir|vintage|brillante|ninguno')
    ap.add_argument('--subtitulos', default='caja', help='caja|karaoke|pop|neon|comic|clasico')
    ap.add_argument('--cta'); ap.add_argument('--semilla', type=int, default=1)
    a = ap.parse_args()
    sb = json.load(open(a.storyboard, encoding='utf-8')); orig = copy.deepcopy(sb)
    tiempos = json.load(open(a.tiempos, encoding='utf-8')) if a.tiempos and os.path.exists(a.tiempos) else None
    beats = []   # tiempos MUSICALES (de sincronizar_beats.py). Si el archivo es otro tipo (p. ej. los beats narrativos de voz.py) se ignora.
    if a.beats and os.path.exists(a.beats):
        try: beats = sorted(float(b) for b in json.load(open(a.beats)).get('beats', []) if isinstance(b, (int, float)))
        except Exception: beats = []
    activas = set(a.solo.split(',')) if a.solo else set(REGLAS)
    if a.sin: activas -= set(a.sin.split(','))
    if not beats: activas.discard('beats')
    if not a.cta: activas.discard('cta')
    rng_t, pal = tiempos_escenas(sb, tiempos); es = sb['escenas']; n = len(es); cambios = []
    nota = lambda i, txt: cambios.append(f'escena {i + 1}: {txt}')
    es_mates = lambda e: any(c.get('tipo') in MATES for c in e.get('capas', []))
    # ---- cámara ----
    if 'camara' in activas:
        ultimo = None; rot = 0
        for i, e in enumerate(es):
            cm = e.setdefault('camara', {})
            if cm.get('preset'): ultimo = cm['preset']; continue
            if i == 0 and 'zoom' not in cm: cm['preset'] = 'impacto' if not es_mates(e) else 'empuje'
            elif i == n - 1 and 'zoom' not in cm: cm['preset'] = 'retirada'
            elif not cm.get('zoom') and not cm.get('x') and not cm.get('mano') and not cm.get('shake'):
                p = ROTACION[(rot + a.semilla) % len(ROTACION)]; rot += 1
                while p == ultimo or (p == 'retirada' and i != n - 1): p = ROTACION[(rot + a.semilla) % len(ROTACION)]; rot += 1   # nunca repetir; «retirada» se reserva para el cierre
                if es_mates(e) and p in ('orbita', 'latido'): p = 'empuje'     # en lecciones: movimientos suaves
                cm['preset'] = p
            else: continue
            ultimo = cm['preset']; nota(i, f'cámara «{cm["preset"]}»')
    # ---- cámara: romper la monotonía (p. ej. 12 escenas con el mismo zoom lento) ----
    if 'camara' in activas and n >= 5:
        def tipo(e):
            cm = e.get('camara', {}) or {}
            if cm.get('preset'): return cm['preset']
            z = cm.get('zoom')
            if isinstance(z, list) and len(z) == 2 and all(isinstance(v, (int, float)) for v in z): return 'zoom_in' if z[1] > z[0] else 'zoom_out'
            return 'paneo' if (cm.get('x') or cm.get('y')) else 'otro'
        tipos = [tipo(e) for e in es]; top = max(set(tipos), key=tipos.count)
        if tipos.count(top) / n > .6:
            alternos = ['mano', 'retirada', 'suspenso', 'orbita', 'latido', 'empuje']; k = 0
            for i, e in enumerate(es):
                if i in (0, n - 1) or i % 2 == 0 or es_mates(e) or tipos[i] != top: continue
                cm = e.setdefault('camara', {}); foco = cm.get('foco')
                p = alternos[k % len(alternos)]
                if p == 'retirada' and (i + 1 == n - 1): p = 'suspenso'
                k += 1; cm.clear(); cm['preset'] = p
                if foco: cm['foco'] = foco
                nota(i, f'cámara «{p}» (rompe la repetición de «{top}»)')
    # ---- golpes en palabras clave ----
    if 'golpes' in activas and pal:
        for i, e in enumerate(es):
            if e.get('golpes') or es_mates(e): continue
            a0, a1 = rng_t[i]; claves = [p for p in pal if a0 + .15 <= p['ini'] < a1 - .3 and es_enfasis(p['t'], {'enfasis': sb.get('subtitulos', {}).get('enfasis', [])})]
            gs = [dict(t=round(max(.05, p['ini'] - a0), 2), fuerza=.055, shake=.004, dur=.18) for p in claves[:2]]
            if i == 0 and not gs: gs = [dict(t=.12, fuerza=.07, shake=.006, dur=.2)]
            if gs: e['golpes'] = gs; nota(i, f'{len(gs)} golpe(s) de zoom ' + ('en ' + ', '.join(f'«{p["t"].strip(".,¡!¿?")}»' for p in claves[:2]) if claves else 'de gancho'))
    # ---- entradas animadas ----
    if 'entradas' in activas:
        tipos = ['pop', 'desliza_izq', 'rebote', 'desliza_der']; k = 0
        for i, e in enumerate(es):
            if es_mates(e): continue
            for c in e.get('capas', []):
                if c.get('entrada') or c.get('tipo') not in ('personaje', 'imagen'): continue
                if c['tipo'] == 'imagen' and not (c.get('parallax', 0) >= .9 and c.get('ancho', 1) < .6): continue
                c['entrada'] = {'tipo': tipos[k % 4] if c['tipo'] == 'personaje' else 'sube', 't': .05 + .08 * (k % 3), 'dur': .38}; k += 1
                nota(i, f'«{c.get("personaje") or os.path.basename(c.get("ruta", ""))}» entra con «{c["entrada"]["tipo"]}»')
    # ---- subtítulos ----
    if 'subtitulos' in activas:
        st = sb.setdefault('subtitulos', {})
        if a.subtitulos != 'clasico' and st.get('estilo', 'clasico') == 'clasico': st['estilo'] = a.subtitulos; cambios.append(f'subtítulos: estilo «{a.subtitulos}» con énfasis automático')
        st.setdefault('enfasis_auto', True); st.setdefault('y', .70)
    # ---- color / look ----
    if 'color' in activas:
        lk = sb.setdefault('look', {})
        if a.color != 'ninguno' and not lk.get('preset'): lk['preset'] = a.color; lk.setdefault('fuerza', .85); cambios.append(f'color: preset «{a.color}»')
        if 'fuga_luz' not in lk and a.color != 'ninguno': lk['fuga_luz'] = {'color': '#ff9a3c', 'intensidad': .22, 'periodo': 7}; cambios.append('luz: fuga de luz sutil')
        lk.setdefault('vineta', .35); lk.setdefault('grano', .03)
        if 'barra_progreso' not in sb and n >= 6: sb['barra_progreso'] = {'y': .045}; cambios.append('barra de progreso arriba')
    # ---- atmósfera ----
    if 'atmosfera' in activas:
        for i, e in enumerate(es):
            if es_mates(e) or any(c.get('tipo') in ('particulas', 'ambiente') for c in e.get('capas', [])): continue
            cielo = e.get('cielo') or ['#140a35']; r, g_, b = (int(cielo[0].lstrip('#')[j:j + 2], 16) for j in (0, 2, 4))
            if (r + g_ + b) / 3 < 90:
                est = ['bokeh', 'estrellas', 'bokeh', 'lluvia'][i % 4]
                e.setdefault('capas', []).append({'tipo': 'ambiente', 'estilo': est, 'cantidad': 18 if est == 'bokeh' else 40, 'opacidad': .3}); nota(i, f'atmósfera «{est}»')
    # ---- transiciones ----
    if 'transiciones' in activas:
        cola = ['latigazo', 'zoom', 'deslizar', 'cortina', 'latigazo']; k = 0; prev = None
        for i, e in enumerate(es):
            if i == 0: continue
            tr = e.get('transicion')
            if tr and tr.get('tipo') not in (None, 'corte'): prev = tr['tipo']; continue
            tipo = None
            if i == n - 1: tipo = 'fundido'
            elif i == n - 2 or (e.get('golpes') and i > n // 2): tipo = 'flash'
            elif i % 3 == 0: tipo = cola[k % len(cola)]; k += 1
            if tipo and tipo != prev: e['transicion'] = {'tipo': tipo, 'dur': .22 if tipo != 'fundido' else .4}; prev = tipo; nota(i, f'transición «{tipo}»')
            else: prev = None
    # ---- beats ----
    if 'beats' in activas:
        def cerca(t):
            b = min(beats, key=lambda x: abs(x - t)); return b if abs(b - t) <= .15 else t
        for i, e in enumerate(es):
            for g in e.get('golpes', []):
                t_abs = rng_t[i][0] + g['t']; nuevo = cerca(t_abs)
                if nuevo != t_abs and nuevo - rng_t[i][0] > .03: g['t'] = round(nuevo - rng_t[i][0], 3); nota(i, f'golpe ajustado al beat ({nuevo:.2f} s)')
    # ---- CTA ----
    if 'cta' in activas and a.cta:
        e = es[-1]; e.setdefault('capas', []).append({'tipo': 'cinta', 'titulo': a.cta, 'y': .17, 'ini': .4, 'fin': 9, 'ancho': .88}); nota(n - 1, f'cinta final «{a.cta}»')
    # ---- ritmo (solo aviso) ----
    avisos = []
    if 'ritmo' in activas:
        for i, e in enumerate(es):
            d = rng_t[i][1] - rng_t[i][0]; cm = e.get('camara', {})
            if d > 4.5 and not (cm.get('preset') or cm.get('zoom') or cm.get('mano')): avisos.append(f'escena {i + 1} dura {d:.1f} s sin movimiento: divídela o añade cámara')
            elif d > 6: avisos.append(f'escena {i + 1} dura {d:.1f} s: parte la frase en dos planos')
    destino = a.salida or os.path.join(os.path.dirname(os.path.abspath(a.storyboard)), 'storyboard_pulido.json')
    json.dump(sb, open(destino, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    inf = ['# Informe de autopulido', '', f'Origen: `{a.storyboard}` → `{destino}`', f'Reglas: {", ".join(r for r in REGLAS if r in activas)}', '', f'## {len(cambios)} cambios'] + [f'- {c}' for c in cambios]
    if avisos: inf += ['', '## Avisos'] + [f'- ⚠ {x}' for x in avisos]
    inf += ['', '## Siguiente paso', 'Renderiza en borrador, mira las hojas de contacto y quita lo que no te guste (cada cambio está en el JSON).']
    open(os.path.join(os.path.dirname(destino), 'pulido-informe.md'), 'w', encoding='utf-8').write('\n'.join(inf) + '\n')
    print('\n'.join(inf[3:]) if len(cambios) < 40 else f'{len(cambios)} cambios (ver pulido-informe.md)'); print(f'\n✔ {destino}')


if __name__ == '__main__':
    main()
