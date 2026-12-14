# 24 · Usar la skill con Claude, ChatGPT (Codex), Gemini y otros

`SKILL.md` es el **estándar abierto Agent Skills**: la misma carpeta la leen Claude (Code y Claude.ai), Codex de OpenAI, Gemini CLI, Antigravity, Cursor y Copilot. Además hay un **servidor MCP** (herramientas) y archivos para cada agente.

| Plataforma | Cómo instalar | Qué esperar |
|---|---|---|
| **Claude Code / Cowork / Claude Desktop** (en tu PC) | `cp -r estudio-shorts ~/.claude/skills/` (o `python3 scripts/instalar_skill.py` según versión) · MCP: ver abajo | **Todo**: voz Edge, render final, guardar en repo |
| **Claude.ai** (web, con ejecución de código) | Ajustes → Capacidades → Skills → subir `dist/estudio-shorts-ligera.zip` (`python3 scripts/empaquetar_skill.py --ligera`); dentro de la conversación: `python3 scripts/descargar_arte.py` | Verificado en un entorno equivalente: Python + FFmpeg, GitHub y PyPI accesibles → **voz Kokoro sin internet funciona** (se baja el modelo de GitHub); la voz **Edge no** (sin acceso). Cada comando dura máx. 5 min: usa `--borrador`; el final en tu PC |
| **ChatGPT con Codex** (CLI/IDE/Cloud, cuenta ChatGPT) | `cp -r estudio-shorts ~/.codex/skills/` o `.agents/skills/` en el proyecto; `AGENTS.md` y `agents/openai.yaml` ya incluidos | Skills + MCP + ejecución local: igual que Claude Code |
| **ChatGPT (chat web / GPT personalizado)** | Sin soporte verificado para instalar esta skill con scripts. Úsalo para **crear guiones, ideas y los prompts de hojas de sprites** (`references/`), no para renderizar | Sin FFmpeg/arte/voz garantizados |
| **Gemini CLI** | `gemini extensions install .` (usa `gemini-extension.json` + `GEMINI.md`) o `cp -r … ~/.gemini/skills/` | Igual que Claude Code |
| **Antigravity** | `python3 scripts/instalar_skill.py --global` | Ya lo usas |
| **Google AI Studio / Gemini web** | Sin ejecución local de la skill; sirve para guiones y prompts | — |

## Servidor MCP (herramientas para cualquier agente compatible)
`pip install mcp` y luego `python3 scripts/servidor_mcp.py` (stdio). Herramientas: `listar_recursos, buscar_arte, crear_historia, validar_guion, crear_voz, crear_storyboard, renderizar, lote_de_temas`.
Claude Desktop / Gemini CLI / Codex (config JSON): `{"mcpServers":{"estudio-shorts":{"command":"python3","args":["/RUTA/skill-de-video/scripts/servidor_mcp.py"],"env":{"ESTUDIO_SHORTS_PROYECTOS":"/RUTA/shorts"}}}}`.
Probado de extremo a extremo con un cliente MCP (stdio) — 8 herramientas. Modo `--http` para conectores remotos: **no probado**; si lo expones, protégelo.

## Qué más se le puede sumar (ideas, no integradas)
- **Voz clonada propia** (Qwen3-TTS / XTTS en GPU) → entrega `voz.wav` y usa `alinear_voz.py`; solo con permiso de la persona.
- **Clips generativos (Veo, Sora u otros)** para escenas de relleno: se insertarían como clips `.mp4` en una capa; hoy no hay capa de video.
- **Subtítulos SRT/idiomas** para publicar en varios idiomas (ya hay tiempos por palabra).
- **Publicación** (YouTube) con la API oficial, siempre con aprobación humana.

## Reglas comunes (todos los agentes)
Nunca pegues tokens en chats ni archivos; revisa el borrador antes del final; escucha la voz completa; datos verificados.
