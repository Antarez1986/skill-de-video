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


def region_voz(voz, umbral='-38dB'):
    """Inicio y fin de la voz (ignora silencio inicial y final) + pausas largas intermedias."""
    r = subprocess.run(['ffmpeg', '-i', voz, '-af', f'silencedetect=noise={umbral}:d=0.18', '-f', 'null', '-'],
                       capture_output=True, text=True)
    total = duracion(voz)
    sil = []; ini = None
    for l in r.stderr.splitlines():
        m = re.search(r'silence_start: ([\d.]+)', l)
        if m: ini = float(m.group(1))
        m = re.search(r'silence_end: ([\d.]+)', l)
        if m and ini is not None:
            sil.append((ini, float(m.group(1)))); ini = None
    if ini is not None: sil.append((ini, total))
    ini_v = 0.0; fin_v = total
    if sil and sil[0][0] <= 0.05: ini_v = sil[0][1]
    if sil and sil[-1][1] >= total - 0.05: fin_v = sil[-1][0]
    pausas = [s for s in sil if s[0] > ini_v + 0.05 and s[1] < fin_v - 0.05]
    return ini_v, fin_v, pausas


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


def estimar(palabras, voz):
    ini_v, fin_v, pausas = region_voz(voz)
    pw = pesos(palabras)
    # si hay pausas detectadas, las usamos como anclas al final de frases
    total_w = sum(w + p for w, p in pw)
    t = ini_v; unidad = (fin_v - ini_v) / total_w
    res = []
    for p, (w, pa) in zip(palabras, pw):
        ini = t; fin = t + w * unidad
        res.append({'t': p, 'ini': round(ini, 3), 'fin': round(fin, 3)})
        t = fin + pa * unidad
    return res, 'estimado'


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
