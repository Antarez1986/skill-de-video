# -*- coding: utf-8 -*-
"""Registro de las capas del «nivel A» (producción profesional): palitos, luz, gráficos de paso.
Se importa desde render_short.py. Guía: references/28-nivel-a-direccion.md"""
from palitos import CAPAS as _P
from luz_escena import CAPAS as _L
from graficos_paso import CAPAS as _G
from mundo3d import CAPAS as _M
CAPAS = {**_P, **_L, **_G, **_M}

# Estilos de subtítulos listos: "subtitulos": {"preset": "viral"}  (se pueden sobrescribir claves sueltas)
PRESETS_SUBS = {
    'viral':   dict(estilo='pop', palabras_por_grupo=1, tam=138, color='#ffffff', color_activa='#ffffff', color_borde='#000000', borde=13, y=.87, enfasis_auto=False, mayusculas=True),
    'limpio':  dict(estilo='caja', palabras_por_grupo=3, tam=96, y=.80),
    'cine':    dict(estilo='clasico', palabras_por_grupo=5, tam=74, color='#ffffff', color_borde='#000000', borde=8, y=.86, mayusculas=False),
}
