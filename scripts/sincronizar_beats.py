#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Detecta el TEMPO y los TIEMPOS (beats) de una música para que los golpes de cámara, flashes y cortes caigan «a ritmo».

  python3 scripts/sincronizar_beats.py --musica public/musica.wav --salida beats-musica.json
  python3 scripts/autopulir.py --storyboard storyboard.json --tiempos tiempos.json --beats beats-musica.json

Sin librerías extra (solo numpy + ffmpeg). Funciona mejor con música de pulso claro (bombo/percusión); con pads suaves da un tempo orientativo.
"""
import argparse, json, subprocess
import numpy as np


def cargar(ruta, sr=22050):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32), sr


def beats_de(ruta, bpm_min=70, bpm_max=170):
    x, sr = cargar(ruta); hop = 256; nfft = 1024
    if len(x) < nfft * 4: return 0.0, []
    ventana = np.hanning(nfft); n = (len(x) - nfft) // hop
    esp = np.abs(np.array([np.fft.rfft(x[i * hop:i * hop + nfft] * ventana) for i in range(n)]))
    dif = np.maximum(0, np.diff(np.log1p(esp * 20), axis=0))                      # cuánto «cambia» cada banda
    def limpia(v):
        v = np.convolve(v, np.ones(3) / 3, mode='same'); return np.maximum(v - np.convolve(v, np.ones(40) / 40, mode='same'), 0)
    flujo = limpia(dif.sum(axis=1)); bajo = limpia(dif[:, 1:16].sum(axis=1)); fs = sr / hop   # bajo ≈ 20-330 Hz (bombo, bajo)
    lags = np.arange(int(fs * 60 / bpm_max), int(fs * 60 / bpm_min) + 1)
    ac = np.array([np.dot(flujo[:-l], flujo[l:]) for l in lags]); ac = ac * (1 + .15 * np.log2(lags[0] * 2 / lags))     # leve preferencia por tempos medios
    lag = lags[int(np.argmax(ac))]; bpm = 60 * fs / lag
    # fase: el desplazamiento que más energía de onset acumula
    def fase_de(v):
        sumas = np.array([v[ph::lag].sum() for ph in range(lag)]); return int(np.argmax(sumas)), float(sumas.max() / (sumas.mean() + 1e-9))
    f_bajo, p_bajo = fase_de(bajo); f_todo, p_todo = fase_de(flujo)               # nos quedamos con la guía que marca el pulso más nítido
    fase = f_bajo if p_bajo >= p_todo * .9 else f_todo
    guia = bajo if p_bajo >= p_todo * .9 else flujo
    mejor = (-1, lag, fase)                                                       # refinamiento fino del periodo y la fase (más allá del fotograma entero)
    for p in np.arange(lag - 1.0, lag + 1.001, 0.02):
        for ph in np.arange(fase - 1.5, fase + 1.51, 0.5):
            pos = np.round(ph + p * np.arange(int((len(guia) - ph) / p))).astype(int); pos = pos[(pos >= 0) & (pos < len(guia))]
            v = guia[pos].sum()
            if v > mejor[0]: mejor = (v, p, ph)
    _, per, fase = mejor; bpm = 60 * fs / per
    desf = (nfft / 2 - hop) / sr                                                  # el pico del flujo llega un pelín después del golpe real
    beats = [round(max(0.0, (fase + k * per) / fs + desf), 3) for k in range(int((len(guia) - fase) / per) + 1)]
    return round(float(bpm), 1), beats


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--musica', required=True); ap.add_argument('--salida', default='beats-musica.json')
    a = ap.parse_args(); bpm, beats = beats_de(a.musica)
    json.dump({'bpm': bpm, 'beats': beats}, open(a.salida, 'w')); print(f'tempo ≈ {bpm} BPM · {len(beats)} tiempos → {a.salida}')
