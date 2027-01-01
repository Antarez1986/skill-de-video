# estudio-shorts
Skill para Google Antigravity: convierte un **tema**, una idea o un guion (con **modo educativo**) en un **Short vertical 1080×1920** con el estilo de tu juego NINJA X.

- Instalación: `INSTALAR.md`
- Instrucciones del agente: `SKILL.md` (+ `references/01…10`)
- Herramientas: `scripts/` (**motor de historias**, **generador de storyboard**, **voz latina natural (`voz.py`)**, **presentadora animada con sincronización de labios**, **182 poses de héroes**, **producción por lotes (`lote.py`)**, capas de matemáticas y 12 transiciones, buscar arte, alinear voz, sonidos propios, render, revisión, prueba de instalación)
- Datos: `data/` (índice de 2.486 imágenes, personajes, escenarios, arcos narrativos, perspectivas, palabras→imagen)
- Arte incluido: `referencias/` (2.300+ imágenes, héroes con todas sus poses del banco, comprimidas)
- Demo: `plantillas/historia-ejemplo.json` + `plantillas/guion-ejemplo.txt` (7 escenas, ficción de ejemplo)
Requisitos: Python 3.9+, ffmpeg, `pip install pillow numpy`.

Probar que todo funciona: `python3 scripts/probar_motores.py` (genera un storyboard de ejemplo y un fotograma).

## Novedades v2 (cámara, voz avanzada, lecciones) — ver `CHANGELOG.md`
- **Cámara:** 11 presets (empuje, revelación, mano, **vértigo/dolly zoom**, órbita, impacto…), desenfoque de movimiento, profundidad de campo, aberración cromática, travelling del foco, textos fijos y latigazo con estela. Demo: `plantillas/demo-camara.json`.
- **Voz avanzada:** `generar_voz.py` (Gemini TTS, Piper, ElevenLabs, edge; marcas de pausa), `mejorar_voz.py` (perfiles de estudio), `texto_tts.py` y `alinear_voz.py` por pausas reales.
- **Lecciones:** capa `pitagoras` + render por tramos (`--tramo`, `--unir-tramos`).
- **Comprobación:** `python3 scripts/autotest.py` (≈1 min) además de `scripts/probar_motores.py`.
- **Voz al máximo (v2.1):** laboratorio `probar_voces.py` (escuchas y eliges), motores nuevos en `generar_voz.py` (**Google Chirp 3 HD es-US**, **Kokoro local con fonética latina**, Azure, Chatterbox para clonar tu voz, audios de cualquier web de IA, o cualquier programa por comando), uniones sin clics, tono de sala, **limpieza de ruido con IA** (`--ruido-ia`), perfiles `podcast`/`infantil`/`radio`, e `instalar_voces.py`. Guía: `references/20-voces-latinas.md`.
- **Edición profesional (v2.2):** `autopulir.py` (le da a cualquier storyboard acabado de editor: cámara variada, entradas animadas, subtítulos estilo CapCut —caja, karaoke, pop, neón, cómic—, color de cine, transiciones), **gráficos de edición** (flecha, círculo dibujado a mano, subrayado, resaltador, etiqueta, cinta, ondas de voz, ambiente), `sincronizar_beats.py` (golpes a ritmo), `exportar_pack.py` (subtítulos `.srt`, portada, miniatura, versiones 1:1 y 16:9), análisis de ritmo visual en `revisar_short.py`, render en paralelo (`--procesos auto`) y codificación de plataforma (BT.709). `lote.py` ya lo encadena todo. Guía: `references/23-edicion-profesional.md`. Demo: `plantillas/demo-edicion-pro.json` (+ video).



## Con Claude, ChatGPT (Codex), Gemini y otros agentes
Es una skill estándar (`SKILL.md`) + `AGENTS.md`/`GEMINI.md`/`CLAUDE.md` + servidor MCP (`scripts/servidor_mcp.py`). Versión ligera (8 MB) con `python3 scripts/empaquetar_skill.py --ligera`; el arte se baja con `scripts/descargar_arte.py`. Guía: `references/24-plataformas.md`.

## Windows sin Python (rápido)
```powershell
powershell -ExecutionPolicy Bypass -File .\instalar_windows.ps1    # una sola vez: uv + ffmpeg + entorno .venv
.\skill.ps1 director.py -s shorts\mi-video\storyboard.json -t shorts\mi-video\tiempos.json --validar
```
Fondos 3D de calidad de estudio con Blender 5.1+: ver `references/28-nivel-a-direccion.md`, sección 9.

## Conectores (otra cuenta: solo conectar)
Registro en `conectores/` y `.mcp.json`. Guía: `conectores/LEEME.md`. Prompt para mejorar los salones con Canva/Adobe/Picsart/Forge/Blender: `conectores/prompt_entornos.md`.
