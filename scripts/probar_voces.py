#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LABORATORIO DE VOCES: genera la MISMA frase con muchas voces y te deja ESCUCHAR y elegir (abre muestras/index.html).

  python3 scripts/probar_voces.py                              # todas las que tengas disponibles (edge, kokoro, google…)
  python3 scripts/probar_voces.py --motores edge,kokoro --salida muestras
  python3 scripts/probar_voces.py --texto "Tu frase de prueba, con números 25 y una pregunta, ¿ves?"
  python3 scripts/probar_voces.py --edge-todas                 # todas las voces en español de Edge (necesita internet)
  python3 scripts/probar_voces.py --motores gemini --voces Charon,Kore,Puck --estilo "Di con acento colombiano neutro, cálido"

Cada muestra pasa por el mismo «mastering» (mejorar_voz, perfil locución) para compararlas en igualdad de condiciones.
El HTML muestra un fragmento listo para copiar a tu voz.json. Lo que no tengas configurado se omite con el motivo.
"""
import argparse, html, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_voz as G
import mejorar_voz as M
from texto_tts import normalizar, cargar_pron

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TEXTO = ('Nadie se atrevía a cruzar ese puente… ¿o sí? En 1964, Sakura respiró hondo y dijo: «¡Vamos, equipo!». '
         'Veinticinco cuadraditos, 5 metros, y una sorpresa al final.')


def disponible(motor):
    if motor == 'edge': return (importlib.util.find_spec('edge_tts') is not None, 'pip install edge-tts')
    if motor == 'kokoro':
        d = os.path.join(os.path.expanduser('~'), '.cache', 'estudio-shorts', 'kokoro')
        ok = importlib.util.find_spec('kokoro_onnx') is not None and os.path.exists(os.path.join(d, 'kokoro-v1.0.onnx'))
        return ok, 'python3 scripts/instalar_voces.py --kokoro'
    if motor == 'google': return bool(os.environ.get('GOOGLE_TTS_API_KEY')), 'define GOOGLE_TTS_API_KEY'
    if motor == 'gemini': return bool(os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')), 'define GEMINI_API_KEY'
    if motor == 'azure': return bool(os.environ.get('AZURE_SPEECH_KEY') and os.environ.get('AZURE_SPEECH_REGION')), 'define AZURE_SPEECH_KEY y AZURE_SPEECH_REGION'
    if motor == 'espeak': return shutil.which('espeak-ng') is not None, 'instala espeak-ng'
    return False, 'pasa --voces con ids concretos'


def medir(ruta):
    l, p, d = M.stats(ruta); return l, p, d


def muestra(motor, voz, texto, carpeta, estilo=None, perfil='locucion'):
    cfg = {'backend': motor, 'voz': voz, 'estilo': estilo, 'velocidad': 1.0, 'tono': '+0Hz'}
    x, _ = G.BACKENDS[motor](texto, dict(cfg, _indice=1))
    tmp = tempfile.mktemp(suffix='.wav'); G.guardar_wav(x, tmp)
    nombre = re.sub(r'[^A-Za-z0-9_.-]+', '_', f'{motor}__{voz}') + '.wav'
    ruta = os.path.join(carpeta, nombre); M.mejorar(tmp, ruta, perfil); os.remove(tmp)
    return nombre, ruta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--texto', default=TEXTO); ap.add_argument('--salida', default='muestras')
    ap.add_argument('--motores', help='lista separada por comas (por defecto: los que tengas disponibles)')
    ap.add_argument('--voces', help='voces concretas (ids separados por comas) para los motores indicados')
    ap.add_argument('--estilo', help='gemini: instrucción de actuación'); ap.add_argument('--perfil', default='locucion')
    ap.add_argument('--edge-todas', action='store_true'); ap.add_argument('--maximo', type=int, default=14)
    a = ap.parse_args()
    cat = json.load(open(os.path.join(RAIZ, 'data', 'voces-latinas.json'), encoding='utf-8'))['motores']
    motores = a.motores.split(',') if a.motores else [m for m in ('edge', 'kokoro', 'google', 'gemini', 'azure') if disponible(m)[0]]
    if not motores: sys.exit('No hay motores disponibles. Prueba: python3 scripts/instalar_voces.py --edge --kokoro')
    texto = normalizar(a.texto, cargar_pron()); os.makedirs(a.salida, exist_ok=True)
    filas = []; omitidas = []; n_pal = len(texto.split())
    for motor in motores:
        ok, como = disponible(motor)
        if not ok and not a.voces: omitidas.append((motor, como)); continue
        if a.voces: lista = [dict(id=v, pais='', genero='', nota='') for v in a.voces.split(',')]
        else: lista = [v for v in cat.get(motor, {}).get('voces', []) if v.get('probar')]
        if motor == 'edge' and a.edge_todas:
            import asyncio, edge_tts
            lista = [dict(id=v['ShortName'], pais=v['Locale'], genero={'Female': 'mujer', 'Male': 'hombre'}.get(v['Gender'], ''), nota='')
                     for v in asyncio.run(edge_tts.list_voices()) if v['Locale'].startswith('es-')]
        for v in lista[:a.maximo]:
            t0 = time.time(); print(f'  {motor:8s} {v["id"]:26s}', end=' ', flush=True)
            try:
                nombre, ruta = muestra(motor, v['id'], texto, a.salida, a.estilo, a.perfil)
                l, p, d = medir(ruta); filas.append(dict(motor=motor, **v, archivo=nombre, dur=d, pps=n_pal / max(d, .1), lufs=l)); print(f'✔ {d:.1f}s ({time.time() - t0:.0f}s)')
            except (Exception, SystemExit) as e:
                msg = str(e).splitlines()[0][:90] if str(e) else type(e).__name__; omitidas.append((f'{motor}/{v["id"]}', msg)); print('✘', msg)
    # ---- HTML ----
    h = ['<meta charset="utf-8"><title>Laboratorio de voces</title><style>body{font-family:system-ui;margin:24px;background:#14102b;color:#eee}'
         'table{border-collapse:collapse;width:100%}td,th{padding:8px 10px;border-bottom:1px solid #3a3366;vertical-align:middle}th{text-align:left;color:#ffe14a}'
         'code{background:#241c4d;padding:2px 6px;border-radius:4px;font-size:12px}audio{width:260px}.m{color:#c9b8ff}</style>',
         f'<h1>🎙️ Laboratorio de voces</h1><p>Frase: <i>{html.escape(texto)}</i></p><p class="m">Escucha con auriculares. Elige la que suene más natural para TU canal y copia su fragmento a <code>voz.json</code>. '
         'Misma voz en todos los videos = identidad.</p><table><tr><th>Motor · voz</th><th>Escuchar</th><th>País · género</th><th>Notas</th><th>Medidas</th><th>voz.json</th></tr>']
    for f in filas:
        snip = html.escape(json.dumps({'backend': f['motor'], 'voz': f['id'], 'perfil': a.perfil}, ensure_ascii=False))
        h.append(f'<tr><td><b>{f["motor"]}</b><br>{html.escape(f["id"])}</td><td><audio controls preload="none" src="{f["archivo"]}"></audio></td>'
                 f'<td>{html.escape(f.get("pais", ""))}<br>{html.escape(f.get("genero", ""))}</td><td>{html.escape(f.get("nota", ""))}</td>'
                 f'<td class="m">{f["dur"]:.1f} s · {f["pps"]:.1f} pal/s<br>{f["lufs"]} LUFS</td><td><code>{snip}</code></td></tr>')
    h.append('</table>')
    if omitidas: h.append('<h3>Omitidas</h3><ul>' + ''.join(f'<li><b>{html.escape(m)}</b>: {html.escape(c)}</li>' for m, c in omitidas) + '</ul>')
    open(os.path.join(a.salida, 'index.html'), 'w', encoding='utf-8').write('\n'.join(h))
    json.dump(dict(texto=texto, muestras=filas, omitidas=omitidas), open(os.path.join(a.salida, 'resumen.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'\n✔ {len(filas)} muestras → {os.path.join(a.salida, "index.html")}  (ábrelo en el navegador y escucha)')
    for m, c in omitidas[:6]: print(f'   omitida {m}: {c}')


if __name__ == '__main__':
    main()
