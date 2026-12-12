# 18 · Lecciones visuales: la capa `pitagoras` y la estructura de un short que explica

> Complementa **`12-modo-educativo.md`** (reglas y motor de historias) y **`14-matematicas-ninos.md`** (capas `operacion`, `matriz`, `fraccion`…). Aquí: dibujar un teorema geométrico paso a paso y cómo se estructura la lección.

Misma tubería, otras reglas. Ejemplo completo: `plantillas/leccion-pitagoras.json` + `plantillas/guion-pitagoras.txt` (teorema de Pitágoras con el triángulo 3-4-5).

## Qué cambia respecto a una historia con giro
| Historia con giro | Lección |
|---|---|
| Máx. 3 cifras | Las cifras SON el contenido: pocas, **siempre en pantalla** a la vez que la voz (`revisar_short.py --leccion`) |
| Giro al 75 % | **“Momento ¡ajá!”** al 75 %: lo que antes eran piezas sueltas encaja (9 + 16 = 25) |
| Remate citable | Remate = **la regla en una frase** + recompensa («¡Ya eres un ninja matemático!») |
| Fondos variados | Dos mundos: **escenario del personaje** (problema real) ↔ **pizarra de mates** (fondo limpio, dibujo grande) |

## Estructura que funciona (≈ 45 s, 12 planos)
1. **Pregunta concreta de la vida real** (¿qué largo tiene la escalera?). Nada de definiciones al principio.
2. **Nombre de la herramienta** (título grande una sola vez).
3. **Construye el dibujo paso a paso**, una idea por frase: triángulo → lados → cuadrados → cuadraditos. El dibujo **aparece mientras se dice**, nunca antes ni después.
4. **Cuenta con ellos** (9, 16, 25): números grandes con rebote y color fijo por elemento (rosa = lado a, azul = lado b, dorado = lado c). El color enlaza voz, dibujo y ecuación.
5. **Momento ¡ajá!** con golpe de cámara, flash y sonido.
6. **Vuelve al mundo real** y resuelve la pregunta inicial (5 metros).
7. **Regla final** en símbolos (a² + b² = c²) y celebración.

## Reglas para niños
- Vocabulario de 8-10 años: «lado largo» antes que «hipotenusa»; «esquina cuadrada» antes que «ángulo recto». Introduce el nombre técnico solo si lo explicas.
- **Una sola idea por video.** Si necesitas dos, haz dos shorts.
- Ritmo algo más pausado (2,2-2,5 palabras/s) y planos de 3-4 s; repite la idea clave dos veces con palabras distintas.
- Personaje guía siempre visible y reaccionando (idle/victoria), pero pequeño para no tapar el dibujo.
- Nada que asuste, sin lenguaje violento (aquí el «ninja» es de aventura y mates, no de peleas).
- **Exactitud matemática:** comprueba tú misma cada cuenta antes de entregar (ej.: 3²=9, 4²=16, 9+16=25=5²). Si el guion dice «mide cinco», el dibujo debe mostrar 5.

## Normas de YouTube específicas
Si el video está **dirigido a niños**, YouTube exige marcarlo como «**contenido para niños**» al subirlo (afecta a comentarios, anuncios personalizados y algunas funciones). Decídelo con la política vigente delante (Centro de Ayuda de YouTube → «Contenido para niños»). Como en cualquier short, varía los ejemplos entre lecciones (otro personaje, otro problema, otra paleta) para que no parezca plantilla en masa.
