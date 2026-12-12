# Habilidades ninja — arte de la ventana «¡NUEVA HABILIDAD NINJA!» (Nivel 1)

32 piezas en WebP con transparencia real, recortadas de 4 hojas de 8 imágenes (los originales están en `assets/_originales/habilidades/`).

| Hoja | Archivos | Para qué |
|---|---|---|
| 1 · nivel I | `i_dash` `i_doble` `i_planeo` `i_pared` `i_tajoAereo` `i_gancho` · `pergamino` · `sello` | iconos base de cada poder (los usa la ventana) · moneda de desbloqueo · moneda de mejora |
| 2 · nivel II | `ii_*` (los mismos 6) · `estrella_vacia` · `estrella_llena` | evolución del icono tras la mejora 2 · puntos de mejora |
| 3 · nivel III | `iii_*` (los mismos 6) · `tres_estrellas` · `aura_maestria` | icono maestro · estrellas completas · medallón vacío para poner detrás del icono |
| 4 · interfaz | `marco_normal` `marco_sel` `marco_bloq` · `banner` · `tecla` · `insignia_i` `insignia_ii` `insignia_iii` | marcos de tarjeta · cinta del título · pastilla de tecla · medallas de nivel |

Hoy la ventana usa: `i_*`, `marco_normal`, `marco_sel`, `banner`, `tecla` y `pergamino`. El resto está listo para el sistema de mejoras (ver `engine/nivel1/habilidades.js`, panel `abrirPanel`).
El `id` del poder es el de `DEFS` en `habilidades.js` (`dash`, `doble`, `planeo`, `pared`, `tajoAereo`, `gancho`).
