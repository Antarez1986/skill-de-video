---
name: estudio-shorts
description: Crea YouTube Shorts y videos cortos verticales 9:16 (25-60 s) que explican un tema con una historia entretenida con giro (modo educativo incluido), con motor de historias, generador de storyboard, 15 perspectivas de cámara, locución, cámara cinematográfica, sonido propio y revisión de calidad, usando el arte del juego NINJA X del usuario (repo luisalbertocaceres2586-cell/Luis) como referencia de estilo, personajes, fondos y decoraciones. Úsala cuando el usuario dé un tema, una idea o un guion, o pida "haz un short / video corto / vídeo vertical / explica X con una historia", o mencione estudio-shorts, historia con giro, stickman o shorts con Antigravity.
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
| **1. Historia** | Propón 3-5 historias con giro (primera frase, giro, **fuente verificada**) y deja que el usuario elija. Si es un **tema educativo**, usa `motor_historias.py` (arcos, metáfora, borrador). No inventes datos. | `01`, `11`, `12` |
| **2. Guion + voz** | Guion de **110-120 palabras**, frases cortas, **máx. 3 cifras**, giro al ~75 %, **última frase citable**. Verifica cada dato. Genera la voz con `voz.py` (voz latina natural + tiempos exactos); si el usuario prefiere voz propia, pide `public/voz.wav` y límpiala con `mejorar_voz.py --ruido-ia`. **La voz se elige escuchando: `probar_voces.py`** (laboratorio con HTML). Más motores latinos (Google Chirp 3 HD, Gemini, Azure, Kokoro local, Chatterbox para clonar la voz del usuario, audios de cualquier web de IA): `generar_voz.py`. | `02`, `15`, `19`, `20` |
| **3. Montaje** | Con la voz grabada: `alinear_voz.py` → **`generar_storyboard.py`** (primer storyboard automático con planos, fondos, objetos, cámara, sfx) → **`autopulir.py`** (acabado profesional: cámara variada, entradas animadas, subtítulos con estilo, color de cine, transiciones) → **retoca el JSON** → render **borrador** → render final (`--procesos auto`). Un tema entero de una vez: `lote.py`. | `03`…`06`, `09`, `11`, `13`, `23` |
| **4. Revisión** | `revisar_short.py` + **mira tú las hojas de contacto**. Corrige lo que salga mal editando el JSON y vuelve a renderizar. Mira también `ritmo.png` (zonas muertas en rojo). Repite hasta que no quede ❌/⚠ relevantes. | `references/06`, `23` |
| **5. Entrega** | Presenta el MP4 final, el guion, título/descripción sugeridos y las fuentes. `exportar_pack.py` deja listo todo: subtítulos `.srt`, portada, miniatura, versiones 1:1 y 16:9 y la lista de publicación. Recuerda las normas de YouTube. | `references/07`, `23` |

## Comandos (desde la carpeta de la skill; las rutas del short son relativas a su carpeta)
```bash
# motor de historias: tema → estructura + borrador; validar guion; storyboard automático
python3 scripts/motor_historias.py --listar
python3 scripts/motor_historias.py --tema "…" --arco mision_aprendiz --lugar "…" --pregunta "…" --problema "…" --regla "…" --hechos "a|b|c" --remate "…" --salida shorts/x
python3 scripts/motor_historias.py --validar shorts/x/guion.txt
python3 scripts/generar_storyboard.py --guion shorts/x/guion.txt --historia shorts/x/historia.json --beats shorts/x/beats.json --salida shorts/x/storyboard.json
# buscar arte (y MIRAR la hoja antes de elegir)
python3 scripts/buscar_referencias.py puente --cat fondos-escenario --hoja shorts/x/revision/refs.jpg
# VOZ: ver qué hay instalado y ESCUCHAR voces antes de elegir (abre muestras/index.html)
python3 scripts/instalar_voces.py --estado        # (--todo instala edge-tts, Kokoro local, limpieza IA y whisper)
python3 scripts/probar_voces.py
# VOZ AVANZADA (opcional): otros servicios (Gemini TTS, Piper…), marcas [pausa 0.6]/[lento], tiempos exactos por frase
python3 scripts/generar_voz.py --guion shorts/x/guion.txt --config shorts/x/voz.json --salida shorts/x/public/voz.wav --tiempos shorts/x/tiempos.json
# limpiar/ecualizar una voz grabada o de otra herramienta (perfiles: locucion · energico · calido · grabada · neutro)
python3 scripts/mejorar_voz.py -e shorts/x/public/voz_cruda.wav -s shorts/x/public/voz.wav --perfil grabada
# ACABADO PROFESIONAL: autopulido del storyboard, música a ritmo, render en paralelo, pack de entrega
python3 scripts/autopulir.py -s shorts/x/storyboard.json -t shorts/x/tiempos.json --color cine --subtitulos caja
python3 scripts/sincronizar_beats.py --musica shorts/x/public/musica.wav --salida shorts/x/beats-musica.json     # opcional: golpes a ritmo (autopulir --beats)
python3 scripts/render_short.py --storyboard shorts/x/storyboard_pulido.json --voz shorts/x/public/voz.wav --tiempos shorts/x/tiempos.json --procesos auto
python3 scripts/exportar_pack.py --video shorts/x/salida/short.mp4 --tiempos shorts/x/tiempos.json --salida shorts/x/entrega --titulo "…" --formatos 1x1,16x9
# comprobar que todo funciona en este equipo (voz, banco de arte, renders, cámara, lecciones)
python3 scripts/autotest.py
# voz latina natural + tiempos por palabra (reemplaza grabar y alinear a mano)
python3 scripts/voz.py --guion shorts/x/guion.txt --salida shorts/x/public/voz.wav --tiempos shorts/x/tiempos.json --perfil ninos --beats shorts/x/beats.json
# presentadora animada (poses + cara con labios) y recortar hojas de sprites nuevas
python3 scripts/generar_storyboard.py --guion g.txt --beats b.json --presentadora --intro "Título|Subtítulo" --rotulo "Profe Sakura|Tema" --cierre "¿Pregunta?|Pie" --aula --look alegre --camara auto --efectos auto --salida sb.json
python3 scripts/recortar_hoja.py hoja.png --filas 5,5 --salida recortes/x
# guardar el video terminado en un repo (privado) y subirlo
python3 scripts/guardar_en_repo.py --carpeta shorts/x --repo ../mis-videos --push      # o lote.py … --guardar-en ../mis-videos --push
# muchos videos de clase de una vez
python3 scripts/lote.py --temas plantillas/temas-matematicas.json --salida shorts --borrador --barra-progreso
# (si la voz viene de otra herramienta) tiempos de cada palabra a partir de la voz (usa whisper si está; si no, estima)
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
2. **Cambio de plano cada 2-4 s** (10-18 planos en 45 s) y **nunca dos planos iguales seguidos**. Alterna general / medio / primer plano. Siempre hay movimiento: cámara, personaje o partículas. **Varía los movimientos de cámara** con `"camara":{"preset":"empuje|retirada|revelacion|mano|vertigo|orbita|latido|terremoto|caida|suspenso|impacto"}` (ver `04`); `revisar_short.py` avisa si repites el mismo.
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
13. **El storyboard automático es un borrador de dirección, no el final**: siempre mira el borrador y corrige planos, objetos y textos que no encajen (el generador acierta ~80 %).
14. **Modo educativo:** un concepto por short, el giro es el concepto, datos correctos y verificados (ver `12`).
15. **La voz se escucha completa antes del render final**; palabras mal dichas se corrigen en `data/pronunciacion.json`, no estirando el audio.
16. **Matemáticas:** cada cifra que dice la voz debe verse en pantalla en ese segundo (`operacion`, `matriz`, `fraccion`…) y el resultado se comprueba con cálculo, no de memoria.
17. **Cámara con intención:** un efecto principal por plano; `vertigo`, `terremoto` e `impacto` solo 1-2 veces por short; usa `motion_blur`, `profundidad` y `aberracion` para dar peso a los golpes, nunca de adorno continuo (ver `04`).
18. **Geometría paso a paso:** para teoremas como Pitágoras usa la capa `pitagoras` (dibuja triángulo y cuadrados mientras la voz los nombra); estructura y ejemplo en `18`.
20. **Nada aparece de golpe:** personajes y objetos entran con animación (`entrada`), cada idea clave lleva UN gráfico de señalización (círculo/flecha/etiqueta), los subtítulos usan estilo `caja` o `pop` con las cifras resaltadas y el color sigue un solo preset. Pasa `autopulir.py` y luego QUITA lo que sobre: menos es más (ver `23`).
19. **Voz latina y constante:** elige la voz **escuchando** (`probar_voces.py`), con acento latino (Edge es-CO/es-MX/es-US, Google es-US, Kokoro es-419, Gemini con `--estilo`) y úsala en todos los shorts del canal; vocabulario del mismo país que la voz; nunca clonar ni imitar a otra persona sin su permiso (ver `20`).

## Si algo falla
- `ffmpeg` no existe → instálalo (Mac `brew install ffmpeg`, Windows `winget install ffmpeg`, Linux `sudo apt install ffmpeg`).
- `No encuentro la imagen …` → `buscar_referencias.py` para la ruta correcta, o `sincronizar_repo.py`.
- Subtítulos desfasados → tiempos estimados; `pip install faster-whisper` y repite `alinear_voz.py`.
- El número de palabras de los `"texto"` de las escenas no coincide con el guion → el render avisa; revisa que las escenas cubran el guion entero, en orden.

## Nivel A · producción profesional (guía 28)
Para que el video se vea dirigido y no solo montado: `director.py` (planos y cámara con variación obligatoria, el zoom nunca corta el contenido), personaje de **palitos** con expresiones y utilería (capa `palitos`), `luz_escena.py` (guion de luz y color por momento emocional), gráficos de producción (`tarjeta_paso`, `pasos`, `titulo_cine`, `linea_tiempo`), audio con ducking suave + sonido por acción + medidor de volumen (`audio_pro.py`), `medidor_ritmo.py` (mide tu video y lo compara con referencias) y `prompts_ia.py` (prompts de imagen/clip para IA e importar tomas). **Mundos 3D** (capa `mundo3d`: 5 salones detallados + biblioteca + patio, tablero donde se dibujan las explicaciones, 8 vistas de cámara fijas, cámara con ángulos y movimientos reales, luz por momento, profundidad de campo, personaje 2D dentro del mundo 3D). **Carteles en las paredes** (`assets_salon/`, `crear_carteles.py`), **Blender** (`blender_preparar.py`), **Forge** (`forge_generar.py`) y **conectores** (Canva, Adobe, Picsart, ElevenLabs, Cardboard, Descript, VideoDB, OpusClip, HyperFrames, Stewdio, vidIQ, Drive: ver `conectores/LEEME.md`; si el conector no está, cada paso tiene alternativa local). Pruebas: `python3 scripts/prueba_nivel_a.py`. Ejemplo: `videos/numeros-decimales/construir_v3.py`.

## Mapa de la skill
`references/` guías (01 historias · 02 guion y voz · 03 dirección visual · 04 cámara y planos · 05 sonido · 06 render y revisión · 07 política YouTube · 08 banco de referencias · 09 storyboard JSON · 10 recetas de escena · **11 motores de historia** · **12 modo educativo** · **13 perspectivas y arte** · **14 matemáticas para niños y transiciones** · **15 voz natural** · **16 herramientas** · **17 héroes y poses** · **18 lecciones visuales y capa `pitagoras`** · **19 voz avanzada** · **20 voces latinas, enlaces y laboratorio** · **21 presentadora animada** · **22 gráficos de producción** · **23 edición profesional automática** · **24 plataformas: Claude, ChatGPT/Codex, Gemini y MCP** · **25 clips de video** · **26 tomas de cámara y efectos** · **27 edición avanzada (transiciones de cine, imágenes y fondos propios, quiz)**) · `scripts/` herramientas · `data/` índice de 2.486 imágenes, personajes, **escenarios, arcos narrativos, perspectivas y palabras→imagen** · `referencias/` imágenes del banco (webp) · `fuentes/` Lilita One (la del juego) · `plantillas/` storyboard y guion de ejemplo.
