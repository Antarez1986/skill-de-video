# 23 · Edición profesional: que se vea hecho con CapCut/Premiere (pero automático)

El 80 % de «se ve profesional» son **detalles repetidos con criterio**: nada aparece de golpe, la cámara siempre respira, los subtítulos se leen y se mueven, el color tiene intención, el audio está limpio y el ritmo nunca se cae. Esta guía junta todas las herramientas para lograrlo.

> Complementa **`22-graficos-de-produccion.md`** (tarjeta de título, rótulo, pizarra, cierre con confeti) y **`21-presentadora-animada.md`**. Todo lo de aquí se combina con eso.

## 1) Flujo automático recomendado
```
tema/guion ──► lote.py (voz + storyboard + AUTOPULIDO + render [+ pack])
                  │
                  ├─ ver: revisar_short.py  → hojas de contacto + gráfica de ritmo + informe
                  └─ ajustar el storyboard a mano (cada cambio automático está en pulido-informe.md) → render final
```
```bash
# todo en uno, para un tema (borrador rápido para revisar)
python3 scripts/lote.py --temas temas.json --salida shorts --solo mi-tema --motor-voz edge --borrador
# final, en paralelo con todos los núcleos, con pack de entrega
python3 scripts/lote.py --temas temas.json --salida shorts --solo mi-tema --motor-voz edge --procesos auto --pack
# o paso a paso con tu propio storyboard
python3 scripts/autopulir.py -s storyboard.json -t tiempos.json --color cine --subtitulos caja --cta "Sígueme para más"
python3 scripts/render_short.py --storyboard storyboard_pulido.json --voz public/voz.wav --tiempos tiempos.json --procesos auto
python3 scripts/revisar_short.py --video salida/video.mp4 --storyboard storyboard_pulido.json --guion guion.txt
python3 scripts/exportar_pack.py --video salida/video.mp4 --tiempos tiempos.json --salida entrega --titulo "…" --formatos 1x1,16x9
```

## 2) Autopulido (`autopulir.py`)
Lee un storyboard y aplica, **sin romper nada** (escribe `storyboard_pulido.json` + `pulido-informe.md` con cada cambio):
| Regla | Qué hace |
|---|---|
| `camara` | presets variados (nunca el mismo dos escenas seguidas), apertura con impacto, cierre con retirada; rompe la monotonía si >60 % de las escenas usan el mismo zoom |
| `golpes` | micro-golpes de zoom en las palabras clave (cifras, énfasis) y en el gancho |
| `entradas` | personajes y objetos entran con pop / desliza / rebote / sube (nunca «aparecen») |
| `subtitulos` | estilo `caja` + énfasis automático de cifras |
| `color` | preset de color de cine + fuga de luz + viñeta/grano + barra de progreso |
| `atmosfera` | bokeh / estrellas / lluvia sutil en escenas nocturnas |
| `transiciones` | variedad (latigazo, zoom, cortina…), flash antes del giro, fundido al final |
| `ritmo` | avisa de planos largos y estáticos |
| `beats` | (con `--beats beats-musica.json`) acerca golpes y flashes al tiempo musical más cercano |
| `cta` | (con `--cta "…"`) cinta final |
Elige reglas: `--solo camara,golpes` o `--sin transiciones`. Es un punto de partida: **mira el resultado y quita lo que sobre** (menos es más).

## 3) Animaciones de entrada y salida (cualquier capa)
```json
{"tipo":"personaje", "personaje":"sakura_hd", "anim":"frente", "x":.3, "y":.82, "altura":.4,
 "entrada": {"tipo":"pop", "t":0.15, "dur":0.4},
 "salida":  {"tipo":"fundido", "antes":0.3}}
```
Tipos: `pop` (rebota al aparecer) · `zoom` · `fundido` · `desliza_izq` · `desliza_der` · `sube` · `baja` · `rebote` · `giro`. `t` = segundo de la escena; en `salida` usa `antes` (segundos antes del final) o `t`. Reglas: entrada ≤ 0,45 s; alterna tipos; los fondos y el suelo NO se animan.

## 4) Gráficos de edición (capas nuevas)
| Capa | Para qué | Ejemplo |
|---|---|---|
| `flecha` | señalar algo (rebota) | `{"tipo":"flecha","x":.55,"y":.46,"rot":-35,"largo":.2,"ini":1.4}` (`rot` en grados, 0 = derecha) |
| `circulo` | rodear con un óvalo **dibujado a mano** | `{"tipo":"circulo","x":.78,"y":.58,"ancho":.3,"alto":.24,"ini":.6,"dur":.55}` |
| `subrayado` | subrayar a mano alzada | `{"tipo":"subrayado","x":.5,"y":.43,"ancho":.7,"ini":.9}` |
| `resaltador` | marcador fosforito que barre | `{"tipo":"resaltador","x":.5,"y":.56,"ancho":.62,"alto":.05,"ini":1.3}` |
| `etiqueta` | globo con colita que apunta | `{"tipo":"etiqueta","t":"TORRE","x":.75,"y":.3,"apunta":[.78,.44],"ini":1.1}` |
| `cinta` | tercio inferior/superior (presentar personaje, lugar, dato) | `{"tipo":"cinta","titulo":"Sakura","subtitulo":"Ninja matemática","y":.2,"ini":.5,"fin":3.4}` |
| `ondas` | ecualizador que baila con la voz | `{"tipo":"ondas","x":.5,"y":.88,"ancho":.55,"alto":.06}` |
| `ambiente` | atmósfera: `lluvia`, `bokeh`, `estrellas`, `hojas`, `brasas` | `{"tipo":"ambiente","estilo":"bokeh","cantidad":14,"opacidad":.35}` |
Todas aceptan `ini`/`fin` (segundos de la escena) y `"fijo": true` (no las recorta la cámara). **Una señal gráfica por idea** (círculo *o* flecha, no ambos sobre lo mismo).

## 5) Subtítulos con estilo (`"subtitulos": {"estilo": …}`)
| Estilo | Look | Úsalo para |
|---|---|---|
| `clasico` | blanco con borde, palabra activa amarilla | sobrio / lecciones |
| `caja` | palabra activa sobre **caja amarilla** (como CapCut) | el más legible, recomendado |
| `karaoke` | palabra activa crece y se pinta | música, ritmo alto |
| `pop` | las palabras **aparecen una a una** con rebote | humor, historias rápidas |
| `neon` | brillo de neón en la activa | misterio, noche |
| `comic` | sombra de color + leve inclinación | infantil, divertido |
Extras: `palabras_por_grupo` (2-4), `y` (.64-.72), `tam`, `color_caja`, `color_enfasis`, `enfasis: ["torre"]` (palabras que siempre destacan) y **énfasis automático** de cifras. El texto **nunca se sale de pantalla** (se reduce solo y se parte en 2 líneas equilibradas).

## 6) Color (`"look": {"preset": …}`)
`cine` (azul-verdoso en sombras, naranja en luces; el comodín) · `neon` · `calido` · `frio` · `sueno` (suave, rosado) · `comic` (saturado) · `noir` · `vintage` · `brillante`. Ajusta con `fuerza` (0-1). Añade `fuga_luz: {"color":"#ff9a3c","intensidad":.25,"periodo":7}`, `nitidez`, `viñeta`, `grano`, `brillo_bloom`. **Un preset por short** (identidad); cambia solo en el giro si quieres un golpe emocional.

## 7) Música a ritmo
`generar_sfx.py --musica epico --dur 40 --bpm 104 --salida public/musica.wav` (con pulso rítmico + `musica.beats.json`) o, con tu música: `sincronizar_beats.py --musica mi.mp3 --salida beats-musica.json`. Luego `autopulir.py --beats beats-musica.json` acerca los golpes al beat (±0,15 s). En pruebas con pulso nítido, el tempo salió con <0,5 BPM de error y ~98-100 % de los tiempos a menos de 60 ms; con música real (sin bombo claro) es orientativo.

## 8) Entrega y reutilización (`exportar_pack.py`)
Crea `entrega/`: `short.mp4`, `subtitulos.srt/.vtt` (súbelos como subtítulos reales: accesibilidad + SEO), `portada_1080x1920.jpg` (mejor fotograma), `miniatura_1280x720.jpg` (con tu título), `short_1x1.mp4` y `short_16x9.mp4` (fondo desenfocado) y `publicacion.md` con lista de comprobación.
**Codificación de plataforma** (automática en `render_short.py`): H.264 High, matriz de color **BT.709** (sin esto los colores se desvían), fotograma clave cada 2 s, AAC 48 kHz, −14 LUFS, `faststart`.

## 9) Revisión con números (`revisar_short.py`)
Además del informe de siempre: **gráfica de energía visual** (`ritmo.png`: amarillo = movimiento, verde = cambios bruscos, rojo = zonas muertas ≥ 1,8 s) y avisos de monotonía de cámara. Objetivo: 14-50 cambios bruscos/min y **cero zonas rojas**.

## 10) Rendimiento
Medido a 1080×1920: ~340 ms por fotograma por núcleo (45 s ≈ 7-8 min en un núcleo). **`--procesos auto`** reparte el render entre todos los núcleos (velocidad ≈ ×núcleos). Para iterar: `--borrador` (≈ 5× más rápido). `--tramo`/`--unir-tramos` si tu entorno corta órdenes largas.

## 11) Checklist «se ve profesional»
- [ ] Primer fotograma potente y movimiento en < 0,5 s
- [ ] Nada aparece de golpe (entradas animadas), nada desaparece de golpe
- [ ] Cámara distinta en planos contiguos; un efecto principal por plano
- [ ] Subtítulos `caja`/`pop`, dentro de la zona segura, cifras resaltadas
- [ ] Un preset de color; luz sube en el giro
- [ ] 1 gráfico de señalización por idea clave (círculo/flecha/etiqueta)
- [ ] Sonido: voz limpia, sfx en transiciones y golpes, música a −26 dB bajo la voz
- [ ] `ritmo.png` sin zonas rojas; `revisar_short.py` sin ❌
- [ ] Miniatura/portada y `.srt` listos
