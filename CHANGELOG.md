# Cambios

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
