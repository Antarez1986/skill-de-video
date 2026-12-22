# -*- coding: utf-8 -*-
"""AUDIO PROFESIONAL: música que BAJA cuando habla la voz (con ataque y suelta suaves), efectos automáticos por acción y medidor de volumen.

Se activa en el storyboard con:
  "audio": {"ducking": true, "bajada_db": -12, "ataque": 0.07, "suelta": 0.45, "sfx_auto": true, "objetivo_lufs": -14}
  (sin esta clave el render usa el comportamiento anterior)

Medir cualquier video o audio:
  python3 scripts/audio_pro.py --medir salida/video.mp4 [--objetivo -14]
  → volumen integrado (LUFS), pico real (dBTP), rango (LU) y veredicto. Plataformas de video corto: -14 LUFS, pico ≤ -1 dBTP.
"""
import argparse, math, re, subprocess, sys
import numpy as np

CTRL = 200   # Hz de la curva de control


def ganancia_ducking(palabras, n, sr, bajada_db=-12.0, ataque=.07, suelta=.45, margen=.05):
    """Curva (n muestras) que multiplica a la música: 1.0 sin voz, 10^(bajada_db/20) con voz; transiciones suaves."""
    nc = int(n / sr * CTRL) + 2; obj = np.zeros(nc, np.float32)
    for p in palabras:
        i0 = max(0, int((p['ini'] - margen) * CTRL)); i1 = min(nc, int((p['fin'] + margen) * CTRL) + 1); obj[i0:i1] = 1.0
    # une huecos muy cortos entre palabras (no bombea entre sílabas)
    hueco = int(.18 * CTRL); idx = np.flatnonzero(obj > 0)
    if len(idx):
        for a, b in zip(idx[:-1], idx[1:]):
            if 1 < b - a <= hueco: obj[a:b] = 1.0
    ka = 1 - math.exp(-1 / (ataque * CTRL)); ks = 1 - math.exp(-1 / (suelta * CTRL)); y = 0.0; env = np.empty(nc, np.float32)
    for i in range(nc):
        y += ((ka if obj[i] > y else ks)) * (obj[i] - y); env[i] = y
    piso = 10 ** (bajada_db / 20.0)
    g = 1.0 - env * (1.0 - piso)
    return np.interp(np.arange(n) / sr * CTRL, np.arange(nc), g).astype(np.float32)


SFX_APARICION = {'operacion': 'pop', 'tarjeta': 'pop', 'tarjeta_paso': 'pop', 'etiqueta': 'pop', 'sello': 'impacto', 'quiz': 'pop',
                 'titulo_cine': 'riser', 'cierre': 'ding', 'pasos': 'tic', 'fraccion': 'pop', 'matriz': 'tic', 'confeti': 'chispa', 'marcador': 'tic'}


def eventos_sfx_auto(sb, ya=None):
    """Un sonido por acción: aparece una pieza gráfica → pop/tic; cambio de escena con transición → whoosh. No duplica sonidos ya pedidos a mano."""
    ev = []; ocupados = [(t, tp) for t, tp, v in (ya or [])]
    for i, e in enumerate(sb['escenas']):
        for c in e.get('capas', []):
            s = SFX_APARICION.get(c.get('tipo'))
            if not s: continue
            t = e['_ini'] + c.get('ini', 0.0) + .02
            if any(abs(t - t0) < .25 for t0, _ in ocupados): continue
            ev.append((t, s, .35 if s in ('pop', 'tic') else .5)); ocupados.append((t, s))
        tr = e.get('transicion') if i > 0 else None
        if tr and tr.get('sfx') is not False:
            t = e['_ini'] - .04
            if not any(abs(t - t0) < .25 for t0, _ in ocupados): ev.append((t, 'whoosh', .4)); ocupados.append((t, 'whoosh'))
    return ev


def medir(ruta):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', ruta, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    txt = r.stderr; fin = txt[txt.rfind('Summary:'):] if 'Summary:' in txt else txt
    def g(p):
        m = re.search(p, fin); return float(m.group(1)) if m else None
    return dict(lufs=g(r'I:\s+(-?[\d.]+) LUFS'), lra=g(r'LRA:\s+([\d.]+) LU'), pico=g(r'Peak:\s+(-?[\d.]+) dBFS'))


def veredicto(m, objetivo=-14.0):
    out = []; ok = True
    if m['lufs'] is None: return False, ['no se pudo medir']
    d = m['lufs'] - objetivo
    if abs(d) <= 1.0: out.append(f"volumen {m['lufs']:.1f} LUFS ✔ (objetivo {objetivo:g} ±1)")
    else: ok = False; out.append(f"volumen {m['lufs']:.1f} LUFS ✘ está {'alto' if d > 0 else 'bajo'} ({d:+.1f} LU respecto a {objetivo:g})")
    if m['pico'] is not None:
        if m['pico'] <= -1.0: out.append(f"pico {m['pico']:.1f} dBFS ✔ (≤ -1)")
        else: ok = False; out.append(f"pico {m['pico']:.1f} dBFS ✘ puede distorsionar (debe ser ≤ -1)")
    if m['lra'] is not None:
        if m['lra'] <= 9: out.append(f"rango {m['lra']:.1f} LU ✔ (parejo)")
        else: out.append(f"rango {m['lra']:.1f} LU ⚠ muy variable: la música tapa o se pierde la voz")
    return ok, out


def main():
    ap = argparse.ArgumentParser(description='Mide el volumen de un video/audio contra el estándar de video corto.')
    ap.add_argument('--medir', required=True); ap.add_argument('--objetivo', type=float, default=-14.0)
    a = ap.parse_args(); m = medir(a.medir); ok, lineas = veredicto(m, a.objetivo)
    print('\n'.join(('  ' + l) for l in lineas)); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
