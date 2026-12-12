# 14 · Videos de matemáticas para niños (capas didácticas + transiciones)

Todo se usa dentro de `capas` de una escena del storyboard (ver `09`). `generar_storyboard.py` las pone **solo** cuando el guion dice «a por b» (→ operación + matriz de estrellas) o «a/b» (→ fracción). Puedes añadirlas a mano en cualquier escena.

| Capa | Para qué | Ejemplo mínimo |
|---|---|---|
| `operacion` | ecuación que aparece ficha por ficha | `{"tipo":"operacion","tokens":["7","×","8","=","56"],"y":.2,"ini":.2,"paso":.45}` |
| `matriz` | multiplicación como filas × columnas de estrellas/círculos/cuadrados/corazones | `{"tipo":"matriz","filas":7,"columnas":8,"y":.42,"ancho":.78,"forma":"estrella","color_por":"fila"}` |
| `fraccion` | pizza o barra partida (rellena `num` de `den`) | `{"tipo":"fraccion","num":3,"den":4,"estilo":"pizza","y":.32,"radio":.22}` |
| `recta` | recta numérica con un saltador | `{"tipo":"recta","desde":0,"hasta":12,"saltos":[{"a":4,"t":1.2},{"a":8,"t":2.2}],"marcar":[12]}` |
| `contador` | número que cuenta hasta un valor | `{"tipo":"contador","desde":0,"hasta":56,"y":.3,"dur_cuenta":1.2}` |
| `tarjeta` | pizarra con título y líneas que salen una a una (regla, truco) | `{"tipo":"tarjeta","titulo":"EL TRUCO","lineas":["7 × 8","= 7 × 4 × 2"],"y":.38}` |
| `confeti` | celebración al lograr el reto | `{"tipo":"confeti","cantidad":70,"ini":.5}` |

**Reglas de diseño para niños**
- Una idea visual por escena; la capa de mates **aparece cuando la voz la dice** (`ini` = segundo de la escena). El generador ya ajusta tiempos a la duración de la escena.
- Mantén la **cámara casi quieta** en escenas con mates (zoom fuerte desplaza las capas): el generador usa `zoom 1.0→1.03`.
- Zona segura: capas de mates entre `y=.15` y `.55`; subtítulos en `y≈.70`; nada importante en el 10 % superior (barra de la app) ni en el 20 % inferior.
- Colores: números amarillos, operadores blancos, **resultado verde**; estrellas de colores por fila (ayuda a contar). Máx. 3 cifras distintas por video.
- Cierra con `confeti` + `victoria` y una **pregunta para la clase** («¿y 7 × 6?»).
- Opcional `"barra_progreso": true` en el storyboard (o `--barra-progreso`): barrita arriba que muestra cuánto falta.

## Transiciones (campo `transicion` de la escena)
`corte · fundido · flash · latigazo · zoom` (clásicas) y nuevas: **`cortina`** (barrido) · **`deslizar`** (empuja a la anterior) · **`subir`** · **`iris`** (círculo con aro amarillo) · **`persiana`** · **`pixelar`** · **`pop`** (salta desde el centro). Ejemplo: `"transicion":{"tipo":"iris","dur":.45,"sfx":true}`.
`generar_storyboard.py --transiciones sobrias|amigables|divertidas` elige el estilo del canal: *sobrias* = solo corte/flash/fundido; *amigables* = deslizar/cortina; *divertidas* (por defecto) = iris, persiana, pop… Regla: **una transición vistosa por cambio de momento**, el resto cortes limpios (si todo se mueve, nada destaca).
