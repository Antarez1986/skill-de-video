# 20 · Voces latinas naturales: motores, enlaces, trucos y laboratorio

Objetivo: que la voz suene **humana, latina y agradable** — y que sea siempre la misma en tu canal (identidad). Cómo conseguirlo: **elegir bien (escuchando)** → **escribir para la voz** → **dirigir la actuación** → **pulir el audio**.

## 0) Elige escuchando: el laboratorio de voces
```bash
python3 scripts/instalar_voces.py --estado             # qué tienes instalado/configurado
python3 scripts/probar_voces.py                        # genera la misma frase con todas las voces disponibles
open muestras/index.html                               # (o doble clic) escucha y copia el fragmento a voz.json
python3 scripts/probar_voces.py --edge-todas           # todas las voces en español de Edge (necesita internet)
python3 scripts/probar_voces.py --motores gemini --voces Charon,Kore,Puck --estilo "Di con acento colombiano neutro, cálido"
```
Todas las muestras pasan por el mismo mastering, así que comparas **voces**, no volúmenes. Decide con auriculares y con **tu** frase (`--texto "…"`).

## 1) Qué motor usar
| Necesito… | Motor | Cuesta | Notas |
|---|---|---|---|
| Lo mejor **gratis y fácil** | `edge` (`es-CO-SalomeNeural`, `es-CO-GonzaloNeural`, `es-MX-…`, `es-AR-…`, `es-US-…`) | gratis | `pip install edge-tts`; da el tiempo exacto de cada palabra |
| **Español neutro latino** muy humano | `google` → Chirp 3 HD `es-US` (Charon, Kore, Puck, Orus, Aoede, Sulafat…) | cupo gratis, luego de pago | clave `GOOGLE_TTS_API_KEY` (activa «Cloud Text-to-Speech API») |
| **Dirigir la actuación con palabras** («más grave», «con suspense», «acento colombiano») | `gemini` | cupo gratis en AI Studio | `--estilo`; clave `GEMINI_API_KEY` |
| Máxima expresividad / voz **clonada** | `elevenlabs` | plan gratis limitado | `--voz <voice_id>`; clona **tu** voz con tu grabación |
| **Sin internet** y gratis | `kokoro` (`ef_dora`, `em_alex`, `em_santa`) | gratis | `instalar_voces.py --kokoro`; **fonética latina es-419** (sinco, no «thinco») |
| Clonar tu voz **en local** | `chatterbox` (MIT, multilingüe) | gratis (necesita buena máquina) | `--muestra mi_voz.wav` de 7-10 s; experimental aquí |
| Voces ya hechas en cualquier web de IA | `carpeta` | — | un audio por frase: `--backend carpeta --carpeta voces/` |
| Otro programa que tú uses | `comando` | — | `--comando "programa {texto} {salida}"` |
| Voces estables corporativas | `azure` | cupo gratis, luego de pago | `AZURE_SPEECH_KEY` + `AZURE_SPEECH_REGION`; estilos SSML |
| Solo probar el montaje | `espeak` | — | robótica |

**No se incluye** `tts-1`/`gpt-4o-mini-tts` de OpenAI: según su aviso oficial se apagan el **6 de enero de 2027**.
**Licencias:** Kokoro (Apache-2.0) y Chatterbox (MIT) permiten uso comercial; los pesos de F5-TTS son CC-BY-NC (no comercial); Piper es GPL y **cada voz** trae su licencia (mira su MODEL_CARD); XTTS-v2 tiene licencia restrictiva. Si monetizas, comprueba la licencia del motor y de la voz.

## 2) Escribir para que suene latino y natural
- **País y vocabulario coherentes**: elige un país (Colombia, México, Argentina, «neutro») y úsalo entero: «carro/computador/celular» (Colombia) vs «coche/ordenador/móvil» (España). Nada de «vosotros». Si usas voz de otro país, ajusta el vocabulario a ese país.
- **Una frase por línea**, ≤ 12 palabras; frases cortas alternadas con medias. Lee en voz alta antes.
- **Puntuación = respiración**: coma = respiro corto; punto = pausa; `…` = duda o suspenso («Y entonces… lo vio»); guion `-` = quiebre brusco. Google lo recomienda para Chirp 3 HD y funciona en casi todos los motores.
- **Muletillas con cuidado**: «bueno», «mira», «a ver» al inicio de una frase le dan humanidad; úsalas 1-2 veces por short, no más.
- **Números y símbolos**: ya los convierte `texto_tts.py`. Nombres raros → diccionario: `data/pronunciacion.json` (de la skill) y `pronunciaciones.json` (de tu proyecto): `{"Pitágoras": "Pitágoras", "wifi": "guaifai"}`.
- **Marcas**: `[pausa 0.6]` antes del giro, `[lento]` en la frase clave, `[rapido]` en la acción (`generar_voz.py`).

## 3) Dirigir la actuación
| Motor | Cómo |
|---|---|
| Gemini | `--estilo "Di en español con acento colombiano neutro, voz grave y cálida, ritmo vivo, como contando un secreto"`; cambia el estilo por escena importante (gancho vs giro) con `[lento]`/`[rapido]` |
| Google Chirp 3 HD | puntuación y frases cortas; `velocidad` 0,95-1,05; una voz fija |
| Azure | `azure_estilo` (p. ej. `cheerful`, `calm`) en `voz.json` si la voz lo admite; `velocidad` |
| ElevenLabs | `estabilidad` bajo (0,3-0,45) = más emoción; `exageracion` 0,2-0,4 |
| Chatterbox | `exageracion` 0,4-0,7 (más = más dramático) |
| Edge / Kokoro | no se dirigen con texto: controla ritmo (`velocidad` 0,95-1,05), puntuación y pausas |
Regla: **prueba una frase** (`--probar` o `probar_voces.py --texto`) antes de generar el short.

## 4) Pulir el audio (lo que separa «robot» de «radio»)
`generar_voz.py` ya hace: **frase a frase** con pausas controladas · **fundidos de 12 ms** en las uniones (adiós clics) · **tono de sala** casi inaudible (−62 dBFS) para que los silencios no sean «digitales» · mastering con `mejorar_voz.py`.
Perfiles: `locucion` · `energico` · `calido` · `podcast` · `infantil` · `radio` · `grabada` · `neutro`. Voz grabada con ruido: `mejorar_voz.py -e cruda.wav -s voz.wav --perfil grabada --ruido-ia` (RNNoise; en una prueba con ruido añadido, el nivel de fondo en las pausas bajó **de −39 a −65 dBFS**). `--sr 48000` para entregar a 48 kHz.
Después, el render mezcla con música (que baja sola bajo la voz) y normaliza a −14 LUFS.

## 5) Tu propia voz (clonación) — con ética
- **Solo tu voz, o la de alguien que lo autorice por escrito.** Nunca la de un famoso, un político o un menor.
- Graba 10-30 s limpias, un solo tono, sin ruido (pásalas por `--perfil grabada --ruido-ia`).
- Opciones: ElevenLabs («Instant Voice Cloning»), Chatterbox local (`--muestra`). Revisa los términos del servicio.
- YouTube pide divulgar contenido sintético realista: ante la duda, márcalo al subir.

## 6) Enlaces directos
| Herramienta | Enlace |
|---|---|
| Google AI Studio (Gemini TTS, clave gratis) | https://aistudio.google.com |
| Google Cloud TTS · Chirp 3 HD (voces y lenguajes) | https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd |
| ElevenLabs | https://elevenlabs.io |
| Kokoro (código y modelos) | https://github.com/thewh1teagle/kokoro-onnx |
| Kokoro en la nube (fal.ai, español) | https://fal.ai/models/fal-ai/kokoro/spanish |
| Chatterbox (clonación MIT) | https://github.com/resemble-ai/chatterbox |
| edge-tts | https://github.com/rany2/edge-tts |
| Modelos RNNoise (limpieza) | https://github.com/GregorR/rnnoise-models |
| Piper (busca «Piper TTS» si el repo cambió de sitio) | https://github.com/OHF-Voice/piper1-gpl |
**Flujo manual con una web de IA** (si prefieres no usar claves): genera cada frase en la web → guarda `01.mp3`, `02.mp3`… en `voces/` → `python3 scripts/generar_voz.py --guion guion.txt --backend carpeta --carpeta voces/` (une, pule y saca tiempos).

## 7) Recetas
| Quiero… | Comando |
|---|---|
| Empezar hoy, gratis, buena voz | `instalar_voces.py --edge` → `generar_voz.py --backend edge --voz es-CO-SalomeNeural --perfil locucion` |
| Sin internet | `instalar_voces.py --kokoro` → `generar_voz.py --backend kokoro --voz ef_dora` |
| Calidad máxima con dirección | `GEMINI_API_KEY=… generar_voz.py --backend gemini --voz Charon --estilo "…"` |
| Voz propia | grabar → `mejorar_voz.py --perfil grabada --ruido-ia` → `alinear_voz.py` (o `--backend chatterbox --muestra …`) |
| Comparar antes de decidir | `probar_voces.py` |
Guarda la elegida en `voz.json` del proyecto y úsala siempre: `generar_voz.py --config voz.json`.

## 8) Problemas típicos
| Síntoma | Solución |
|---|---|
| Dice «thinco» (c/z como en España) | usa un motor latino (Edge es-CO/es-MX/es-US, Google es-US) o Kokoro con es-419 (ya por defecto) |
| Suena monótona | cambia de motor; acorta frases; añade `…` y `[pausa]`; velocidad 0,97 en tensión y 1,04 en acción |
| Clic entre frases | ya hay fundidos de 12 ms; si persiste, sube `fundido_ms` en `voz.json` |
| Silencios «muertos» | tono de sala activo por defecto (`--ambiente-db -62`) |
| Voz grabada con ruido | `--ruido-ia` (+ micrófono cerca, habitación sin eco) |
| Pronuncia mal un nombre | `pronunciaciones.json` (escríbelo como suena) |
