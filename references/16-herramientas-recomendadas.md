# 16 · Herramientas: qué usa la skill y qué se puede sumar

**Núcleo (ya integrado):** Python + Pillow/NumPy (render propio, 1080×1920), FFmpeg (audio, mastering, codificación). Es suficiente para videos educativos con calidad de «motion graphics» y funciona en cualquier PC sin instalar editores.

| Necesidad | Herramienta | Estado |
|---|---|---|
| Voz latina natural | `edge-tts` (Microsoft) · `kokoro-onnx` (offline) · ElevenLabs (pago) | integrado en `voz.py` |
| Tiempos por palabra | WordBoundary de Edge · `faster-whisper` | integrado (`voz.py`, `alinear_voz.py`) |
| Animación matemática | capas propias (`operacion`, `matriz`, `fraccion`, `recta`…) | integrado (`capas_mates.py`) |
| Transiciones | 12 propias (`transiciones.py`) | integrado |
| Producción en serie | `lote.py` + `plantillas/temas-matematicas.json` | integrado |
| Gráficas/ecuaciones complejas (secundaria, cálculo) | **Manim Community** (Python) — se renderiza aparte y se inserta como clip | sugerido, no integrado (requiere LaTeX; pesado) |
| Plantillas web/React animadas | **Remotion** (Node/React) | no necesario hoy; solo si algún día quieres plantillas de marca con web |
| Clonar TU voz | Qwen3‑TTS / XTTS‑v2 (GPU) | externo; entrega `voz.wav` y usa `alinear_voz.py` |
| Subtítulos SRT / revisión | ya generados desde `tiempos.json` | ver `06` |

Instalación: `pip install -r requirements.txt` (núcleo) y `requirements-opcional.txt` (kokoro, whisper). Comprobar: `python3 scripts/probar_motores.py`.
Nota de honestidad: la síntesis de voz en línea (Edge/ElevenLabs) solo se puede probar con internet; en la verificación de esta versión el flujo (texto→pausas→tiempos→mastering→render) se probó con un motor simulado y las llamadas a Edge se escribieron contra la API de `edge-tts` 7.x. Si algo falla en tu equipo, avisa con el mensaje de error.
