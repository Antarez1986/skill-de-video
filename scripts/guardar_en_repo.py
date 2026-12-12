#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GUARDAR VIDEOS EN UN REPO — copia el video terminado (y su guion/storyboard) a <repo>/videos/<slug>/ y hace commit (y push si quieres).

  python3 scripts/guardar_en_repo.py --carpeta shorts/tabla-del-7 --repo ../mis-videos --push
  python3 scripts/lote.py --temas temas.json --salida shorts --guardar-en ../mis-videos --push      # todo el lote

Guarda: video.mp4 · miniatura.jpg · guion.txt · storyboard.json · tiempos.json (NO guarda voz.wav, música ni sonidos: se regeneran).
Autenticación del push: usa tu sesión normal de git (gh auth login / administrador de credenciales) o, si prefieres, la variable de
entorno GITHUB_TOKEN (nunca la escribas en archivos ni la pegues en chats). El token no se imprime.
⚠ Un repo PÚBLICO deja los videos visibles para todos. Para tus videos usa un repo PRIVADO aparte (ej. «mis-videos»), no el de la skill.
GitHub rechaza archivos > 100 MB; con > 50 MB conviene Git LFS (`git lfs track "videos/**/*.mp4"`) o GitHub Releases.
"""
import argparse, glob, os, re, shutil, subprocess, sys


def git(repo, *a, token=None, check=True):
    cmd = ['git', '-C', repo]
    if token:
        import base64
        cmd += ['-c', 'http.extraHeader=Authorization: Basic ' + base64.b64encode(f'x-access-token:{token}'.encode()).decode()]
    r = subprocess.run(cmd + list(a), capture_output=True, text=True, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'})
    if check and r.returncode:
        err = (r.stdout + r.stderr)
        if token: err = err.replace(token, '***')
        sys.exit('git falló: ' + err[-600:])
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--carpeta', required=True, help='carpeta del proyecto (shorts/<slug>)'); ap.add_argument('--repo', required=True, help='carpeta de un repo git ya clonado')
    ap.add_argument('--destino', default='videos'); ap.add_argument('--slug'); ap.add_argument('--video', help='ruta del mp4 (si no, el más reciente de <carpeta>/salida)')
    ap.add_argument('--mensaje'); ap.add_argument('--push', action='store_true'); ap.add_argument('--incluir-borrador', action='store_true')
    a = ap.parse_args()
    slug = a.slug or re.sub(r'[^a-z0-9]+', '-', os.path.basename(os.path.abspath(a.carpeta)).lower()).strip('-')
    if not os.path.isdir(os.path.join(a.repo, '.git')): sys.exit(f'{a.repo} no es un repo git (clónalo primero: git clone <url> {a.repo})')
    vid = a.video
    if not vid:
        c = sorted(glob.glob(os.path.join(a.carpeta, 'salida', '*.mp4')), key=os.path.getmtime)
        if not a.incluir_borrador: c = [x for x in c if 'borrador' not in os.path.basename(x).lower() and 'prueba' not in os.path.basename(x).lower()] or c
        if not c: sys.exit('No hay mp4 en ' + os.path.join(a.carpeta, 'salida'))
        vid = c[-1]
    mb = os.path.getsize(vid) / 1e6
    if mb > 95: sys.exit(f'{os.path.basename(vid)} pesa {mb:.0f} MB: GitHub no admite archivos > 100 MB. Usa Git LFS o Releases.')
    if mb > 50: print(f'⚠ {mb:.0f} MB: considera Git LFS (git lfs track "{a.destino}/**/*.mp4")')
    d = os.path.join(a.repo, a.destino, slug); os.makedirs(d, exist_ok=True)
    shutil.copy(vid, os.path.join(d, 'video.mp4'))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '1.5', '-i', vid, '-frames:v', '1', '-vf', 'scale=360:-2', os.path.join(d, 'miniatura.jpg')])
    for f in ('guion.txt', 'storyboard.json', 'tiempos.json', 'storyboard-plan.txt'):
        p = os.path.join(a.carpeta, f)
        if os.path.exists(p): shutil.copy(p, os.path.join(d, f))
    git(a.repo, 'add', os.path.join(a.destino, slug))
    if not git(a.repo, 'status', '--porcelain', '--', os.path.join(a.destino, slug), check=False).stdout.strip(): print('Sin cambios: ya estaba guardado.'); return
    git(a.repo, 'commit', '-q', '-m', a.mensaje or f'Video: {slug}')
    print(f'✔ guardado en {d} ({mb:.1f} MB) y confirmado (commit)')
    if a.push:
        tok = os.environ.get('GITHUB_TOKEN')
        git(a.repo, 'push', token=tok); print('✔ subido al repositorio remoto')
    else: print('Para subirlo: git -C', a.repo, 'push   (o repite con --push)')


if __name__ == '__main__':
    main()
