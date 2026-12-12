# assets/nivel10 · Sprites del Mundo 10 "Corta y Gana" (y reutilizables en otros niveles)

56 sprites PNG con **transparencia real (RGBA)**, recortados de 7 hojas de 8 sprites generadas con ChatGPT Image a partir del
*Prompt Maestro Universal* (diciembre 2026). Estilo: dibujo casual de juego móvil, contorno grueso azul marino, colores saturados y brillos marcados,
igual que las gemas de `assets/nivel7/gemas`.

- Las hojas originales completas están en `assets/_originales/nivel10/` (no se publican en el juego; sirven para volver a recortar).
- Los metadatos de cada sprite (nombre, descripción, uso, etiquetas, tamaño, origen) están en `sprites-metadatos.json` y en las tablas de abajo;
  `npm run banco` los lee y los deja en el banco de arte (`assets/banco.html`, `BancoArte.buscar('bomba')`).
- Ningún sprite lleva número ni texto propio (salvo `2X` y `XP`, que forman parte del icono): el juego dibuja los números encima.
- Nombres: minúsculas, sin tildes, `categoria_nombre.png`. Las carpetas siguen las categorías del banco: `gemas`, `obstaculos` (bombas), `jefes`, `poderes`, `items`, `interfaz`.

## Cómo usarlos desde cualquier nivel
```js
await BancoArte.cargar();
const bombas = BancoArte.buscar('bomba', { nivel: 'nivel10' });
const rayo   = BancoArte.obtener('nivel10-obstaculos-bomba-rayo');
```
o directamente `new Image().src = 'assets/nivel10/obstaculos/bomba_rayo.png'` (`webp.js` sirve el `.webp` si existe).

## Aviso de propiedad intelectual
Están guardados pero **no se usan en el juego**; conviene reemplazar el emblema antes de publicarlos.

## Inventario

| Ruta | Nombre y descripción | Uso | Tamaño |
|---|---|---|---|
| `gemas/gema_roja_rubi.png` | **Gema roja (rubí facetado).** Gema roja facetada con reflejos naranjas y contorno azul marino grueso, silueta hexagonal irregular. | Gema cortable con número encima en Corta y Gana; sirve como gema normal o ficha de color en cualquier nivel. | 406×426 |
| `gemas/gema_cristal_azul.png` | **Racimo de cristal azul.** Grupo de tres cristales de cuarzo azul claro en punta, con brillos blancos y base ancha. | Gema de zona fría (Monte Helado) o recompensa de hielo. | 349×411 |
| `gemas/gema_verde_esmeralda.png` | **Gema verde (esmeralda).** Esmeralda verde brillante de forma romboidal con facetas claras y oscuras. | Gema cortable normal; color verde para variar la oleada. | 379×392 |
| `gemas/gema_ambar_topacio.png` | **Gema ámbar (topacio).** Topacio amarillo-anaranjado con facetas simétricas y borde más oscuro. | Gema cortable normal; color cálido para zonas de fuego y festival. | 367×394 |
| `gemas/gema_morada_amatista.png` | **Gema morada (amatista).** Amatista alargada con facetas violetas y un gran brillo blanco en la cara superior. | Gema cortable normal; color morado para zonas nocturnas. | 362×430 |
| `gemas/orbe_misterioso.png` | **Orbe misterioso (?).** Esfera azul-violeta con destellos dorados y un signo de interrogación amarillo grande, marco dorado. | Gema sorpresa: al cortarla da un premio al azar (poder o puntos). Sirve también para retos de "caja misteriosa". | 386×381 |
| `gemas/gema_estrella_dorada.png` | **Gema estrella dorada.** Estrella de cinco puntas dorada y anaranjada con facetas, contorno azul marino. | Gema de bonus, estrellas de nivel, recompensas de racha. | 385×395 |
| `gemas/gema_arcoiris.png` | **Gema arcoíris.** Gema facetada con degradado de rojo, amarillo, verde, azul y morado. | Gema especial o comodín; premio de combo alto. | 380×426 |
| `obstaculos/bomba_calavera.png` | **Bomba con calavera.** Bomba negra clásica con calavera blanca de ojos enojados y mecha encendida con chispa. | Bomba estándar de Corta y Gana (quita una vida). Peligro básico para cualquier nivel. | 405×477 |
| `obstaculos/bomba_humo.png` | **Bomba de humo.** Bomba morada con espiral y nubes de humo violeta alrededor de la mecha. | Bomba de la zona nocturna: al cortarla suelta una nube que tapa parte de la pantalla. | 422×485 |
| `obstaculos/bomba_hielo.png` | **Bomba de hielo.** Bomba azul con copo de nieve rodeada de cristales de hielo. | Bomba del Monte Helado: quita una vida y congela la pantalla un momento. | 390×476 |
| `obstaculos/bomba_lava.png` | **Bomba de lava.** Bomba de roca volcánica agrietada con lava naranja y fragmentos de roca saliendo. | Bomba del Volcán de Fuego, más peligrosa. | 380×493 |
| `obstaculos/bomba_rayo.png` | **Bomba relámpago.** Bomba oscura con rayo amarillo y chispas eléctricas azules alrededor. | Bomba de tormenta (Cielo de tormenta, jefe Raijin). | 406×510 |
| `obstaculos/bomba_escudo.png` | **Bomba burbuja con escudo.** Bomba azul dentro de una burbuja de cristal con un escudo azul en el centro. | Bomba protegida: idea de bomba que necesita dos cortes o un poder para romper la burbuja. | 397×412 |
| `obstaculos/bomba_reloj.png` | **Bomba de reloj.** Bomba con reloj analógico dorado y anillos de movimiento alrededor. | Bomba con cuenta atrás: idea para retos contra el tiempo. | 394×437 |
| `obstaculos/bomba_toxica.png` | **Bomba tóxica.** Bomba negra con calavera-máscara verde y nubes de gas verde. | Bomba de veneno: idea de peligro que deja efecto persistente. | 386×456 |
| `jefes/jefe_cerezo_samurai.png` | **Guardián del cerezo (samurái).** Guerrero con sombrero cónico, máscara blanca de ojos rosados, kimono carmesí, katana y rama de cerezo en flor. | Jefe de la zona del Huerto del Dojo. Puede coincidir en personaje con el Cerezo Guardián de assets/nivel3: revisar antes de duplicar. | 395×488 |
| `jefes/jefe_farolillo_embrujado.png` | **Farolillo embrujado.** Farol de papel con cara de calabaza enojada, sombrero de ladrillo y llamas moradas con manos de madera. | Jefe del Mercado Nocturno. Puede coincidir con el Farolillo Furioso de nivel3. | 394×498 |
| `jefes/jefe_golem_hielo.png` | **Gólem de hielo.** Gigante de cristales de hielo azul con copo de nieve en el pecho y ojos celestes. | Jefe del Monte Helado. Puede coincidir con el Gólem de Hielo de nivel3. | 374×491 |
| `jefes/jefe_dragon_fuego.png` | **Dragón de fuego.** Dragón rojo y dorado enroscado, rodeado de llamas y echando fuego. | Jefe del Volcán de Fuego. Puede coincidir con el Dragón de Brasas de nivel3. | 378×499 |
| `jefes/jefe_raijin_trueno.png` | **Raijin (dios del trueno).** Ser azul con melena plateada, cuernos dorados y rayos eléctricos alrededor, puños cerrados. | Jefe final de tormenta. Puede coincidir con Raijin de nivel3. | 420×488 |
| `jefes/jefe_ninja_sombra.png` | **Ninja de la sombra.** Ninja con sombrero cónico dorado, ropa negra con detalles dorados, bufanda morada, ojos violeta y un shuriken grande. | Jefe o rival ninja oscuro. Nuevo: no estaba entre los guardianes anteriores. | 370×502 |
| `jefes/jefe_kitsune_nueve_colas.png` | **Kitsune de nueve colas.** Zorro blanco con marcas rojas, nueve colas, cascabel dorado y llamas espirituales azules y moradas. | Jefe o mascota espiritual. Nuevo. | 390×486 |
| `jefes/jefe_golem_musgo.png` | **Gólem de piedra con musgo.** Gigante de piedra tallada con espirales, cubierto de musgo y hojas, ojos verdes brillantes. | Jefe de bosque o bambuzal. Nuevo. | 391×474 |
| `poderes/poder_reloj_arena_dorado.png` | **Poder: reloj de arena dorado.** Reloj de arena de madera y oro con arena amarilla y anillos de luz dorada. | Poder de tiempo lento (ya usado en Corta y Gana). | 377×459 |
| `poderes/poder_estrella_2x.png` | **Poder: puntos dobles 2X.** Estrella dorada con letras 2X y cintas azules. | Poder de puntos dobles (usado en Corta y Gana). | 415×437 |
| `poderes/poder_escudo_shuriken.png` | **Poder: escudo con shuriken.** Escudo azul y plata con shuriken gris y remolinos de aire azul. | Poder de escudo que absorbe un error o una bomba. | 392×426 |
| `poderes/poder_corazon_vida.png` | **Poder: corazón de vida.** Corazón rojo con cruz blanca y corazones rosados flotando. | Poder que devuelve una vida. | 340×391 |
| `poderes/poder_rayo_azul.png` | **Poder: rayo de energía.** Rayo amarillo con descargas eléctricas azules alrededor. | Poder de ráfaga o energía. | 385×438 |
| `poderes/poder_iman_rojo.png` | **Poder: imán.** Imán rojo y plata en herradura con remolinos de viento azul. | Poder de imán: atrae la gema correcta (usado en Corta y Gana). | 409×415 |
| `poderes/poder_diamante_aura.png` | **Poder: diamante con aura.** Diamante azul brillante con aura de remolinos y destellos celestes. | Poder de visión: resalta la respuesta o da gemas extra. | 378×394 |
| `poderes/poder_corona_dorada.png` | **Poder: corona dorada.** Corona de oro con rubí rojo y brillos dorados girando. | Poder o premio de rey: racha máxima, invencibilidad corta. | 376×431 |
| `poderes/poder_v2_escudo_dorado.png` | **Escudo dorado con shuriken (versión 2).** Escudo oscuro con marco dorado y un shuriken dorado en el centro, sin aura. | Versión sólida del escudo para HUD o inventario. | 390×423 |
| `poderes/poder_v2_corazon_nubes.png` | **Corazón rojo con nubes (versión 2).** Corazón rojo brillante con marco dorado y remolinos de nube tallados. | Icono de vida para HUD o inventario. | 389×348 |
| `poderes/poder_v2_reloj_arena_azul.png` | **Reloj de arena azul con borlas (versión 2).** Reloj de arena de madera con arena azul y borlas rojas. | Icono de tiempo lento para HUD. | 361×448 |
| `poderes/poder_v2_iman_azul_rojo.png` | **Imán rojo y azul (versión 2).** Imán clásico rojo y azul con puntas plateadas y chispas eléctricas. | Icono de imán para HUD. | 402×451 |
| `items/item_moneda_shuriken.png` | **Moneda dorada con shuriken.** Moneda dorada con shuriken grabado y nubes decorativas. | Moneda de recompensa o tienda. | 381×398 |
| `items/item_cofre_gemas_azules.png` | **Cofre con gemas azules.** Cofre de madera y oro abierto con gemas azules brillantes y candado. | Recompensa al terminar un nivel o mundo. | 401×435 |
| `items/item_pergamino_shuriken.png` | **Pergamino con shuriken.** Pergamino enrollado con borlas rojas y shuriken negro dibujado. | Pergamino de habilidad o misión. | 426×470 |
| `poderes/poder_v2_rayo_dorado.png` | **Rayo dorado (versión 2).** Rayo amarillo-dorado con chispas finas alrededor, sin contorno oscuro. | Efecto o poder de velocidad. | 336×511 |
| `interfaz/interfaz_estrella_brillo.png` | **Estrella de logro con destellos.** Estrella dorada grande con destellos a los lados. | Estrellas de nivel, logros, puntuación. | 403×401 |
| `interfaz/interfaz_escudo_xp.png` | **Escudo XP.** Escudo azul y dorado con las letras XP y remolinos azules. | Indicador de experiencia o nivel del jugador. | 399×403 |
| `interfaz/interfaz_trofeo_dorado.png` | **Trofeo dorado.** Copa dorada con estrella y cintas rojas sobre base negra. | Premio de ranking, victoria o mundo completado. | 402×424 |
| `interfaz/interfaz_cofre_cristales.png` | **Cofre con cristales.** Cofre abierto lleno de cristales azules con algunos fuera. | Recompensa diaria o botín. | 396×425 |
| `interfaz/interfaz_pergamino_sello.png` | **Pergamino con sello rojo.** Pergamino con shuriken y un sello de cera rojo con cintas. | Diploma, certificado o misión completada. | 388×461 |
| `interfaz/interfaz_calendario_diario.png` | **Calendario con marca.** Calendario de anillas con un visto rojo en una casilla. | Reto diario o racha de días. | 401×397 |
| `interfaz/interfaz_medalla_diana.png` | **Medalla con diana.** Medalla dorada con diana roja y blanca, estrella al centro y cintas rojas. | Objetivo cumplido o puntería perfecta. | 384×409 |
| `interfaz/interfaz_caja_regalo.png` | **Caja de regalo.** Caja azul con estrellas, cintas y lazo dorado. | Premio sorpresa, regalo diario. | 376×434 |
| `items/item_corona_gema_laurel.png` | **Gema dorada con corona y laureles.** Gema amarilla facetada con corona de oro y ramas de laurel doradas. | Insignia de campeón o rango máximo. | 428×417 |
| `items/item_gato_maneki_neko.png` | **Gato de la suerte (maneki-neko).** Gato blanco sentado en cojín rojo, con la pata levantada y una moneda dorada. | Amuleto de suerte, bonus o mascota. | 342×425 |
| `items/item_pocion_morada.png` | **Poción morada ninja.** Frasco morado con corcho, humo violeta y etiqueta dorada con shuriken. | Poción de poder o invisibilidad. | 410×418 |
| `items/item_corazon_aura_dorada.png` | **Corazón con aura dorada.** Corazón rojo brillante rodeado de anillos de luz dorada. | Vida extra o revivir. | 392×356 |
| `items/item_diamante_destellos.png` | **Diamante con destellos.** Diamante azul con cuatro destellos alrededor. | Moneda premium o recompensa. | 364×414 |
| `items/item_estrella_aura_dorada.png` | **Estrella con aura dorada.** Estrella dorada con anillos de luz dorada giratorios. | Bonus de estrellas. | 388×381 |
