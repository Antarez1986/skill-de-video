#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueba rápida de que TODO funciona en tu equipo (≈ 1 min). Ejecútala tras instalar la skill o tras tocar scripts.

  python3 scripts/autotest.py
"""
import json, os, shutil, subprocess, sys, tempfile, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..'))
sys.path.insert(0, AQUI)
ok = fallos = 0


def prueba(nombre, fn):
    global ok, fallos
    t = time.time()
    try:
        r = fn(); ok += 1; print(f'  ✅ {nombre}' + (f' — {r}' if r else '') + f'  ({time.time() - t:.1f}s)')
    except Exception as e:
        fallos += 1; print(f'  ❌ {nombre}: {e}')


def t_deps():
    for m in ('PIL', 'numpy'): __import__(m)
    for b in ('ffmpeg', 'ffprobe'):
        if not shutil.which(b): raise RuntimeError(f'falta {b}')
    return 'Pillow, numpy, ffmpeg'


def t_imagenes():
    from lib_referencias import resolver, cargar_indice
    for r in ('assets/characters/sakura/run_00.png', 'assets/environment/backgrounds/themes/montanas_night.png'):
        if not resolver(r): raise RuntimeError('no encuentro ' + r)
    return f'{len(cargar_indice())} imágenes indexadas'


def t_tts():
    from texto_tts import normalizar
    r = normalizar('En 1964 midió 5 m: a² + b² = c²')
    assert 'mil novecientos sesenta y cuatro' in r and 'cinco metros' in r and 'al cuadrado' in r, r
    return r[:50]


def t_sfx():
    import generar_sfx as g
    d = tempfile.mkdtemp(); g.guardar(g.whoosh(), os.path.join(d, 'w.wav')); assert os.path.getsize(os.path.join(d, 'w.wav')) > 1000


def t_voz():
    if not shutil.which('espeak-ng'): return 'omitida (sin espeak-ng; no es obligatorio)'
    d = tempfile.mkdtemp(); g = os.path.join(d, 'g.txt'); open(g, 'w').write('Hola mundo.\nEsto es una prueba.\n')
    r = subprocess.run([sys.executable, os.path.join(AQUI, 'generar_voz.py'), '--guion', g, '--backend', 'espeak', '--salida', os.path.join(d, 'voz.wav'), '--tiempos', os.path.join(d, 't.json')], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-300:])
    t = json.load(open(os.path.join(d, 't.json'))); assert len(t['palabras']) == 6 and len(t['frases']) == 2
    return f"{t['duracion']} s, {len(t['palabras'])} palabras"


def t_voz_motores():
    if not shutil.which('espeak-ng'): return 'omitida (sin espeak-ng)'
    d = tempfile.mkdtemp(); g = os.path.join(d, 'g.txt'); open(g, 'w').write('Hola mundo.\nEsto es una prueba.\n')
    vd = os.path.join(d, 'voces'); os.makedirs(vd)
    for i, f in enumerate(('Hola mundo.', 'Esto es una prueba.'), 1): subprocess.run(['espeak-ng', '-v', 'es', '-w', os.path.join(vd, f'0{i}.wav'), f], check=True)
    for extra in (['--backend', 'carpeta', '--carpeta', vd], ['--backend', 'comando', '--comando', 'espeak-ng -v es -w {salida} {texto}']):
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'generar_voz.py'), '--guion', g, '--salida', os.path.join(d, 'v.wav'), '--tiempos', os.path.join(d, 't.json'), *extra], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(extra[1] + ': ' + (r.stdout + r.stderr)[-200:])
    return 'carpeta + comando'


def t_ruido_ia():
    import numpy as np, wave, mejorar_voz
    try: mejorar_voz.modelo_rnnoise()
    except Exception: return 'omitida (sin internet para bajar el modelo; instalar_voces.py --limpieza)'
    d = tempfile.mkdtemp(); e = os.path.join(d, 'e.wav'); s = os.path.join(d, 's.wav')
    rng = np.random.default_rng(0); x = (rng.standard_normal(44100 * 2) * 0.05).astype('float32')
    with wave.open(e, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((x * 32767).astype('<i2').tobytes())
    mejorar_voz.mejorar(e, s, 'neutro', ruido_ia=True)
    assert os.path.getsize(s) > 1000
    return 'arnndn funciona'


def t_laboratorio():
    if not shutil.which('espeak-ng'): return 'omitida (sin espeak-ng)'
    d = tempfile.mkdtemp()
    r = subprocess.run([sys.executable, os.path.join(AQUI, 'probar_voces.py'), '--motores', 'espeak', '--salida', d, '--texto', 'Hola, esta es una prueba.'], capture_output=True, text=True)
    if r.returncode or not os.path.exists(os.path.join(d, 'index.html')): raise RuntimeError((r.stdout + r.stderr)[-300:])
    assert '<audio' in open(os.path.join(d, 'index.html'), encoding='utf-8').read()
    return 'index.html con reproductores'


def render_un_fotograma(plantilla, seg):
    d = tempfile.mkdtemp(); out = os.path.join(d, 'f.png')
    r = subprocess.run([sys.executable, os.path.join(AQUI, 'render_short.py'), '--storyboard', os.path.join(RAIZ, 'plantillas', plantilla), '--borrador', '--solo-fotograma', str(seg), '--salida', out], capture_output=True, text=True)
    if r.returncode or not os.path.exists(out): raise RuntimeError((r.stderr or r.stdout)[-400:])
    if 'No encuentro' in r.stdout: raise RuntimeError(r.stdout[-300:])


if __name__ == '__main__':
    print('Autotest de estudio-shorts')
    prueba('dependencias', t_deps); prueba('banco de imágenes', t_imagenes); prueba('normalizador de texto para voz', t_tts)
    prueba('sonidos propios', t_sfx); prueba('generar voz + tiempos (espeak)', t_voz)
    prueba('motores de voz carpeta y comando', t_voz_motores); prueba('limpieza de ruido con IA', t_ruido_ia); prueba('laboratorio de voces', t_laboratorio)
    prueba('render: historia de ejemplo', lambda: render_un_fotograma('historia-ejemplo.json', 3.0))
    prueba('render: lección de Pitágoras', lambda: render_un_fotograma('leccion-pitagoras.json', 20.0))
    prueba('render: efectos de cámara', lambda: render_un_fotograma('demo-camara.json', 11.0))
    def t_motores():
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'probar_motores.py')], capture_output=True, text=True)
        if r.returncode: raise RuntimeError((r.stdout + r.stderr)[-300:])
        return 'tema → historia → storyboard → fotograma'
    if os.path.exists(os.path.join(AQUI, 'probar_motores.py')): prueba('motor de historias + storyboard automático', t_motores)
    print(f'\n{ok} bien · {fallos} con problemas'); sys.exit(1 if fallos else 0)
