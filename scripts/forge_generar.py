# -*- coding: utf-8 -*-
"""FORGE (Stable Diffusion WebUI Forge / AUTOMATIC1111) → imágenes de tus tomas, usando su API local. Solo biblioteca estándar (sin instalar nada).

En tu PC, arranca Forge con la API activada (webui-user.bat → set COMMANDLINE_ARGS=--api) y déjalo abierto (por defecto http://127.0.0.1:7860).
  python3 scripts/forge_generar.py --probar                          comprueba la conexión y lista los modelos
  python3 scripts/forge_generar.py --tomas prompts_ia/tomas.json --salida tomas [--ancho 768 --alto 1344] [--modelo nombre] [--semilla 1234] [--n 2]
        genera tomas/toma_01.png, toma_02.png… con los prompts de prompts_ia.py (los que ya existan se saltan; --rehacer los repite; --solo 3 genera solo la escena 3)
  python3 scripts/forge_generar.py --prompt "hoja de personaje de un muñeco de palitos…" --salida hojas --nombre personaje      una imagen suelta (hoja de personaje, lugares…)
Después:  python3 scripts/prompts_ia.py --storyboard sb.json --importar tomas --salida sb_con_tomas.json   (mete cada imagen como fondo de su escena)
Windows sin Python:  .\\skill.ps1 forge_generar.py --probar
Consejos: SD 1.5 → 512x896 · SDXL → 768x1344 o 832x1216. Para que el personaje no cambie, fija --semilla y usa en el prompt los mismos rasgos (o un LoRA/ControlNet que elijas en Forge).
"""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request

NEGATIVO = 'text, letters, words, watermark, logo, signature, blurry, lowres, deformed, extra limbs, photo of real person'


def _http(url, datos=None, timeout=900, reintentos=2):
    for k in range(reintentos + 1):
        try:
            req = urllib.request.Request(url, data=None if datos is None else json.dumps(datos).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='GET' if datos is None else 'POST')
            with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            if k == reintentos: raise SystemExit(f'✘ No pude conectar con Forge en {url}: {e}\n  ¿Está abierto y lanzado con --api? (webui-user.bat → set COMMANDLINE_ARGS=--api)')
            time.sleep(2)


def modelos(url): return [m.get('title') or m.get('model_name') for m in _http(url.rstrip('/') + '/sdapi/v1/sd-models')]


def generar(url, prompt, negativo=NEGATIVO, ancho=768, alto=1344, pasos=28, cfg=6.5, sampler='Euler a', semilla=-1, n=1, modelo=None):
    base = url.rstrip('/')
    if modelo: _http(base + '/sdapi/v1/options', {'sd_model_checkpoint': modelo})
    r = _http(base + '/sdapi/v1/txt2img', dict(prompt=prompt, negative_prompt=negativo, width=ancho, height=alto, steps=pasos, cfg_scale=cfg, sampler_name=sampler, seed=semilla, batch_size=1, n_iter=n, save_images=False))
    return [base64.b64decode(b) for b in r.get('images', [])]


def main(argv=None):
    ap = argparse.ArgumentParser(description='Genera las imágenes de tus tomas con Forge (API local).')
    ap.add_argument('--url', default=os.environ.get('FORGE_URL', 'http://127.0.0.1:7860')); ap.add_argument('--probar', action='store_true')
    ap.add_argument('--tomas', default='prompts_ia/tomas.json'); ap.add_argument('--salida', default='tomas'); ap.add_argument('--prompt'); ap.add_argument('--nombre', default='imagen')
    ap.add_argument('--ancho', type=int, default=768); ap.add_argument('--alto', type=int, default=1344); ap.add_argument('--pasos', type=int, default=28); ap.add_argument('--cfg', type=float, default=6.5)
    ap.add_argument('--sampler', default='Euler a'); ap.add_argument('--semilla', type=int, default=-1); ap.add_argument('--n', type=int, default=1); ap.add_argument('--modelo'); ap.add_argument('--negativo', default=NEGATIVO)
    ap.add_argument('--solo', type=int); ap.add_argument('--rehacer', action='store_true')
    a = ap.parse_args(argv)
    if a.probar:
        ms = modelos(a.url); print(f'✔ Forge responde en {a.url} · {len(ms)} modelos:'); [print('  •', m) for m in ms[:20]]; return 0
    os.makedirs(a.salida, exist_ok=True)
    if a.prompt:
        for k, img in enumerate(generar(a.url, a.prompt, a.negativo, a.ancho, a.alto, a.pasos, a.cfg, a.sampler, a.semilla, a.n, a.modelo)):
            ruta = os.path.join(a.salida, f'{a.nombre}{"" if k == 0 else "_" + chr(98 + k - 1)}.png'); open(ruta, 'wb').write(img); print('✔', ruta)
        return 0
    datos = json.load(open(a.tomas, encoding='utf-8')); hechas = 0
    for t in datos:
        i = t['escena']
        if a.solo and i != a.solo: continue
        ruta = os.path.join(a.salida, f'toma_{i:02d}.png')
        if os.path.exists(ruta) and not a.rehacer: print(f'· escena {i}: ya existe, se salta'); continue
        print(f'→ escena {i}/{len(datos)} ({t.get("plano", "")}, {t.get("momento", "")})…', flush=True)
        imgs = generar(a.url, t['prompt_imagen'], a.negativo, a.ancho, a.alto, a.pasos, a.cfg, a.sampler, a.semilla if a.semilla >= 0 else -1, a.n, a.modelo)
        for k, img in enumerate(imgs):
            r = ruta if k == 0 else os.path.join(a.salida, f'toma_{i:02d}_{chr(98 + k - 1)}.png'); open(r, 'wb').write(img)
        hechas += 1
    print(f'✔ {hechas} imágenes nuevas en {a.salida}/ · siguiente: prompts_ia.py --importar {a.salida}'); return 0


if __name__ == '__main__':
    sys.exit(main())
