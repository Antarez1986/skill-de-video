# 15 · Voz natural latina (motor `voz.py`)

```bash
python3 scripts/voz.py --listar
python3 scripts/voz.py --guion shorts/x/guion.txt --salida shorts/x/public/voz.wav --tiempos shorts/x/tiempos.json \
       --perfil ninos --beats shorts/x/beats.json          # edge-tts: gratis, requiere internet
python3 scripts/voz.py --guion g.txt --ver-texto           # cómo se leerá (números y símbolos en palabras)
```
Genera `voz.wav` (mono, 48 kHz, −16 LUFS) **y** `tiempos.json` con el tiempo de cada palabra del guion: ya no hace falta `alinear_voz.py`.

## Elegir motor
| Motor | Calidad | Costo / requisitos | Cuándo |
|---|---|---|---|
| **edge** (por defecto) | muy buena, natural | gratis, sin clave, internet. `pip install edge-tts`. Tiempos exactos por palabra | el 90 % de los videos |
| **kokoro** | buena, liviana | gratis y **sin internet** tras `--instalar-kokoro`; `pip install kokoro-onnx soundfile`. Voces `ef_dora`, `em_alex`, `em_santa` | sin conexión / privacidad |
| **elevenlabs** | la más expresiva | de pago, `ELEVENLABS_API_KEY` (variable de entorno) y `--voz <voice_id>`. Experimental | un canal con voz propia y presupuesto |
| otros (Qwen3‑TTS, XTTS‑v2, Chatterbox) | clonación de voz | requieren GPU; úsalos fuera de la skill y entrega `voz.wav` → `alinear_voz.py` | solo con **permiso** de la persona cuya voz se clona |

## Perfiles (`--perfil`)
`ninos` (Salomé, colombiana, cálida; por defecto) · `profe` (Gonzalo, colombiano) · `energico` (Dalia, mexicana) · `misterio` (Jorge, mexicano, grave). Otras voces latinas de Edge: `es-AR-ElenaNeural`, `es-US-PalomaNeural`, `es-PE-CamilaNeural`, `es-VE-PaolaNeural`, `es-CL-CatalinaNeural`… (`--voz`). **Misma voz en todos los videos del canal** = identidad.

## Qué la hace humana
1. **Frase por frase** con pausas reales (coma 0,20 s · punto 0,45 s · antes del giro 0,65 s), no una tirada continua.
2. **Ritmo y tono por momento** (con `--beats`): gancho vivo, giro más lento y marcado, remate cálido.
3. **Texto hablado**: «7 × 8 = 56» → «siete por ocho es igual a cincuenta y seis»; «3/4» → «tres cuartos»; «25 %» → «veinticinco por ciento».
4. **`data/pronunciacion.json`**: escribe cómo suena lo que lee mal (kunai → kunái…). Añade lo que oigas mal; es lo que más mejora la voz.
5. **Mastering** (ffmpeg): filtro de graves, compresión suave, calidez/presencia, de-esser, −16 LUFS. `--calidez 0.5` si suena muy brillante, `--sin-master` para no tocarla.

## Si algo suena robótico
- Frases más cortas y sin paréntesis; usa comas donde respiraría una persona.
- Cambia `--ritmo -4` (más lento suele sonar más humano) o prueba otro perfil.
- Palabra mal dicha → diccionario de pronunciación. Número raro → escríbelo con letras en el guion.
- **Escucha siempre el audio completo antes de renderizar el final** (regla 3 de `SKILL.md`).

> Más motores (Google Chirp 3 HD es-US, Gemini TTS, Azure, Chatterbox para clonar tu voz), laboratorio para **escuchar y comparar voces** (`probar_voces.py`) y limpieza con IA: `20-voces-latinas.md`. Nota: Kokoro ahora usa fonética latinoamericana (es-419).
