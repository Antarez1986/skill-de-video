# 17 · Héroes, villanos y sus poses

Catálogo completo en `data/personajes.json` (se genera aquí a modo de guía rápida). En el storyboard: `{"tipo":"personaje","personaje":"antarez","anim":"melee_raiden","x":.5,"y":.9,"altura":.5}`. `"espejo":true` invierte el sentido (todos miran a la derecha).

## Sakura (`sakura`) — 10 animaciones
Sakura original del juego (sprites pequeños).

`idle` · `run` · `run2` · `sprint` · `jump` · `atk` · `hurt` · `death` · `crouch` · `extra`

## Kage (`kage`) — 5 animaciones
Héroe de pelo negro-rojo y bufanda roja.

`idle` · `run` · `atk` · `hurt` · `death`

## Mago del Caos (`mago_del_caos`) — 2 animaciones
Villano de la saga: usa `antagonista_cerca` (retrato) o `duelo`.

`walk` · `idle`

## Sakura HD (perspectivas) (`sakura_hd`) — 24 animaciones
Sakura con direcciones (frente, espalda, 3/4, diagonales): la que usan las perspectivas del generador.

`correr_lado` · `correr_frente` · `correr_espalda` · `correr_diag_frente` · `correr_diag_espalda` · `salto_frente` · `salto` · `kunai` · `frente` · `espalda` · `lado_der` · `lado_izq` · `3_4_frente_der` · `3_4_frente_izq` · `3_4_espalda_der` · `3_4_espalda_izq` · `idle` · `victoria` · `victoria_frente` · `golpe` · `caida` · `agachar` · `deslizar` · `doble_salto`

## Antarez (`antarez`) — 45 animaciones
Héroe de pelo plateado con katanas de fuego (`_hono`), viento (`_kaze`) y rayo (`_raiden`).

`idle` · `idle_hono` · `idle_raiden` · `idle_kaze` · `walk` · `run` · `sprint` · `crouch_enter` · `crouch` · `crawl` · `slide` · `dash` · `dash_hono` · `dash_raiden` · `dash_kaze` · `jump` · `jump_up` · `jump_fall` · `fall_fast` · `dive` · `jump_up_A` · `jump_fall_A` · `jump_flip` · `land` · `land_hard` · `glide` · `wall_grab` · `wall_slide` · `wall_climb` · `wall_jump` · `melee` · `melee_hono` · `melee_air_hono` · `melee_raiden` · `melee_air_raiden` · `melee_kaze` · `melee_air_kaze` · `special` · `special_hono` · `special_raiden` · `special_kaze` · `kunai` · `hurt` · `death` · `win`

## Sakura Eve (`sakura_eve`) — 28 animaciones
Sakura en alta calidad (frames de ~500 px): ideal para primeros planos y escenas de acción.

`idle` · `walk` · `run` · `jump` · `jump_rise` · `jump_fall` · `land` · `glide_full` · `glide_start` · `glide` · `fall` · `crouch_enter` · `crouch` · `crawl` · `slide` · `dash` · `crouch_sheet_full` · `wall_grab` · `wall_slide` · `wall_climb` · `wall_jump` · `melee` · `kunai` · `special` · `special_full` · `hurt` · `death` · `win`

## Otras poses sueltas (imágenes estáticas)
`intro-2026/sakura/*` y `intro-2026/kage/*` (aparición, giro, meditación, ready, salto, victoria, ataque, teletransporte…), `nivel1/heroe_armadura/*` (armadura: golpe, embestida, caída, salto), `nivel1/heroes_extra/ninja_poses_6`, `nivel3/heroe/*`, `nivel4/heroe/*`. Búscalas con `python3 scripts/buscar_referencias.py "victoria" --cat personajes --hoja revision/poses.jpg`.

## Cómo elegir héroe para un video
- **Matemáticas/clases:** `sakura_hd` (perspectivas) o `sakura_eve` (primer plano); el mismo héroe en toda la serie crea identidad.
- **Acción, retos, katanas:** `antarez` (cada espada tiene su propio color de efecto: fuego naranja, viento verde, rayo azul).
- **Variedad entre videos:** alterna héroe y escenario (regla 9 de `SKILL.md`).