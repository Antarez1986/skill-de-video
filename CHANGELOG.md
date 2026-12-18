# Cambios

## v2.2 — edición profesional automática
- **`edicion_pro.py`** (nuevo): animaciones `entrada`/`salida` para cualquier capa (pop, zoom, desliza, sube, rebote, giro…); 6 estilos de subtítulo (clásico, caja, karaoke, pop, neón, cómic) con énfasis automático de cifras y **ajuste al ancho garantizado** (arregla un desborde del estilo clásico con palabras largas); capas `flecha`, `circulo` (dibujado a mano), `subrayado`, `resaltador`, `etiqueta`, `cinta`, `ondas`, `ambiente` (lluvia, bokeh, estrellas, hojas, brasas); 9 presets de color + fuga de luz + nitidez.
- **`autopulir.py`** (nuevo): acabado profesional automático de un storyboard con informe de cambios; rompe la monotonía de cámara y puede acercar golpes al beat musical.
- **`sincronizar_beats.py`** (nuevo) y `generar_sfx.py --bpm`: música con pulso y detección de tempo/beats (en pruebas: <0,5 BPM de error y 98-100 % de beats a <60 ms con pulso nítido).
- **`exportar_pack.py`** (nuevo): `.srt/.vtt`, portada (mejor fotograma), miniatura 1280×720 con título, versiones 1:1 y 16:9 con fondo desenfocado, `publicacion.md`.
- **`revisar_short.py`**: gráfica de energía visual (`ritmo.png`), cambios bruscos por minuto y zonas muertas.
- **`render_short.py`**: `--procesos N|auto` (render en paralelo), cámara en una sola pasada afín, rayos y bloom más rápidos (≈ −18 % de tiempo por fotograma), **codificación de plataforma BT.709** (colores correctos), AAC 48 kHz.
- **`lote.py`**: autopulido, `--procesos`, `--pack`; corrige rutas relativas al ejecutar el render dentro de la carpeta del short.
- Guía `23-edicion-profesional.md`; demo `plantillas/demo-edicion-pro.json`.

## v2.1 — voz al máximo
- `probar_voces.py`: laboratorio que genera la misma frase con todas las voces disponibles y crea `muestras/index.html` para escuchar y elegir (con fragmento de `voz.json`).
- `generar_voz.py`: motores nuevos **kokoro** (local, fonética latina es-419), **google** (Chirp 3 HD, es-US), **azure** (SSML), **chatterbox** (clonar tu voz, local), **carpeta** (audios hechos en cualquier web de IA) y **comando** (cualquier programa); fundidos de 12 ms entre frases y tono de sala (−62 dBFS); error claro si falla la conexión.
- `mejorar_voz.py`: `--ruido-ia` (RNNoise vía ffmpeg `arnndn`; en la prueba el fondo en las pausas bajó de −39 a −65 dBFS), perfiles `podcast`, `infantil`, `radio`, `--sr 48000`.
- `instalar_voces.py`: instala/diagnostica edge-tts, Kokoro (+ modelo), limpieza IA, whisper, Piper y Chatterbox; muestra qué claves hay definidas sin revelarlas.
- `texto_tts.py`: usa también `data/pronunciacion.json` de la skill (insensible a mayúsculas).
- **Corrección en `voz.py`:** Kokoro pronunciaba castellano de España («thinco»); ahora usa `es-419` (latinoamericano).
- `data/voces-latinas.json` (39 voces catalogadas) y guía `20-voces-latinas.md` con enlaces. No se incluye el TTS de OpenAI: se apaga el 6-ene-2027.

## v2 — voz, cámara, lecciones y repo completo
**Voz**
- `generar_voz.py`: voz frase a frase (edge-tts, Gemini TTS, ElevenLabs, Piper, espeak) con pausas por puntuación y marcas `[pausa 0.6]`, `[lento]`, `[rapido]`; escribe `voz.wav`, `tiempos.json` (palabras y frases) y `guion_voz.txt`. Prioridad: línea de comandos > `voz.json` > valores por defecto.
- `mejorar_voz.py`: perfiles locución / enérgico / cálido / grabada / neutro (filtro de graves, ruido, de-esser, EQ, compresión, ambiente, normalización); ritmo y recorte de pausas opcionales.
- `texto_tts.py`: números, años, decimales, %, unidades, ², ×, +, =, siglos romanos, abreviaturas y `pronunciaciones.json`.
- `alinear_voz.py`: estimación por energía y pausas reales (inicio de frase: error medio 0,00 s frente a 0,37 s del método anterior en la prueba sintética); `mapear_a_guion()` reutilizable.

**Cámara** (`render_short.py`)
- Presets: empuje, retirada, revelación, mano, vértigo, órbita, latido, terremoto, caída, suspenso, impacto.
- `motion_blur`, `profundidad` (desenfoque por parallax) y `desenfoque` por capa, `aberracion` (en golpes, flash y latigazo), `foco` animado, `pulso`, `mano`, textos `fijo`.
- Latigazo con estela direccional; render por tramos (`--tramo`, `--unir-tramos`).

**Contenido**
- Capa `pitagoras` y guía de shorts educativos (`18`); lección de ejemplo; demo de cámara.
- `revisar_short.py`: modo `--leccion`, aviso de poca variedad de cámara.
- `autotest.py`: comprobación de todo el entorno en ~1 min.

**Repo**
- Resolvedor de imágenes que acepta `assets/…` y `assets/environment/…`, en `referencias/` o en `assets/` plano.
- Integrado con el trabajo previo del repo: motor de historias, generador de storyboard, `voz.py`, capas de mates y 7 transiciones nuevas (todo sigue funcionando; ver `probar_motores.py`).

## v1
Primera versión: 5 pasos, renderizador, sonidos propios, revisión y banco de arte.

## Multiplataforma
- AGENTS.md, GEMINI.md, CLAUDE.md, agents/openai.yaml, gemini-extension.json; servidor MCP (8 herramientas, probado por stdio); empaquetar_skill.py (completa/ligera); descargar_arte.py; guía 24.
- Capa `clip` (recuadro o fondo con .mp4/.webm/.mov), `preparar_clip.py`, guía 25.
- Tomas de cámara nuevas (paneos, tilt, grúa, holandés, reacción, seguimiento, planos clásicos) y 12 efectos de video (efectos_video.py); --camara auto / --efectos auto; guía 26.
- Transiciones de cine (+8), crear_assets.py (21 props didácticos propios), 5 fondos nuevos (sala_pc, biblioteca, laboratorio, patio, espacio), capas quiz/cuenta_regresiva/comparar, --guias; guía 27.
