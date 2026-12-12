# Sakura · perspectivas (6 hojas)

> 🔎 **Para buscar un cuadro rápido: [`INDICE.md`](INDICE.md)** (catálogo con descripción, tamaño y ancla de los 48 cuadros, y receta para caminar en 8 direcciones) y la imagen [`hoja_contacto.webp`](hoja_contacto.webp) con todo a la vista. El Nivel 6 ya camina en las 8 direcciones con estos sprites.

Hojas generadas con ChatGPT a partir de la referencia de Sakura; recortadas a PNG con fondo transparente.
Se quitaron a mano los parches blancos del falso "tablero" de transparencia que quedaron en la capa y la falda de la hoja de carrera.

| Archivos | Contenido | Manifest |
|---|---|---|
| `run_lado_01..08.png` | Ciclo de carrera de lado, mirando a la derecha. Todos comparten la misma línea de suelo (`ay`); los cuadros en el aire quedan más arriba | `SAKURA_PERSP_MANIFEST.animations.run_lado` |
| `vista_*.png` | Frente, 3/4 frontal der./izq., lado der./izq., 3/4 trasero der./izq. y espalda | `SAKURA_PERSP_MANIFEST.views` + `order` |

- `ax` = centro de los pies, `ay` = suelas (en píxeles del PNG recortado). `refH` = alto de referencia.
- Ver todo: abrir `preview.html` (animación de carrera + giro de 360° + las 8 vistas).

| Hoja | Archivos | Animación en el manifest |
|---|---|---|
| 3 | `salto_01..08_*.png` | `salto` (agacha, despegue, subida, recogida, cima, inicio caída, caída, aterriza) |
| 4 | `kunai_01..08_*.png` | `kunai` (guardia, carga, lanza der., izq., doble, corriendo, en el aire, recupera) |
| 5 | `espalda_*.png`, `frente_correr_a/b.png` | `carriles` (correr de espalda ×2, inclinación a/b, salto, deslizar, correr de frente ×2) |
| 6 | `accion_*.png` | `acciones` (idle, agachar, deslizar, golpe, caída, doble salto, victoria, victoria de frente) |

- `espalda_inclina_a/b`: comprobar hacia qué lado se inclina cada una antes de usarlas en el cambio de carril (si hace falta, se voltea el dibujo).
- Diseño distinto al de Sakura Eve del juego actual (aquí: traje negro, sin katana en la espalda). Si se mezclan en un mismo nivel se nota.

## Hojas nuevas: correr en todas las direcciones y salto hacia la cámara (88 cuadros en total)
Cinco hojas más (4×2 cuadros, hechas con ChatGPT). Los originales están en [`_originales/`](_originales/) y se recortan con `python3 tools/procesar_sakura_direcciones.py` (limpia el ruido del alfa, separa los 8 cuadros, escala todos igual y deja el ancla de los pies fija).

| Hoja original | Cuadros | Animación en el manifest |
|---|---|---|
| `hoja_correr_espalda.png` | `run_espalda_01..08` | `correr_espalda` |
| `hoja_correr_frente.png` | `run_frente_01..08` | `correr_frente` |
| `hoja_correr_diag_espalda_der.png` | `run_diag_espalda_der_01..08` | `correr_diag_espalda_der` |
| `hoja_correr_diag_frente_der.png` | `run_diag_frente_der_01..08` | `correr_diag_frente_der` |
| `hoja_salto_frente.png` | `salto_frente_01..08` | `salto_frente` (1-3 subida, 4-6 caída, 7-8 aterrizaje) |

- Las diagonales **izquierdas** no tienen hoja: se usan las derechas volteadas (`scale.x = -1`).
- La hoja de salto salió como una secuencia de frente / 3/4 (no las 4 direcciones pedidas); sirve para saltar hacia la cámara.
- Cuadro por cuadro con descripción, tamaño y ancla: [`INDICE.md`](INDICE.md).

## Cómo se usa en el juego
Abre cualquier página del juego con **`?persp=1`** (por ejemplo `nivel1.html?persp=1`, `nivel3.html?persp=1` o `index.html?persp=1`). Queda guardado en ese navegador; con **`?persp=0`** vuelve la Sakura anterior. Sin el parámetro no cambia nada.

`eve.js` reemplaza `SAKURA_EVE_MANIFEST` (juego principal, niveles 1 y 2) y `NIVEL3_SAKURA_ESPALDA` (nivel 3):
| En el juego | Cuadros nuevos |
|---|---|
| Correr / caminar / sprint | `run_lado` (8) |
| Salto, subida, caída, aterrizaje | `salto` (8) |
| Lanzar kunai, tajo (usa la pose de lanzar) y habilidad | `kunai` (8) |
| Agacharse, deslizar, dash | `accion_agachar`, `accion_deslizar`, `run_lado_04` |
| Daño, caída, derrota, victoria | `accion_golpe`, `accion_caida`, `accion_victoria*` |
| Planeo / doble salto | `accion_doble_salto` |
| Nivel 3: correr, saltar, deslizar, cambiar de carril | `espalda_*` (correr ×2, salto, deslizar, inclinación a/b) |
| Reposo | `accion_idle` + `vista_lado_der` |

Sin cuadros nuevos (conservan los anteriores): pared, planeo completo, daño/patineta/celebración del nivel 3.
Prueba: `node tests/sakura-persp.test.js`. Los `.webp` son los que carga el juego; los `.png` son el original.
