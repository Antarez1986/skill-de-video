# 21 · Presentadora animada (poses, primeros planos y sincronización de labios)

**Biblioteca:** `data/poses-heroes.json` + `referencias/assets/heroes_poses/` (182 poses recortadas de tus hojas, WebP con transparencia real; las hojas originales están en `_hojas_originales/`).

| Personaje | Poses | Caras (busto) | Notas |
|---|---|---|---|
| `sakura` | 94 | 24 | comunicación, acción, emociones, **presentadora** (libro, pizarra, puntero, gráfico, bombilla), 28 con capa, 26 variadas |
| `antarez` (pelo plateado) | 10 | – | katanas de fuego, viento y rayo, de frente |
| `antarez_azul` (pelo azul y mechón rojo) | 34 | – | comunicación + 24 variadas (aura, escudo, flecha, orbe) |
| `kage` | 10 | – | comunicación |
| `mago_del_caos` | 10 | – | villano: amenazante, risa, hechizo, **asustado**, derrotado |

Buscar por descripción: `python3 scripts/buscar_referencias.py "pizarra puntero" --cat personajes --hoja revision/poses.jpg`.

## Capas
```json
{"tipo":"pose","personaje":"sakura","secuencia":[{"t":0,"pose":"saludar"},{"t":1.6,"pose":"explicar"}],"x":.5,"y":.94,"altura":.52}
{"tipo":"cara","personaje":"sakura","emocion":"neutral","habla":true,"x":.5,"y":1.0,"altura":.66}
```
- `pose`: cuerpo entero. `"pose"` acepta el id completo (`sakura.presentadora.pizarra_puntero`), el final del id (`pizarra_puntero`) o una **etiqueta**: `saludar, explicar, señalar, pensar, pregunta, idea, pizarra, gráfico, celebrar, aprobar, gracias, sorpresa, confusión, preocupación, victoria…`. Se mueve sola (balanceo, respiración, rebote al cambiar de gesto); `"balanceo":0` la deja quieta; `"entrada":"izquierda"` entra deslizando. **Cambiar de pose cada 1,5–2,5 s** da el «movimiento de brazos».
- `cara`: primer plano. Con `"habla":true` la boca sigue **el volumen de la voz** (`voz.wav`; sin voz usa los tiempos de las palabras). Emociones: `neutral, feliz, sorpresa, enojo, triste, llorar, miedo, pensar, duda, guiño, serena, vergüenza, celebrar, seria, señalar`. Héroes sin hoja de caras usan un recorte del busto (la boca no se mueve; rebota al hablar).

## Automático
```bash
python3 scripts/generar_storyboard.py --guion guion.txt --historia historia.json --beats beats.json --presentadora [sakura] --barra-progreso --salida storyboard.json
```
Alterna **cuerpo** y **primer plano** (gancho y giro en cara), elige el gesto según el texto (¿pregunta → duda; «truco/idea» → bombilla; «¡» → celebra; números → pizarra), pone saludo al inicio y cierre al final, achica a la presentadora cuando hay operaciones o fracciones y mueve los subtítulos abajo. Después **retoca el JSON**: el generador acierta ~80 %.

## Receta de un video de clase con presentadora
1. `motor_historias.py` (o guion propio) → 2. `voz.py` (voz + tiempos) → 3. `generar_storyboard.py --presentadora` → 4. `render_short.py --borrador` → mirar → 5. render final → 6. `guardar_en_repo.py`.
Ejemplo completo: `ejemplos/division-partes/` (`python3 construir_storyboard.py --presentadora`).

## Nuevas hojas de poses
Genera la hoja (prompts en el documento de los 7 prompts) → `python3 scripts/recortar_hoja.py hoja.png --filas 5,5 --salida recortes/x` → revisa `contacto.jpg` → pídele a Claude que las registre con nombre, descripción y etiquetas.
