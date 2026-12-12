# assets/nivel9 · Banco de arte del Mundo 9 «Lluvia de Shurikens»

**286 sprites recortados, con transparencia real (PNG, con .webp liviano cuando existe), nombrados y descritos.**
Todo es reutilizable en cualquier nivel. Para buscar: abre `assets/banco.html` (escribe «kusari», «shuriken hielo», «mira», «pergamino»…)
o desde el código: `BancoArte.buscar('shuriken fuego', { nivel: ['nivel9'] })`. Descripciones y etiquetas de cada imagen: `assets/descripciones.json`
(claves `assets/nivel9/...`) y el índice generado `assets/banco-arte.json` (`npm run banco`).

## Carpetas
| Carpeta | Sprites |
|---|---:|
| `bloques/` | 17 |
| `decorado/` | 9 |
| `destruccion/` | 4 |
| `efectos/anillos/` | 6 |
| `efectos/cielo/` | 3 |
| `efectos/estelas/` | 30 |
| `efectos/humo/` | 3 |
| `efectos/impactos/` | 30 |
| `efectos/petalos/` | 5 |
| `interfaz/iconos/` | 13 |
| `interfaz/tutorial/` | 16 |
| `lanzadores/canon/` | 43 |
| `lanzadores/kusari/` | 23 |
| `mira/` | 40 |
| `pergaminos/` | 11 |
| `proyectiles/kunai/` | 6 |
| `proyectiles/shurikens/` | 11 |
| `proyectiles/shurikens_aura/` | 16 |

## Qué hay en cada una
- **lanzadores/kusari** – poste ancla de bambú con anillo (el que usa el nivel), postes morados y la animación de giro de la cadena kusari (`kusari_giro_01…18`).
- **lanzadores/canon** – cañón ninja en 3 versiones (`canon_kunai_alto`, `canon_kunai_inclinado`, `canon_sakura_vista`, `canon_morado_vista/disparo`): vistas rotadas para apuntar y cuadros de disparo con humo. **Todavía sin usar en el juego.**
- **proyectiles/shurikens** y **shurikens_aura** – shurikens elementales (acero, viento, fuego, hielo, trueno, sombra, cristal, sakura) y versiones con aura. **proyectiles/kunai** – 6 kunai.
- **bloques** – piezas de torre: madera, piedra, hielo, cristal (+ `_fisurado` y `_por_romperse`), hierro reforzado, viga de bambú (inclinada y `_horizontal`), techo de pagoda, pilar.
- **pergaminos** – pergamino abierto/cerrado/correcto/incorrecto, versiones `horizontal` (las que usa el juego como «placa»), sellos de acierto y error, tarima y estandarte.
- **destruccion** – estallidos al romperse madera, piedra, hielo y cristal.
- **efectos** – `impactos`, `estelas`, `anillos` (de suelo), `humo`, `petalos`, `cielo` (nubes).
- **mira** – retículas (aros de colores, esquinas, estrellas), barra de potencia en arcos, abanico de ángulo y trayectorias punteadas.
- **interfaz** – `tutorial` (flechas, botones de dirección, mano de toque) e `iconos` (pausa, reloj de arena, cofre, moneda, corona, gema, cartel «Perfect»).
- **decorado** – pórtico, torii, cerezo con farol, bancos, bambú, rocas.
- **_hojas** – las 10 hojas originales tal como se recibieron (para volver a recortar). No se publican en el juego.

## Ya en uso (Mundo 9)
Poste kusari (`kusari_poste_ancla`), bloques de madera/piedra/hielo/cristal, pergaminos horizontales (con cambio a correcto/incorrecto), 6 tiros
(hielo, trueno, acero, kunai, sakura, fuego), estallidos de destrucción, remolino de viento, estela dorada, destellos y las estrellas de la mira.

## Notas
- Los efectos (`efectos/`, `mira/`) se ven mejor con mezcla aditiva sobre fondos oscuros; las estelas y destellos son coloridos y también funcionan en normal.
- El fondo de las hojas originales traía una neblina casi transparente; los recortes ya la tienen limpia (umbral de alfa).
- `pergamino_horizontal_*`, `bloque_cristal_fisurado/por_romperse` y `viga_bambu_horizontal` se derivaron de otros sprites de la misma carpeta.
- Prompts y análisis del mundo: `docs/nivel9/DISENO_NIVEL9.md`.
