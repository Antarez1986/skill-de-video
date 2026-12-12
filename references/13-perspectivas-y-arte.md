# 13 · Perspectivas, planos y banco de arte ampliado

## 15 perspectivas listas (`data/perspectivas.json`)
| id | Tamaño | Uso |
|---|---|---|
| `general_lado` | general | viaje, persecución, avance lateral |
| `general_quieto` | general | abrir lugar, escala |
| `picado` | general | personaje pequeño: vulnerabilidad, problema grande |
| `inclinado` | general | plano torcido: tensión, algo no cuadra |
| `salto` | general | superar obstáculo |
| `duelo` | general | cara a cara (dos personajes, uno espejado) |
| `medio_frente` | medio | explicar, dudar |
| `medio_3_4` | medio | reflexión, descubrimiento |
| `espalda` | medio | mirar el peligro, entrar a un lugar |
| `persecucion_diagonal` | medio | carrera hacia la cámara, urgencia |
| `contrapicado` | medio | personaje enorme: poder, decisión |
| `victoria` | medio | cierre |
| `primer_plano` | primer | emoción, giro, gancho |
| `antagonista_cerca` | primer | rostro del villano |
| `detalle_objeto` | detalle | la pista / el dato / la cifra |

Las perspectivas con dirección (frente, espalda, 3/4, diagonal, salto) usan **`sakura_hd`** (24 animaciones: `correr_lado/frente/espalda/diag_*`, `3_4_*`, `victoria`, `kunai`…). Para `sakura`, `kage` o `mago_del_caos` se usa la versión `basico` (idle/run/jump). Añade perspectivas nuevas copiando una entrada del JSON.

## Arte nuevo en el banco (≈1 427 imágenes indexadas; 1 150 viajan en la skill)
Se añadió de nivel 9 (efectos, lanzadores, mira, proyectiles, bloques, pergaminos, decorado, destrucción), intro-2026 (auras, ambiente) y nivel 2 (vehículos, suelo). Búscalo igual que lo demás: `python3 scripts/buscar_referencias.py pergamino --cat objetos-items --hoja revision/refs.jpg`.
El resto del repo del juego (≈ 4 600 imágenes) se obtiene con `sincronizar_repo.py` en calidad original.

## Qué falta y cómo pedirlo (huecos del banco)
Sin arte propio todavía: **aulas/pizarra, computador, libros, números 3D grandes, caras de personaje con emociones, personajes secundarios (aprendices, maestro)**. Hasta tenerlos: (a) usa `texto` grande para números/palabras, (b) objetos genéricos del banco (pergaminos, cofres, cartel), (c) pide al usuario que añada PNG con fondo transparente en `assets_propios/assets/...` y refiérelos por ruta.
