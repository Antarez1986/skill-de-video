# 26 · Tomas de cámara y efectos de video

## Tomas de cámara (campo `camara` de la escena)
Se usan con `"camara":{"preset":"nombre"}` y puedes sobrescribir claves (`{"preset":"empuje","zoom":[1,1.3]}`).

| Toma | Efecto | Úsala para |
|---|---|---|
| `empuje` / `retirada` | acercamiento / alejamiento con desenfoque de movimiento | enfatizar / cerrar |
| `revelacion` | arranca muy cerca y se abre | apertura, mostrar el lugar |
| `reaccion` | zoom rápido hacia el rostro | sorpresa, la respuesta correcta |
| `impacto` | golpe de zoom con aberración | el giro, el «¡ahí está!» |
| `vertigo` | dolly zoom (efecto Hitchcock) | momento de tensión (muy poco) |
| `paneo_der` / `paneo_izq` | paneo lateral suave | mostrar un escenario, transición suave |
| `tilt_arriba` / `tilt_abajo` | inclinación vertical | pasar de la pizarra a la presentadora |
| `grua` | sube y se aleja | cierres y finales felices |
| `seguimiento` / `deriva` | movimiento lateral lento con pulso de mano | mantener vida en explicaciones largas |
| `holandes` | plano torcido | misterio, algo no cuadra |
| `orbita`, `latido`, `suspenso`, `terremoto`, `caida`, `mano` | ver `04-camara-planos.md` | |
| `plano_general`, `plano_medio`, `primer_plano`, `plano_detalle` | zoom fijo 1,0 · 1,3 · 1,75 · 2,3 | encuadres clásicos |

**Automático:** `generar_storyboard.py --camara auto` elige tomas por momento de la historia (gancho: revelación; giro: impacto; remate: retirada/grúa; resto: empuje, deriva, paneos) sin repetir la misma dos veces y deja **quieta** la cámara en escenas con matemáticas. Regla: una toma llamativa por cambio de momento; el resto, movimientos suaves.

## Efectos de video (campo `efectos` de la escena)
```json
"efectos":[{"tipo":"onda","ini":.1,"fin":.9,"x":.5,"y":.45},{"tipo":"spotlight","ini":1.0,"fin":3.0,"x":.5,"y":.27,"radio":.2}]
```
| Efecto | Para qué |
|---|---|
| `lineas_velocidad` (`modo`: radial / horizontal) | velocidad, acción, entrada del giro |
| `onda` | onda de choque desde (x, y): impacto, revelación |
| `glitch` | error, confusión, sorpresa (breve: ≤ 0,5 s) |
| `spotlight` | **oscurece todo menos un círculo**: señala la cifra que dice la voz |
| `lupa` | lente de aumento sobre un detalle |
| `destello` | brillo de lente: logro, final feliz |
| `crt`, `blanco_negro`, `sepia`, `duotono` | pantalla antigua, «antes / recuerdo», estilo |
| `pixelar`, `parpadeo` | aviso, transformación |

- `ini`/`fin` en segundos **de la escena**; `fuerza` 0–2.
- **Automático:** `--efectos auto` (onda + líneas de velocidad en el giro, glitch breve en el error, destello en el cierre).
- **Didáctico:** `spotlight` o `lupa` sobre el número exacto que se nombra; `blanco_negro` para «lo que pasaba antes»; nunca más de un efecto fuerte a la vez ni en todas las escenas.
- Los efectos son por escena y se ejecutan en NumPy (sin instalar nada más).
