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

## 7 · Mundos 3D — `escenario3d.py`, `camara3d.py`, capa `mundo3d`
Fondo en **3D de verdad** hecho con numpy (sin GPU ni programas extra): escenarios `aula`, `biblioteca`, `patio` (muebles, árboles, edificio, ventanas con sol, lámparas, sombras suaves y oclusión de contacto), cámara real, niebla, brillo, mapeo de tonos y **profundidad de campo** (lo lejano y lo cercano se desenfocan; el enfoque sigue al sujeto).
```json
{"tipo":"mundo3d","escenario":"aula","luz":"dia_calido","res":.4,"grano":.03,"aberracion":1.0}
{"tipo":"palitos","mundo":"frente","alto_m":1.3,"pose":"señalar"}          // personaje 2D dentro del mundo: tamaño y lugar según la cámara
{"tipo":"palitos","mundo":"pasillo","mundo_fin":"frente","mundo_dur":2.5,"pose":"caminar"}   // camina por el mundo
```
- **Director 3D**: `director.py` detecta las escenas con `mundo3d` y escribe `camara3d` eligiendo **ángulo** (nivel · contrapicado · picado · hombro · dutch; nunca el mismo seguido) y **movimiento** (empuje · retirada · órbita · grúa · paneo · mano · deriva) según el plano. La cámara siempre queda dentro del escenario. Objetivo: el personaje, `"mira_a"` (nombre de punto o `[x,y,z]`) o `"detalle_a"` para los planos de detalle. Puntos y spots de cada escenario: ver `escenario3d.py` (`puntos`, `spots`).
- **Luz 3D**: `luz_escena.py` asigna `luz` según el momento (misterio, día cálido, tensión, eureka, calma dorada, atardecer…) y las escenas 3D se iluminan de verdad (lámparas, sol por las ventanas, niebla de color). Otras: `noche_azul`, `tormenta`, `neutro`.
- **Efectos de cámara**: desenfoque de profundidad, cámara en mano, plano inclinado, grano de película, aberración cromática, viñeta, brillo.
- **Velocidad**: el 3D se calcula a `res` (0.4 = 40 % del tamaño final) y se escala; ≈ 0.3–0.45 s por fotograma en un solo núcleo, y se reutiliza si la cámara está quieta. Bájalo a .3 para borradores.
- **Alcance honesto**: es 3D estilizado (cajas, materiales procedurales), no fotorrealista. Para calidad de estudio, exporta tomas desde Blender o un generador de IA e impórtalas (`prompts_ia.py --importar`).

## 8 · Salones 3D detallados y tablero que se dibuja — `aulas3d.py`, `pizarra.py`
Cinco salones (`escenario`): **aula** (clásica: tablero verde, pupitres de madera, tarima, bandera de Colombia, corcho, mapa, reloj) · **aula_moderna** (pizarra blanca + pantalla de proyección, mesas de a dos, ventanales con persianas) · **aula_primaria** (colores vivos, friso del abecedario, mesitas pequeñas, tapete, casilleros, juguetes) · **sala_computo** (filas de computadores, proyector) · **aula_grupos** (islas de mesas, rincón de lectura). Más `biblioteca` y `patio`. Catálogo visual de todas las vistas: `videos/catalogo-aulas-3d.jpg` (se regenera con `scripts/catalogo_3d.py`).
- **Muebles y detalles**: pupitres con silla y cuaderno, escritorio del profesor con computador, estantes de libros, plantas, basureros, lámparas fluorescentes, ventiladores, proyector. Paredes con zócalo, rodapié, ventanas con persiana, puertas, carteles, corcho, mapa, abecedario, reloj, bandera. Pisos de madera o baldosa, techo con paneles. Luz: una lámpara por panel (se normaliza para no quemar el salón) + sol por las ventanas con manchas en el piso + rayos de luz.
- **Vistas fijas de cámara** (ángulos): `pizarra_frontal · pov_alumno · pov_profesor · esquina_alta · cenital · rasante · tres_cuartos · contraluz`, además de nivel · contrapicado · picado · hombro · dutch. El director reparte los ángulos sin repetirlos y la cámara nunca atraviesa un mueble.
- **Tablero**: la capa `mundo3d` acepta `"pizarra": [ops]`. Se escribe letra por letra y trazo a trazo (tiza sobre verde, marcador sobre blanca): texto, línea, flecha, subrayado, círculo, caja, recta numérica con coma, barra de fracción, cuadrícula 10×10, tabla, `borrar`. Plantillas: `pizarra.plantilla('decimales_recta' | 'decimales_barra' | 'decimales_posicional' | 'decimales_cuadricula', …)`. Con pizarra, el director apunta la cámara al tablero (y un poco al personaje). Personaje: `"mundo": "junto_pizarra"` (otros spots: frente, pasillo, ventana, centro…).

## 9 · Blender (calidad de estudio) y Windows sin Python
**Windows sin Python**: `powershell -ExecutionPolicy Bypass -File .\instalar_windows.ps1` instala `uv` (que descarga su propio Python), ffmpeg (winget) y crea `.venv`; después `.\skill.ps1 <script.py> <argumentos>` ejecuta cualquier script (ej. `.\skill.ps1 director.py -s sb.json -t t.json --validar`). Blender no necesita Python aparte: trae el suyo.
**Blender 5.1+ (probado con 5.3)**: `conectar_blender_claude.ps1` instala el servidor MCP oficial de Blender Lab y lo registra en Claude Desktop (reinicia Claude Desktop del todo; en Blender, inicia el servidor desde el complemento MCP). El servidor también admite `--transport http` (puerto 8000) por si quieres conectarlo a otras herramientas.
Flujo híbrido (Blender hace el fondo 3D; el skill hace todo lo pedagógico):
1. `director.py` + `luz_escena.py` como siempre (plan de cámara y luz).
2. `blender_preparar.py -s sb.json -t t.json -o tomas` → `tomas/escena_NN.json`, el tablero animado como secuencia de PNG y `render_blender.ps1/.sh`.
3. Renderizar: `powershell -File tomas\render_blender.ps1 -Res 0.5 -Muestras 32` (o a mano: `blender -b -P scripts\blender_escena.py -- tomas\escena_03.json --salida tomas\toma_03 --res .5`). Reanuda solo si se corta. Dentro de Blender (servidor MCP): define `ARGS = ["tomas/escena_03.json","--salida","tomas/toma_03"]` y ejecuta `blender_escena.py`.
4. `blender_preparar.py … --aplicar sb_blender.json` pone `"fondo": "tomas/toma_NN"` en cada capa `mundo3d`; luego `render_short.py` compone personajes, gráficos, subtítulos, voz y música encima. La cámara de Blender coincide con la del skill (verificado numéricamente), así que los personajes `palitos` encajan en la perspectiva.
Estado: el cálculo de cámara, el corte de paredes, el lote y el fondo externo están probados (`prueba_nivel_a.py`); la construcción de la escena dentro de Blender (materiales, luces, tablero) **no se pudo probar fuera de Blender**: si algo sale raro, ajusta `blender_escena.py` con Claude conectado al MCP y vuelve a ejecutar.

## 10 · Forge (Stable Diffusion WebUI Forge) para generar imágenes de las tomas — `forge_generar.py`
Forge no se «conecta» desde el chat: corre en tu PC. El skill lo usa por su API local (`http://127.0.0.1:7860`): arráncalo con `--api` (en `webui-user.bat`: `set COMMANDLINE_ARGS=--api`) y déjalo abierto.
`.\skill.ps1 forge_generar.py --probar` (comprueba conexión y lista modelos) → `.\skill.ps1 prompts_ia.py -s sb.json -t t.json --estilo estilo.json -o prompts_ia` → `.\skill.ps1 forge_generar.py --tomas prompts_ia\tomas.json --salida tomas --ancho 768 --alto 1344 --semilla 1234` → `.\skill.ps1 prompts_ia.py -s sb.json --importar tomas -o sb_con_tomas.json`. Opciones: `--modelo`, `--n 2` (variantes), `--solo 3`, `--rehacer`, `--prompt "…" --nombre personaje` para una imagen suelta (hoja de personaje, lugares). SD 1.5: 512x896; SDXL: 768x1344. Coherencia del personaje: misma semilla y mismos rasgos en el prompt, o un LoRA/ControlNet que elijas en Forge. También existen servidores MCP de la comunidad para Forge/A1111 (no oficiales; revísalos antes de instalar) si prefieres manejarlo desde Claude de escritorio.

## 11 · Carteles en los salones y conectores
- **Carteles con imagen**: cada salón cambia sus rectángulos «cartel» por carteles didácticos de `assets_salon/carteles/` (los lee de `assets_salon/carteles.json`). `python3 scripts/crear_carteles.py` genera 8 propios (recta numérica, tabla del 7, partes de la suma, decimales, figuras, sistema solar, normas, valor de posición). Para añadir los tuyos (Canva, Picsart, Adobe, Forge…): PNG/JPG vertical 3:4 en `assets_salon/carteles/` + una línea en `carteles.json`. También puedes poner un decorado propio en un salón: `dict(t='imagen', u=(a,b), v=(v0,v1), ruta='carteles/mi.png')`. Blender recibe las imágenes con su ruta.
- **Conectores**: `conectores/conectores.json` (registro), `.mcp.json` (Claude Code/Antigravity), `conectores/LEEME.md` (cómo usarlos en otra cuenta: solo «Conectar») y `conectores/prompt_entornos.md` (prompt para generar carteles y revisar los salones con Canva/Adobe/Picsart/Forge/Blender). Herramienta: `scripts/conectores.py` (`--listar`, `--mcp-json`, `--claude-code`, `--desktop`, `--verificar`).
