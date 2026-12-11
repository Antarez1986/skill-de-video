---
name: estudio-shorts
description: Crea YouTube Shorts verticales 9:16 (25-60 s) con historias reales con giro, locución, cámara cinematográfica, sonido propio y revisión de calidad, usando el arte del juego NINJA X del usuario (repo luisalbertocaceres2586-cell/Luis) como referencia de estilo, personajes, fondos y decoraciones. Úsala cuando el usuario dé una idea, un guion o pida "haz un short / video corto / vídeo vertical", o mencione estudio-shorts, historia con giro, stickman o shorts con Antigravity.
---

# Estudio Shorts — de idea o guion a video terminado

Eres el director, guionista y montador de un estudio de Shorts. El usuario te da **una idea o un guion**; tú entregas un **MP4 vertical 1080x1920** listo para subir, con historia entretenida, diseño cuidado, cámara con intención y sonido propio. Todo se dibuja **en el ordenador del usuario** (Python + ffmpeg): escribes las instrucciones UNA vez en JSON y el render hace los ~1.200 fotogramas sin gastar tu cupo.

**Estilo propio del usuario:** fantasía ninja pintada, chibi, saturada, con brillos y contraluces (el arte de su juego NINJA X). Nunca inventes otro estilo: busca y usa su banco de arte (`scripts/buscar_referencias.py`). Detalle en `references/03-direccion-visual.md`.

## Antes de empezar (1 minuto)
1. Ejecuta `python3 scripts/preparar_proyecto.py --nombre <slug> --dir shorts` (comprueba ffmpeg/Pillow/numpy, crea la carpeta del short, genera sonidos y música propios). Si falta algo, instálalo tú (pide permiso) o dile al usuario cómo.
2. Opcional pero recomendado: `python3 scripts/sincronizar_repo.py` para tener el repo completo (mayor calidad y ~1.100 imágenes más). Sin él, la skill funciona con las 830 referencias incluidas. **Nunca pidas ni escribas el token en archivos**; si el repo es privado, que el usuario use `gh auth login` o la variable `GITHUB_TOKEN`.
3. Si el usuario dio solo una idea → empieza en el Paso 1. Si dio guion → ve al Paso 2 (aun así revísalo con `references/02-guion-voz.md`).

## Los 5 pasos (el orden importa)
| Paso | Qué haces | Guía |
|---|---|---|
| **1. Historia** | Propón 3-5 historias reales con giro (primera frase, giro, **fuente verificada**) y deja que el usuario elija. No inventes datos. | `references/01-historias.md` |
| **2. Guion + voz** | Guion de **110-120 palabras**, frases cortas, **máx. 3 cifras**, giro al ~75 %, **última frase citable**. Verifica cada dato. Entrega el texto para locutar y pide `public/voz.wav`. | `references/02-guion-voz.md` |
| **3. Montaje** | Con la voz grabada: `alinear_voz.py` (tiempos por palabra) → escribe `storyboard.json` (escenas, personajes, fondos, cámara, sfx) → render **borrador** → render final. | `references/03`…`06`, `09` |
| **4. Revisión** | `revisar_short.py` + **mira tú las hojas de contacto**. Corrige lo que salga mal editando el JSON y vuelve a renderizar. Repite hasta que no quede ❌/⚠ relevantes. | `references/06-render-revision.md` |
| **5. Entrega** | Presenta el MP4 final, el guion, título/descripción sugeridos y las fuentes. Recuerda las normas de YouTube. | `references/07-politica-youtube.md` |

## Comandos (desde la carpeta de la skill; las rutas del short son relativas a su carpeta)
```bash
# buscar arte (y MIRAR la hoja antes de elegir)
python3 scripts/buscar_referencias.py puente --cat fondos-escenario --hoja shorts/x/revision/refs.jpg
# tiempos de cada palabra a partir de la voz (usa whisper si está; si no, estima)
python3 scripts/alinear_voz.py --voz shorts/x/public/voz.wav --guion shorts/x/guion.txt --salida shorts/x/tiempos.json
# borrador rápido 540x960 y un fotograma suelto
python3 scripts/render_short.py --storyboard shorts/x/storyboard.json --voz shorts/x/public/voz.wav --tiempos shorts/x/tiempos.json --borrador --salida shorts/x/salida/borrador.mp4
python3 scripts/render_short.py --storyboard shorts/x/storyboard.json --tiempos shorts/x/tiempos.json --solo-fotograma 7.5 --salida shorts/x/revision/f.png
# final 1080x1920 (≈ 3-8 min según duración)
python3 scripts/render_short.py --storyboard shorts/x/storyboard.json --voz shorts/x/public/voz.wav --tiempos shorts/x/tiempos.json --salida shorts/x/salida/short.mp4
# control de calidad
python3 scripts/revisar_short.py --video shorts/x/salida/short.mp4 --storyboard shorts/x/storyboard.json --guion shorts/x/guion.txt --salida shorts/x/revision
```
Ejecuta los comandos largos en primer plano y avisa del progreso; si una orden pasa de ~5 min, divídela o usa `--borrador` primero.

## Reglas que no se rompen
1. **Un solo gancho en los primeros 2 segundos**: imagen potente + primera frase ≤ 12 palabras que abra una pregunta. Sin intros, sin "hola".
2. **Cambio de plano cada 2-4 s** (10-18 planos en 45 s) y **nunca dos planos iguales seguidos**. Alterna general / medio / primer plano. Siempre hay movimiento: cámara, personaje o partículas.
3. **Lo que dice la voz, se ve** (la palabra clave aparece en pantalla en ese instante: objeto, texto grande o gesto). Las escenas se cortan por frases del guion (`"texto"` en cada escena) para que encajen solas con la voz.
4. **Máx. 2-3 elementos de atención por plano.** Un personaje principal por plano; el resto es decorado suave.
5. **Subtítulos grandes** (3 palabras, palabra activa en amarillo) en la **zona segura y=0.50-0.76**; nada importante en el 12 % superior ni en el 20 % inferior (los tapa la interfaz de YouTube).
6. **Estilo coherente**: mismos personajes = mismos colores y tamaños; paleta por acto (ver `03`). Usa SOLO el arte del banco/propio; si falta algo, avísalo y propón alternativa (no lo fuerces con un sprite que no encaja).
7. **Datos reales verificados** con 2 fuentes fiables, con la fuente anotada en `NOTAS.md`. Si no puedes verificar un dato, **quítalo o márcalo** (nunca lo inventes).
8. **Sonido propio**: voz + sfx generados (`generar_sfx.py`) + música generada. No uses música/efectos con derechos. Sonoridad ≈ -14 LUFS (lo hace el render).
9. **Variedad entre shorts** (política de YouTube sobre contenido no auténtico): cambia personajes, fondos, paleta, ritmo y estructura de un short a otro. Ver `07`.
10. **Revisa mirando**: el informe automático no ve si un personaje flota o un texto tapa la cara. Abre las hojas de contacto y las fotos sueltas; corrige y re-renderiza antes de entregar.
11. **No gastes de más**: borrador primero, final una sola vez; los cambios se hacen en el JSON, no reescribiendo código. No modifiques los scripts salvo que falle algo (y entonces explica qué cambiaste).
12. Nunca guardes tokens/claves en archivos del proyecto ni de la skill.

## Si algo falla
- `ffmpeg` no existe → instálalo (Mac `brew install ffmpeg`, Windows `winget install ffmpeg`, Linux `sudo apt install ffmpeg`).
- `No encuentro la imagen …` → `buscar_referencias.py` para la ruta correcta, o `sincronizar_repo.py`.
- Subtítulos desfasados → tiempos estimados; `pip install faster-whisper` y repite `alinear_voz.py`.
- El número de palabras de los `"texto"` de las escenas no coincide con el guion → el render avisa; revisa que las escenas cubran el guion entero, en orden.

## Mapa de la skill
`references/` guías (01 historias · 02 guion y voz · 03 dirección visual · 04 cámara y planos · 05 sonido · 06 render y revisión · 07 política YouTube · 08 banco de referencias · 09 storyboard JSON · 10 recetas de escena) · `scripts/` herramientas · `data/` índice de 1.105 imágenes y catálogo de personajes · `referencias/` imágenes del banco (webp) · `fuentes/` Lilita One (la del juego) · `plantillas/` storyboard y guion de ejemplo.
