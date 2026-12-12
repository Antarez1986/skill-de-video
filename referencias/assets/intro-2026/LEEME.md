# Recursos de la intro 2026 (hojas de sprites recortadas)
Cada PNG es un recurso independiente con transparencia real, recortado de las 9 hojas generadas.
Carpetas: ambiente, efectos, transiciones, sakura, kage, auras, identidad, interfaz, iconos.

## Iconos del dock del menú
`interfaz/icono_trofeo.webp` (Ranking), `interfaz/icono_medalla.webp` (Logros) e `interfaz/icono_pergamino.webp` (Historia) se dibujan en SVG
(fuentes en `assets/_originales/iconos-dock/`) y se regeneran con `python3 tools/generar-iconos-dock.py`. El botón de cada icono se decide por su etiqueta en `engine/ui/iconos-2026.js`.
