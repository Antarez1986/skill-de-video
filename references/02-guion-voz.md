# 02 · Guion y voz

## Medidas (de un short que funciona)
| Medida | Objetivo |
|---|---|
| Palabras | **110-120** (≈ 45-50 s a 2,4-2,8 palabras/s). Menos de 100 → se queda corto; más de 130 → se atropella |
| Frase | **≤ 12 palabras**; alterna cortas (3-6) y medias (8-12) |
| Cifras | **máx. 3** (año, cantidad…). Escríbelas en letra o como se dicen |
| Gancho | primera frase ≤ 12 palabras, abre una pregunta |
| Giro | hacia el **75-80 %** del guion |
| Remate | **última frase ≤ 10 palabras, citable** (que se pueda copiar en un comentario) |
| Registro | oral, directo, verbos de acción; sin subordinadas largas ni tecnicismos |

## Estructura en 6 golpes (≈ 50 s)
1. **Gancho (0-3 s)** — imagen+frase intrigante.
2. **Contexto (3-12 s)** — quién, dónde, qué quería. 2-3 frases.
3. **Tensión (12-25 s)** — el problema, el obstáculo, la decisión rara.
4. **Escalada (25-35 s)** — la cosa se complica o se vuelve absurda.
5. **Giro (35-43 s)** — la revelación. Frase corta, pausa.
6. **Remate (43-50 s)** — consecuencia + frase citable. **Cierre que enlaza con el inicio** (bucle): la última imagen puede ser la primera.

## Escribir para la voz (TTS en español)
- Escribe **tal como se habla**: «mil novecientos sesenta y cuatro» o «en 1964» según suene mejor en tu voz TTS (prueba una frase).
- Evita siglas, paréntesis y abreviaturas. Nombres difíciles: escríbelos fonéticos si el TTS los lee mal («Panjús») **solo en el texto de locución** y deja el correcto en el rótulo.
- Los **puntos y comas** marcan respiración: un punto = pausa de giro; comas para el ritmo. Frases-golpe aisladas en línea propia.
- Sin signos raros ni emojis. Sin comillas dobles dentro de frases (confunden al TTS).

## Entregables de este paso (los 3)
1. **`guion.txt`** — solo el texto de locución, una frase por línea (el render lo trata como una sola secuencia de palabras).
2. **Tabla de verificación** — dato → fuente → URL (en `NOTAS.md`).
3. **Instrucciones de voz** para el usuario (ver abajo) y la ruta donde pegar el audio: `shorts/<slug>/public/voz.wav`.

## Voz (el usuario la graba/genera)
- Voz **cercana y con energía contenida** (en el tutorial original usaron una voz masculina grave, «crisp and eager, low pitch»). Misma voz en todos los shorts del canal = identidad.
- Prompt de estilo para un TTS con instrucciones: *«Narra en español neutro, como contando un secreto a un amigo: ritmo vivo, voz grave y cálida, pausas breves antes del giro, sin sonar a anuncio.»*
- Formato del archivo: WAV o MP3, mono o estéreo, 44,1/48 kHz, sin música. Recorta el silencio largo del inicio. Si la locución suena rápida o lenta, **regenerar la voz** es mejor que estirarla.
- Cuando exista `voz.wav`: `alinear_voz.py` saca los tiempos de cada palabra (con `faster-whisper` son exactos).

## Revisión del guion antes de pasar a montaje
- Cuenta palabras y cifras (`revisar_short.py --guion` lo hace).
- Lee en voz alta: ¿alguna frase se atasca? Pártela.
- ¿Cada frase aporta algo nuevo? Si una frase se puede quitar sin perder nada, quítala.
- ¿El giro está **justo antes del final** y no antes de la mitad?
- ¿Toda la información sale de las fuentes anotadas? Nada «de memoria».


## Voz automática (recomendado)
`python3 scripts/voz.py …` genera la locución latina natural y `tiempos.json`. Ver `references/15-voz-natural.md`. Grabar tu propia voz sigue siendo válido: entrega `public/voz.wav` y ejecuta `alinear_voz.py`.

Más servicios (Gemini TTS, Piper), marcas `[pausa 0.6]` y mejora de una voz grabada: `references/19-voz-avanzada.md`.
