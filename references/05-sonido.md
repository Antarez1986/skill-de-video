# 05 · Sonido (todo propio, sin derechos)

**El 50 % de la sensación de calidad es audio.** Orden de importancia: voz limpia → efectos que “pegan” a la imagen → música casi inaudible que da clima.

## Capas
1. **Voz** (`public/voz.wav`): manda. Sin reverb ni música incrustada. Cómo generarla, limpiarla y sincronizarla: `15-voz-natural.md` (`voz.py`) y `19-voz-avanzada.md` (`generar_voz.py`, `mejorar_voz.py`, `alinear_voz.py`).
2. **Efectos** (`scripts/generar_sfx.py --todos`, se crean en `public/sfx/*.wav`):
| Sonido | Para… |
|---|---|
| `whoosh` | latigazos, movimientos rápidos de cámara/personaje (automático en `latigazo`/`zoom`) |
| `impacto` | golpes de zoom, giro, dato clave, flash (automático en `flash` y en `golpes`) |
| `pop` | aparición de texto o rótulos pequeños |
| `ding` | acierto, idea, “¡eureka!”, remate positivo |
| `riser` | tensión creciente antes del giro (1-1,6 s antes) |
| `bajada` | fracaso, caída, decepción |
| `latido` | miedo, suspense (bajo, vol .4-.5) |
| `tic` | texto tipo máquina, cuenta atrás |
| `chispa` | magia, electricidad, brillos |
| `papel` | documentos, cartas, mapas |
| `campana` | templo, paso del tiempo, solemnidad |
| `golpe_madera` | pasos, puertas, puentes |
3. **Música** (`generar_sfx.py --musica misterio|epico|calma|tension|alegre --dur 60`): cama suave; el render la **baja sola** cuando habla la voz (ducking) y hace fade in/out. `volumen_musica` .25-.35.

## Cómo colocar efectos
En la escena: `"sfx":[{"t":0.3,"tipo":"riser","vol":.5}]` (t = segundos desde el inicio de ESA escena). Regla: **sonido cae 1-3 fotogramas antes de la imagen**, no después (usa t ligeramente menor).
Densidad: **un efecto cada 2-3 s**, más en la acción, ninguno durante la frase del giro (deja la voz respirar) salvo el `impacto` en la palabra clave.
Varía el volumen (.4-.9); todo a vol 1 suena a plano.

## Mezcla final (automática en `render_short.py`)
- Voz a 100 %, música con ducking -65 % bajo la voz, sfx por escena.
- Normalización **−14 LUFS**, pico < −1,5 dB, limitador. Comprueba en `revisar_short.py` (aviso si se sale de −17…−11 LUFS).

## Silencios
0,3 s de aire antes de la primera palabra y ~0,9 s de cola al final (`cola`). El silencio justo antes del giro (0,3-0,5 s) potencia la revelación: si lo quieres, añade un punto y una pausa en el guion.

## Nunca
Música comercial, efectos de librerías sin licencia, voces de personas reales clonadas sin permiso.
