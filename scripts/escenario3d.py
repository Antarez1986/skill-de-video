# -*- coding: utf-8 -*-
"""MOTOR 3D LIGERO (numpy, sin GPU): escenarios en 3D de verdad con cámara real, luces, sombras suaves, niebla, profundidad de campo y bloom.

  escenarios: aula · biblioteca · patio        luces: dia_calido · atardecer · noche_azul · tension · calma_dorada · misterio · eureka · tormenta · neutro
  render(escenario, cam, W, H, t, luz, enfoque, desenfoque)  →  (imagen PIL RGB, profundidad np)
  cam = {"pos":(x,y,z), "yaw":rad, "pitch":rad, "roll":rad, "fov":grados}      (yaw 0 mira hacia +z; pitch>0 mira arriba; roll = plano inclinado «dutch»)

Los personajes 2D se colocan como «carteles» en el mundo con `proyectar()` (escala y posición según la distancia).
Cada escenario define: sala (cuarto cerrado) o exterior, cajas (muebles, árboles, edificios), ventanas con sol, lámparas, puntos de interés y zona permitida de cámara.
"""
import math, os
import numpy as np
from PIL import Image, ImageFilter


def base_camara(yaw, pitch, roll):
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    fwd = np.array([sy * cp, sp, cy * cp]); der = np.cross([0, 1, 0], fwd); der /= np.linalg.norm(der); arr = np.cross(fwd, der)
    cr, sr = math.cos(roll), math.sin(roll)
    return der * cr + arr * sr, -der * sr + arr * cr, fwd


ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets_salon')
_IMG = {}


def _img(ruta):
    """Imagen (RGBA 0-1) de un cartel: ruta absoluta o relativa a assets_salon/. None si no se puede leer."""
    p = ruta if os.path.isabs(ruta) else os.path.join(ASSETS, ruta)
    if p not in _IMG:
        try: _IMG[p] = np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255.0
        except Exception: _IMG[p] = None
    return _IMG[p]


def _h(a): return (np.sin(a * 127.1 + 311.7) * 43758.5453) % 1.0
def _col(c): return np.array(c, np.float32)
def _z(n): return np.zeros((n, 3), np.float32)


# ───────────────────────── materiales (devuelven albedo 0-1 y emisión) ─────────────────────────
def m_piso_madera(x, y, z, col, E):
    tab = np.floor(x / .28); gr = _h(tab); c = (.69 + gr * .10 - .05)[:, None] * _col((1, .76, .5))
    c = c * (1 + .06 * np.sin(z * 6 + gr * 20))[:, None]; j = (np.abs((x / .28) % 1 - .5) > .47) | (np.abs((z / 1.4 + gr) % 1 - .5) > .497)
    return np.where(j[:, None], c * .6, c).astype(np.float32), _z(len(x))

def m_pared(x, y, z, col, E, zocalo=(.44, .66, .77), arriba=(.96, .89, .74)):
    c = np.where((y < .95)[:, None], _col(zocalo), _col(arriba)); c = np.where((np.abs(y - .95) < .035)[:, None], _col((.92, .96, .97)), c)
    return c.astype(np.float32), _z(len(x))

def m_color(x, y, z, col, E): return np.broadcast_to(col, (len(x), 3)).copy(), _z(len(x))

def m_madera(x, y, z, col, E):
    g = (.92 + .08 * np.sin(y * 40 + x * 7 + z * 5))[:, None]; return (np.broadcast_to(col, (len(x), 3)) * g).astype(np.float32), _z(len(x))

def m_libros(x, y, z, col, E):
    u = x + z; fila = np.floor(y / .30); b = _h(np.floor(u / .045) * 3.1 + fila * 7.7); c = np.stack([.35 + .6 * _h(b * 11), .25 + .55 * _h(b * 23), .25 + .6 * _h(b * 37)], axis=1)
    c = c * (.75 + .25 * _h(np.floor(u / .045) + 9))[:, None]; tabla = (np.abs((y / .30) % 1) < .07) | (np.abs((y / .30) % 1) > .93)
    return np.where(tabla[:, None], _col((.45, .30, .18)), c).astype(np.float32), _z(len(x))

def m_cesped(x, y, z, col, E):
    r = _h(np.floor(x * 5) * 1.7 + np.floor(z * 5) * 3.3); c = _col((.36, .66, .27)) * (.88 + .22 * r)[:, None]
    ban = (np.abs(((x + z * .6) / 2.2) % 1 - .5) < .25)[:, None]; c = np.where(ban, c * 1.06, c)
    cam = (np.abs(x) < 1.6) & (z < 12.0); c[cam] = _col((.78, .76, .72)) * (.94 + .06 * _h(np.floor(x * 2) + np.floor(z * 2)))[cam][:, None]
    junta = cam & ((np.abs(x % 1 - .5) > .485) | (np.abs(z % 1 - .5) > .485)); c[junta] = _col((.55, .53, .5)); return c.astype(np.float32), _z(len(x))

def m_fachada(x, y, z, col, E):
    c = np.broadcast_to(_col((.80, .42, .32)), (len(x), 3)).copy() * (.9 + .1 * _h(np.floor(x / .26) + np.floor(y / .12) * 5))[:, None]
    ladr = ((np.floor(y / .12) % 2) * .5 + x / .26) % 1; c[(np.abs(ladr - .5) > .47) | (np.abs((y / .12) % 1 - .5) > .46)] *= .75
    e = _z(len(x)); vx = (x + 20) % 2.6; vy = y % 2.2; v = (vx > .5) & (vx < 2.1) & (vy > .7) & (vy < 1.9) & (y > .5) & (y < 4.6)
    c[v] = _col((.62, .80, .95)); e[v] = _col((.45, .62, .80)) * 1.2; c[y > 4.7] = _col((.5, .3, .25)); return c, e

def m_hojas(x, y, z, col, E): return (np.broadcast_to(col, (len(x), 3)) * (.85 + .3 * _h(np.floor(x * 4) + np.floor(y * 4) * 3 + np.floor(z * 4) * 7))[:, None]).astype(np.float32), _z(len(x))

def m_valla(x, y, z, col, E):
    c = np.broadcast_to(_col((.93, .92, .88)), (len(x), 3)).copy(); c[np.abs((x + z) / .16 % 1 - .5) > .45] *= .6; return c, _z(len(x))

def m_pared_crema(x, y, z, col, E): return m_pared(x, y, z, col, E, zocalo=(.55, .38, .26), arriba=(.95, .86, .70))

def m_biblio_fondo(x, y, z, col, E):
    c, e = m_pared_crema(x, y, z, col, E); v = (np.abs(x) < 1.2) & (y > .9) & (y < 2.5); marco = (np.abs(x) < 1.3) & (y > .82) & (y < 2.58) & ~v
    c[marco] = _col((.45, .30, .18)); e[v] = _col((.72, .86, 1.0)) * 1.9; return c, e





# ───────────────────────── materiales nuevos: pisos, techo con paneles, paredes decoradas, metal, pantallas, tela ─────────────────────────
def m_techo(x, y, z, col, P):
    e = _z(len(x)); pan = np.zeros(len(x), bool)
    for (xa, xb, za, zb) in (P.get('paneles') if isinstance(P, dict) and P.get('paneles') else [(-1.3, 1.3, 1.0, 2.2), (-1.3, 1.3, 4.5, 5.7)]): pan |= (x > xa) & (x < xb) & (z > za) & (z < zb)
    e[pan] = 1.5; c = np.broadcast_to(_col((.93, .93, .90)), (len(x), 3)).copy(); c[(np.abs(x % .6 - .3) > .29) | (np.abs(z % .6 - .3) > .29)] *= .88
    return c, e

def m_piso_baldosa(x, y, z, col, P):
    par = ((np.floor(x / .4) + np.floor(z / .4)) % 2 == 0); base = np.where(par[:, None], _col((.70, .69, .64)), _col((.58, .62, .58)))
    junta = (np.abs(x / .4 % 1 - .5) > .485) | (np.abs(z / .4 % 1 - .5) > .485); base = np.where(junta[:, None], _col((.55, .55, .52)), base)
    return (base * (.96 + .04 * _h(np.floor(x / .4) * 3 + np.floor(z / .4) * 7))[:, None]).astype(np.float32), _z(len(x))

def m_piso_cemento(x, y, z, col, P):
    r = _h(np.floor(x * 3) * 1.3 + np.floor(z * 3) * 2.9); c = _col((.55, .56, .58)) * (.92 + .1 * r)[:, None]
    junta = (np.abs(x / 1.5 % 1 - .5) > .49) | (np.abs(z / 1.5 % 1 - .5) > .49); return np.where(junta[:, None], c * .6, c).astype(np.float32), _z(len(x))

def m_metal(x, y, z, col, P):
    g = (.85 + .15 * np.sin(y * 60))[:, None]; return (np.broadcast_to(col, (len(x), 3)) * g).astype(np.float32), _z(len(x))

def m_pantalla(x, y, z, col, P):
    e = np.broadcast_to(_col((.35, .62, .95)), (len(x), 3)).copy() * (.75 + .25 * np.sin(y * 90))[:, None] * 1.1
    return np.broadcast_to(_col((.08, .09, .12)), (len(x), 3)).copy(), e

def m_tela(x, y, z, col, P):
    g = (.9 + .1 * _h(np.floor(x * 20) + np.floor(z * 20) * 3))[:, None]; return (np.broadcast_to(col, (len(x), 3)) * g).astype(np.float32), _z(len(x))

def _cielo_vent(y, v0, v1):
    k = np.clip((y - v0) / max(.1, v1 - v0), 0, 1)[:, None]; return _col((.59, .80, 1.0)) * (1 - k * .35) + _col((.95, .97, 1.0)) * k * .15

def m_pared_deco(x, y, z, col, P):
    """Pared con zócalo y decorados (ventanas con persiana, pizarras, puertas, bandera, mapa, corcho, carteles, abecedario, reloj…). P['eje'] = 'z' o 'x' (coordenada horizontal de la pared)."""
    u = z if P['eje'] == 'z' else x; n = len(x)
    c = np.where((y < P.get('zocalo_h', .95))[:, None], _col(P['zocalo']), _col(P['arriba'])); c = np.where((np.abs(y - P.get('zocalo_h', .95)) < .035)[:, None], _col((.92, .96, .97)), c).astype(np.float32)
    c = c * (.97 + .03 * _h(np.floor(u * 6) * 1.1 + np.floor(y * 6) * 2.3))[:, None]; c[y < .08] = _col((.30, .27, .25)); e = _z(n)    # rodapié
    for d in P.get('deco', []):
        t = d['t']
        if t == 'circ':
            m = ((u - d['u']) ** 2 + (y - d['v']) ** 2) < d['r'] ** 2; c[m] = _col(d.get('col', (.98, .98, .98)))
            if d.get('manecillas'): c[m & ((np.abs(u - d['u']) < .012) & (y > d['v']) | (np.abs(y - d['v']) < .012) & (u > d['u']))] = _col((.1, .1, .1))
            continue
        a, b = d['u']; v0, v1 = d['v']; m = (u > a) & (u < b) & (y > v0) & (y < v1); fr = .06
        if t == 'rect': c[m] = _col(d['col']); e[m] = _col(d['col']) * d.get('emi', 0)
        elif t == 'cartel':
            c[(u > a - .03) & (u < b + .03) & (y > v0 - .03) & (y < v1 + .03)] = _col((.95, .95, .92)); c[m] = _col(d['col'])
            for k in range(3): c[m & (np.abs(y - (v0 + (v1 - v0) * (.25 + .25 * k))) < (v1 - v0) * .05) & (u > a + (b - a) * .12) & (u < b - (b - a) * .12)] = _col((.15, .15, .2))
        elif t == 'ventana':
            marco = (u > a - fr) & (u < b + fr) & (y > v0 - fr) & (y < v1 + fr); cruz = m & ((np.abs(u - (a + b) / 2) < .025) | (np.abs(y - (v0 + v1) / 2) < .022))
            c[marco] = _col((.97, .97, .95)); vid = m & ~cruz; e[vid] = (np.broadcast_to(_col((.59, .80, 1.0)), (n, 3)) * 1.9 * (1 - np.clip((y - v0) / 1.5, 0, 1)[:, None] * .35))[vid]; c[vid] = _col((.7, .85, 1.0))
            pers = d.get('persiana', 0)
            if pers > 0:
                lim = v1 - (v1 - v0) * pers; sl = vid & (y > lim); c[sl] = _col((.93, .90, .80)); e[sl] = 0; c[sl & (np.abs(y / .045 % 1 - .5) > .38)] *= .75
        elif t == 'imagen':          # cartel/mural con una imagen (PNG/JPG): se recorta para cubrir el rectángulo sin deformarla
            c[(u > a - .03) & (u < b + .03) & (y > v0 - .03) & (y < v1 + .03)] = _col((.96, .95, .90)); arr = _img(d['ruta'])
            if arr is None or not m.any(): c[m] = _col((.8, .8, .82))
            else:
                Ht, Wt = arr.shape[:2]; su = (u[m] - a) / (b - a); sv = (v1 - y[m]) / (v1 - v0); ra, ri = (b - a) / (v1 - v0), Wt / Ht
                if ra > ri: sv = .5 + (sv - .5) * (ri / ra)
                else: su = .5 + (su - .5) * (ra / ri)
                px = arr[np.clip((sv * (Ht - 1)).astype(int), 0, Ht - 1), np.clip((su * (Wt - 1)).astype(int), 0, Wt - 1)]; al = px[:, 3:4]; c[m] = px[:, :3] * al + c[m] * (1 - al)
        elif t == 'pizarra':
            ver = d.get('tipo', 'verde') == 'verde'; marco = (u > a - fr) & (u < b + fr) & (y > v0 - fr) & (y < v1 + fr); c[marco] = _col((.62, .42, .25) if ver else (.80, .80, .82))
            base = _col((.13, .31, .24)) if ver else _col((.96, .96, .95)); c[m] = base
            if ver: c[m] = base * (.9 + .1 * _h(np.floor(u * 40) + np.floor(y * 40) * 5))[m][:, None]
            bandeja = (u > a) & (u < b) & (y > v0 - fr) & (y < v0 - fr * .2); c[bandeja] = _col((.55, .55, .58))
            tex = P.get('tex')
            if tex is not None and m.any():
                Ht, Wt = tex.shape[:2]; iu = np.clip(((u[m] - a) / (b - a) * (Wt - 1)).astype(int), 0, Wt - 1); iv = np.clip(((v1 - y[m]) / (v1 - v0) * (Ht - 1)).astype(int), 0, Ht - 1)
                tx = tex[iv, iu]; al = tx[:, 3:4]; cc = c[m]; c[m] = cc * (1 - al) + tx[:, :3] * al
        elif t == 'puerta':
            c[(u > a - .05) & (u < b + .05) & (y < v1 + .05)] = _col((.45, .30, .20)); c[m] = _col(d.get('col', (.63, .43, .27))); c[m & (u > a + (b - a) * .25) & (u < b - (b - a) * .25) & (y > v0 + (v1 - v0) * .55) & (y < v1 - .1)] = _col((.7, .85, .95))
            c[(np.abs(u - (b - .12)) < .03) & (np.abs(y - 1.0) < .04)] = _col((.8, .8, .75))
        elif t == 'franjas':
            fr3 = np.clip(((y - v0) / (v1 - v0) * len(d['cols'])).astype(int), 0, len(d['cols']) - 1); cols = np.array(d['cols'], np.float32); c[m] = cols[::-1][fr3[m]] if d.get('invertir', True) else cols[fr3[m]]
        elif t == 'corcho':
            c[(u > a - .04) & (u < b + .04) & (y > v0 - .04) & (y < v1 + .04)] = _col((.55, .38, .2)); c[m] = _col((.78, .58, .36)) * (.9 + .15 * _h(np.floor(u * 50) * 1.7 + np.floor(y * 50) * 3.1))[m][:, None]
            for k, cc in enumerate(((.95, .5, .5), (.5, .8, .6), (.95, .85, .4), (.6, .7, .95), (.9, .65, .85))):
                uu = a + (b - a) * (.12 + .19 * k); c[(np.abs(u - uu) < (b - a) * .07) & (np.abs(y - (v0 + (v1 - v0) * (.35 + .25 * (k % 2)))) < (v1 - v0) * .2)] = _col(cc)
        elif t == 'abecedario':
            k = np.floor((u - a) / ((b - a) / 26)).astype(int); r = _h(k * 3.7)
            col3 = np.stack([.4 + .6 * _h(k * 11.0), .4 + .55 * _h(k * 23.0), .4 + .6 * _h(k * 41.0)], axis=1); c[m] = col3[m]; c[m & ((u - a) / ((b - a) / 26) % 1 < .08)] *= .6
        elif t == 'mapa':
            c[(u > a - .03) & (u < b + .03) & (y > v0 - .03) & (y < v1 + .03)] = _col((.9, .9, .85)); c[m] = _col((.55, .78, .95)); r = _h(np.floor(u * 9) * 1.9 + np.floor(y * 9) * 3.3); c[m & (r > .45) & (np.sin(u * 7 + y * 5) > -.3)] = _col((.45, .72, .4)); c[m & (r > .78)] = _col((.85, .8, .5))
        elif t == 'proyeccion':
            c[m] = _col((.97, .97, .97)); e[m] = _col((.4, .42, .5)) * d.get('emi', .1)
    return c, e

MATS = dict(piso_madera=m_piso_madera, techo=m_techo, pared=m_pared, color=m_color, madera=m_madera, libros=m_libros, cesped=m_cesped, fachada=m_fachada, hojas=m_hojas, valla=m_valla,
            pared_crema=m_pared_crema, biblio_fondo=m_biblio_fondo, piso_baldosa=m_piso_baldosa, piso_cemento=m_piso_cemento, metal=m_metal, pantalla=m_pantalla, tela=m_tela, pared_deco=m_pared_deco)


# ───────────────────────── escenarios ─────────────────────────
def _mesa(x, z, col, silla=True):
    b = [dict(c=(x, .70, z), s=(.9, .05, .6), mat='madera', col=col, sombra=False), dict(c=(x - .40, 0, z), s=(.05, .70, .5), mat='madera', col=tuple(np.array(col) * .8), sombra=True),
         dict(c=(x + .40, 0, z), s=(.05, .70, .5), mat='madera', col=tuple(np.array(col) * .8), sombra=True)]
    if silla: b += [dict(c=(x, .42, z - .62), s=(.42, .04, .42), mat='color', col=(.35, .45, .75), sombra=False), dict(c=(x, .46, z - .84), s=(.42, .42, .04), mat='color', col=(.35, .45, .75), sombra=False)]
    return b

def esc_biblioteca():
    cajas = []
    for k in range(4):
        cajas.append(dict(c=(-3.2, 0, 1.4 + k * 1.9), s=(.5, 2.7, 1.7), mat='libros', top='madera', col=(.5, .33, .2), sombra=True)); cajas.append(dict(c=(3.2, 0, 1.4 + k * 1.9), s=(.5, 2.7, 1.7), mat='libros', top='madera', col=(.5, .33, .2), sombra=True))
    cajas.append(dict(c=(0, .76, 4.5), s=(2.4, .06, 1.1), mat='madera', col=(.55, .36, .2), sombra=False))
    for sx in (-1.1, 1.1): cajas.append(dict(c=(sx, 0, 4.5), s=(.08, .76, .9), mat='madera', col=(.45, .3, .17), sombra=True))
    for sx in (-.8, 0, .8): cajas.append(dict(c=(sx, .44, 3.55), s=(.42, .04, .42), mat='color', col=(.62, .25, .25), sombra=False)); cajas.append(dict(c=(sx, .48, 3.3), s=(.42, .42, .04), mat='color', col=(.62, .25, .25), sombra=False))
    cajas.append(dict(c=(0, .82, 4.5), s=(.22, .2, .16), mat='color', col=(1, .8, .4), sombra=False, emi=1.4))
    return dict(nombre='biblioteca', sala=dict(x0=-3.5, x1=3.5, y0=0., y1=3.2, z0=0., z1=9.), planos=['pared_crema', 'pared_crema', 'piso_madera', 'techo', 'pared_crema', 'biblio_fondo'], cajas=cajas,
                ventanas=[], vent_y=(1, 2), lamparas=[(0, 2.9, 2.5), (0, 2.9, 6.5), (0, 1.0, 4.5)], puntos=dict(alumno=(.0, 1.0, 6.5), mesa=(0, .8, 4.5), estante=(-2.9, 1.5, 4.0), centro=(0, 1.2, 4.5), ventana=(0, 1.7, 8.9)),
                spots=dict(frente=(0, 0, 6.6), mesa=(1.5, 0, 2.4), pasillo=(0, 0, 1.6)), zona=dict(x=(-2.5, 2.5), y=(.25, 2.9), z=(.3, 7.5)), sol_dir=(0, .6, -.8), sin_sol=True)

def esc_patio():
    cajas = [dict(c=(0, 0, 17), s=(22, 5.0, 2.4), mat='fachada', sombra=True), dict(c=(-6, 0, 11.5), s=(10, .9, .08), mat='valla', sombra=True), dict(c=(8, 0, 11.5), s=(10, .9, .08), mat='valla', sombra=True)]
    for x, z, h in ((-5.2, 7.5, 2.4), (5.6, 8.8, 2.8), (-6.8, 13, 3.0), (4.2, 3.6, 2.2), (-4.4, 2.2, 2.0)):
        cajas += [dict(c=(x, 0, z), s=(.3, h * .55, .3), mat='madera', col=(.42, .28, .17), sombra=True), dict(c=(x, h * .5, z), s=(1.7, 1.5, 1.7), mat='hojas', col=(.22, .55, .24), sombra=True), dict(c=(x, h * .5 + 1.1, z), s=(1.1, 1.0, 1.1), mat='hojas', col=(.28, .62, .28), sombra=True)]
    for x, z in ((-2.6, 5.5), (2.6, 7.5)): cajas += [dict(c=(x, .42, z), s=(1.4, .06, .5), mat='madera', col=(.78, .52, .28), sombra=False), dict(c=(x, .0, z), s=(1.3, .42, .08), mat='madera', col=(.3, .3, .35), sombra=True), dict(c=(x, .45, z + .34), s=(1.4, .5, .05), mat='madera', col=(.78, .52, .28), sombra=False)]
    return dict(nombre='patio', sala=None, planos=[], cajas=cajas, ventanas=[], vent_y=(1, 2), lamparas=[], puntos=dict(alumno=(.0, 1.0, 5.0), edificio=(0, 2.2, 15.5), arbol=(-5.2, 1.5, 7.5), centro=(0, 1.0, 6.0), banca=(-2.6, .6, 5.5)),
                spots=dict(frente=(.2, 0, 4.5), camino=(0, 0, 3.0), banca=(-1.4, 0, 4.2)), zona=dict(x=(-5, 5), y=(.25, 4.0), z=(-3, 10.5)), sol_dir=(-.45, .78, .25), suelo='cesped')

ESCENARIOS = {'biblioteca': esc_biblioteca, 'patio': esc_patio}
try:
    from aulas3d import AULAS as _AULAS
    ESCENARIOS.update(_AULAS)
except ImportError:
    pass
_CACHE = {}
def escenario(nombre):
    if nombre not in _CACHE: _CACHE[nombre] = ESCENARIOS[nombre]()
    return _CACHE[nombre]

LUCES = {   # ambiente, lámparas (intensidad, color), sol (intensidad, color), niebla, tinte, cielo (cenit, horizonte), exposición
    'dia_calido':   dict(amb=.46, lamp=(.8, (1, .95, .85)), sol=(1.55, (1, .93, .80)), niebla=(.80, .85, .93), tinte=(1, .98, .94), cielo=((.35, .62, .95), (.80, .90, 1.0)), expo=1.0),
    'atardecer':    dict(amb=.32, lamp=(.9, (1, .8, .55)), sol=(1.5, (1, .62, .30)), niebla=(.95, .68, .55), tinte=(1.05, .92, .85), cielo=((.35, .30, .60), (1.0, .62, .35)), expo=1.0),
    'noche_azul':   dict(amb=.14, lamp=(1.7, (1, .78, .48)), sol=(0, (.4, .5, 1)), niebla=(.06, .08, .20), tinte=(.78, .86, 1.12), cielo=((.02, .03, .12), (.10, .14, .32)), expo=.95),
    'tension':      dict(amb=.18, lamp=(1.1, (1, .55, .45)), sol=(0, (1, .4, .3)), niebla=(.20, .06, .08), tinte=(1.08, .85, .85), cielo=((.15, .04, .06), (.45, .12, .12)), expo=.95),
    'calma_dorada': dict(amb=.50, lamp=(.9, (1, .9, .7)), sol=(1.3, (1, .85, .6)), niebla=(.95, .86, .70), tinte=(1.04, .98, .88), cielo=((.55, .65, .90), (1.0, .88, .62)), expo=1.02),
    'misterio':     dict(amb=.20, lamp=(1.3, (.75, .6, 1)), sol=(.4, (.6, .5, 1)), niebla=(.14, .08, .28), tinte=(.9, .85, 1.12), cielo=((.08, .04, .20), (.22, .14, .45)), expo=.95),
    'eureka':       dict(amb=.42, lamp=(1.0, (1, .96, .75)), sol=(1.25, (1, .93, .68)), niebla=(.97, .92, .75), tinte=(1.05, 1.0, .88), cielo=((.55, .75, 1.0), (1.0, .95, .75)), expo=.98),
    'tormenta':     dict(amb=.30, lamp=(.8, (.9, .95, 1)), sol=(.35, (.7, .8, .9)), niebla=(.35, .40, .46), tinte=(.88, .93, 1.0), cielo=((.22, .26, .32), (.52, .57, .62)), expo=.95),
    'neutro':       dict(amb=.5, lamp=(.7, (1, 1, 1)), sol=(1.2, (1, 1, 1)), niebla=(.8, .85, .92), tinte=(1, 1, 1), cielo=((.45, .65, .95), (.85, .9, 1)), expo=1.0),
}


# ───────────────────────── geometría y render ─────────────────────────
def proyectar(cam, p, W, H):
    """Punto del mundo → (x_px, y_px, profundidad, focal_px). None si queda detrás de la cámara."""
    o = np.array(cam['pos'], np.float32); der, arr, fwd = base_camara(cam.get('yaw', 0), cam.get('pitch', 0), cam.get('roll', 0))
    v = np.array(p, np.float32) - o; zc = float(v @ fwd)
    if zc < .2: return None
    f = (W / 2) / math.tan(math.radians(cam.get('fov', 60)) / 2)
    return W / 2 + float(v @ der) / zc * f, H / 2 - float(v @ arr) / zc * f, zc, f


def _rect(cam, lo, hi, W, H):
    xs, ys = [], []; det = 0
    for ix in (lo[0], hi[0]):
        for iy in (lo[1], hi[1]):
            for iz in (lo[2], hi[2]):
                p = proyectar(cam, (ix, iy, iz), W, H)
                if p is None: det += 1
                else: xs.append(p[0]); ys.append(p[1])
    if det == 8: return 0, 0, 0, 0                       # la caja entera queda detrás de la cámara
    if det: return 0, H, 0, W                            # parte detrás: hay que mirar toda la pantalla
    return max(0, int(min(ys)) - 2), min(H, int(max(ys)) + 3), max(0, int(min(xs)) - 2), min(W, int(max(xs)) + 3)


def render(nombre, cam, W=432, H=768, t=0.0, luz='dia_calido', enfoque=None, desenfoque=.6, ambiente_extra=0.0, tex_pizarra=None):
    E = escenario(nombre); LZ = LUCES.get(luz, LUCES['dia_calido']) if isinstance(luz, str) else luz
    o = np.array(cam['pos'], np.float32); der, arr, fwd = base_camara(cam.get('yaw', 0), cam.get('pitch', 0), cam.get('roll', 0))
    th = math.tan(math.radians(cam.get('fov', 60)) / 2)
    u = ((np.arange(W) + .5) / W * 2 - 1) * th; v = (1 - (np.arange(H) + .5) / H * 2) * th * (H / W)
    d = (fwd + der * u[None, :, None] + arr * v[:, None, None]).astype(np.float32); d /= np.linalg.norm(d, axis=2, keepdims=True)
    tb = np.full((H, W), 1e9, np.float32); sid = np.zeros((H, W), np.int16); na = np.zeros((H, W), np.int8); ns = np.zeros((H, W), np.float32)
    S = E['sala']
    planos = [(0, S['x0'], 1), (0, S['x1'], -1), (1, S['y0'], 1), (1, S['y1'], -1), (2, S['z0'], 1), (2, S['z1'], -1)] if S else [(1, 0.0, 1)]
    for k, (ax, c, sg) in enumerate(planos, 1):
        da = d[..., ax]; ok = np.abs(da) > 1e-5; tt = np.where(ok, (c - o[ax]) / np.where(ok, da, 1), 1e9); m = (tt > 1e-3) & (tt < tb)
        tb = np.where(m, tt, tb); sid = np.where(m, k, sid); na = np.where(m, ax, na); ns = np.where(m, sg, ns)
    for bi, b in enumerate(E['cajas']):
        cx, cy, cz = b['c']; sx, sy, sz = b['s']; lo = np.array([cx - sx / 2, cy, cz - sz / 2], np.float32); hi = np.array([cx + sx / 2, cy + sy, cz + sz / 2], np.float32)
        y0, y1, x0, x1 = _rect(cam, lo, hi, W, H)
        if y1 <= y0 or x1 <= x0: continue
        ds = d[y0:y1, x0:x1]; inv = 1.0 / np.where(np.abs(ds) > 1e-6, ds, 1e-6); t1 = (lo - o) * inv; t2 = (hi - o) * inv
        tmin = np.minimum(t1, t2); tmax = np.maximum(t1, t2); tn = tmin.max(2); tf = tmax.min(2); eje = tmin.argmax(2)
        sub = tb[y0:y1, x0:x1]; m = (tf >= np.maximum(tn, 1e-3)) & (tn > 1e-3) & (tn < sub)
        if not m.any(): continue
        sg = -np.sign(np.take_along_axis(ds, eje[..., None], 2)[..., 0]); top = (eje == 1) & (sg > 0); sidv = (100 + bi * 2 + top.astype(np.int16)).astype(np.int16)
        tb[y0:y1, x0:x1] = np.where(m, tn, sub); sid[y0:y1, x0:x1] = np.where(m, sidv, sid[y0:y1, x0:x1]); na[y0:y1, x0:x1] = np.where(m, eje, na[y0:y1, x0:x1]); ns[y0:y1, x0:x1] = np.where(m, sg, ns[y0:y1, x0:x1])
    hit = tb < 1e8; N = H * W; hid = np.flatnonzero(hit.ravel()); sidf = sid.ravel()[hid]; tbf = tb.ravel()[hid]
    P = o[None, :] + d.reshape(N, 3)[hid] * tbf[:, None]; X, Y, Z = P[:, 0], P[:, 1], P[:, 2]
    nrm = np.zeros((len(hid), 3), np.float32); nrm[np.arange(len(hid)), na.ravel()[hid]] = ns.ravel()[hid]
    alb = np.zeros((len(hid), 3), np.float32); emi = np.zeros((len(hid), 3), np.float32); ctx = dict(ventanas=E['ventanas'], vent_y=E['vent_y'])
    for s in np.unique(sidf):
        idx = np.flatnonzero(sidf == s)
        if s < 100:
            ent = E['planos'][s - 1] if S else E.get('suelo', 'cesped'); col = _col((1, 1, 1)); b = None
            if isinstance(ent, dict):
                mat = ent['m']; ctx_s = dict(ent, tex=tex_pizarra if (tex_pizarra is not None and E.get('pizarra', {}).get('plano') == s - 1) else None)
            else: mat = ent; ctx_s = ctx
        else:
            ctx_s = ctx
            b = E['cajas'][(s - 100) // 2]; es_top = (s - 100) % 2 == 1; mat = b.get('top', b['mat']) if es_top else b['mat']; col = _col(b.get('col', (.8, .8, .8)))
        a, e = MATS[mat](X[idx], Y[idx], Z[idx], col, ctx_s); alb[idx] = a; emi[idx] = e
        if b is not None and b.get('emi'): emi[idx] = alb[idx] * b['emi']
    # ── iluminación ──
    luzv = np.full((len(hid), 3), LZ['amb'] + ambiente_extra, np.float32)
    li, lc = LZ['lamp']; lc = _col(lc); li = li * min(1.0, 4.0 / max(1, len(E['lamparas'])))      # muchas lámparas: cada una aporta menos (no se quema el salón)
    for lx, ly, lz in E['lamparas']:
        L = np.stack([lx - X, ly - Y, lz - Z], axis=1); r2 = (L ** 2).sum(1); L /= np.sqrt(r2)[:, None]
        luzv += (li * np.clip((nrm * L).sum(1), 0, 1) / (1 + .1 * r2))[:, None] * lc[None, :]
    si, sc = LZ['sol']; si = si * E.get('sol_k', 1.0); sol = np.array(E['sol_dir'], np.float32); sol /= np.linalg.norm(sol); ndl = np.clip((nrm * sol[None, :]).sum(1), 0, 1)
    vr = []
    suelo = (np.abs(Y) < 1e-3) & (nrm[:, 1] > .5)
    if suelo.any():     # oclusión ambiental de contacto (aterriza los muebles); la sombra del sol se calcula abajo
        ao = np.ones(len(hid), np.float32)
        for b in E['cajas']:
            if not b.get('sombra'): continue
            cx, cy, cz = b['c']; sx, sy, sz = b['s']
            fx = np.maximum(np.maximum(cx - sx / 2 - X, X - cx - sx / 2), 0); fz = np.maximum(np.maximum(cz - sz / 2 - Z, Z - cz - sz / 2), 0)
            ao = np.minimum(ao, 1 - .38 * np.exp(-np.sqrt(fx ** 2 + fz ** 2) / .3) * suelo)
        luzv *= ao[:, None]
    if si > 0 and not E.get('sin_sol'):
        pasa = np.ones(len(hid), bool); vr = []
        if S:
            p0 = E['planos'][0]
            if isinstance(p0, dict): vr = [(d['u'][0], d['u'][1], d['v'][0], d['v'][1]) for d in p0.get('deco', []) if d['t'] == 'ventana']
            elif E['ventanas']: vr = [(a_, b_, E['vent_y'][0], E['vent_y'][1]) for a_, b_ in E['ventanas']]
        if S and vr:
            s_t = (S['x0'] - X) / sol[0]; hz = Z + sol[2] * s_t; hy = Y + sol[1] * s_t; pasa = np.zeros(len(hid), bool)
            for z0, z1, y0_, y1_ in vr: pasa |= (hz > z0) & (hz < z1) & (hy > y0_) & (hy < y1_)
            pasa &= (s_t > 0) & (X > S['x0'] + .05)
        sombra = np.zeros(len(hid), np.float32)
        if suelo.any():
            for b in E['cajas']:
                if not b.get('sombra'): continue
                cx, cy, cz = b['c']; sx, sy, sz = b['s']; h = cy + sy; dx = -sol[0] / sol[1] * h; dz = -sol[2] / sol[1] * h
                xa, xb = cx - sx / 2 + min(0, dx), cx + sx / 2 + max(0, dx); za, zb = cz - sz / 2 + min(0, dz), cz + sz / 2 + max(0, dz)
                dist = np.sqrt(np.maximum(np.maximum(xa - X, X - xb), 0) ** 2 + np.maximum(np.maximum(za - Z, Z - zb), 0) ** 2)
                sombra = np.maximum(sombra, np.clip(1 - dist / .22, 0, 1) * suelo)
        luzv += (ndl * pasa * (1 - sombra) * si)[:, None] * _col(sc)[None, :]
    col = alb * luzv * _col(LZ['tinte'])[None, :] + emi
    f = 1 - np.exp(-tbf * (.022 if S else .012)); nb = _col(LZ['niebla']); col = col * (1 - f[:, None]) + nb[None, :] * f[:, None]
    img = np.zeros((N, 3), np.float32); cen, hor = _col(LZ['cielo'][0]), _col(LZ['cielo'][1]); nohit = np.flatnonzero(~hit.ravel())
    if len(nohit):     # cielo con disco de sol para los rayos que no chocan (exterior)
        dd = d.reshape(N, 3)[nohit]; k = (np.clip(dd[:, 1], 0, 1) ** .6)[:, None]; cs = hor[None, :] * (1 - k) + cen[None, :] * k
        glow = np.clip((dd * sol[None, :]).sum(1), 0, 1) ** 120 * 2.5; img[nohit] = cs + (glow[:, None] * _col(sc)[None, :] if si > 0 else 0)
    img[hid] = col; img = img.reshape(H, W, 3) * LZ['expo']; pr = np.where(hit, tb, 60.0).astype(np.float32)
    if S and vr and si > 0 and not E.get('sin_sol') and cam.get('rayos', 1.0) > 0:      # rayos de luz volumétricos: la luz «se ve» entrar por las ventanas
        ps = [proyectar(cam, (S['x0'], (v[2] + v[3]) / 2, (v[0] + v[1]) / 2), W, H) for v in vr]; ps = [p for p in ps if p]
        if ps:
            lx = sum(p[0] for p in ps) / len(ps); ly = sum(p[1] for p in ps) / len(ps); masc = np.clip(img.max(axis=2) - 1.3, 0, 1)[..., None] * img
            base = Image.fromarray((np.clip(masc, 0, 1) * 255).astype(np.uint8)); acum = np.zeros((H, W, 3), np.float32); dec = 1.0
            for k in range(1, 9):
                sc = 1 + k * .045; sh = Image.fromarray(np.asarray(base)).transform((W, H), Image.AFFINE, (1 / sc, 0, lx - lx / sc, 0, 1 / sc, ly - ly / sc), Image.BILINEAR)
                acum += np.asarray(sh, np.float32) / 255 * dec; dec *= .80
            img = img + acum * .16 * si
    br = np.clip(img.max(axis=2) - 1.25, 0, 1)[..., None] * img                       # brillo solo en lo MUY luminoso (ventanas, lámparas)
    bloom = np.asarray(Image.fromarray((np.clip(br, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 40)), np.float32) / 255
    img = 1 - np.exp(-1.25 * img)                                                       # mapeo de tonos suave: no se «quema» el blanco
    im = Image.fromarray((np.clip(img + bloom * .55, 0, 1) * 255).astype(np.uint8))
    if enfoque:
        r = np.clip(np.abs(pr - enfoque) / (pr + .5) * 2.2 * desenfoque, 0, 1); a0 = np.asarray(im, np.float32)
        b1 = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 170)), np.float32); b2 = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 70)), np.float32)
        w2 = np.clip((r - .5) * 2, 0, 1)[..., None]; w1 = np.clip(r * 2, 0, 1)[..., None] * (1 - w2); im = Image.fromarray(np.clip(a0 * (1 - w1 - w2) + b1 * w1 + b2 * w2, 0, 255).astype(np.uint8))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vg = 1 - .32 * (((xx / W - .5) * 2) ** 2 + ((yy / H - .5) * 2) ** 2) ** 1.1
    return Image.fromarray(np.clip(np.asarray(im, np.float32) * vg[..., None], 0, 255).astype(np.uint8)), pr


def coc(prof_m, enfoque, desenfoque=.6):
    """Círculo de confusión 0..1 para un objeto a prof_m metros (también se usa para desenfocar al personaje)."""
    if not enfoque: return 0.0
    return float(np.clip(abs(prof_m - enfoque) / (prof_m + .5) * 2.2 * desenfoque, 0, 1))
