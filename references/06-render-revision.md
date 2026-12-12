# 06 · Render y revisión (el bucle que garantiza calidad)

## Principio de ahorro
**La IA escribe las instrucciones una vez (`storyboard.json`); el ordenador dibuja los ~1.200 fotogramas.** No gasta tu cupo. Los cambios se hacen **editando el JSON** y volviendo a renderizar, nunca reescribiendo código.

## Flujo
1. `preparar_proyecto.py --nombre <slug>` → carpeta del short (guion, storyboard, public/, salida/, revision/, NOTAS.md).
2. Guion verificado → el usuario deja `public/voz.wav`.
3. `alinear_voz.py` → `tiempos.json` (palabra a palabra).
4. Escribe `storyboard.json` (cada escena = una frase o dos del guion con su `"texto"` exacto; todas las frases cubiertas, en orden).
5. **Fotogramas sueltos primero** (segundos): `render_short.py --solo-fotograma T --salida revision/f.png` en 5-6 momentos clave (primer fotograma, cada cambio de paleta, giro, final). Mira las imágenes.
6. **Borrador** (`--borrador`, 540×960 a 24 fps, ≈ 1/5 del tiempo): ve el video completo en conjunto.
7. `revisar_short.py` → `revision/informe.md` + `hoja_N.jpg`. **Abre las hojas.**
8. Corrige, repite 5-7 hasta que no queden ❌ ni ⚠ relevantes.
9. **Render final** (sin `--borrador`) → `salida/short.mp4`. Vuelve a pasar `revisar_short.py` sobre el final.
Tiempo orientativo del final: 45 s de video ≈ 4-8 min en un portátil normal. Anuncia el progreso y no lances nada que pase de 5 min sin avisar.

## Render por tramos (si tu entorno corta las órdenes largas o quieres repartir el trabajo)
```bash
python3 scripts/render_short.py --storyboard storyboard.json --tiempos tiempos.json --tramo 0 15  --salida salida/tramos/t1.mp4
python3 scripts/render_short.py --storyboard storyboard.json --tiempos tiempos.json --tramo 15 30 --salida salida/tramos/t2.mp4
python3 scripts/render_short.py --storyboard storyboard.json --tiempos tiempos.json --tramo 30 99 --salida salida/tramos/t3.mp4
python3 scripts/render_short.py --storyboard storyboard.json --voz public/voz.wav --tiempos tiempos.json --unir-tramos salida/tramos/t1.mp4 salida/tramos/t2.mp4 salida/tramos/t3.mp4 --salida salida/short.mp4
```
Cada tramo va sin audio; `--unir-tramos` los junta y mezcla voz + música + sfx una sola vez (−14 LUFS). Tramos de ~15 s tardan ~2 min cada uno.

## Checklist de revisión visual (mirando las hojas y fotogramas)
- [ ] Primer fotograma = póster potente (no fondo vacío).
- [ ] Cada personaje con **los pies en el suelo** y sombra; ninguno flotando o hundido.
- [ ] Nada **cortado** por los bordes (salvo intención); nada importante en el 12 % superior / 20 % inferior.
- [ ] **Subtítulos** legibles, dentro de y .50-.76, no tapan la cara; palabra activa resaltada.
- [ ] Texto grande (años, palabra clave) entra en el momento de la voz y se lee entero.
- [ ] **Colisiones**: personajes atravesando decorados, dos sprites solapados sin querer, props que tapan la cara.
- [ ] **Escala coherente**: el mismo personaje tiene tamaño parecido en planos del mismo tipo.
- [ ] **Sin repetición** de plano ni de fondo seguidos; variedad general/medio/primer plano.
- [ ] Paleta por acto; la luz sube en el giro.
- [ ] Transiciones con sentido y con su sonido.
- [ ] Ningún bloque de >4 s sin movimiento.
- [ ] El último plano rima con el primero (bucle).

## Problemas típicos → arreglo en el JSON
| Síntoma | Arreglo |
|---|---|
| Personaje borroso | baja `altura` (≤.36 para sprites 245 px) o usa `sakura_hd`/retrato; sincroniza el repo para calidad original |
| Personaje flotando | ajusta `y` (.80-.84) a la línea del `suelo` |
| Subtítulos tapan la cara | cambia `subtitulos.y` (.64-.72) o sube el `foco`/la `y` del personaje |
| Texto cortado | reduce `tam` en la capa `texto` (se autoajusta al ancho; usa `ancho_max`) |
| Fondo vacío entre montañas y suelo | sube `y` de las montañas (.62-.68), añade `niebla` y capa media |
| Plano estático | añade `camara.zoom` o `x`, `flotar`, partículas, o `secuencia` de animación |
| Escena se corta antes de la frase | revisa que el `"texto"` de esa escena sea la frase exacta; sube `anticipo` si la imagen llega tarde |
| Desfase de subtítulos | tiempos estimados → instala `faster-whisper` y repite `alinear_voz.py` |
| Faltan palabras / avisa suma distinta | los `"texto"` de las escenas deben sumar las mismas palabras que `guion.txt` |
| Audio saturado / bajo | revisa vol. de sfx y `volumen_musica`; el render normaliza a −14 LUFS |
| Render lento | cierra otras apps; usa `--borrador` para iterar; baja `particulas.cantidad` |

## Entrega
Presenta al usuario: **MP4 final**, `guion.txt`, `NOTAS.md` con fuentes, **título** (≤ 60 car., con gancho, sin clickbait falso), **descripción** (2-3 líneas + fuentes), **3-5 hashtags** (#shorts + tema), y la **frase final citable** como comentario fijado. Resume qué corregiste en la revisión.
