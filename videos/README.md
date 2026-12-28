# videos

Videos terminados creados con la skill `estudio-shorts`. Cada carpeta trae el MP4, el guion, el storyboard y los tiempos (la voz y la música se regeneran con los scripts).

- `numeros-decimales/` — Los números decimales para 4.º de primaria (1080×1920, ≈73 s, Sakura como presentadora). Para regenerar el storyboard: `python3 construir_storyboard.py`.
- `numeros-decimales/numeros-decimales-v3.mp4` — versión 3 hecha con el **nivel A** (Profe Palitos, director de planos, guion de luz, barra de pasos, quiz, audio con ducking). Se regenera con `construir_v3.py`. La v2 (`numeros-decimales.mp4`, con Sakura) se conserva.
- `numeros-decimales/avance-decimales-3d.mp4` — avance (14 s) de la **v4 en mundos 3D** (aula/patio, cámara con ángulos reales, luz por momento, Profe Palitos dentro del mundo). Se regenera con `construir_v4_3d.py` (después de `construir_v3.py`). Render completo: unos 30 s de cálculo por segundo de video en un solo núcleo; en una PC con varios núcleos va mucho más rápido.
- `catalogo-aulas-3d.jpg` — catálogo de los 5 salones 3D × 8 vistas de cámara fijas (con una explicación escrita en el tablero). Se regenera con `scripts/catalogo_3d.py`.
- `partes-de-la-suma/partes-de-la-suma.mp4` — mini-video de 10 s sobre las partes de la suma (sumandos, signo más, suma o total), con salón 3D, tablero que se escribe y Profe Palitos. Se regenera con `construir.py`.
