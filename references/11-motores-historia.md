# 11 · Motores: de un TEMA a un video (historia → guion → storyboard)

Tres herramientas encadenadas. Hacen el **esqueleto**; tú (el agente) pules con datos verificados y mirando el resultado.

```
tema ──motor_historias.py──▶ historia.json + guion-borrador.txt + beats.json + brief.md
        (pulir → guion.txt, grabar voz.wav, alinear_voz.py)
guion ─generar_storyboard.py─▶ storyboard.json + storyboard-plan.txt
        render_short.py --borrador → revisar → ajustar JSON → render final
```

## 1) `motor_historias.py` — estructura con giro
```bash
python3 scripts/motor_historias.py --listar                       # arcos, escenarios, perspectivas, personajes
python3 scripts/motor_historias.py --tema "la tabla del 7" --arco mision_aprendiz \
   --protagonista sakura_hd --antagonista mago_del_caos --escenario bambu --lugar "el puente de bambú" \
   --pregunta "¿Cómo cruzó Sakura un puente de 56 tablones?" --problema "contar 56 tablones antes del amanecer" \
   --regla "7 por 8 es 7 por 4, doblado" --hechos "7 por 4 es 28|28 y 28 suman 56|…" --remate "Dividir el problema es resolver la mitad." \
   --salida shorts/tabla7
python3 scripts/motor_historias.py --validar shorts/tabla7/guion.txt --palabras 115
```
**Arcos** (`data/arcos-narrativos.json`, editable): `mision_aprendiz` (regla/procedimiento), `pregunta_respuesta` (mito y verdad), `villano_ridiculo` (humor, perder el miedo a un tema), `cuenta_atras` (pasos/secuencias). Cada uno reparte las palabras por momentos (gancho, reto, intento, **giro al ~70-75 %**, aplicación, remate) y sugiere planos, sonido y transición por momento.

**El motor NO inventa hechos.** Solo coloca lo que le pasas (`--pregunta --problema --regla --hechos --remate`). Lo que falte queda como «…» y `--validar` lo marca ❌ hasta que lo rellenes con datos verificados (regla 7 de `SKILL.md`).

**Cómo pulir el borrador:** léelo en voz alta; quita repeticiones; frases ≤ 14 palabras; una idea por frase; que la **última frase** se pueda citar sola. `--validar` comprueba palabras (110-120 ≈ 45 s), gancho ≤ 12, saludo inicial, cifras distintas (máx. 3; en temas de números es normal pasarse, pero que no se amontonen), frases largas y marcas sin rellenar.

## 2) `generar_storyboard.py` — guion → storyboard
```bash
python3 scripts/generar_storyboard.py --guion shorts/tabla7/guion.txt --historia shorts/tabla7/historia.json \
   --beats shorts/tabla7/beats.json --salida shorts/tabla7/storyboard.json [--semilla 9] [--escena-objetivo 6]
```
Decide: escenas de 2-4 s (cortadas por frases, sin cruzar de un momento a otro) · plano por escena sin repetir plano ni tamaño seguidos · fondo/suelo/niebla/props/partículas del **escenario** (`data/escenarios.json`, 13 ambientes con variante oscura) · objeto de la **palabra clave** (`data/palabras-imagen.json`: fuego, puente, luna, tesoro, cueva…) · cifras/años en texto grande (no en primeros planos) · cámara, golpe + flash en el giro, sonidos y transiciones.
- Si `beats.json` no coincide con tu guion pulido (distinto número de frases), reparte por posición con los pesos del arco: funciona igual.
- `--semilla` cambia la elección de planos: pruébalo para tener variedad **entre shorts** (regla 9).
- Añade palabras clave nuevas editando `data/palabras-imagen.json` (`"palabra": [ruta, ancho, y]`); busca la ruta con `buscar_referencias.py`.
- Si pasas `--beats` y las frases no coinciden con tu guion pulido, el reparto por posición se usa automáticamente.

## 3) Después del generador (siempre)
1. `render_short.py --borrador` y **mira** `storyboard-plan.txt` + hojas de contacto (`06`).
2. Retoca el JSON a mano donde haga falta: cambia `anim`, `x`, `altura`, añade un `texto` clave, sustituye un objeto (el generador acierta ~80 %; el último 20 % es dirección tuya).
3. Comprueba que lo que dice la voz **se ve** (regla 3) y que ningún texto tapa la cara (regla 4).
