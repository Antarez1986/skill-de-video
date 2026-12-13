#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deja la voz «de radio»: limpia, ecualiza, comprime, quita sibilancias y normaliza. Solo necesita ffmpeg.

  python3 scripts/mejorar_voz.py --entrada public/voz_cruda.wav --salida public/voz.wav --perfil locucion
  python3 scripts/mejorar_voz.py -e voz_cruda.wav -s voz.wav --perfil energico --ritmo 1.06 --acortar-pausas

Perfiles:  locucion (equilibrado) · energico (más presencia, shorts rápidos) · calido (graves, misterio/calma) · podcast (voz con cuerpo)
           infantil (brillante y suave, clases para niños) · radio (muy compacta) · grabada (tu micrófono: quita ruido y zumbido) · neutro (solo normaliza)
Limpieza con IA:  --ruido-ia  (RNNoise vía ffmpeg `arnndn`; descarga un modelo de ~300 KB una sola vez) — ideal para voz grabada con ruido de fondo.
IMPORTANTE: si cambias el ritmo o acortas pausas, los tiempos cambian → ejecuta esto ANTES de alinear_voz.py.
            (Sin --ritmo ni --acortar-pausas los tiempos NO cambian y puedes usarlo después.)
"""
import argparse, os, re, subprocess, sys

PERFILES = {
    'locucion': dict(hp=80, ruido=False, eq=[(220, -2.0, 1.0), (3200, 2.5, 1.2), (8500, 1.0, 1.5)], deess=0.35, comp=(0.1, 3, 5, 90, 2.5)),
    'energico': dict(hp=90, ruido=False, eq=[(200, -3.0, 1.0), (3500, 3.5, 1.2), (9000, 1.5, 1.5)], deess=0.45, comp=(0.08, 4, 3, 70, 3.0)),
    'calido':   dict(hp=70, ruido=False, eq=[(140, 2.5, 0.9), (250, -1.0, 1.0), (3000, 1.5, 1.2)], deess=0.30, comp=(0.12, 2.5, 8, 110, 2.0)),
    'grabada':  dict(hp=90, ruido=True, eq=[(250, -2.5, 1.0), (3200, 2.5, 1.2)], deess=0.45, comp=(0.1, 3, 5, 90, 3.0)),
    'podcast':  dict(hp=80, ruido=False, eq=[(120, 2.0, 0.9), (250, -1.5, 1.0), (3500, 2.0, 1.2), (10000, 1.5, 1.5)], deess=0.40, comp=(0.09, 3.5, 4, 80, 3.0)),
    'infantil': dict(hp=100, ruido=False, eq=[(250, -1.5, 1.0), (4000, 3.0, 1.1), (9500, 2.0, 1.5)], deess=0.40, comp=(0.12, 2.5, 6, 100, 2.0)),
    'radio':    dict(hp=110, ruido=False, eq=[(180, -3.0, 1.0), (2800, 3.5, 1.0), (7500, -1.0, 1.5)], deess=0.50, comp=(0.07, 5, 2, 60, 3.5)),
    'neutro':   dict(hp=60, ruido=False, eq=[], deess=0.0, comp=None),
}


def stats(ruta):
    r = subprocess.run(['ffmpeg', '-i', ruta, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr); p = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r.stderr)
    d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', ruta], capture_output=True, text=True)
    return (float(i[-1]) if i else None, float(p[-1]) if p else None, float(d.stdout.strip() or 0))


RN_URL = 'https://raw.githubusercontent.com/GregorR/rnnoise-models/master/beguiling-drafter-2018-08-30/bd.rnnn'


def modelo_rnnoise():
    """Ruta del modelo RNNoise (se descarga la primera vez desde GitHub)."""
    d = os.path.join(os.path.expanduser('~'), '.cache', 'estudio-shorts', 'rnnoise'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'bd.rnnn')
    if not os.path.exists(p):
        import urllib.request
        try: urllib.request.urlretrieve(RN_URL, p)
        except Exception as e: raise RuntimeError(f'No pude descargar el modelo de limpieza ({e}). Descárgalo a mano de {RN_URL} y guárdalo en {p}')
    return p


def construir(perfil, ritmo, acortar, sala, aire, objetivo_lufs, ruido_ia=False):
    P = PERFILES[perfil]; f = [f"highpass=f={P['hp']}"]
    if ruido_ia:
        mp = modelo_rnnoise().replace('\\', '/').replace(':', '\\:')   # ffmpeg exige escapar «:» (rutas de Windows)
        f.append(f'arnndn=m={mp}')
    if P['ruido']: f.append('afftdn=nr=14:nf=-32')
    if P['deess']: f.append(f"deesser=i={P['deess']}:m=0.5:f=0.5")
    for fr, g, w in P['eq']: f.append(f'equalizer=f={fr}:t=q:w={w}:g={g}')
    if P['comp']:
        th, ra, at, re_, mk = P['comp']; f.append(f'acompressor=threshold={th}:ratio={ra}:attack={at}:release={re_}:makeup={mk}')
    if acortar: f.append('silenceremove=stop_periods=-1:stop_duration=0.6:stop_threshold=-45dB:stop_silence=0.35')
    if abs(ritmo - 1.0) > 0.005: f.append(f'atempo={ritmo}')
    if sala > 0: f.append(f'aecho=0.85:{0.8 + 0.1 * sala:.2f}:{int(25 + 45 * sala)}|{int(60 + 80 * sala)}:{0.12 * sala + 0.03:.2f}|{0.07 * sala + 0.02:.2f}')
    if aire > 0: f.append(f'adelay={int(aire * 1000)}|{int(aire * 1000)}')
    f.append(f'loudnorm=I={objetivo_lufs}:TP=-1.5:LRA=7'); f.append('alimiter=limit=0.89:level=disabled')
    return ','.join(f)


def mejorar(entrada, salida, perfil='locucion', ritmo=1.0, acortar=False, sala=0.0, aire=0.0, lufs=-16, ruido_ia=False, sr=44100):
    filtro = construir(perfil, ritmo, acortar, sala, aire, lufs, ruido_ia)
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', entrada, '-af', filtro, '-ar', str(sr), '-ac', '1', '-c:a', 'pcm_s16le', salida], capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError('ffmpeg falló:\n' + r.stderr[-600:])
    return filtro


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--entrada', '-e', required=True); ap.add_argument('--salida', '-s', required=True)
    ap.add_argument('--perfil', default='locucion', choices=sorted(PERFILES))
    ap.add_argument('--ritmo', type=float, default=1.0, help='1.0 = igual · 1.08 = 8 %% más rápida (rango sensato 0.85-1.2)')
    ap.add_argument('--acortar-pausas', action='store_true', help='recorta silencios largos (>0,6 s) a 0,35 s')
    ap.add_argument('--sala', type=float, default=0.0, help='0-1: un poco de ambiente/eco de habitación')
    ap.add_argument('--aire-inicial', type=float, default=0.0, help='segundos de silencio al principio')
    ap.add_argument('--ruido-ia', action='store_true', help='quita ruido de fondo con IA (RNNoise)')
    ap.add_argument('--sr', type=int, default=44100, choices=[44100, 48000], help='frecuencia de muestreo de salida')
    ap.add_argument('--lufs', type=float, default=-16, help='sonoridad objetivo de la voz sola (la mezcla final queda en -14)')
    a = ap.parse_args()
    if not 0.8 <= a.ritmo <= 1.25: sys.exit('--ritmo fuera de rango (0.8-1.25): suena artificial. Mejor regenera la voz más lenta/rápida.')
    antes = stats(a.entrada)
    mejorar(a.entrada, a.salida, a.perfil, a.ritmo, a.acortar_pausas, a.sala, a.aire_inicial, a.lufs, a.ruido_ia, a.sr)
    despues = stats(a.salida)
    print(f'antes:   {antes[0]} LUFS · pico {antes[1]} dBFS · {antes[2]:.1f} s')
    print(f'después: {despues[0]} LUFS · pico {despues[1]} dBFS · {despues[2]:.1f} s  (perfil {a.perfil})')
    if a.ritmo != 1.0 or a.acortar_pausas: print('⚠ Cambió la duración: vuelve a ejecutar alinear_voz.py.')
