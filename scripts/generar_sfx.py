#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera SONIDOS PROPIOS (sin descargar nada, sin derechos de autor) y una cama musical simple.

  python3 scripts/generar_sfx.py --todos --salida public/sfx
  python3 scripts/generar_sfx.py --musica misterio --dur 45 --salida public/musica_misterio.wav
Climas de música: misterio · epico · calma · tension · alegre

Sonidos: whoosh, impacto, pop, ding, riser, latido, tic, chispa, papel, campana, golpe_madera, bajada
"""
import argparse, os, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-t / max(r, 1e-4))
    return e


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s; y[i] = s
    return y


def lp_fast(x, fc):  # filtro de media móvil rápido (aprox.)
    k = max(1, int(SR / max(fc, 50) / 2))
    return np.convolve(x, np.ones(k) / k, mode='same')


def norm(x, pico=0.8):
    m = np.max(np.abs(x)) or 1
    return (x / m * pico).astype(np.float32)


def whoosh(dur=0.7):
    n = int(SR * dur); t = np.arange(n) / SR
    ruido = rng.standard_normal(n)
    out = np.zeros(n)
    for fc, w in ((400, 1), (1500, .8), (4000, .5)):
        out += lp_fast(ruido, fc) * w
    sw = np.sin(np.pi * t / dur) ** 2
    return norm(out * sw * (0.4 + 0.6 * t / dur))


def impacto(dur=0.9):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 120 * np.exp(-t * 5) + 38
    cuerpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .22)
    golpe = lp_fast(rng.standard_normal(n), 3000) * env(n, .001, .05) * .7
    return norm(cuerpo + golpe)


def pop(dur=0.18):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 25) + 250
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .04))


def ding(dur=1.2):
    n = int(SR * dur); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1319, 1), (2637, .35), (3951, .15)))
    return norm(s * env(n, .002, .45))


def campana(dur=2.0):
    n = int(SR * dur); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((220, 1), (554, .6), (660, .4), (1102, .25), (1990, .12)))
    return norm(s * env(n, .003, .8))


def riser(dur=1.6):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 200 + 1800 * (t / dur) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * .6 + lp_fast(rng.standard_normal(n), 2500) * (t / dur) * .8
    return norm(s * (t / dur) ** 1.3)


def bajada(dur=1.0):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 3.2) + 60
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .003, .5))


def latido(dur=1.0):
    n = int(SR * dur); out = np.zeros(n)
    for off in (0.0, 0.22):
        i = int(off * SR); m = int(0.25 * SR); t = np.arange(m) / SR
        out[i:i + m] += np.sin(2 * np.pi * (70 * np.exp(-t * 9) + 40) * t) * env(m, .004, .07)
    return norm(out)


def tic(dur=0.08):
    n = int(SR * dur)
    return norm(lp_fast(rng.standard_normal(n), 6000) * env(n, .0005, .01))


def chispa(dur=0.6):
    n = int(SR * dur); t = np.arange(n) / SR; out = np.zeros(n)
    for _ in range(14):
        i = int(rng.uniform(0, n * .8)); f = rng.uniform(2500, 7000); m = min(int(.08 * SR), n - i)
        tt = np.arange(m) / SR; out[i:i + m] += np.sin(2 * np.pi * f * tt) * env(m, .001, .02)
    return norm(out)


def papel(dur=0.35):
    n = int(SR * dur)
    r = rng.standard_normal(n) - lp_fast(rng.standard_normal(n), 800)
    return norm(r * env(n, .02, .12))


def golpe_madera(dur=0.25):
    n = int(SR * dur); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 330 * t) * env(n, .001, .03) + np.sin(2 * np.pi * 660 * t) * env(n, .001, .02) * .5
    return norm(s + lp_fast(rng.standard_normal(n), 2000) * env(n, .001, .01) * .6)


SFX = dict(whoosh=whoosh, impacto=impacto, pop=pop, ding=ding, riser=riser, latido=latido, tic=tic,
           chispa=chispa, papel=papel, campana=campana, golpe_madera=golpe_madera, bajada=bajada)

CLIMAS = {  # notas MIDI de acordes en bucle, tempo (s por acorde)
    'misterio': ([[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]], 5.0),
    'epico':    ([[50, 57, 62], [46, 53, 58], [48, 55, 60], [45, 52, 57]], 4.0),
    'calma':    ([[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]], 6.0),
    'tension':  ([[45, 51, 57], [46, 52, 58], [45, 51, 57], [43, 49, 55]], 3.0),
    'alegre':   ([[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67]], 3.0),
}


def musica(clima='misterio', dur=40.0, bpm=None):
    acordes, paso = CLIMAS.get(clima, CLIMAS['misterio'])
    n = int(SR * dur); t = np.arange(n) / SR; out = np.zeros(n)
    i = 0; k = 0
    while i < n:
        m = min(int(paso * SR), n - i); tt = np.arange(m) / SR
        seg = np.zeros(m)
        for nota in acordes[k % len(acordes)]:
            f = 440 * 2 ** ((nota - 69) / 12)
            for det in (-0.4, 0.0, 0.4):
                seg += np.sin(2 * np.pi * (f + det) * tt + rng.uniform(0, 6)) * .12
            seg += np.sin(2 * np.pi * f / 2 * tt) * .10
        a = np.minimum(tt / 1.2, 1) * np.minimum((paso - tt) / 1.2, 1).clip(0, 1)
        out[i:i + m] += seg * a
        i += m; k += 1
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * t / 7)
    out = norm(out * lfo, 0.5)
    if bpm:   # pulso rítmico: bombo en cada tiempo y hi-hat a contratiempo (la cuadrícula queda en beats.json)
        paso = 60.0 / bpm; perc = np.zeros(n, np.float32)
        kick = (np.sin(2 * np.pi * np.cumsum(120 * np.exp(-np.arange(int(.22 * SR)) / SR * 22) + 45) / SR) * np.exp(-np.arange(int(.22 * SR)) / SR * 14)).astype(np.float32)
        hat = (lp_fast(rng.standard_normal(int(.05 * SR)), 9000) * np.exp(-np.arange(int(.05 * SR)) / SR * 70)).astype(np.float32)
        k = 0
        while k * paso < dur:
            i = int(k * paso * SR); perc[i:i + len(kick)] += kick[:max(0, n - i)][:len(kick)] * (.55 if k % 4 == 0 else .38)
            j = int((k + .5) * paso * SR)
            if j < n: perc[j:j + len(hat)] += hat[:max(0, n - j)][:len(hat)] * .18
            k += 1
        out = norm(out * .75 + perc[:n], 0.5)
    return out


def guardar(x, ruta):
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--todos', action='store_true')
    ap.add_argument('--uno', choices=sorted(SFX))
    ap.add_argument('--musica', choices=sorted(CLIMAS))
    ap.add_argument('--dur', type=float, default=40)
    ap.add_argument('--bpm', type=float, help='añade pulso rítmico (bombo + hi-hat) y escribe <archivo>.beats.json')
    ap.add_argument('--salida', default='public/sfx')
    a = ap.parse_args()
    if a.todos:
        for k, f in SFX.items():
            guardar(f(), os.path.join(a.salida, k + '.wav')); print('✔', k)
    if a.uno:
        guardar(SFX[a.uno](), os.path.join(a.salida, a.uno + '.wav')); print('✔', a.uno)
    if a.musica:
        ruta_m = a.salida if a.salida.endswith('.wav') else os.path.join(a.salida, f'musica_{a.musica}.wav')
        guardar(musica(a.musica, a.dur, a.bpm), ruta_m)
        if a.bpm:
            import json
            json.dump({'bpm': a.bpm, 'beats': [round(k * 60.0 / a.bpm, 3) for k in range(int(a.dur * a.bpm / 60) + 1)]}, open(ruta_m[:-4] + '.beats.json', 'w'))
        print('✔ música', a.musica)
