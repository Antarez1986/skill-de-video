#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Instala y comprueba las herramientas de VOZ en tu equipo. No toca claves (esas van en variables de entorno).

  python3 scripts/instalar_voces.py --estado            # qué tienes y qué te falta
  python3 scripts/instalar_voces.py --todo              # edge + kokoro + limpieza con IA + whisper
  python3 scripts/instalar_voces.py --edge              # voces neuronales de Microsoft Edge (gratis, internet)
  python3 scripts/instalar_voces.py --kokoro            # voz local sin internet (modelo ~350 MB, una vez)
  python3 scripts/instalar_voces.py --limpieza          # modelo RNNoise (quitar ruido con IA, ~300 KB)
  python3 scripts/instalar_voces.py --whisper           # faster-whisper: tiempos exactos para voces grabadas
  python3 scripts/instalar_voces.py --piper es_MX-claude-high   # Piper (local) + esa voz
  python3 scripts/instalar_voces.py --chatterbox        # clonación local (pesado: usa torch)
"""
import argparse, importlib.util, os, shutil, subprocess, sys, urllib.request

CACHE = os.path.join(os.path.expanduser('~'), '.cache', 'estudio-shorts')
KOKORO = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'


def pip(*paquetes):
    for extra in ([], ['--break-system-packages']):
        r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *paquetes, *extra], capture_output=True, text=True)
        if r.returncode == 0: return True
        if 'externally-managed' not in (r.stderr + r.stdout): break
    print('  ✘ pip falló:', (r.stderr or r.stdout).strip().splitlines()[-1:] or ''); return False


def bajar(url, destino):
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    if os.path.exists(destino): print('  ya está', os.path.basename(destino)); return True
    print('  descargando', os.path.basename(destino), '…', flush=True)
    try: urllib.request.urlretrieve(url, destino); return True
    except Exception as e: print('  ✘ no pude descargar:', e); return False


def tiene(mod): return importlib.util.find_spec(mod) is not None


def estado():
    k = os.path.join(CACHE, 'kokoro')
    filas = [
        ('ffmpeg (obligatorio)', bool(shutil.which('ffmpeg')), 'brew/apt/winget install ffmpeg'),
        ('edge-tts (voces Edge, gratis)', tiene('edge_tts'), '--edge'),
        ('Kokoro (voz local) · paquete', tiene('kokoro_onnx') and tiene('soundfile'), '--kokoro'),
        ('Kokoro · modelo', os.path.exists(os.path.join(k, 'kokoro-v1.0.onnx')) and os.path.exists(os.path.join(k, 'voices-v1.0.bin')), '--kokoro'),
        ('Limpieza con IA (RNNoise) · modelo', os.path.exists(os.path.join(CACHE, 'rnnoise', 'bd.rnnn')), '--limpieza'),
        ('faster-whisper (tiempos exactos)', tiene('faster_whisper'), '--whisper'),
        ('Piper (local)', bool(shutil.which('piper')) or tiene('piper'), '--piper <voz>'),
        ('Chatterbox (clonar tu voz)', tiene('chatterbox'), '--chatterbox'),
        ('espeak-ng (solo pruebas)', bool(shutil.which('espeak-ng')), 'apt/brew install espeak-ng'),
    ]
    claves = [('GEMINI_API_KEY', 'Gemini TTS'), ('GOOGLE_TTS_API_KEY', 'Google Cloud Chirp 3 HD'), ('AZURE_SPEECH_KEY', 'Azure Speech'), ('ELEVENLABS_API_KEY', 'ElevenLabs')]
    print('Herramientas:')
    for n, ok, como in filas: print(f'  {"✅" if ok else "⬜"} {n}' + ('' if ok else f'   → {como}'))
    print('Servicios con clave (solo se muestra si existe, nunca su valor):')
    for v, n in claves: print(f'  {"✅" if os.environ.get(v) else "⬜"} {n}  ({v})')
    if not shutil.which('ffmpeg'): print('\n⚠ Sin ffmpeg nada funciona.')
    else:
        r = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
        print('  ffmpeg con arnndn (limpieza IA):', 'sí' if 'arnndn' in r else 'NO (actualiza ffmpeg)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for f in ('estado', 'todo', 'edge', 'kokoro', 'limpieza', 'whisper', 'chatterbox'): ap.add_argument('--' + f, action='store_true')
    ap.add_argument('--piper', metavar='VOZ', nargs='?', const='es_MX-claude-high')
    a = ap.parse_args()
    if not any(vars(a).values()): a.estado = True
    if a.todo: a.edge = a.kokoro = a.limpieza = a.whisper = True
    if a.edge: print('• edge-tts'); pip('edge-tts')
    if a.kokoro:
        print('• Kokoro'); pip('kokoro-onnx', 'soundfile')
        d = os.path.join(CACHE, 'kokoro')
        for n in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'): bajar(KOKORO + n, os.path.join(d, n))
    if a.limpieza:
        print('• Limpieza con IA (RNNoise)'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import mejorar_voz
        try: print('  ✔', mejorar_voz.modelo_rnnoise())
        except Exception as e: print('  ✘', e)
    if a.whisper: print('• faster-whisper'); pip('faster-whisper')
    if a.piper:
        print('• Piper'); pip('piper-tts')
        r = subprocess.run([sys.executable, '-m', 'piper.download_voices', a.piper], capture_output=True, text=True)
        print('  ', (r.stdout + r.stderr).strip().splitlines()[-1:] or 'listo', '\n   Úsala con:  --backend piper --modelo <ruta/a/', a.piper + '.onnx>')
    if a.chatterbox: print('• Chatterbox (descarga pesada)'); pip('chatterbox-tts')
    print(); estado()
