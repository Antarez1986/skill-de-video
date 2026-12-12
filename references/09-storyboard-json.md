# 09 · Referencia del `storyboard.json`

Un short = lista de **escenas**. Cada escena = una o dos frases del guion + sus capas, cámara, sonidos y transición. Ejemplo completo: `plantillas/historia-ejemplo.json`.

## Nivel raíz
```json
{"titulo":"…","fps":30,"ancho":1080,"alto":1920,
 "musica":"public/musica.wav","volumen_musica":0.30,"carpeta_sfx":"public/sfx",
 "anticipo":0.06,"cola":0.9,
 "subtitulos":{"activo":true,"palabras_por_grupo":3,"y":0.68,"tam":104,"mayusculas":true,
               "color":"#ffffff","color_activa":"#ffe14a","color_borde":"#1a0b2e","borde":10},
 "look":{"contraste":1.06,"saturacion":1.12,"brillo_bloom":0.22,"vineta":0.38,"grano":0.035,"tinte":"#201040","tinte_fuerza":0.08},
 "escenas":[ … ]}
```
`anticipo`: segundos que la imagen se adelanta a la voz. `cola`: segundos tras la última palabra.

## Escena
```json
{"texto":"Frase exacta del guion.",          // define cuándo empieza (con voz). Sin voz usa "dur" (segundos)
 "cielo":["#0b0626","#2a1560","#a2407f"],   // degradado vertical (2-3 colores)
 "capas":[ … ],                              // de atrás hacia delante
 "camara":{"zoom":[1.0,1.2],"x":[0,.3],"y":0,"rot":[-1,1],"foco":[.5,.5],"shake":0.0},
 "golpes":[{"t":0.3,"fuerza":0.1,"shake":0.012,"sfx":"impacto","dur":0.22}],
 "transicion":{"tipo":"corte|fundido|flash|latigazo|zoom","dur":0.18,"sfx":true},
 "sfx":[{"t":0.4,"tipo":"riser","vol":0.5}],   // t = segundos desde el inicio de la escena
 "look":{ … }}                                  // opcional: sobreescribe el look del short
```
**Reglas de tiempos con voz:** las escenas se cortan donde empieza su primera palabra. La suma de palabras de todos los `"texto"` debe igualar la de `guion.txt` (el render avisa si no).

## Valores animables
Cualquier número animable (`x`, `y`, `escala`, `zoom`, `opacidad`, `rot`…) acepta:
- `0.5` fijo · `[a, b]` de principio a fin de la escena · `[[t,v],[t,v],…]` fotogramas clave (t en segundos de la escena) · `{"de":a,"a":b,"ease":"suave","ini":0.2,"fin":1.0}`.
Easings: `lineal`, `suave`, `entra`, `sale`, `golpe`, `rebote`.
`x`,`y` de capas = fracción de ancho/alto del lienzo (0-1). `ancho` = fracción del ancho · `altura` = fracción del alto.

## Capas (`tipo`)
**imagen** — decorado, fondo, objeto, retrato.
`{"tipo":"imagen","ruta":"assets/…png","ancho":0.3 | "altura":0.4,"x":.5,"y":.5,"ancla":"centro|abajo","parallax":0.2,"escala":1,"opacidad":1,"rot":0,"espejo":false,"tinte":"#2a1560","tinte_fuerza":0.3,"flotar":{"amp":0.01,"vel":0.5},"repetir_x":false}`
`parallax`: 0 fijo · .1-.3 lejano · .6-1 medio · 1.2-1.5 primer plano.

**personaje** — animado desde `data/personajes.json`.
`{"tipo":"personaje","personaje":"sakura","anim":"run","x":[.2,.7],"y":.82,"altura":.3,"espejo":false,"sombra":true,"aura":"#ff4fd8","aura_fuerza":.4,"secuencia":[[0,"idle"],[1.2,"run"]],"salto":{"ini":.5,"fin":1.1,"altura":.12},"desfase":0,"tinte":"#000","tinte_fuerza":.2,"opacidad":1}`

**suelo** — suelo/puente procedural: `{"tipo":"suelo","y":.80,"alto":.20,"color":"#3a2418","color_borde":"#c98a4b","estilo":"tablones|plano","cuerda":true}`

**niebla** — banda de bruma: `{"tipo":"niebla","y":.62,"alto":.18,"opacidad":.3,"color":"#8a6fd0"}`

**particulas** — `{"tipo":"particulas","estilo":"petalos|nieve|chispas|polvo","cantidad":30,"color":"#ffd0e8","tam":7,"vel":1,"opacidad":.8,"semilla":3}`

**rayos** — haces de luz: `{"tipo":"rayos","cantidad":4,"x":.3,"color":"#ffe9b0","opacidad":.12}`

**texto** — texto grande con rebote (año, cifra, palabra clave): `{"tipo":"texto","t":"1964","x":.5,"y":.28,"tam":150,"ini":0.5,"fin":3,"color":"#ffe14a","color_borde":"#1a0b2e","borde":12,"rebote":true,"mayus":true}`

**pitagoras** — triángulo rectángulo con un cuadrado de cuadraditos sobre cada lado (lecciones de mates; también sirve para 5-12-13, 6-8-10…).
`{"tipo":"pitagoras","catetos":[3,4],"x":.5,"y":.42,"u":.072,"progreso":{"de":0,"a":.75,"ini":0,"fin":2},"lados":{"a":1.0,"b":1.6,"c":3.0},"numeros":{"a":.5,"b":1.5,"c":3.0},"resaltar":[{"que":"c","ini":2,"fin":9}],"cuadricula":true}`
`progreso`: 0-.2 dibuja el triángulo · .2-.5 cuadrados de los catetos · .5-.75 cuadrado de la hipotenusa. `lados`: segundos (de la escena) en que aparece el número de cada lado. `numeros`: segundos en que aparece el área en el centro de cada cuadrado. `resaltar`: pulsa `a`, `b`, `c` o `angulo` (la esquina recta). `u`: tamaño de un cuadradito (fracción del ancho; .07 deja el dibujo a ~75 % del ancho). Coloca el texto de ecuaciones arriba (`y` .15) y los subtítulos en y .70.

## Cámara
Además de lo siguiente, `"preset"`, `mano`, `motion_blur`, `profundidad`, `vertigo`, `pulso`, `aberracion` y `foco` animado (ver `04-camara-planos.md`, sección «Efectos de cámara avanzados»). En capas: `desenfoque` (px) e `imagen`/`personaje`; en `texto`: `fijo:true`.
`zoom` (>1 acerca), `x`/`y` desplazan las capas con parallax (fracción del lienzo), `rot` grados, `foco [fx,fy]` punto hacia el que se hace zoom, `shake` temblor continuo. `golpes`: pulsos de zoom+temblor en instantes concretos.

## Personajes disponibles
`sakura`, `sakura_hd`, `kage`, `mago_del_caos` y sus animaciones: ver `data/personajes.json` (campo `animaciones`). Sprites originales miran a la derecha.

## Sonidos
`tipo`: whoosh, impacto, pop, ding, riser, latido, tic, chispa, papel, campana, golpe_madera, bajada (carpeta `public/sfx/`), o la ruta de un WAV/MP3 propio.

## Errores frecuentes
- Ruta de imagen incorrecta → el render avisa `⚠ No encuentro la imagen …` y sigue (revísalo en la salida).
- Capas en orden equivocado: la primera se dibuja al fondo.
- Olvidar `"ancla":"abajo"` en decorados que deben «apoyarse» en una línea.
- Subtítulos con `y` > .76 o < .50 → fuera de zona segura.
