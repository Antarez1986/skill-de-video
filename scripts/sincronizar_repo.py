#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Descarga/actualiza el repo de arte (carpeta assets/) dentro de la skill: referencias_repo/Luis

  python3 scripts/sincronizar_repo.py            # clona o actualiza (solo assets/, sin historial)
  python3 scripts/sincronizar_repo.py --completo # clona todo el repo
  python3 scripts/sincronizar_repo.py --repo https://github.com/usuario/otro.git

AUTENTICACIÓN (repo privado) — el token NUNCA se escribe en ningún archivo de la skill:
  - Lo más fácil: tener `gh auth login` hecho, o el gestor de credenciales de git ya configurado.
  - O definir la variable de entorno GITHUB_TOKEN (solo vive en esa terminal).
"""
import argparse, os, subprocess, sys, base64, shutil

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DEST = os.path.join(RAIZ, 'referencias_repo', 'Luis')
REPO = 'https://github.com/luisalbertocaceres2586-cell/Luis.git'


def git(args, cwd=None, extra=None):
    cmd = ['git'] + (extra or []) + args
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=REPO)
    ap.add_argument('--completo', action='store_true')
    a = ap.parse_args()
    if not shutil.which('git'):
        sys.exit('No encuentro git. Instálalo (https://git-scm.com) y repite.')
    extra = []
    tok = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if tok:
        b = base64.b64encode(f'x-access-token:{tok}'.encode()).decode()
        extra = ['-c', f'http.extraHeader=Authorization: Basic {b}']
    elif shutil.which('gh'):
        t = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True)
        if t.returncode == 0 and t.stdout.strip():
            b = base64.b64encode(f'x-access-token:{t.stdout.strip()}'.encode()).decode()
            extra = ['-c', f'http.extraHeader=Authorization: Basic {b}']
    if os.path.isdir(os.path.join(DEST, '.git')):
        print('Actualizando', DEST)
        rc, out = git(['pull', '--ff-only'], cwd=DEST, extra=extra)
    else:
        os.makedirs(os.path.dirname(DEST), exist_ok=True)
        print('Clonando', a.repo, '->', DEST)
        if a.completo:
            rc, out = git(['clone', '--depth', '1', a.repo, DEST], extra=extra)
        else:
            rc, out = git(['clone', '--depth', '1', '--filter=blob:none', '--sparse', a.repo, DEST], extra=extra)
            if rc == 0:
                rc, out = git(['sparse-checkout', 'set', 'assets'], cwd=DEST)
    print(out[-800:])
    if rc != 0:
        sys.exit('\nNo se pudo sincronizar. Si el repo es privado: ejecuta `gh auth login` o define GITHUB_TOKEN. '
                 'Mientras tanto la skill funciona con las referencias incluidas en referencias/.')
    # el remote no debe guardar credenciales
    git(['remote', 'set-url', 'origin', a.repo], cwd=DEST)
    print('Listo. Las rutas assets/... ahora se resuelven primero contra el repo clonado (mayor calidad).')


if __name__ == '__main__':
    main()
