# assets/nivel8 · Biblioteca de arte del Mundo 8 «Burbujas Ninja»

Todo está **recortado, con transparencia real (PNG), descrito en `assets/CATALOGO.md` y `assets/catalogo.json`** (ruta, nombre, descripción, para qué sirve, etiquetas y en qué archivo se usa).
**Para buscar de un vistazo abre `galeria.html`** (con buscador y filtro por carpeta). Todo es reutilizable en otros niveles.

```
assets/nivel8/
├── burbujas/
│   ├── elementales/   8  Esferas del juego: agua, cerezo, bambú, farolillo, shuriken, fuego + bomba + arcoíris (256 px)
│   └── especiales/    8  Piezas con mecánica: capullo, capullo floreciendo, sombra, humo del Oni, linterna, nudo de soga, espejo de bronce, kunai extra (256 px)
├── escenario/         8  Techos (bosque, mina, cielo, noche) y paredes (bosque, mina, cielo, noche): marco de cada zona (300 px)
├── efectos/           8  Revelado de sombra, aro de luz, cerradura rota, estela de tiro, chispa de rebote, remolino de portal, humo del Oni, golpe del techo (384 px)
│   └── alternativa/   8  Segunda versión de los mismos 8 efectos (por si prefieres otro estilo)
├── obstaculos/       10  Sello numerado (intacto, agrietado, liberado, con y sin número), aros de viento dorado y azul, máscara del Oni intacta y herida (256-320 px)
├── interfaz/          9  Tirachinas, mira de aterrizaje, botón cambiar, medalla de misión, barrera de peligro, brújula de viento, marco de vida del Oni, cartel de nivel (con y sin número) (256 px)
├── interactivos/     10  Toldo morado, aro de viento, orbe de cristal, pergamino colgante, humo morado, nube, aro de shuriken, shuriken con cuerda, tajo de pétalos, tornado de agua (256 px)
└── _hojas/                Las 7 hojas originales completas, tal como se recibieron (para volver a recortar)
```

## Cómo usar una imagen en cualquier nivel
```js
const img = new Image(); img.src = 'assets/nivel8/burbujas/elementales/burbuja_fuego.png';   // el juego pide el .webp solo si existe
```
- Los efectos (`efectos/`) se ven mejor con mezcla aditiva (`globalCompositeOperation = 'lighter'`) sobre fondos oscuros; el humo, mejor con mezcla normal.
- `efecto_chispa_rebote` tiene el lado plano a la izquierda: gíralo 180° para la pared derecha.
- Techos y paredes están pensados para repetirse (techo: 6 módulos a lo ancho; pared: apilados en vertical).

## Qué se usa ya en el juego y qué está disponible
- **En uso (`nivel8.html`):** burbujas elementales y especiales, techos y paredes, máscaras del Oni y marco de vida (jefe 8-9), 7 de los 8 efectos, sello numerado, aros dorado y azul, mira, botón cambiar, medalla, barrera de peligro, tirachinas (tutorial), cartel de nivel, pergamino colgante y nube.
- **Disponibles sin usar:** brújula de viento, `efecto_estela_tiro`, la versión `alternativa/` de los efectos y 8 de los 10 objetos de `interactivos/`.

Otros íconos sueltos reutilizables: `assets/items-comunes/`. Las hojas se generaron con los prompts del análisis del Mundo 8. Los sellos y el cartel traen una versión `_sin_numero` para escribir el texto por código.
