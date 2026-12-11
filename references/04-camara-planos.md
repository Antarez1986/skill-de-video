# 04 · Cámara y planos (cómo se ve “buena cámara” en un short)

## Vocabulario de planos (con parámetros del renderizador)
| Plano | Cuándo | Cómo se logra |
|---|---|---|
| **General / establecer** | abrir lugar, mostrar escala, soledad | personajes `altura` .18-.28, fondo completo, `camara.zoom [1.0,1.2]` lento |
| **Entero** | acción, desplazamiento | `altura` .30-.40, `camara.x` para seguir + parallax |
| **Medio** | diálogo, emoción, decisión | `sakura_hd` `altura` .45-.55, `zoom [1.0,1.1]` |
| **Primer plano / retrato** | amenaza, giro, reacción | retrato `altura` .70-.85 (`villain/portrait`, `ui/select`), `zoom [1.05,1.25]`, `foco` en la cara |
| **Detalle (insert)** | el objeto clave de la historia | prop grande centrado + `texto` + `golpes` (zoom de impacto) |
| **Contrapicado** (poder) | villano/autoridad | personaje grande, `foco [.5,.30]`, cámara sube lenta |
| **Picado** (fragilidad) | duda, caída | `foco [.5,.75]`, personaje pequeño |
| **De espaldas** | seguir al protagonista, misterio | `sakura_hd` anim `espalda`/`correr_espalda` |

## Movimientos de cámara
- **Zoom in lento** (`zoom:[1.0,1.2]`): tensión, atención. **Zoom out** (`[1.2,1.0]`): revelación, alivio, escala.
- **Paneo con parallax** (`camara.x:[0,.35]` y capas con `parallax` distinto): sensación de profundidad y de viaje. Fondo lejano .1-.25, medio .6-1.0, primer plano 1.2-1.5.
- **Golpe de zoom** (`golpes:[{"t":.15,"fuerza":.12,"shake":.015,"sfx":"impacto"}]`): impacto, giro, dato clave.
- **Temblor** (`camara.shake` .002-.006): miedo, motores, tensión. Pico fuerte solo en golpes.
- **Giro** (`camara.rot:[-1.5,1.5]`): desorientación, mareo, villano.
- **Cambio de ángulo** del mismo personaje con `sakura_hd`: frente → 3/4 → espalda (da sensación de cámara 3D que gira).
Regla: **siempre se mueve algo**, pero **un solo movimiento principal por plano**.

## Ritmo de planos (montaje)
- **Cambio cada 2-4 s** (10-18 planos en 45 s). Frases cortas del guion = planos cortos.
- **Ritmo con curva**: arranca rápido (hook), respira en el contexto (plano más largo, 3-4 s), acelera en la escalada (1,5-2,5 s), **un plano largo y quieto justo antes del giro** y el giro con golpe.
- Alterna tamaños: general → medio → primer plano → detalle. **Nunca dos planos iguales seguidos.**
- **Corte en la acción** y en el punto de la frase (las escenas con `"texto"` cortan solas cuando empieza cada frase; `anticipo` .06 s adelanta la imagen a la voz).
- **Eje de acción**: si el protagonista avanza de izquierda a derecha, mantenlo así en toda la persecución (consistencia). Cambia el sentido solo con un plano intermedio o un golpe de cámara.
- **Mirada**: los personajes miran hacia el espacio libre de la pantalla (`espejo:true` para invertir).

## Transiciones (`transicion` en la escena entrante)
| Tipo | Úsalo para | Duración |
|---|---|---|
| `corte` | continuidad, la mayoría | 0 |
| `latigazo` | salto de lugar / aceleración | .15-.20 |
| `flash` | impacto, giro, recuerdo | .15-.25 |
| `zoom` | entrar en un detalle o en un recuerdo | .18-.25 |
| `fundido` | paso del tiempo, calma, cierre | .35-.6 |
**≥ 2 tipos distintos por short, pero con parquedad: 70 % cortes.** Cada latigazo/flash lleva su `sfx` automático.

## Gancho y bucle
- **Primer fotograma = póster**: el plano más potente del short (personaje grande + objeto clave + luz fuerte). Nada de fondo vacío ni “título”.
- **Primeros 1,5 s**: movimiento ya en marcha (zoom, golpe, partículas).
- **Bucle**: el último plano repite o rima con el primero (mismo encuadre, un detalle cambiado) para que al reiniciarse se note poco el salto.

## Plantilla de plano (copiar)
```json
{"texto":"Frase del guion exacta.",
 "cielo":["#0b0626","#2a1560","#a2407f"],
 "capas":[ …fondo…, {"tipo":"suelo","y":.80,"alto":.20},
   {"tipo":"personaje","personaje":"sakura_hd","anim":"frente","x":.5,"y":.82,"altura":.5,"aura":"#ff4fd8","aura_fuerza":.35} ],
 "camara":{"zoom":[1.0,1.15],"foco":[.5,.45]},
 "golpes":[{"t":.2,"fuerza":.08,"sfx":"impacto"}],
 "transicion":{"tipo":"latigazo","dur":.18}}
```
