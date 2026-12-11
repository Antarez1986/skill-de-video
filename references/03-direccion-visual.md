# 03 · Dirección visual: el estilo NINJA X

## El look en una línea
**Fantasía ninja pintada, chibi, muy saturada, con contraluces, brillos y colores de neón sobre fondos oscuros.** Figuras con silueta clara, bordes oscuros y un color de acento fuerte por personaje (magenta · rojo · morado). Escenarios con montañas en capas, niebla, cielos nocturnos con luna grande, faroles encendidos, cerezos rosas, cristales que brillan.

## Reparto fijo (usa siempre `data/personajes.json`)
| Personaje | Aspecto | Úsalo para | Animaciones |
|---|---|---|---|
| **Sakura** (`sakura`) | pelo negro con mechas magenta, flor rosa, traje magenta oscuro | protagonista ágil / curiosa / valiente | idle, run, run2, sprint, jump, atk, hurt, death, extra |
| **Sakura HD** (`sakura_hd`) | ~500 px, pelo rosa-violeta con cinta; **vistas de frente, espalda, 3/4, lado, diagonales** | **planos medios y primeros planos**, giros de cámara, emociones (victoria, golpe, salto, kunai) | correr_lado/frente/espalda/diag, salto, kunai, victoria, idle, golpe, caída… |
| **Kage** (`kage`) | pelo en pinchos negro-rojo, bufanda roja larga | protagonista intenso / rival / mentor | idle, run, atk, hurt, death |
| **Mago del Caos** (`mago_del_caos`) | capucha morada, armadura negra y dorada, ojos rojos | antagonista, misterio, autoridad, amenaza | walk (+ retrato `assets/characters/villain/portrait.png` para primeros planos) |
| Antarez y más | ver `buscar_referencias.py --cat personajes` / `--cat vehiculos` (alfombra, vagoneta) | cameos, escenas de viaje | series de imágenes |
| Enemigos y jefes | kappa, oni, tengu, kitsune, samurái fantasma, gólems, dragón de fuego, Raijin, faraón momia… | comparsas y “monstruos” de historias | `--cat enemigos` / `--cat jefes` |

**Regla de casting:** en historias reales los personajes son *actores*; identifica el papel con **rótulo, objeto y decorado** («INGENIERO», un avión al fondo). Mismo papel = mismo actor en todo el short. Máx. **2 personajes con protagonismo** por plano.

## Composición vertical 9:16 (1080×1920)
```
y 0.00 ┌──────────────┐
       │  zona NO     │  0-0.12  tapada por la interfaz de YouTube (título, nombre del canal)
y 0.12 │  cielo/luna  │  elementos grandes de fondo, texto grande secundario (y .20-.35)
y 0.35 │  montañas    │  capas lejanas (parallax 0.1-0.3)
y 0.50 │  zona SEGURA │  0.50-0.76: subtítulos (y=.68) y la acción principal
y 0.66 │  media       │  decorado medio (parallax 0.6-1.0): faroles, árboles, edificios
y 0.80 │  SUELO       │  los pies de los personajes (y=.80-.84)
y 0.88 │  zona NO     │  0.80-1.00 tapada por botones/descripción (no pongas nada importante)
       └──────────────┘
```
- **Regla de tercios vertical:** cara/foco en el tercio superior-medio (y .30-.55). Subtítulos NO sobre la cara.
- **Capas siempre** (de atrás adelante): cielo degradado → luna/sol → montañas (parallax .1-.25) → niebla → fondo medio → suelo → personajes → primer plano (parallax 1.2-1.5, borroso o más oscuro) → partículas.
- **Escala:** personaje de cuerpo entero = `altura` .26-.36 del alto; plano medio .45-.55; primer plano / retrato .70-.85. Los sprites pequeños (Sakura/Kage ≈ 245 px) se **amplían como máximo 2,5×**; para planos cercanos usa `sakura_hd` o retratos (`villain/portrait`, `ui/select`).
- **Pies en el suelo:** `y` de los personajes = línea del suelo del plano (.80-.84). Sombra activa.
- **No amplíes decorados pequeños** (< 500 px de ancho) más de 2,2×: se ve borroso. Mejor `suelo` procedural y props a su tamaño natural (farol ≈ `ancho .20`).

## Paleta por acto (cielo `["arriba","medio","horizonte"]` + `look.tinte`)
| Momento | Cielo | Acento | Sensación |
|---|---|---|---|
| Gancho / misterio | `#0b0626 #2a1560 #a2407f` | magenta `#ff4fd8` | noche, luna llena |
| Calma / contexto | `#1c2b6b #3f6fb0 #f2b48a` | dorado `#ffd27a` | atardecer cálido |
| Tensión | `#08041a #1d0f4a #5a2a80` | morado `#8f3bff` | peligro, niebla |
| Peligro / acción | `#2a0a12 #6a1530 #ff6a3d` | rojo `#ff3b3b` | fuego, brasas |
| Frío / aislamiento | `#0d1f3a #1f5a8f #bfe6ff` | cian `#7fe0ff` | hielo, soledad |
| Giro / revelación | `#2a1560 #8a3a8a #ffb06b` | amarillo `#ffe14a` | sube la luz de golpe |
| Remate / calidez | `#3a1d6b #d46a7e #ffd9a0` | rosa `#ffb3d9` | cierre amable |
Un short = **2-3 paletas**, no más. La luz **sube en el giro**.

## Iluminación y “pintura”
- Contraluz: `aura` del color de acento sobre el personaje principal (fuerza .3-.5); `rayos` de luz en escenas de revelación; `brillo_bloom` .18-.30 en el `look`.
- Viñeta .35-.45 y grano .03 en todo el short (da unidad). No satures el blanco.
- Partículas con sentido: pétalos (calma), chispas (acción), polvo (misterio), nieve (frío). Máx. 40.

## Recetas rápidas
Ver `10-recetas-escenas.md` (cinco escenas completas copiables) y `plantillas/historia-ejemplo.json` (short completo de 7 escenas).

## Arte que falta
1. Busca alternativas en el banco (`buscar_referencias.py`, prueba sinónimos y la hoja de contacto).
2. Compón con capas: un objeto puede construirse con props + `texto` + partículas.
3. Si hay una herramienta de generación de imágenes disponible, crea el elemento **con transparencia y en el mismo estilo** (prompt: *«pixel-painterly fantasy ninja chibi style, saturated neon rim light, dark outlines, [objeto], isolated on transparent background»*), guárdalo en `assets_propios/assets/custom/<nombre>.png` y úsalo con la ruta `assets/custom/<nombre>.png`. Dile al usuario que lo añada a su repo para el futuro.
4. Nunca fuerces un sprite que no encaja con la historia (un oni como “Napoleón” confunde): usa rótulo + objeto.

## Coherencia entre shorts
Mismo logotipo/tipografía (Lilita One), mismos colores de subtítulo, mismo ritmo de cámara = **identidad de canal**. Pero cambia reparto, escenarios y paleta de un short a otro para no parecer plantilla en masa (ver `07`).
