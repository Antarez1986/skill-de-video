# -*- coding: utf-8 -*-
"""CONECTORES del skill: qué servicios externos ayudan a cada paso y cómo conectarlos en otra cuenta o equipo.
  python3 scripts/conectores.py --listar [--paso voz|imagen|edicion|motion|publicar|almacenamiento|3d]
  python3 scripts/conectores.py --mcp-json [.mcp.json]        escribe la configuración de proyecto para Claude Code (todos, o --solo canva elevenlabs …)
  python3 scripts/conectores.py --claude-code                 imprime los comandos «claude mcp add …»
  python3 scripts/conectores.py --desktop                     qué buscar en Configuración → Conectores (claude.ai / Claude de escritorio)
  python3 scripts/conectores.py --verificar                   revisa el registro (y, con --red, si las URLs responden)
Registro: conectores/conectores.json · Guía: conectores/LEEME.md"""
import argparse, json, os, sys, urllib.request, urllib.error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REG = os.path.join(RAIZ, 'conectores', 'conectores.json')


def cargar(): return json.load(open(REG, encoding='utf-8'))['conectores']


def seleccion(paso=None, solo=None):
    cs = cargar()
    if paso: cs = [c for c in cs if c['paso'] == paso]
    if solo: cs = [c for c in cs if c['id'] in solo]
    return cs


def mcp_json(cs):
    srv = {}
    for c in cs:
        if c['tipo'] == 'remoto-http': srv[c['id']] = {'type': 'http', 'url': c['url']}
        elif c['tipo'] == 'local-stdio': srv[c['id']] = {'command': c['comando'], 'args': c['argumentos']}
    return {'mcpServers': srv}


def comandos_claude_code(cs):
    out = []
    for c in cs:
        if c['tipo'] == 'remoto-http': out.append(f"claude mcp add --transport http --scope project {c['id']} {c['url']}")
        elif c['tipo'] == 'local-stdio': out.append(f"claude mcp add --scope project {c['id']} -- {c['comando']} " + ' '.join(c['argumentos']))
    return out


def verificar(red=False):
    cs = cargar(); pr = []; ids = set()
    for c in cs:
        if c['id'] in ids: pr.append(f"id repetido: {c['id']}")
        ids.add(c['id'])
        for k in ('id', 'nombre', 'tipo', 'paso', 'para_que'):
            if not c.get(k): pr.append(f"{c.get('id', '?')}: falta «{k}»")
        if c['tipo'] == 'remoto-http' and not (c.get('url') or '').startswith('https://'): pr.append(f"{c['id']}: la URL debe ser https")
        if c['tipo'] == 'local-stdio' and not (c.get('comando') and c.get('argumentos')): pr.append(f"{c['id']}: falta comando/argumentos")
        if c.get('uuid') and len(c['uuid']) != 36: pr.append(f"{c['id']}: uuid mal formado")
        if red and c['tipo'] == 'remoto-http':
            try: urllib.request.urlopen(urllib.request.Request(c['url'], method='GET'), timeout=8)
            except urllib.error.HTTPError as e: print(f"  {c['id']}: responde ({e.code}; normal si pide iniciar sesión)")
            except Exception as e: pr.append(f"{c['id']}: no responde ({e})")
    return pr


def main(argv=None):
    ap = argparse.ArgumentParser(description='Registro y conexión de conectores del skill.'); ap.add_argument('--listar', action='store_true'); ap.add_argument('--paso'); ap.add_argument('--solo', nargs='*')
    ap.add_argument('--mcp-json', nargs='?', const='.mcp.json'); ap.add_argument('--claude-code', action='store_true'); ap.add_argument('--desktop', action='store_true'); ap.add_argument('--verificar', action='store_true'); ap.add_argument('--red', action='store_true')
    a = ap.parse_args(argv); cs = seleccion(a.paso, a.solo)
    if a.verificar:
        pr = verificar(a.red); print('✔ registro correcto' if not pr else '\n'.join('✘ ' + p for p in pr)); return 1 if pr else 0
    if a.mcp_json:
        json.dump(mcp_json(cs), open(a.mcp_json, 'w', encoding='utf-8'), indent=2, ensure_ascii=False); print(f'✔ {a.mcp_json} ({len(cs)} servidores). Claude Code te pedirá iniciar sesión en cada uno al usarlos (/mcp).'); return 0
    if a.claude_code: print('\n'.join(comandos_claude_code(cs))); return 0
    if a.desktop:
        print('En claude.ai o Claude de escritorio: Configuración → Conectores → «Explorar/Directorio» y conecta (cada uno pedirá iniciar sesión):')
        for c in cs: print(f"  • {c['nombre']}" + ('' if c['tipo'] == 'remoto-http' else f"   (local: {c['notas']})"))
        return 0
    for c in cs: print(f"[{c['paso']:<14}] {c['id']:<12} {c['nombre']}\n                 {c['para_que']}\n                 sin conector: {c['alternativa_sin_conector']}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
