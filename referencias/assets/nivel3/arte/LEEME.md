# Nivel 3 · arte nuevo (hojas de ChatGPT recortadas)

Originales en `assets/_originales/nivel3_arte/`. Cada pieza está recortada, con fondo transparente.

| Carpeta | Piezas | Uso en el juego |
|---|---|---|
| `monedas/` | coin_1–4, coin_racha, gema, bolsa | moneda girando (4 cuadros), moneda rosa en la cima de los arcos (+3), gema en el tramo de cielo (+10), bolsa de regalo al entrar a un mundo nuevo (+15) |
| `potenciadores/` | caja, cofre, cofre_abierto, iman, escudo, corazon_alas | caja sorpresa, cofre al final del tramo de patineta (+25), íconos de imán y escudo en el HUD, corazón con alas (+1 vida si te falta) |
| `obstaculos/` | barril, caja, valla, roca, farol_roto (saltar) · torii_bajo, viga (agacharse) · trampolin | obstáculos normales y trampolín con arco de monedas |
| `efectos/` | destello, polvo, remolino, choque, estrellas, burbuja, velocidad | brillo al recoger, polvo al aterrizar, remolino al recoger premios, choque de la patineta, estrellas al golpearse, burbuja del escudo, líneas de velocidad con patineta |
| `zorro/` | run_1–4, salto, senala, celebra, espera | zorro compañero de espalda |
| `mundos/` | pano_lava, pano_sakura, `lava/…` | fondo del Camino de Fuego y del Jardín de Sakura; obstáculos y decorado de lava |

Sin usar todavía: `efectos/velocidad` solo con patineta y la hoja `sakura16` (repite cambio de carril y celebración).

Ahora también: `potenciadores/reloj` = «tiempo ninja» (la pista va a 62 % durante 8 s, sale de la caja sorpresa junto con imán y escudo), `monedas/shuriken` = shuriken giratorio en el zigzag (+3) y `efectos/iman` = destello al tomar el imán.

Paisajes completos de los 6 mundos en `mundos/`: pano_bambu, pano_sakura, pano_aldea, pano_lava, pano_hielo, pano_trueno (JPG de 1160 px; originales en `assets/_originales/nivel3_arte/`).

Decorado de los costados (Bambú, Aldea, Hielo y Trueno): se reutiliza el arte de `assets/nivel1/decorado/` y `assets/nivel2/extras/`; los faroles y el toro de piedra se copiaron a `mundos/lights/` para conservar su brillo.

## v12 · arte nuevo (dibujado en vectores, fuentes en `assets/_originales/nivel3_arte_vectores/`)
- `guardianes/g0…g5` — un guardián de frente por mundo (Panda, Cerezo, Farolillo, Dragón, Golem de Cristal, Raijin). Salen al final de cada mundo (el 6.º antes del jefe) con 3 preguntas seguidas.
- `obstaculos/puente_hueco` — tablones rotos del hueco del puente (se pinta por franjas para dar perspectiva).
- `mundos/pano_*_loop.jpg` — los 6 panoramas SIN costura; el motor los desliza en bucle. Los `pano_*.jpg` originales quedan de respaldo.
- Los farolillos de cristal del mundo de hielo se dibujan por código (`cristalOrbe`), no son imagen.
