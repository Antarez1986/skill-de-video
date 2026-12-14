# 22 · Gráficos de producción (título, rótulo, cierre, pizarra, contorno)

Capas para que el video se vea terminado, no «de borrador». Se usan en `capas` de cualquier escena; `ini`/`fin` son segundos **de la escena**.

| Capa | Para qué | Ejemplo |
|---|---|---|
| `titulo` | tarjeta animada con logo, título y subtítulo; atenúa la escena mientras se lee | `{"tipo":"titulo","titulo":"Las partes de la división","subtitulo":"Matemáticas · 4.º de primaria","logo":"assets/logo-ninja-x/logo_completo.webp","ini":.1,"fin":2.5}` |
| `rotulo` | tercio inferior con nombre y detalle de la presentadora | `{"tipo":"rotulo","nombre":"Profe Sakura","detalle":"División · 4.º","ini":2.8,"fin":5.8,"y":.56}` |
| `pizarra` | pizarra de tiza que se escribe sola (línea por línea, letra a letra) | `{"tipo":"pizarra","lineas":["17 ÷ 5 = 3","sobran 2"],"y":.43,"ancho":.86,"alto":.2,"cps":12}` |
| `cierre` | tarjeta final con pregunta para la clase y confeti | `{"tipo":"cierre","pregunta":"¿Y si fuera 20 ÷ 6?","pie":"¡Inténtalo en tu cuaderno!","desde_fin":3.0}` |

- **Contorno tipo sticker** (blanco) en `pose` y `cara`: hace resaltar a los personajes sobre fondos recargados. Color propio: `"contorno":"#ffe14a"`; apagado: `"contorno":false`.
- **Automático:** `generar_storyboard.py … --intro "Título|Subtítulo" --rotulo "Profe Sakura|División · 4.º" --cierre "¿Y si fuera 20 ÷ 6?|¡Inténtalo en tu cuaderno!"`. `--cierre` alarga la cola del video (≈3 s) para que la tarjeta se lea después de la voz.
- **Reglas:** el título dura 2–2,5 s y no se pone sobre una operación que aparezca en ese segundo; un solo gráfico grande a la vez; el cierre siempre con una pregunta que invite a **hacer algo** (resolver, dibujar, contar).
- Rótulos y títulos usan la tipografía del juego (Lilita One) con borde oscuro: legible en celular.
