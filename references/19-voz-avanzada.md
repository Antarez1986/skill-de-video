# 19 · Voz avanzada: servicios, marcas de pausa, mejora de estudio y sincronía

> La voz **por defecto** de la skill es `voz.py` (perfiles latinos, momentos de la historia, ver `15-voz-natural.md`). Esta guía añade **`generar_voz.py`** (más servicios: Gemini TTS, Piper; marcas `[pausa 0.6]`; tiempos exactos por frase), **`mejorar_voz.py`** (para tu propia grabación o cualquier audio) y la alineación por pausas reales de **`alinear_voz.py`**. Úsalos cuando `voz.py` no baste o ya tengas un audio. **Elegir voz escuchando, motores latinos, enlaces y trucos: `20-voces-latinas.md`** (`probar_voces.py`, `instalar_voces.py`).

La voz es lo primero que juzga el espectador. Tubería recomendada (cada paso es opcional si ya tienes tu audio):

```
guion.txt ──► generar_voz.py ──► voz.wav + tiempos.json ──► (render)
 (una frase       │  normaliza números/símbolos (texto_tts)
  por línea)      │  sintetiza FRASE A FRASE con el servicio elegido
                  │  une con pausas exactas + limpia/ecualiza (mejorar_voz)
                  └► tiempos de cada palabra y de cada frase
Tu propia grabación ──► mejorar_voz.py --perfil grabada ──► alinear_voz.py ──► tiempos.json
```

## 1) Elegir servicio (`--backend`)
| Servicio | Calidad | Coste | Tiempos de palabra | Notas |
|---|---|---|---|---|
| `edge` | muy buena (neural) | gratis | **nativos** | `pip install edge-tts`; voces `es-CO-GonzaloNeural`, `es-CO-SalomeNeural`, `es-MX-JorgeNeural`, `es-ES-AlvaroNeural`… (`--listar-voces edge`). Necesita internet |
| `gemini` | excelente y **dirigible por texto** | clave de Google AI Studio (`GEMINI_API_KEY`) | frases exactas + palabras estimadas | modelo por defecto `gemini-3.1-flash-tts-preview` (`--modelo` para cambiarlo); voz p. ej. `Kore`, `Charon`, `Puck`; `--estilo "Di con voz grave y cálida, ritmo vivo"`; comprueba nombres y modelos vigentes en AI Studio |
| `elevenlabs` | excelente, voces clonables | de pago (`ELEVENLABS_API_KEY`) | **nativos** (por carácter) | `--voz <voice_id>` |
| `piper` | buena, **sin internet** | gratis | estimados | `--modelo es_ES-…onnx` descargado |
| `espeak` | robótica | gratis | estimados | solo para **probar el montaje** |
| tu grabación | la mejor si hablas bien | gratis | `alinear_voz.py` | usa `mejorar_voz.py --perfil grabada` |

> Los servicios de red se probaron aquí con datos simulados (tiempos, casado de palabras, errores); la primera vez en tu equipo ejecuta `generar_voz.py --backend <x> --probar` (crea `prueba_voz.wav`) antes de generar el short entero.
> Las claves van en **variables de entorno** (`export GEMINI_API_KEY=…`), **nunca** en archivos del proyecto ni en el chat.

## 2) Escribir el guion para que suene bien
- **Una frase por línea** en `guion.txt` (cada línea se sintetiza aparte).
- Escribe como se habla; el normalizador convierte «1964», «5 m», «50 %», «a² + b² = c²», «siglo XIX», «EE. UU.»… en palabras. Para nombres que la voz lee mal, usa `pronunciaciones.json` del proyecto: `{"Jalón": "Jalón", "Wi-Fi": "guifi"}`.
- Marcas por línea: `[pausa 0.6]` al final = silencio extra después (antes del giro: 0,5-0,8 s) · `[pausa 0.4]` al inicio = silencio antes · `[lento]` / `[rapido]` para esa frase.
- Lo que se **lee** queda en `guion_voz.txt`. Si difiere del guion (números → palabras), usa `guion_voz.txt` como `guion.txt` para que las escenas (`"texto"`) encajen palabra por palabra con los tiempos.

## 3) Dirección de voz (qué pedirle al servicio)
| Momento | Instrucción de estilo (gemini) / ajuste |
|---|---|
| Gancho | «Di con curiosidad y energía contenida, como empezando un secreto» · ritmo 1.0-1.05 |
| Contexto | «Tono narrativo cercano, claro, sin prisa» · 1.0 |
| Tensión | «Más grave y pausado, con suspense» · `[lento]` en 1-2 frases · pausas largas |
| Giro | `[pausa 0.6]` antes · «Di con sorpresa contenida» · frase corta |
| Remate | «Con calidez y seguridad, cierre redondo» · última palabra con peso |
Una sola voz y un solo estilo por canal (identidad). Prueba **una frase** antes de generar las doce.

## 4) Mejorar la voz (`mejorar_voz.py`, solo ffmpeg)
`--perfil` **locucion** (equilibrado) · **energico** (más presencia, shorts rápidos) · **calido** (graves, misterio) · **grabada** (quita ruido/zumbido a tu micrófono) · **neutro**.
La cadena: filtro de graves → (reducción de ruido) → de-esser → ecualizador (menos «caja», más claridad) → compresor → ambiente opcional (`--sala 0.2`) → normaliza a −16 LUFS (la mezcla final queda en −14 con música y efectos).
Con `--ritmo 1.06` (rango 0,8-1,25) o `--acortar-pausas` cambia la duración → **vuelve a alinear** (`alinear_voz.py`). `generar_voz.py` ya lo hace bien: aplica el perfil sin alterar tiempos.

## 5) Sincronizar (`alinear_voz.py`) — cómo de preciso es
1. `faster-whisper` instalado → tiempos reales por palabra (mejor opción para voz grabada).
2. Sin él: estimación **por energía y pausas reales**: reparte por sílabas y se engancha a los silencios del audio. En una prueba con audio de verdad conocida, el inicio de cada frase salió con **error 0,00 s** (el método anterior fallaba hasta 0,7 s). Las palabras dentro de una frase siguen siendo estimadas (±0,1-0,2 s).
3. `generar_voz.py` conoce el instante exacto de cada frase (las sintetiza por separado) y, con `edge`/`elevenlabs`, también el de cada palabra.

## Problemas típicos
| Síntoma | Solución |
|---|---|
| La voz lee un número raro | escríbelo en letras o añádelo a `pronunciaciones.json` |
| Suena a robot | cambia de servicio; prueba `calido`/`locucion`; baja `--velocidad` a 0.95 |
| Las frases suenan «cortadas» | sube pausas (`[pausa 0.4]`) o usa `--perfil` sin `--acortar-pausas` |
| Subtítulos adelantados | tiempos estimados → instala `faster-whisper` o usa `edge`/`elevenlabs` |
| Volumen bajo/alto | `--lufs` en `mejorar_voz.py`; el render ya normaliza el conjunto a −14 LUFS |
