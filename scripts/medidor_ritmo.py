# -*- coding: utf-8 -*-
"""MEDIDOR DE RITMO: convierte «se siente lento» en números, y compara tu video con videos de referencia.

1) Sobre el PLAN (storyboard):   python3 scripts/medidor_ritmo.py --storyboard sb.json --tiempos tiempos.json
   Cuenta los «eventos visuales» (escena nueva, pieza gráfica que aparece, cambio de pose, movimiento de cámara) y avisa de los huecos largos.
2) Sobre el VIDEO terminado:     python3 scripts/medidor_ritmo.py --video mio.mp4
   Mide cambios de escena, toma media, tiempo casi sin movimiento, zonas muertas (≥ 2 s), brillo, color y cuánto varía la luz.
3) Contra REFERENCIAS:           python3 scripts/medidor_ritmo.py --video mio.mp4 --referencia ref1.mp4 ref2.mp4
   Tabla «tú vs referencias» y correcciones concretas. Mide lo que ves, no lo que supones: así se afina un estilo.
Salida: informe en pantalla + <salida>.png (gráfica de movimiento) + <salida>.json. Si el video dura más de --max seg. se analiza solo el principio.
"""
import argparse, json, os, statistics as st, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

FPS_M = 5; AN = 96   # muestreo: 5 fotogramas/s a 96 px de ancho


def _alto(ruta):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', ruta], capture_output=True, text=True)
    w, h = [int(x) for x in r.stdout.strip().split(',')[:2]]; return max(2, int(round(AN * h / w / 2)) * 2)


def medir_video(ruta, max_seg=240):
    h = _alto(ruta); fb = AN * h * 3
    cmd = ['ffmpeg', '-v', 'error', '-i', ruta, '-t', str(max_seg), '-vf', f'fps={FPS_M},scale={AN}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE); ant = None; diffs = []; bril = []; sat = []; cont = []
    while True:
        b = p.stdout.read(fb)
        if len(b) < fb: break
        f = np.frombuffer(b, np.uint8).reshape(h, AN, 3).astype(np.float32) / 255.0
        lum = f.mean(axis=2); bril.append(float(lum.mean())); cont.append(float(lum.std()))
        mx, mn = f.max(axis=2), f.min(axis=2); sat.append(float(((mx - mn) / (mx + 1e-4)).mean()))
        diffs.append(0.0 if ant is None else float(np.abs(f - ant).mean())); ant = f
    p.wait()
    n = len(diffs); dur = n / FPS_M
    if n < 5: return None
    d = np.array(diffs); thr_cut = .10
    cortes = []
    for i, v in enumerate(d):
        if v > thr_cut and (not cortes or (i - cortes[-1]) / FPS_M > .6): cortes.append(i)
    tomas = [(b - a) / FPS_M for a, b in zip([0] + cortes, cortes + [n])]
    quieto = d < .004; zonas = []; i = 0
    while i < n:
        if quieto[i]:
            j = i
            while j < n and quieto[j]: j += 1
            if (j - i) / FPS_M >= 2.0: zonas.append((round(i / FPS_M, 1), round(j / FPS_M, 1)))
            i = j
        else: i += 1
    por_s = [float(d[k:k + FPS_M].mean()) for k in range(0, n - FPS_M + 1, FPS_M)]
    b_s = [float(np.mean(bril[k:k + FPS_M])) for k in range(0, n - FPS_M + 1, FPS_M)]
    return dict(archivo=os.path.basename(ruta), duracion=round(dur, 1), cortes=len(cortes), cortes_min=round(len(cortes) / dur * 60, 1),
                toma_media=round(st.mean(tomas), 2), toma_mediana=round(st.median(tomas), 2), toma_max=round(max(tomas), 1),
                tiempo_quieto=round(float(quieto.mean()), 3), zonas_muertas=zonas, movimiento=round(float(d.mean()), 4),
                brillo=round(float(np.mean(bril)), 3), saturacion=round(float(np.mean(sat)), 3), contraste=round(float(np.mean(cont)), 3),
                variacion_luz=round(float(np.std(b_s)), 3), mov_por_s=por_s)


# ───────────────────────── plan (storyboard) ─────────────────────────
def analizar_plan(sb):
    ev = []; esc = sb['escenas']
    for i, e in enumerate(esc):
        a = e['_ini']; ev.append(a)
        for c in e.get('capas', []):
            if c.get('tipo') in ('particulas', 'niebla', 'suelo', 'imagen', 'luz_ambiente', 'ambiente'): continue
            if c.get('ini', 0) > 0: ev.append(a + c['ini'])
            for k in c.get('secuencia', [])[1:]: ev.append(a + k.get('t', 0))
        cm = e.get('camara', {})
        if e.get('movimiento') not in (None, 'deriva') or cm.get('mano'): ev.append(a + (e['_fin'] - a) * .5)
    ev = sorted(set(round(x, 2) for x in ev)); fin = esc[-1]['_fin']
    huecos = [(round(b - a, 2), round(a, 1)) for a, b in zip(ev, ev[1:] + [fin])]
    mx = max(huecos); prom = fin / max(1, len(ev))
    puntos = 100 - max(0, (mx[0] - 3.5)) * 12 - max(0, (prom - 2.2)) * 18
    lista = [f'hueco de {h:.1f} s sin eventos visuales desde {t:.1f} s' for h, t in sorted(huecos, reverse=True)[:3] if h > 3.5]
    from collections import Counter
    pl = Counter(e.get('plano') for e in esc if e.get('plano'))
    return dict(eventos=len(ev), por_10s=round(len(ev) / fin * 10, 1), hueco_max=mx[0], en=mx[1], promedio=round(prom, 2), puntaje=int(max(0, min(100, puntos))), avisos=lista, planos=dict(pl))


# ───────────────────────── informes ─────────────────────────
CLAVES = [('toma_media', 'toma media (s)', -1), ('cortes_min', 'cortes por minuto', 1), ('tiempo_quieto', 'tiempo casi sin movimiento', -1),
          ('movimiento', 'energía de movimiento', 1), ('brillo', 'brillo medio', 0), ('saturacion', 'saturación', 1), ('contraste', 'contraste', 1), ('variacion_luz', 'variación de la luz', 1)]


def comparar(mio, refs):
    f = ['| medida | tu video | ' + ' | '.join(r['archivo'][:18] for r in refs) + ' | referencia (mediana) |', '|---|---|' + '---|' * (len(refs) + 1)]
    con = []
    for k, nombre, _ in CLAVES:
        vs = [r[k] for r in refs]; med = st.median(vs)
        f.append(f'| {nombre} | **{mio[k]}** | ' + ' | '.join(str(v) for v in vs) + f' | {round(med, 3)} |')
        if med and abs(mio[k] - med) / abs(med) > .30:
            alto = mio[k] > med
            txt = {'toma_media': ('tus tomas son más largas: parte las escenas largas o añade planos de detalle', 'tus tomas son más cortas que las de la referencia: deja respirar las ideas clave'),
                   'cortes_min': ('cortas más que la referencia: puede cansar', 'cortas menos que la referencia: añade tomas de detalle o cambios de plano'),
                   'tiempo_quieto': ('hay más tiempo estático que en la referencia: la cámara/los elementos deben moverse', 'te mueves más que la referencia'),
                   'movimiento': ('hay más movimiento que la referencia', 'hay menos movimiento que la referencia: aumenta empuje de cámara y entradas animadas'),
                   'brillo': ('es más claro que la referencia', 'es más oscuro que la referencia'),
                   'saturacion': ('colores más intensos que la referencia', 'colores más apagados: sube la saturación o el look'),
                   'contraste': ('más contraste que la referencia', 'menos contraste: usa un look con más contraste'),
                   'variacion_luz': ('la luz cambia más que en la referencia', 'la luz casi no cambia: usa el guion de luz (luz_escena.py)')}[k]
            con.append(f'{nombre}: {txt[0] if alto else txt[1]} (tú {mio[k]} vs {round(med, 3)})')
    return '\n'.join(f), con


def grafica(series, ruta):
    W, H = 1200, 360; im = Image.new('RGB', (W, H), (18, 18, 28)); d = ImageDraw.Draw(im); cols = [(255, 214, 64), (90, 190, 255), (255, 120, 150), (120, 230, 150)]
    mxv = max(max(v) for _, v in series if v) or 1; mxn = max(len(v) for _, v in series)
    d.line([(50, H - 40), (W - 20, H - 40)], fill=(90, 90, 110)); d.line([(50, 20), (50, H - 40)], fill=(90, 90, 110))
    for j, (nom, v) in enumerate(series):
        pts = [(50 + (W - 70) * i / max(1, mxn - 1), H - 40 - (H - 70) * min(1, x / mxv)) for i, x in enumerate(v)]
        if len(pts) > 1: d.line(pts, fill=cols[j % 4], width=3 if j == 0 else 2)
        d.text((60 + j * 230, 6), '■ ' + nom[:26], fill=cols[j % 4])
    d.text((W // 2 - 80, H - 28), 'segundos →  (movimiento por segundo)', fill=(170, 170, 190)); im.save(ruta)


def main():
    ap = argparse.ArgumentParser(description='Mide el ritmo de un plan o de un video y lo compara con referencias.')
    ap.add_argument('--storyboard', '-s'); ap.add_argument('--tiempos', '-t'); ap.add_argument('--video', '-v'); ap.add_argument('--referencia', '-r', nargs='*', default=[])
    ap.add_argument('--salida', '-o', default='ritmo'); ap.add_argument('--max', type=int, default=240)
    a = ap.parse_args(); res = {}
    if a.storyboard:
        sb = json.load(open(a.storyboard, encoding='utf-8'))
        if a.tiempos:
            pal = json.load(open(a.tiempos, encoding='utf-8'))['palabras']; i = 0; ant = sb.get('anticipo', .06); ini = []
            for e in sb['escenas']: ini.append(0.0 if i == 0 else max(0.0, pal[min(i, len(pal) - 1)]['ini'] - ant)); i += len(e['texto'].split())
            tot = pal[-1]['fin'] + sb.get('cola', .9)
            for k, e in enumerate(sb['escenas']): e['_ini'] = ini[k]; e['_fin'] = ini[k + 1] if k + 1 < len(ini) else tot
        else:
            t = 0.0
            for e in sb['escenas']: e['_ini'] = e.get('ini', t); e['_fin'] = e['_ini'] + e.get('dur', 3.0); t = e['_fin']
        p = analizar_plan(sb); res['plan'] = p
        print(f"PLAN · {p['eventos']} eventos visuales ({p['por_10s']} por cada 10 s) · hueco máximo {p['hueco_max']} s (en {p['en']} s) · puntaje {p['puntaje']}/100")
        if p['planos']: print('  planos:', ', '.join(f'{k} {v}' for k, v in p['planos'].items()))
        for av in p['avisos']: print('  ⚠', av)
        if not p['avisos']: print('  ✔ sin huecos largos')
    if a.video:
        m = medir_video(a.video, a.max)
        if not m: sys.exit('No pude leer fotogramas del video.')
        res['video'] = {k: v for k, v in m.items() if k != 'mov_por_s'}
        print(f"\nVIDEO · {m['archivo']} · {m['duracion']} s · {m['cortes']} cambios de escena ({m['cortes_min']}/min) · toma media {m['toma_media']} s (máx. {m['toma_max']} s)")
        print(f"  tiempo casi sin movimiento: {m['tiempo_quieto'] * 100:.0f} % · brillo {m['brillo']} · saturación {m['saturacion']} · contraste {m['contraste']} · variación de luz {m['variacion_luz']}")
        if m['zonas_muertas']: print('  ⚠ zonas muertas (≥ 2 s sin cambio):', ', '.join(f'{x}-{y} s' for x, y in m['zonas_muertas'][:6]))
        else: print('  ✔ sin zonas muertas')
        series = [('tu video', m['mov_por_s'])]
        if a.referencia:
            refs = [r for r in (medir_video(x, a.max) for x in a.referencia) if r]
            if refs:
                tabla, con = comparar(m, refs); print('\n' + tabla); res['comparacion'] = con
                print('\nCORRECCIONES' if con else '\n✔ estás dentro del ±30 % de las referencias en todo'); [print('  •', c) for c in con]
                series += [(r['archivo'], r['mov_por_s']) for r in refs[:3]]
        grafica(series, a.salida + '.png'); print('\n→', a.salida + '.png')
    json.dump(res, open(a.salida + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
