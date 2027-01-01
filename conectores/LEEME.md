# Conectores del skill (guardados para usar en cualquier cuenta o equipo)

El skill funciona SIN conectores (todo tiene una alternativa local). Los conectores añaden voz natural, diseño, edición y publicación. Están registrados en `conectores.json` y en `.mcp.json` (raíz del repo).

## Qué conector usar en cada paso
| Paso del flujo | Conector | Para qué | Si no lo tienes |
|---|---|---|---|
| Voz | **ElevenLabs** | voz natural en español, efectos, música | `voz.py` (edge/kokoro) |
| Imágenes y carteles de los salones | **Canva · Adobe · Forge (local)** | carteles, murales, texturas, miniaturas | `crear_carteles.py` |
| Gráficos en movimiento | **Picsart · Stewdio · HyperFrames** | títulos, infografías, composiciones | capas del skill |
| Edición y montaje | **Cardboard · Descript · VideoDB · OpusClip** | línea de tiempo, subtítulos, música con licencia, b-roll, exportar | `render_short.py` + `audio_pro.py` |
| 3D de estudio | **Blender (MCP oficial)** | luz, sombras y materiales reales | `mundo3d` (motor propio) |
| Publicación e investigación | **vidIQ** | palabras clave, títulos, miniaturas, métricas | manual |
| Almacenamiento | **Google Drive** | guardar/compartir MP4 pesados | carpeta local |
Detalles, herramientas clave y notas de cada uno: `python3 scripts/conectores.py --listar`.

## Usarlos en OTRA cuenta (solo conectar)
1. **claude.ai / Claude de escritorio:** Configuración → Conectores → busca el nombre (`python3 scripts/conectores.py --desktop` te lista cuáles) → **Conectar** e inicia sesión en cada servicio. Los conectores son por cuenta: hay que conectarlos una vez en cada una.
2. **Claude Code / Antigravity (por proyecto):** ya está el archivo `.mcp.json`. Abre el repo, escribe `/mcp` y autoriza cada servidor. Otra forma: `python3 scripts/conectores.py --claude-code` imprime los comandos `claude mcp add …`.
3. **Blender:** `powershell -ExecutionPolicy Bypass -File .\conectar_blender_claude.ps1` (instala el servidor oficial de Blender Lab y lo registra en Claude de escritorio; luego inicia el servidor desde el complemento MCP dentro de Blender).
4. **Forge:** arráncalo con `--api` (ver `references/28…`, sección 10). No es un conector: se usa con `forge_generar.py`.
Para regenerar la configuración: `python3 scripts/conectores.py --mcp-json`. Para revisar el registro: `--verificar` (y `--red` comprueba las URLs).

## Seguridad y costos
- Cada conector da acceso a tu cuenta de ese servicio: conéctalos solo si los vas a usar y revoca los que no. Los servidores locales (Blender) ejecutan código generado por la IA: trabaja sobre copias.
- Muchos gastan créditos/planes (ElevenLabs, Canva IA, Picsart, Cardboard, OpusClip). Pide siempre confirmación antes de generar en lote.
- Nunca guardes claves en el repo: usa variables de entorno (`ELEVENLABS_API_KEY`).
- Licencias: revisa `references/07-politica-youtube.md` (voz sintética, música con licencia, contenido generado).
