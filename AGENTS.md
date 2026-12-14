# Estudio Shorts — instrucciones para agentes (Codex, Copilot, Cursor, Gemini, Claude…)

Esta carpeta es una **skill** (`SKILL.md`) que produce videos cortos verticales 9:16 explicando un tema con una historia, personajes ninja y gráficos didácticos
(matemáticas para primaria incluidas). **Lee `SKILL.md` primero**: tiene el flujo completo y las reglas. Resumen operativo:

1. Historia/guion: `python3 scripts/motor_historias.py --tema … --arco … --salida shorts/x` y `--validar` (no inventes datos; verifica cifras con cálculo).
2. Voz: `python3 scripts/voz.py --guion … --motor edge|kokoro --perfil ninos --beats …` (edge necesita internet; kokoro funciona sin internet tras `--instalar-kokoro`).
3. Storyboard: `python3 scripts/generar_storyboard.py --guion … --presentadora --aula --look alegre --intro … --cierre …`.
4. Render: `python3 scripts/render_short.py --storyboard … --voz … --tiempos … --borrador` (revisa el borrador; el final tarda minutos).
5. Revisar con fotogramas, corregir el JSON a mano, y entregar. Opcional: `scripts/guardar_en_repo.py` (usar un repo PRIVADO).

Reglas críticas: no guardar ni imprimir tokens/claves; la voz se escucha completa antes del render final; un concepto por video; todo número que se dice se ve en pantalla.
Herramientas por MCP: `python3 scripts/servidor_mcp.py` (ver `references/24-plataformas.md`). Si falta el arte: `python3 scripts/descargar_arte.py`.
