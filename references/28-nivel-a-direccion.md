# 28 · Nivel A — dirección, personaje de palitos, luz, gráficos de producción, audio y ritmo

Seis piezas que se enchufan al motor sin romper nada anterior (todo es opcional). Pruébalas con `python3 scripts/prueba_nivel_a.py` (también corre dentro de `autotest.py`).

## Flujo recomendado
```
voz.py → construir storyboard → director.py → luz_escena.py → (prompts_ia.py si usas tomas de IA) → render_short.py (por tramos) → audio_pro.py --medir → medidor_ritmo.py
```
Ejemplo completo y probado: `videos/numeros-decimales/construir_v3.py`.

## 1 · Director de planos — `scripts/director.py`
Asigna a cada escena un **plano** (general · medio · primer_plano · detalle) y un **movimiento** (empuje · retirada · paneo_izq · paneo_der · mano · deriva) y escribe `camara`.
Reglas obligatorias (`--validar` las comprueba): empieza en general; nunca el mismo plano ni el mismo movimiento seguidos; ningún plano pasa del 40 %; con 6+ escenas aparecen los cuatro tamaños; escenas cortas (<2 s) en plano cerrado; escenas largas (>4 s) siempre con movimiento; la cámara nunca se queda del todo quieta («deriva»).
- **El zoom nunca corta el contenido:** calcula la caja de las capas de contenido (cifras, tarjetas, barras, matriz…) y limita el zoom para que todo se vea y quede por encima de los subtítulos (`ZONA_SUBTITULOS`). Diseña el contenido compacto (ancho ≤ .6) para permitir planos cerrados.
- **La mirada viaja:** el foco arranca donde miraba la escena anterior y va hacia lo que se está diciendo (`foco: {de, a}`).
- Plan manual: `--plan plan.json` (`["general","medio",…]` o `{"3":"detalle"}`); `"camara_manual": true` en una escena la deja intacta.
- Capas marcadas `"fijo": true` (barra de pasos, títulos) no se mueven con la cámara. En planos muy cerrados el personaje se oculta (`ocultar`).

## 2 · Personaje de palitos — capa `palitos`
Dibujado con código, sin imágenes. Poses (`neutral saludar señalar senalar_arriba pensar celebrar explicar sorpresa cruzado derrotado caminar`), expresiones (`neutral feliz risa triste enojado sorpresa pensando orgulloso cansado guiño`), props en la mano (`lapiz lupa libro regla puntero bombilla calculadora cinta_metrica tiza`), accesorios (`gafas birrete banda gorro_pico mochila bigote`), capa, camisa/pantalón de color, parpadeo, respiración y boca que habla al ritmo de la voz (`habla: true`). `secuencia` cambia de pose/expresión con transición suave. Ver cabecera de `scripts/palitos.py`.

## 3 · Guion de luz y color — `scripts/luz_escena.py` (+ capas `luz_ambiente`, `foco_luz`)
`--arco leccion|descubrimiento|problema_solucion` reparte momentos emocionales (gancho · explica · reto · giro · celebra · calma · cierre); cada uno fija un look de color del motor + un lavado de luz (+ foco sobre el sujeto en reto y giro). Una escena puede forzar `"momento"`. La luz se inserta DESPUÉS del fondo y ANTES de personajes y textos, así no tiñe las letras.

## 4 · Gráficos de producción — `scripts/graficos_paso.py`
`tarjeta_paso` (insignia numerada), `pasos` (recorrido con ✓ y nodo activo), `titulo_cine` (apertura con banda y palabras que entran), `linea_tiempo` (pistas video/voz/música con aguja). Paletas: dorado · neon · tiza · infantil o propia.

## 5 · Audio — `scripts/audio_pro.py`
En el storyboard: `"audio": {"ducking": true, "bajada_db": -12, "sfx_auto": true, "objetivo_lufs": -14}`. La música baja 12 dB mientras suena cada palabra (ataque .07 s, suelta .45 s, sin «bombeo» entre sílabas); `sfx_auto` pone un sonido por acción (pop, tic, impacto, whoosh en transiciones). Mide el resultado: `python3 scripts/audio_pro.py --medir video.mp4` (−14 ±1 LUFS, pico ≤ −1 dBFS).
Voz natural: ElevenLabs ya está en `voz.py` (`--motor elevenlabs`, clave en la variable de entorno `ELEVENLABS_API_KEY`, nunca en archivos); con tiempos por palabra. Pídela un poco más rápida y sin pausas largas.

## 6 · Medidor de ritmo y prompts de IA
- `medidor_ritmo.py --storyboard sb.json --tiempos t.json` mide el plan (eventos visuales, huecos).
- `medidor_ritmo.py --video mio.mp4 --referencia ref1.mp4 ref2.mp4` mide cortes, toma media, tiempo sin movimiento, zonas muertas, brillo, saturación, contraste y variación de luz, y da correcciones. **Mide los shorts de referencia y compara: no te fíes de la impresión.** Cada referencia tiene su propio estilo: compara con la que más se parezca a lo que buscas.
- `prompts_ia.py` genera hoja de personaje, hoja de lugares y un prompt de imagen y de clip por escena para tus herramientas de IA; `--importar tomas/` mete las tomas `toma_NN.png|mp4` bajo los gráficos de cada escena.
- Letras: `"subtitulos": {"preset": "viral"}` (una palabra, blanca con borde negro), `limpio` o `cine`.

## Límites honestos
El estilo «cine» de los videos de referencia (fondos pintados, cámara real animada) lo producen generadores de IA (Kling, Higgsfield…); aquí se obtiene animación 2D limpia hecha con código. Para ese salto: `prompts_ia.py` + tomas importadas.
