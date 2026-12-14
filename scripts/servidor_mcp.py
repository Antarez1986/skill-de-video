#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SERVIDOR MCP de Estudio Shorts — para que Claude Desktop/Code, Codex, Gemini CLI y otros agentes usen la skill como HERRAMIENTAS.

  pip install mcp                         (y los requirements de la skill)
  python3 scripts/servidor_mcp.py         # stdio (Claude Desktop, Claude Code, Codex, Gemini CLI)
  python3 scripts/servidor_mcp.py --http  # HTTP en http://127.0.0.1:8765/mcp (para conectores remotos; exponlo con un túnel y protégelo)

Configuración típica (Claude Desktop / Gemini CLI):
  {"mcpServers": {"estudio-shorts": {"command": "python3", "args": ["/RUTA/skill-de-video/scripts/servidor_mcp.py"],
                                     "env": {"ESTUDIO_SHORTS_PROYECTOS": "/RUTA/shorts"}}}}
Herramientas: listar_recursos · buscar_arte · crear_historia · validar_guion · crear_voz · crear_storyboard · renderizar · lote_de_temas
Cada herramienta ejecuta los scripts de scripts/ (los mismos que en la línea de comandos) y devuelve texto + rutas de archivos.
"""
import json, os, subprocess, sys, re
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..'))
PROYECTOS = os.environ.get('ESTUDIO_SHORTS_PROYECTOS', os.path.join(os.getcwd(), 'shorts'))

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    try: from mcp.server.mcpserver import MCPServer as FastMCP       # mcp 2.x
    except ImportError: sys.exit('Falta el SDK de MCP: pip install mcp')
mcp = FastMCP('estudio-shorts')


def _run(script, *args, timeout=280, cwd=None):
    r = subprocess.run([sys.executable, os.path.join(AQUI, script), *map(str, args)], capture_output=True, text=True, timeout=timeout, cwd=cwd)
    out = (r.stdout + r.stderr).strip()
    return (out[-3500:] if len(out) > 3500 else out) + ('' if r.returncode == 0 else f'\n[código de salida {r.returncode}]')


def _dir(proyecto):
    slug = re.sub(r'[^a-z0-9]+', '-', proyecto.lower()).strip('-') or 'video'
    d = os.path.join(PROYECTOS, slug); os.makedirs(os.path.join(d, 'public', 'sfx'), exist_ok=True); os.makedirs(os.path.join(d, 'salida'), exist_ok=True); return d


@mcp.tool()
def listar_recursos() -> str:
    """Arcos de historia, escenarios, perspectivas, personajes, voces y capas disponibles."""
    cat = json.load(open(os.path.join(RAIZ, 'data', 'poses-heroes.json'), encoding='utf-8'))['personajes']
    poses = {k: f"{len(v['poses'])} poses, {len(v['caras'])} caras" for k, v in cat.items()}
    return _run('motor_historias.py', '--listar') + '\nPOSES: ' + json.dumps(poses, ensure_ascii=False) + '\nVOCES: python3 scripts/voz.py --listar'


@mcp.tool()
def buscar_arte(consulta: str, categoria: str = '', max_resultados: int = 8) -> str:
    """Busca imágenes del banco (2.400+) por descripción en español. categoria opcional: personajes, fondos-escenario, efectos, objetos-items…"""
    a = [consulta, '--max', max_resultados] + (['--cat', categoria] if categoria else [])
    return _run('buscar_referencias.py', *a, timeout=60)


@mcp.tool()
def crear_historia(proyecto: str, tema: str, arco: str = 'mision_aprendiz', pregunta: str = '', problema: str = '', regla: str = '', hechos: str = '', remate: str = '',
                   lugar: str = '', escenario: str = 'noche', protagonista: str = 'sakura_hd') -> str:
    """Estructura de historia con giro + guion borrador (guion-borrador.txt, beats.json). hechos = 'a|b|c'. No inventa datos: lo que falte queda como «…»."""
    d = _dir(proyecto)
    return _run('motor_historias.py', '--tema', tema, '--arco', arco, '--pregunta', pregunta, '--problema', problema, '--regla', regla, '--hechos', hechos,
                '--remate', remate, '--lugar', lugar, '--escenario', escenario, '--protagonista', protagonista, '--salida', d) + f'\nCarpeta: {d}'


@mcp.tool()
def validar_guion(proyecto: str, texto: str = '', palabras: int = 115) -> str:
    """Valida el guion (palabras, gancho, cifras, marcas «…»). Si pasas texto, se guarda como guion.txt del proyecto."""
    d = _dir(proyecto); g = os.path.join(d, 'guion.txt')
    if texto: open(g, 'w', encoding='utf-8').write(texto.strip() + '\n')
    elif not os.path.exists(g) and os.path.exists(os.path.join(d, 'guion-borrador.txt')): open(g, 'w', encoding='utf-8').write(open(os.path.join(d, 'guion-borrador.txt'), encoding='utf-8').read())
    return _run('motor_historias.py', '--validar', g, '--palabras', palabras, timeout=60)


@mcp.tool()
def crear_voz(proyecto: str, motor: str = 'kokoro', perfil: str = 'ninos') -> str:
    """Voz latina + tiempos por palabra para el guion.txt del proyecto. motor: edge (internet) | kokoro (sin internet, tras --instalar-kokoro) | prueba."""
    d = _dir(proyecto); b = os.path.join(d, 'beats.json')
    a = ['--guion', os.path.join(d, 'guion.txt'), '--motor', motor, '--perfil', perfil, '--salida', os.path.join(d, 'public', 'voz.wav'), '--tiempos', os.path.join(d, 'tiempos.json')]
    return _run('voz.py', *a, *(['--beats', b] if os.path.exists(b) else []))


@mcp.tool()
def crear_storyboard(proyecto: str, presentadora: str = 'sakura', aula: bool = True, look: str = 'alegre', intro: str = '', rotulo: str = '', cierre: str = '', escenario: str = 'aldea') -> str:
    """Storyboard automático (planos, poses, mates, transiciones, gráficos). intro='Título|Subtítulo', rotulo='Nombre|Detalle', cierre='Pregunta|Pie'."""
    d = _dir(proyecto); h = os.path.join(d, 'historia.json'); b = os.path.join(d, 'beats.json')
    a = ['--guion', os.path.join(d, 'guion.txt'), '--escenario', escenario, '--look', look, '--barra-progreso', '--salida', os.path.join(d, 'storyboard.json')]
    if os.path.exists(h): a += ['--historia', h]
    if os.path.exists(b): a += ['--beats', b]
    if presentadora: a += ['--presentadora', presentadora]
    if aula: a += ['--aula']
    for k, v in (('--intro', intro), ('--rotulo', rotulo), ('--cierre', cierre)):
        if v: a += [k, v]
    sfx = os.path.join(d, 'public', 'sfx')
    if not os.listdir(sfx): _run('generar_sfx.py', '--todos', '--salida', sfx, timeout=120)
    if not os.path.exists(os.path.join(d, 'public', 'musica_alegre.wav')): _run('generar_sfx.py', '--musica', 'alegre', '--dur', 60, '--salida', os.path.join(d, 'public'), timeout=120)
    return _run('generar_storyboard.py', *a, timeout=120)


@mcp.tool()
def renderizar(proyecto: str, borrador: bool = True) -> str:
    """Renderiza el video (borrador 540x960 rápido, o final 1080x1920 — puede tardar varios minutos). Devuelve la ruta del mp4."""
    d = _dir(proyecto); sb = os.path.join(d, 'storyboard.json'); voz = os.path.join(d, 'public', 'voz.wav'); t = os.path.join(d, 'tiempos.json')
    sbj = json.load(open(sb, encoding='utf-8'))
    if os.path.exists(os.path.join(d, 'public', 'musica_alegre.wav')) and not sbj.get('musica'): sbj['musica'] = 'public/musica_alegre.wav'; sbj['volumen_musica'] = .16; json.dump(sbj, open(sb, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    out = os.path.join(d, 'salida', 'borrador.mp4' if borrador else 'video.mp4')
    a = ['--storyboard', sb, '--salida', out] + (['--voz', voz] if os.path.exists(voz) else []) + (['--tiempos', t] if os.path.exists(t) else []) + (['--borrador'] if borrador else [])
    return _run('render_short.py', *a, timeout=290, cwd=d) + f'\nVideo: {out}'


@mcp.tool()
def lote_de_temas(archivo_temas: str, motor_voz: str = 'kokoro', borrador: bool = True) -> str:
    """Produce varios videos desde un JSON de temas (ver plantillas/temas-matematicas.json)."""
    return _run('lote.py', '--temas', archivo_temas, '--salida', PROYECTOS, '--motor-voz', motor_voz, *(['--borrador'] if borrador else []), timeout=290)


if __name__ == '__main__':
    if '--http' in sys.argv:
        try: mcp.settings.port = 8765; mcp.run(transport='streamable-http')
        except Exception as e: sys.exit(f'No pude iniciar HTTP ({e}). Usa stdio.')
    else: mcp.run()
