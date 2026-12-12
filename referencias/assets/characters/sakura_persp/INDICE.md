# Sakura · índice de sprites (perspectivas)

Catálogo para encontrar rápido cualquier cuadro de Sakura y reutilizarlo en otros niveles. **Ver todo de un vistazo: [`hoja_contacto.webp`](hoja_contacto.webp)** (o abrir `preview.html`).

- **88 cuadros**, PNG con fondo transparente (originales) y `.webp` (los que carga el juego). Mismo nombre, distinta extensión.
- **Medidas:** `w`, `h`, `ax`, `ay` están en px de referencia (alto 492). Las 5 animaciones nuevas (`res: 0.7`) tienen los archivos reducidos al 70 % para ahorrar memoria: se dibujan del mismo tamaño y la imagen se estira sola.
- **Ancla:** `ax` = centro de los pies y `ay` = suelas, en píxeles del dibujo. Sirven para que los pies queden siempre sobre el suelo aunque cada cuadro tenga distinto tamaño. En los ciclos de carrera los 8 cuadros comparten el mismo punto de anclaje (el cuerpo no tiembla).
- **Escala:** `refH = 492` px es el alto de Sakura de pie. En el Nivel 6, 3.0 unidades de mundo ÷ 492 px = `KH`. Todos los ciclos de carrera ya están a la misma escala entre sí.
- **Datos:** `manifest.js` define `window.SAKURA_PERSP_MANIFEST` con `base`, `animations`, `views` y `order`.
- **Hojas originales** (las de ChatGPT, 4×2 cuadros): `_originales/`. Para recortar hojas nuevas: `python3 tools/procesar_sakura_direcciones.py`. Para regenerar este índice: `python3 tools/generar_indice_sakura.py`.

## Dónde se usa hoy

| Nivel | Qué usa | Cómo |
|---|---|---|
| **Nivel 6** | Caminar en 8 direcciones con ciclos de 8 cuadros (lado, espalda, frente y diagonales; las izquierdas son espejo), saltos de lado, de espalda y hacia la cámara, reposo según hacia dónde mira | Siempre activo. `?persp=0` vuelve a la Sakura anterior |
| Nivel 3 | `carriles` (espalda, inclinaciones, salto, deslizar) | `eve.js` con `?persp=1` |
| Juego principal, Niveles 1 y 2 | `run_lado`, `salto`, `kunai`, `acciones` | `eve.js` con `?persp=1` |

## Catálogo por tipo de movimiento

### Correr de lado
_8 cuadros en bucle · 12 fps · mira a la derecha (voltear con scale.x = -1 para la izquierda)_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `run_lado_01.webp` | Carrera de lado (mira a la derecha), cuadro 1 de 8 | 339×486 | 130, 479 |
| `run_lado_02.webp` | Carrera de lado (mira a la derecha), cuadro 2 de 8 | 334×484 | 125, 484 |
| `run_lado_03.webp` | Carrera de lado (mira a la derecha), cuadro 3 de 8 | 340×476 | 144, 478 |
| `run_lado_04.webp` | Carrera de lado (mira a la derecha), cuadro 4 de 8 | 330×456 | 126, 491 |
| `run_lado_05.webp` | Carrera de lado (mira a la derecha), cuadro 5 de 8 | 341×490 | 128, 491 |
| `run_lado_06.webp` | Carrera de lado (mira a la derecha), cuadro 6 de 8 | 322×492 | 138, 488 |
| `run_lado_07.webp` | Carrera de lado (mira a la derecha), cuadro 7 de 8 | 326×484 | 112, 486 |
| `run_lado_08.webp` | Carrera de lado (mira a la derecha), cuadro 8 de 8 | 313×478 | 100, 491 |

### Correr de espalda
_8 cuadros en bucle · 12 fps · se aleja de la cámara_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `run_espalda_01.webp` | Correr de espalda (se aleja de la cámara), cuadro 1 de 8 | 333×504 | 208, 496 |
| `run_espalda_02.webp` | Correr de espalda (se aleja de la cámara), cuadro 2 de 8 | 335×467 | 211, 472 |
| `run_espalda_03.webp` | Correr de espalda (se aleja de la cámara), cuadro 3 de 8 | 332×504 | 209, 496 |
| `run_espalda_04.webp` | Correr de espalda (se aleja de la cámara), cuadro 4 de 8 | 333×494 | 215, 486 |
| `run_espalda_05.webp` | Correr de espalda (se aleja de la cámara), cuadro 5 de 8 | 341×494 | 215, 490 |
| `run_espalda_06.webp` | Correr de espalda (se aleja de la cámara), cuadro 6 de 8 | 337×433 | 213, 488 |
| `run_espalda_07.webp` | Correr de espalda (se aleja de la cámara), cuadro 7 de 8 | 324×437 | 205, 491 |
| `run_espalda_08.webp` | Correr de espalda (se aleja de la cámara), cuadro 8 de 8 | 314×491 | 197, 487 |

### Correr de frente
_8 cuadros en bucle · 12 fps · viene hacia la cámara_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `run_frente_01.webp` | Correr de frente (viene hacia la cámara), cuadro 1 de 8 | 321×493 | 206, 489 |
| `run_frente_02.webp` | Correr de frente (viene hacia la cámara), cuadro 2 de 8 | 315×491 | 202, 488 |
| `run_frente_03.webp` | Correr de frente (viene hacia la cámara), cuadro 3 de 8 | 317×500 | 208, 490 |
| `run_frente_04.webp` | Correr de frente (viene hacia la cámara), cuadro 4 de 8 | 325×490 | 209, 490 |
| `run_frente_05.webp` | Correr de frente (viene hacia la cámara), cuadro 5 de 8 | 324×484 | 207, 488 |
| `run_frente_06.webp` | Correr de frente (viene hacia la cámara), cuadro 6 de 8 | 321×489 | 201, 486 |
| `run_frente_07.webp` | Correr de frente (viene hacia la cámara), cuadro 7 de 8 | 317×492 | 201, 488 |
| `run_frente_08.webp` | Correr de frente (viene hacia la cámara), cuadro 8 de 8 | 320×494 | 201, 488 |

### Correr en diagonal de espalda (derecha)
_8 cuadros en bucle · 12 fps · la izquierda se obtiene volteando_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `run_diag_espalda_der_01.webp` | Correr en diagonal 3/4 de espalda: se aleja y va hacia la derecha, cuadro 1 de 8 | 348×499 | 183, 484 |
| `run_diag_espalda_der_02.webp` | Correr en diagonal 3/4 de espalda: se aleja y va hacia la derecha, cuadro 2 de 8 | 321×476 | 157, 490 |
| `run_diag_espalda_der_03.webp` | Correr en diagonal 3/4 de espalda: se aleja y va hacia la derecha, cuadro 3 de 8 | 328×493 | 174, 488 |
| `run_diag_espalda_der_04.webp` | Correr en diagonal 3/4 de espalda: se aleja y va hacia la derecha, cuadro 4 de 8 | 344×508 | 183, 489 |
| `run_diag_espalda_der_05.webp` | Correr en diagonal 3/4 de espalda: se aleja y va hacia la derecha, cuadro 5 de 8 | 343×476 | 183, 489 |
| `run_diag_espalda_der_06.webp` | Correr en diagonal 3/4 de espalda: se aleja y va hacia la derecha, cuadro 6 de 8 | 325×491 | 165, 488 |
| `run_diag_espalda_der_07.webp` | Correr en diagonal 3/4 de espalda: se aleja y va hacia la derecha, cuadro 7 de 8 | 334×491 | 180, 493 |
| `run_diag_espalda_der_08.webp` | Correr en diagonal 3/4 de espalda: se aleja y va hacia la derecha, cuadro 8 de 8 | 344×519 | 179, 490 |

### Correr en diagonal de frente (derecha)
_8 cuadros en bucle · 12 fps · la izquierda se obtiene volteando_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `run_diag_frente_der_01.webp` | Correr en diagonal 3/4 de frente: viene hacia la cámara y va hacia la derecha, cuadro 1 de 8 | 348×488 | 201, 487 |
| `run_diag_frente_der_02.webp` | Correr en diagonal 3/4 de frente: viene hacia la cámara y va hacia la derecha, cuadro 2 de 8 | 352×457 | 203, 487 |
| `run_diag_frente_der_03.webp` | Correr en diagonal 3/4 de frente: viene hacia la cámara y va hacia la derecha, cuadro 3 de 8 | 351×498 | 199, 487 |
| `run_diag_frente_der_04.webp` | Correr en diagonal 3/4 de frente: viene hacia la cámara y va hacia la derecha, cuadro 4 de 8 | 345×489 | 196, 486 |
| `run_diag_frente_der_05.webp` | Correr en diagonal 3/4 de frente: viene hacia la cámara y va hacia la derecha, cuadro 5 de 8 | 371×494 | 212, 490 |
| `run_diag_frente_der_06.webp` | Correr en diagonal 3/4 de frente: viene hacia la cámara y va hacia la derecha, cuadro 6 de 8 | 361×451 | 203, 488 |
| `run_diag_frente_der_07.webp` | Correr en diagonal 3/4 de frente: viene hacia la cámara y va hacia la derecha, cuadro 7 de 8 | 364×497 | 206, 488 |
| `run_diag_frente_der_08.webp` | Correr en diagonal 3/4 de frente: viene hacia la cámara y va hacia la derecha, cuadro 8 de 8 | 347×505 | 185, 489 |

### Salto hacia la cámara
_8 cuadros, sin bucle: 1-3 subida · 4-6 caída · 7-8 aterrizaje (poses aproximadas, ver tabla)_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `salto_frente_01.webp` | Despegue: 3/4 hacia la izquierda, rodilla arriba y puño al frente | 345×476 | 170, 472 |
| `salto_frente_02.webp` | Cima de frente: puños arriba y piernas recogidas | 330×440 | 171, 437 |
| `salto_frente_03.webp` | 3/4 hacia la derecha, pierna doblada, todavía subiendo | 331×480 | 188, 476 |
| `salto_frente_04.webp` | Cuerpo inclinado, brazos abiertos y cabello hacia arriba: empieza a caer | 340×479 | 201, 475 |
| `salto_frente_05.webp` | Cayendo agachada, 3/4 hacia la derecha | 355×463 | 203, 459 |
| `salto_frente_06.webp` | Cayendo de frente: brazos abiertos y una suela hacia la cámara | 346×449 | 187, 445 |
| `salto_frente_07.webp` | Aterriza agachada con una mano en el suelo | 356×447 | 182, 443 |
| `salto_frente_08.webp` | Aterriza agachada con las dos manos en el suelo | 346×456 | 195, 452 |

### Las 8 vistas (giro de 360°)
_Poses de pie, estáticas · sirven de reposo según hacia dónde mira_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `vista_frente.webp` | De pie, de frente | 250×501 | 148, 494 |
| `vista_tres_cuartos_der_frente.webp` | 3/4 frontal hacia la derecha (diagonal hacia ti, derecha) | 242×505 | 146, 498 |
| `vista_lado_der.webp` | De lado mirando a la derecha | 260×512 | 174, 511 |
| `vista_tres_cuartos_der_espalda.webp` | 3/4 trasera hacia la derecha (diagonal alejándose, derecha) | 265×501 | 167, 494 |
| `vista_espalda.webp` | De pie, de espalda | 275×500 | 160, 493 |
| `vista_tres_cuartos_izq_espalda.webp` | 3/4 trasera hacia la izquierda (diagonal alejándose, izquierda) | 317×502 | 220, 495 |
| `vista_lado_izq.webp` | De lado mirando a la izquierda | 269×497 | 98, 490 |
| `vista_tres_cuartos_izq_frente.webp` | 3/4 frontal hacia la izquierda (diagonal hacia ti, izquierda) | 270×505 | 100, 498 |

### Salto de lado
_8 cuadros en orden · 12 fps_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `salto_01_agacha.webp` | Se agacha para saltar | 340×408 | 138, 401 |
| `salto_02_despegue.webp` | Despegue | 306×477 | 94, 470 |
| `salto_03_subida.webp` | Subiendo | 284×459 | 60, 452 |
| `salto_04_recogida.webp` | Recoge las piernas | 301×404 | 156, 397 |
| `salto_05_cima.webp` | Cima del salto | 325×398 | 170, 391 |
| `salto_06_inicio_caida.webp` | Empieza a caer | 309×467 | 205, 460 |
| `salto_07_caida.webp` | Cayendo | 295×478 | 160, 471 |
| `salto_08_aterriza.webp` | Aterriza | 305×411 | 167, 404 |

### Lanzar kunai / ataque
_8 cuadros · 14 fps · de lado_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `kunai_01_guardia.webp` | Guardia con kunai en mano | 326×455 | 134, 448 |
| `kunai_02_carga.webp` | Carga el brazo | 334×482 | 152, 475 |
| `kunai_03_lanza_der.webp` | Lanza a la derecha | 405×495 | 118, 488 |
| `kunai_04_lanza_izq.webp` | Lanza a la izquierda | 318×491 | 99, 484 |
| `kunai_05_lanza_doble.webp` | Lanza dos kunai a la vez | 422×485 | 82, 478 |
| `kunai_06_lanza_corriendo.webp` | Lanza mientras corre | 346×482 | 50, 475 |
| `kunai_07_lanza_aire.webp` | Lanza en el aire | 408×456 | 148, 449 |
| `kunai_08_recupera.webp` | Recupera la postura | 340×459 | 174, 452 |

### Espalda y frente (carriles, 2 cuadros)
_Versión corta del nivel 3: correr, inclinaciones, salto y deslizamiento de espalda_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `espalda_correr_a.webp` | Corre alejándose (de espalda), pierna A | 260×505 | 155, 498 |
| `espalda_correr_b.webp` | Corre alejándose (de espalda), pierna B | 253×513 | 150, 506 |
| `espalda_inclina_a.webp` | De espalda, inclinada a un lado (cambio de carril A) | 240×498 | 40, 491 |
| `espalda_inclina_b.webp` | De espalda, inclinada al otro lado (cambio de carril B) | 241×511 | 70, 504 |
| `espalda_salto.webp` | Salto de espalda (1 cuadro) | 262×424 | 134, 417 |
| `espalda_deslizar.webp` | Deslizamiento de espalda (baja) | 363×374 | 181, 367 |
| `frente_correr_a.webp` | Corre hacia la cámara (de frente), pierna A | 275×516 | 154, 513 |
| `frente_correr_b.webp` | Corre hacia la cámara (de frente), pierna B | 297×491 | 162, 484 |

### Acciones sueltas
_Reposo, agachada, deslizar, golpe, caída, doble salto y victoria_

| Archivo | Qué es | Tamaño | Ancla (ax, ay) |
|---|---|---|---|
| `accion_idle.webp` | Reposo (de lado, mirando a la derecha) | 326×519 | 184, 512 |
| `accion_agachar.webp` | Agachada | 338×393 | 200, 386 |
| `accion_deslizar.webp` | Deslizamiento de lado | 467×366 | 246, 359 |
| `accion_golpe.webp` | Recibe un golpe | 344×392 | 220, 385 |
| `accion_caida.webp` | Cae derrotada | 426×310 | 222, 303 |
| `accion_doble_salto.webp` | Doble salto / planeo | 332×508 | 152, 501 |
| `accion_victoria.webp` | Celebra la victoria (de lado) | 308×504 | 172, 497 |
| `accion_victoria_frente.webp` | Celebra la victoria de frente | 291×510 | 174, 503 |

## Cómo caminar en 8 direcciones en otro nivel (receta del Nivel 6)

1. Carga `assets/characters/sakura_persp/manifest.js` y crea una textura por cuadro (`base + file`, cambiando `.png` por `.webp`).
2. Calcula hacia dónde va **en pantalla** (no en el mundo). Con una cámara de ángulo `yaw`: derecha = `vx·cos(yaw) − vz·sin(yaw)`, alejarse = `−(vx·sin(yaw) + vz·cos(yaw))`. El ángulo es `atan2(derecha, alejarse)`; se divide en 8 sectores de 45° con un poco de histéresis (±7°) para que no parpadee en el límite.
3. Elige el ciclo por sector (el índice del cuadro es `floor(fase) % 8`; la fase avanza con la velocidad):

| Sector | Mira | Animación | ¿Voltear? |
|---|---|---|---|
| 0 | Se aleja | `correr_espalda` | no |
| 1 | Diagonal alejándose, derecha | `correr_diag_espalda_der` | no |
| 2 | Derecha | `run_lado` | no |
| 3 | Diagonal hacia ti, derecha | `correr_diag_frente_der` | no |
| 4 | Hacia ti | `correr_frente` | no |
| 5 | Diagonal hacia ti, izquierda | `correr_diag_frente_der` | **sí** (`scale.x = -1`) |
| 6 | Izquierda | `run_lado` | **sí** |
| 7 | Diagonal alejándose, izquierda | `correr_diag_espalda_der` | **sí** |

4. Parada: usa la vista fija del sector (`vista_*`) o `accion_idle` si mira de lado.
5. Salto: de lado `salto`; de espalda `espalda_salto`; hacia la cámara `salto_frente` (subida 1-3, caída 4-6, aterrizaje 7-8).
6. Pon el cuadro con `ax, ay` sobre los pies del personaje y escala `altura_deseada / 492`. Si volteas, el desplazamiento horizontal del ancla también se invierte.

El código completo está en `nivel6.html`: busca `PERSP`, `DIR` y `fsec`.

## Lo que todavía no existe

- Salto de espalda y de las diagonales con varios cuadros (hoy: 1 cuadro de espalda y `salto_frente`).
- Reposo animado (respirar) en cada dirección; hoy son poses fijas.
- Lanzar kunai de espalda, de frente y en diagonal.

> Si agregas sprites nuevos aquí, descríbelos en `tools/generar_indice_sakura.py` y vuelve a ejecutarlo.
