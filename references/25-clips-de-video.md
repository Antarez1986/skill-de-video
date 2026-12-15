# 25 · Clips de video dentro de tus videos (capa `clip`)

Sirve para meter **clips generados con IA (Veo, Sora u otros), grabaciones de pantalla o tus propios videos** como recuadro o como fondo.

```json
{"tipo":"clip","ruta":"public/clips/maqueta.mp4","ancho":.8,"x":.5,"y":.34,"ini":.3,"fin":3.5}          // recuadro con marco
{"tipo":"clip","ruta":"public/clips/fondo.mp4","ajuste":"cubrir","bucle":true}                              // pantalla completa de fondo
```
Opciones: `recorte:[desde,hasta]` (segundos del clip), `velocidad`, `bucle` (por defecto sí), `radio` (esquinas), `marco:false`, `alfa:true` (clips con transparencia: .mov/.webm con canal alfa), `entrada:false`.

## Preparar el clip
`python3 scripts/preparar_clip.py origen.mp4 --salida shorts/x/public/clips/maqueta.mp4 --desde 1 --hasta 6 [--fondo-borroso]` → vertical 9:16, 30 fps, sin audio.
**El audio del clip no se mezcla** (la voz y la música son las del video). Los fotogramas se extraen una vez a una carpeta temporal.

## Si generas el clip con IA (consejos para pedirlo)
- Pide **9:16, 4–8 s, sin texto ni letras en la imagen, sin personas reales identificables** (los textos los pone la skill con capas; los de IA suelen salir deformados).
- Descríbelo como **escena de apoyo**: «cámara lenta sobre un puente de bambú al atardecer», «pergamino que se desenrolla», «estrellas ninja flotando». Mantén los héroes con las poses de la skill, no con video de IA (cambian de cara entre tomas).
- Coherencia: misma paleta que el escenario del video (consulta `data/escenarios.json`) y movimiento suave (el video educativo necesita calma para leer).
- Revisa derechos de uso y las reglas de la plataforma donde publicarás (`07-politica-youtube.md`); si el clip es sintético, decláralo cuando la plataforma lo exija.
- Los clips largos pesan: recórtalos a lo que se usa (`--desde/--hasta`).

## Cuándo usarlo
Apertura (clip de fondo + título), «mira cómo se ve en la vida real» (recuadro), demostración con grabación de pantalla (un programa, una hoja de cálculo), cierre con clip de ambiente. En matemáticas para niños: **menos es más**; el protagonista sigue siendo la explicación.
