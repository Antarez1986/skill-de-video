#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PRODUCCIÓN POR LOTES — muchos videos de clase de una vez, desde una lista de temas.

  python3 scripts/lote.py --temas plantillas/temas-matematicas.json --salida shorts --borrador
  python3 scripts/lote.py --temas mis-temas.json --salida shorts --motor-voz edge --perfil ninos --solo tabla-del-7

Por cada tema: motor_historias (estructura+borrador) → voz.py (voz natural + tiempos) → generar_storyboard (planos, mates, transiciones)
→ render (borrador rápido o final). Si en el tema escribes "guion", se usa TAL CUAL (lo pulido a mano manda sobre el borrador).
Deja en shorts/<slug>/: guion.txt, public/voz.wav, tiempos.json, storyboard.json, storyboard-plan.txt, salida/video.mp4 (o borrador.mp4).
Formato de temas (lista JSON): {"slug","tema","arco","escenario","lugar","pregunta","problema","regla","hechos":["a","b","c"],"remate","guion"?}
"""
import argparse, json, os, re, subprocess, sys, shutil
AQUI = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable


def correr(*cmd, cwd=None):
    r = subprocess.run([PY, *cmd], capture_output=True, text=True, cwd=cwd)
    if r.returncode: raise RuntimeError((r.stdout + r.stderr)[-900:])
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--temas', required=True); ap.add_argument('--salida', default='shorts'); ap.add_argument('--solo', help='slug de un solo tema')
    ap.add_argument('--motor-voz', default='edge'); ap.add_argument('--perfil', default='ninos'); ap.add_argument('--voz')
    ap.add_argument('--borrador', action='store_true', help='render rápido 540x960 (revisar antes del final)')
    ap.add_argument('--guardar-en', metavar='REPO', help='tras renderizar, guarda cada video en <REPO>/videos/<slug>/ (commit)'); ap.add_argument('--push', action='store_true')
    ap.add_argument('--sin-pulir', action='store_true', help='no aplicar el autopulido profesional (autopulir.py)'); ap.add_argument('--color', default='cine'); ap.add_argument('--subtitulos', default='caja')
    ap.add_argument('--procesos', default='1', help='render en paralelo: N o «auto»'); ap.add_argument('--pack', action='store_true', help='tras renderizar, crea entrega/ (subtítulos .srt, portada, miniatura, formatos)')
    ap.add_argument('--sin-render', action='store_true'); ap.add_argument('--transiciones', default='divertidas'); ap.add_argument('--barra-progreso', action='store_true')
    a = ap.parse_args()
    temas = json.load(open(a.temas, encoding='utf-8'))
    ok = []; mal = []
    for t in temas:
        slug = t.get('slug') or re.sub(r'[^a-z0-9]+', '-', t['tema'].lower()).strip('-')
        if a.solo and a.solo != slug: continue
        d = os.path.abspath(os.path.join(a.salida, slug)); os.makedirs(os.path.join(d, 'public', 'sfx'), exist_ok=True); os.makedirs(os.path.join(d, 'salida'), exist_ok=True)
        print(f'\n▶ {slug}')
        try:
            args = ['--tema', t['tema'], '--arco', t.get('arco', 'mision_aprendiz'), '--escenario', t.get('escenario', 'noche'), '--lugar', t.get('lugar', ''),
                    '--pregunta', t.get('pregunta', ''), '--problema', t.get('problema', ''), '--regla', t.get('regla', ''), '--hechos', '|'.join(t.get('hechos', [])),
                    '--remate', t.get('remate', ''), '--protagonista', t.get('protagonista', 'sakura_hd'), '--antagonista', t.get('antagonista', 'mago_del_caos'), '--salida', d]
            correr(os.path.join(AQUI, 'motor_historias.py'), *args)
            g = os.path.join(d, 'guion.txt')
            if t.get('guion'): open(g, 'w', encoding='utf-8').write(t['guion'].strip() + '\n')
            else: shutil.copy(os.path.join(d, 'guion-borrador.txt'), g)
            v = subprocess.run([PY, os.path.join(AQUI, 'motor_historias.py'), '--validar', g], capture_output=True, text=True)
            if v.returncode: print('  ⚠ el guion tiene problemas (revisa y pule antes de publicar):\n   ' + '\n   '.join(v.stdout.strip().splitlines()[:4]))
            vz = [os.path.join(AQUI, 'voz.py'), '--guion', g, '--salida', os.path.join(d, 'public', 'voz.wav'), '--tiempos', os.path.join(d, 'tiempos.json'),
                  '--motor', a.motor_voz, '--perfil', a.perfil, '--beats', os.path.join(d, 'beats.json')]
            if a.voz: vz += ['--voz', a.voz]
            print('  ' + correr(*vz).splitlines()[0])
            sb = os.path.join(d, 'storyboard.json')
            gs = [os.path.join(AQUI, 'generar_storyboard.py'), '--guion', g, '--historia', os.path.join(d, 'historia.json'), '--beats', os.path.join(d, 'beats.json'),
                  '--escenario', t.get('escenario', 'noche'), '--transiciones', a.transiciones, '--salida', sb]
            if a.barra_progreso: gs.append('--barra-progreso')
            print('  ' + correr(*gs).splitlines()[0])
            if not a.sin_pulir:
                ap_ = correr(os.path.join(AQUI, 'autopulir.py'), '--storyboard', sb, '--tiempos', os.path.join(d, 'tiempos.json'), '--color', a.color, '--subtitulos', a.subtitulos, '--salida', sb)
                print('  ✨ autopulido:', next((x for x in ap_.splitlines() if x.startswith('## ')), '').replace('## ', ''))
            sfx = os.path.join(d, 'public', 'sfx')
            if not os.listdir(sfx): correr(os.path.join(AQUI, 'generar_sfx.py'), '--salida', sfx)
            if not a.sin_render:
                rs = [os.path.join(AQUI, 'render_short.py'), '--storyboard', sb, '--voz', os.path.join(d, 'public', 'voz.wav'), '--tiempos', os.path.join(d, 'tiempos.json'),
                      '--salida', os.path.join(d, 'salida', 'borrador.mp4' if a.borrador else 'video.mp4')]
                if a.borrador: rs.append('--borrador')
                if str(a.procesos) != '1': rs += ['--procesos', str(a.procesos)]
                correr(*rs, cwd=d); print('  ✔ video:', rs[rs.index('--salida') + 1])
                if a.pack and not a.borrador:
                    correr(os.path.join(AQUI, 'exportar_pack.py'), '--video', rs[rs.index('--salida') + 1], '--tiempos', os.path.join(d, 'tiempos.json'), '--salida', os.path.join(d, 'entrega'), '--titulo', t.get('tema', slug), '--formatos', '1x1,16x9')
                    print('  ✔ pack de entrega en', os.path.join(d, 'entrega'))
                if a.guardar_en: print('  ' + correr(os.path.join(AQUI, 'guardar_en_repo.py'), '--carpeta', d, '--repo', a.guardar_en, '--slug', slug, '--incluir-borrador' if a.borrador else '--incluir-borrador').splitlines()[0])
            ok.append(slug)
        except Exception as ex:
            mal.append(slug); print('  ✘ falló:', str(ex)[-500:])
    if a.guardar_en and a.push and ok:
        import base64; tok = os.environ.get('GITHUB_TOKEN'); cmd = ['git', '-C', a.guardar_en] + (['-c', 'http.extraHeader=Authorization: Basic ' + base64.b64encode(f'x-access-token:{tok}'.encode()).decode()] if tok else []) + ['push']
        r = subprocess.run(cmd, capture_output=True, text=True); print('✔ subido al repo' if r.returncode == 0 else '✘ push falló: ' + r.stderr.replace(tok or '\0', '***')[-300:])
    print(f'\nResumen: {len(ok)} listos' + (f', {len(mal)} con error: {", ".join(mal)}' if mal else '') + f'  → {a.salida}/')


if __name__ == '__main__':
    main()
