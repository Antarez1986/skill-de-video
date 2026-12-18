# 27 · Edición avanzada: transiciones de cine, imágenes propias, fondos y herramientas didácticas

## Transiciones nuevas (15 en total en `transiciones.py`; se usan con `"transicion":{"tipo":"cruce_zoom","dur":.6,"sfx":true}`)
| Tipo | Se ve como | Úsala para |
|---|---|---|
| `cruce_zoom` | zoom con desenfoque que cruza de una escena a otra | cambio de idea con energía |
| `reloj` | barrido circular tipo manecilla | paso del tiempo, «tres horas después» |
| `diagonal` | cortina diagonal suave | cambio de tema ordenado |
| `luz` | destello cálido de luz | final feliz, «¡eureka!» |
| `tinta` | mancha orgánica que se expande | cambio de ambiente, misterio |
| `glitch` | cortes y desfase de color | tecnología, error |
| `estrellas` | iris en forma de estrella con aro | celebración, juegos |
| `voltear` | giro de página en el eje vertical | pasar de «pregunta» a «respuesta» |
Más las anteriores (cortina, deslizar, subir, iris, persiana, pixelar, pop). Generador: `--transiciones cine` usa cruce_zoom/luz/diagonal/tinta/reloj/estrellas en los cambios de momento (el resto, cortes). Regla: una transición vistosa por cambio de momento.

## Fábrica de imágenes propias (`scripts/crear_assets.py`)
Dibuja con código objetos que faltaban y los registra en el banco y en «palabra → imagen» (si el guion dice «calculadora», aparece sola):
regla, lápiz, borrador, cuaderno, **calculadora**, reloj, **bombilla**, cohete, **trofeo**, medalla, libro, **laptop**, **monitor_pc**, mouse, **candado**, **wifi**, manzana, estrella, corazón, globo de texto y pizza → `referencias/assets/props_didacticos/`.
Añadir uno: escribe `d_<nombre>(d, S)` en el script, agrégalo a `OBJETOS/DESC/TAGS` y ejecuta `python3 scripts/crear_assets.py --solo nombre`.
Buscar: `python3 scripts/buscar_referencias.py "computador" --cat objetos-items`.

## Fondos propios (capa `aula`, 7 estilos, dibujados al vuelo — no pesan)
`calido`, `frio` (aula) · **`sala_pc`** (sala de informática) · `biblioteca` · `laboratorio` · `patio` (colegio) · `espacio`. `{"tipo":"aula","estilo":"sala_pc","desenfoque":1.6}`. En el generador: `--aula sala_pc` (acepta `calido|frio` hoy; para los otros usa la capa a mano o dime y lo agrego a la opción).

## Herramientas didácticas
| Capa | Para qué | Ejemplo |
|---|---|---|
| `quiz` | pregunta con opciones A/B/C; en `revelar` (s) la correcta se pone verde con check | `{"tipo":"quiz","pregunta":"¿Cuál es el cociente?","opciones":["2","3","5"],"correcta":1,"revelar":3.5,"y":.30}` |
| `cuenta_regresiva` | 3-2-1 con anillo que se vacía (pausa para pensar) | `{"tipo":"cuenta_regresiva","desde":3,"texto_final":"¡YA!","y":.3}` |
| `comparar` | dos imágenes con barra que barre: antes/después, error/correcto, mito/verdad | `{"tipo":"comparar","izquierda":"assets/…","derecha":"assets/…","etq":["ERROR","CORRECTO"],"barrido":[.6,1.8]}` |
Patrón de clase: **pregunta (quiz) → cuenta regresiva (pausa 3 s) → revelar la respuesta → explicación**.

## Guías de composición para revisar
`render_short.py … --guias` dibuja las **zonas seguras** (arriba 10 %, abajo 20 %, laterales 6 %) y la regla de tercios. Úsalo en el borrador; **nunca en el final**. Títulos, subtítulos y caras deben quedar dentro de la zona segura.
