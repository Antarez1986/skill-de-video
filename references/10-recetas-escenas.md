# 10 · Recetas de escena (copiar y adaptar)

Todas asumen `suelo` en y=.80 y cielo nocturno `["#0b0626","#2a1560","#a2407f"]`. Cámbialas por la paleta del acto (`03`).

## A) Plano general de apertura (gancho de lugar)
```json
{"texto":"…","cielo":["#0b0626","#2a1560","#a2407f"],
 "capas":[
  {"tipo":"imagen","ruta":"assets/environment/sky/sun_moon/moon_full.png","ancho":.34,"x":.72,"y":.17,"parallax":.03},
  {"tipo":"imagen","ruta":"assets/environment/backgrounds/themes/montanas_night.png","ancho":2.6,"x":.5,"y":.66,"ancla":"abajo","parallax":.15},
  {"tipo":"niebla","y":.62,"alto":.18,"opacidad":.3,"color":"#8a6fd0"},
  {"tipo":"suelo","y":.80,"alto":.20},
  {"tipo":"imagen","ruta":"assets/environment/props/lights/stone_lantern_a.png","ancho":.22,"x":.12,"y":.80,"ancla":"abajo"},
  {"tipo":"particulas","estilo":"petalos","cantidad":30}],
 "camara":{"zoom":[1.0,1.22],"foco":[.5,.62]}}
```

## B) Primer plano del antagonista (amenaza / giro)
```json
{"texto":"…","cielo":["#14061f","#3a0f4a","#7a1d4f"],
 "capas":[{"tipo":"rayos","cantidad":3,"opacidad":.1,"color":"#c070ff"},
  {"tipo":"imagen","ruta":"assets/characters/villain/portrait.png","altura":.78,"x":[.62,.5],"y":.60,"parallax":.05},
  {"tipo":"particulas","estilo":"chispas","cantidad":25,"color":"#c070ff"}],
 "camara":{"zoom":[1.05,1.22],"foco":[.5,.35],"rot":[-1.5,1.5]},
 "transicion":{"tipo":"latigazo","dur":.18},"sfx":[{"t":.3,"tipo":"riser","vol":.4}]}
```

## C) Persecución / viaje con parallax
```json
{"texto":"…",
 "capas":[ …fondo con parallax .1-.3…, {"tipo":"suelo","y":.80,"alto":.20},
  {"tipo":"personaje","personaje":"sakura_hd","anim":"correr_lado","x":.42,"y":.80,"altura":.34,"aura":"#ff4fd8","aura_fuerza":.35}],
 "camara":{"x":[0,.35],"zoom":[1.0,1.08],"foco":[.5,.7]}}
```

## D) Giro / impacto (golpe de cámara + flash)
```json
{"texto":"…",
 "capas":[ …fondo…, {"tipo":"suelo","y":.80,"alto":.2},
  {"tipo":"personaje","personaje":"sakura_hd","anim":"golpe","x":.5,"y":.84,"altura":.45,"aura":"#ffe14a","aura_fuerza":.5},
  {"tipo":"particulas","estilo":"chispas","cantidad":40}],
 "camara":{"zoom":[1.1,1.0],"foco":[.5,.62]},
 "golpes":[{"t":.15,"fuerza":.12,"shake":.015,"sfx":"impacto"}],
 "transicion":{"tipo":"flash","dur":.2}}
```

## E) Remate cálido con texto
```json
{"texto":"…","cielo":["#2a1560","#8a3a8a","#ffb06b"],
 "capas":[ …fondo…, {"tipo":"suelo","y":.80,"alto":.2},
  {"tipo":"personaje","personaje":"sakura_hd","anim":"victoria","x":.34,"y":.84,"altura":.38},
  {"tipo":"texto","t":"FRASE CLAVE","x":.5,"y":.28,"tam":120,"ini":1.0,"fin":9}],
 "camara":{"zoom":[1.05,1.0]},"sfx":[{"t":1.0,"tipo":"ding","vol":.7}]}
```

## F) Detalle del objeto clave (insert)
Objeto grande centrado + halo + golpe de zoom:
```json
{"texto":"…",
 "capas":[{"tipo":"rayos","cantidad":3,"opacidad":.14,"color":"#ffe9b0"},
  {"tipo":"imagen","ruta":"assets/…objeto.png","altura":.4,"x":.5,"y":.5,"flotar":{"amp":.01,"vel":.6}},
  {"tipo":"texto","t":"1964","x":.5,"y":.22,"tam":170,"ini":.2,"fin":3}],
 "camara":{"zoom":[1.0,1.15]},"golpes":[{"t":.1,"fuerza":.08}]}
```

## Estructura de un short de 45 s (guía de 14 planos)
| # | Función | Plano | Duración | Cámara |
|---|---|---|---|---|
| 1 | Gancho | primer plano o detalle potente | 2-3 s | golpe de zoom al inicio |
| 2 | Contexto | general con fondo | 3 s | zoom in lento |
| 3-4 | Personaje y deseo | medio / entero | 3 s | paneo parallax |
| 5-6 | Problema | medio + detalle | 2-3 s | zoom, rotación leve |
| 7-9 | Escalada | planos cortos alternos | 2 s | latigazos, shake |
| 10 | Pausa antes del giro | plano quieto | 3 s | zoom muy lento |
| 11 | **Giro** | primer plano | 2-3 s | golpe + flash + `impacto` |
| 12-13 | Consecuencia | entero / medio | 3 s | zoom out |
| 14 | Remate + bucle | encuadre del primer plano | 3-4 s | rima con el inicio |
