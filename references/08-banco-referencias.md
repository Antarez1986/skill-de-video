# 08 · Banco de referencias (tu repo NINJA X)

Repo: `luisalbertocaceres2586-cell/Luis` (privado → no pegues tokens en ningún archivo). La skill trae un **índice de 1.105 imágenes** (`data/banco-referencias.json`) con nombre, descripción, etiquetas, tamaño y si el archivo viaja en el paquete (`en_paquete`), más **830 imágenes comprimidas** en `referencias/assets/...` con **las mismas rutas del repo**.

## Dónde mira cada ruta (`assets/...`)
1. `NINJAX_REPO` (variable de entorno, si existe)
2. `./assets_propios/` (tu arte nuevo del proyecto)
3. `referencias_repo/Luis/` (repo clonado con `sincronizar_repo.py` → **calidad original**)
4. `referencias/` (paquete, webp ≤ 1100 px)
Prueba `.png` y `.webp` automáticamente: en el storyboard escribe la ruta tal como sale del buscador.

## Categorías
`personajes` · `enemigos` · `jefes` · `fondos-escenario` (montañas por tema, islas flotantes, props de luces, puentes, cuevas…) · `decorado` (cerezos, bambú, cascadas, arcos, banderas, estandartes, cofres…) · `cielo` (lunas, soles, nubes, vórtices) · `efectos` (auras, anillos, brasas, explosiones) · `poderes` · `objetos-items` · `plataformas-terreno` · `vehiculos` (alfombra, vagoneta). Lista con `python3 scripts/buscar_referencias.py --categorias`.

## Cómo buscar bien
```bash
python3 scripts/buscar_referencias.py farol --cat fondos-escenario --hoja revision/faroles.jpg --max 18
python3 scripts/buscar_referencias.py montañas noche --solo-paquete
python3 scripts/buscar_referencias.py "" --cat jefes --hoja revision/jefes.jpg --max 30
```
- Todas las palabras deben aparecer (nombre, etiquetas, descripción, ruta). Prueba con **una palabra** y sinónimos (nube/tormenta, cristal, faro/farol, templo/pagoda, hielo/nieve).
- **Mira siempre la hoja de contacto** (`--hoja`) antes de elegir; el nombre engaña.
- `[solo en el repo]` = hay que ejecutar `sincronizar_repo.py` para usarla.

## Series y personajes
- Animaciones de personajes: `data/personajes.json` (sakura, sakura_hd, kage, mago_del_caos). Para otros personajes/enemigos/jefes con series (`"cuadros"` en el buscador), usa capas `imagen` con la ruta del cuadro y cámbialo por escenas, o pide ampliar `personajes.json` (formato: carpeta, archivos[], fps, bucle).
- Los sprites miran a la **derecha**; usa `"espejo":true` para que miren a la izquierda.

## Recetas de uso
- **Fondo de noche**: `sky/sun_moon/moon_full` + `backgrounds/themes/montanas_night` + `niebla`.
- **Atardecer**: cielo degradado cálido + nubes de atardecer + montañas azules con niebla.
- **Templo/pagoda**: `backgrounds/scenery/floating_islands_sakura` (tintada), faroles de piedra y cerezos.
- **Cueva/misterio**: cristales azules/morados + antorchas + rayos de luz.
- **Hielo**: `montañas hielo` + cristales + nieve (`particulas estilo nieve`).
Más en `10-recetas-escenas.md`.

## Añadir arte nuevo
1. Pon el PNG/WebP (fondo transparente) en `assets_propios/assets/custom/…` y úsalo como `assets/custom/nombre.png`.
2. Si te gusta, súbelo al repo; el banco del juego se indexa con su propio `npm run banco` y la skill lo verá tras `sincronizar_repo.py` (pide al usuario que te pase el índice nuevo si quieres que aparezca en el buscador).
