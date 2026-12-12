#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Saca los TIEMPOS de cada palabra de la voz (para subtítulos y para cambiar de escena justo cuando toca).

  python3 scripts/alinear_voz.py --voz public/voz.wav --guion guion.txt --salida tiempos.json

Métodos (usa el mejor disponible, en este orden):
  1) faster-whisper  (pip install faster-whisper)  -> tiempos reales por palabra
  2) openai-whisper  (pip install openai-whisper)
  3) estimación      -> sin instalar nada: detecta dónde hay voz y reparte las palabras por peso silábico y pausas
El guion (texto) manda: las palabras del JSON son SIEMPRE las del guion (mismo orden y número), así las escenas encajan.
"""
import argparse, json, os, re, subprocess, sys, difflib
sys.path.insert(0, os.path.dirname(__file__))
from lib_referencias import normalizar


def duracion(voz):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', voz],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def cargar_mono(voz, sr=16000):
    import numpy as np
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', voz, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32), sr


def analizar(x, sr=16000, rel=0.05, min_pausa=0.14):
    """Devuelve (inicio_voz, fin_voz, pausas[(ini,fin)]) a partir de la energía de la señal (adaptativo: no depende del volumen)."""
    import numpy as np
    hop = int(sr * 0.01); n = len(x) // hop
    if n == 0: return 0.0, 0.0, []
    rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(axis=1))
    thr = max(np.percentile(rms, 95) * rel, 1e-5)
    vox = rms > thr
    # rellenar huecos < 60 ms dentro de la voz (consonantes oclusivas) y quitar chispas < 40 ms
    runs = []; ini = None
    for k, v in enumerate(vox):
        if v and ini is None: ini = k
        if (not v) and ini is not None: runs.append([ini, k]); ini = None
    if ini is not None: runs.append([ini, n])
    fus = []
    for r in runs:
        if fus and r[0] - fus[-1][1] < 6: fus[-1][1] = r[1]
        else: fus.append(r)
    fus = [r for r in fus if r[1] - r[0] >= 4]
    if not fus: return 0.0, n * 0.01, []
    pausas = [(a[1] * 0.01, b[0] * 0.01) for a, b in zip(fus, fus[1:]) if (b[0] - a[1]) * 0.01 >= min_pausa]
    return fus[0][0] * 0.01, fus[-1][1] * 0.01, pausas


def region_voz(voz, umbral='-38dB'):
    x, sr = cargar_mono(voz); a, b, p = analizar(x, sr); return a, b, p


def pesos(palabras):
    out = []
    for p in palabras:
        limpia = re.sub(r'[^\wáéíóúüñ]', '', p.lower())
        silabas = max(1, len(re.findall(r'[aeiouáéíóúü]+', limpia)))
        w = silabas + 0.25 * len(limpia) / 4
        pausa = 0.0
        if re.search(r'[.!?…]$', p): pausa = 2.2
        elif re.search(r'[,;:—-]$', p): pausa = 1.0
        out.append((w, pausa))
    return out


def estimar_array(palabras, x, sr=16000, t0=0.0):
    """Tiempos por palabra: reparte por sílabas y se ENGANCHA a las pausas reales detectadas en el audio
    (mucho más preciso que repartir a ojo). t0 desplaza todos los tiempos (útil si x es un trozo de un audio mayor)."""
    ini_v, fin_v, pausas = analizar(x, sr)
    pw = pesos(palabras); n = len(palabras)
    ini_i = [0]; fin_i = []  # (no usado)
    anclas = []  # (índice de la última palabra antes de la pausa, pausa_ini, pausa_fin)
    ultimo_fin = ini_v; usadas = 0
    k = 0
    while k < n:
        w_pausa = pw[k][1]
        if w_pausa > 0 and k < n - 1:
            resto = sum(w + p for w, p in pw[k + 1:]) + 1e-9
            hasta = sum(w + (p if i < k else 0) for i, (w, p) in enumerate(pw[:k + 1]) if i > (anclas[-1][0] if anclas else -1))
            span = fin_v - ultimo_fin
            tot = hasta + resto
            esperado = ultimo_fin + span * hasta / tot
            tol = (0.14 if w_pausa >= 2 else 0.07) * (fin_v - ini_v)
            mejor = None
            for (ps, pe) in pausas[usadas:]:
                if ps < ultimo_fin: continue
                if abs((ps + pe) / 2 - esperado) <= tol and (w_pausa >= 2 or pe - ps >= 0.16):
                    if mejor is None or abs((ps + pe) / 2 - esperado) < abs((mejor[0] + mejor[1]) / 2 - esperado): mejor = (ps, pe)
            if mejor:
                anclas.append((k, mejor[0], mejor[1])); ultimo_fin = mejor[1]; usadas = pausas.index(mejor) + 1
        k += 1
    # repartir palabras por tramos entre anclas
    res = [None] * n; ini_tramo = 0; t_ini = ini_v
    cortes = anclas + [(n - 1, fin_v, fin_v)]
    for (idx, ps, pe) in cortes:
        tramo = list(range(ini_tramo, idx + 1))
        if tramo:
            ws = [pw[j][0] + (pw[j][1] * 0.6 if j < idx else 0) for j in tramo]; tot = sum(ws) or 1
            t = t_ini; dur = max(0.05, ps - t_ini)
            for j, w in zip(tramo, ws):
                res[j] = (t, t + dur * w / tot); t += dur * w / tot
        ini_tramo = idx + 1; t_ini = pe
    return [{'t': p, 'ini': round(t0 + a, 3), 'fin': round(t0 + b, 3)} for p, (a, b) in zip(palabras, res)]


def estimar(palabras, voz):
    x, sr = cargar_mono(voz)
    return estimar_array(palabras, x, sr), 'estimado (energía + pausas)'


def mapear_a_guion(palabras, ws):
    """Casa las palabras que devolvió un reconocedor/TTS (ws = [(texto, ini, fin)]) con las del guion (mismo orden y número).
    Las que no casan se interpolan entre sus vecinas."""
    a = [normalizar(p)[0] if normalizar(p) else p for p in palabras]
    b = [normalizar(w[0])[0] if normalizar(w[0]) else w[0] for w in ws]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    tiempos = [None] * len(palabras)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1): tiempos[i1 + k] = (ws[j1 + k][1], ws[j1 + k][2])
    # interpolar huecos
    n = len(palabras); i = 0
    while i < n:
        if tiempos[i] is None:
            j = i
            while j < n and tiempos[j] is None: j += 1
            t0 = tiempos[i - 1][1] if i > 0 else 0.0
            t1 = tiempos[j][0] if j < n else (ws[-1][2] if ws else t0 + 1)
            for k in range(i, j):
                f0 = (k - i) / (j - i); f1 = (k - i + 1) / (j - i)
                tiempos[k] = (t0 + (t1 - t0) * f0, t0 + (t1 - t0) * f1)
            i = j
        else: i += 1
    return [(t[0], t[1]) for t in tiempos]


def con_whisper(palabras, voz):
    ws = []
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel('small', compute_type='int8')
        segs, _ = m.transcribe(voz, language='es', word_timestamps=True)
        for s in segs:
            for w in s.words: ws.append((w.word.strip(), w.start, w.end))
        metodo = 'faster-whisper'
    except ImportError:
        try:
            import whisper
            mod = whisper.load_model('small')
            r = mod.transcribe(voz, language='es', word_timestamps=True)
            for s in r['segments']:
                for w in s['words']: ws.append((w['word'].strip(), w['start'], w['end']))
            metodo = 'openai-whisper'
        except ImportError:
            return None, None
    if not ws: return None, None
    tiempos = mapear_a_guion(palabras, ws)
    return [{'t': p, 'ini': round(t[0], 3), 'fin': round(t[1], 3)} for p, t in zip(palabras, tiempos)], metodo


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--voz', required=True)
    ap.add_argument('--guion', required=True, help='texto del guion (.txt), tal cual se locutó')
    ap.add_argument('--salida', default='tiempos.json')
    ap.add_argument('--solo-estimar', action='store_true')
    a = ap.parse_args()
    palabras = open(a.guion, encoding='utf-8').read().split()
    res, metodo = (None, None) if a.solo_estimar else con_whisper(palabras, a.voz)
    if res is None:
        res, metodo = estimar(palabras, a.voz)
    out = {'metodo': metodo, 'duracion': round(duracion(a.voz), 3), 'palabras': res}
    json.dump(out, open(a.salida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(res)} palabras · método: {metodo} · voz {out["duracion"]}s → {a.salida}')
    if metodo == 'estimado':
        print('Aviso: tiempos ESTIMADOS (±0.3 s). Para precisión exacta: pip install faster-whisper y repite.')
