# -*- coding: utf-8 -*-
"""Personaje de PALITOS dibujado con código (sin imágenes): poses, expresiones, utilería, accesorios, caminata y boca que habla.

Capa del storyboard (se registra desde nivel_a.py):
  {"tipo":"palitos","x":.5,"y":.97,"altura":.42,"pose":"señalar","expresion":"feliz",
   "camisa":"#3fc1ff","props":["lapiz"],"accesorios":["gafas","birrete"],"capa":"#c0392b",
   "mira":"der","habla":true,
   "secuencia":[{"t":0,"pose":"saludar","expresion":"feliz"},{"t":1.6,"pose":"pensar","expresion":"pensando"}],
   "entrada":{"tipo":"pop","t":.1,"dur":.4}}

Poses:       neutral · saludar · señalar · pensar · celebrar · explicar · sorpresa · cruzado · derrotado · caminar · senalar_arriba
Expresiones: neutral · feliz · triste · enojado · sorpresa · pensando · orgulloso · cansado · guiño · risa
Props (mano derecha): lapiz · lupa · libro · regla · puntero · bombilla · calculadora · cinta_metrica · tiza
Accesorios:  gafas · birrete · banda · gorro_pico · mochila · bigote
`habla: true` abre y cierra la boca mientras suena una palabra del guion (sincronía simple con la voz).
"""
import math
from PIL import Image, ImageDraw, ImageOps
from edicion_pro import _hex, anim_capa, componer, _activo

SS = 2            # supermuestreo (bordes suaves)
ALTO_U = 104.0    # alto de la figura en «unidades» (cabeza arriba = -99, pies = 0)
NEGRO = (26, 26, 34)
BLANCO = (252, 252, 250)
PIEL = BLANCO

# ángulos en grados medidos desde «hacia abajo»; + = hacia la derecha de la pantalla
POSES = {
    'neutral':   dict(bi=(-9, -4), bd=(9, 4), pi=(-5, -3), pd=(5, 3), incl=0, cab=0, dy=0),
    'saludar':   dict(bi=(-9, -4), bd=(150, 172), pi=(-5, -3), pd=(5, 3), incl=0, cab=4, dy=0),
    'señalar':   dict(bi=(-42, 38), bd=(104, 118), pi=(-6, -3), pd=(6, 3), incl=-3, cab=-3, dy=0),
    'senalar_arriba': dict(bi=(-42, 38), bd=(142, 158), pi=(-6, -3), pd=(6, 3), incl=-4, cab=-6, dy=0),
    'pensar':    dict(bi=(-26, 70), bd=(48, 156), pi=(-5, -3), pd=(6, 3), incl=2, cab=6, dy=0),
    'celebrar':  dict(bi=(-148, -166), bd=(148, 166), pi=(-9, -6), pd=(9, 6), incl=0, cab=0, dy=-4),
    'explicar':  dict(bi=(-62, -80), bd=(62, 80), pi=(-5, -3), pd=(5, 3), incl=0, cab=2, dy=0),
    'sorpresa':  dict(bi=(-104, -126), bd=(104, 126), pi=(-8, -4), pd=(8, 4), incl=-6, cab=-4, dy=-1),
    'cruzado':   dict(bi=(-8, 108), bd=(8, -108), pi=(-5, -3), pd=(5, 3), incl=0, cab=-3, dy=0),
    'derrotado': dict(bi=(-4, -2), bd=(4, 2), pi=(-4, -2), pd=(4, 2), incl=9, cab=14, dy=1.5),
    'caminar':   dict(bi=(-9, -4), bd=(9, 4), pi=(-5, -3), pd=(5, 3), incl=2, cab=0, dy=0),
}

EXPR = {   # ojos: lid (0 abierto … 1 cerrado), r (tamaño), forma · ceja: (alto, inclinación interior) · boca
    'neutral':   dict(lid=0.0, r=1.0, ceja=(0, 0), boca='linea'),
    'feliz':     dict(lid=0.0, r=1.0, ceja=(1.5, -1), boca='grande', ojos='arco'),
    'risa':      dict(lid=0.0, r=1.0, ceja=(2, -1), boca='risa', ojos='arco'),
    'triste':    dict(lid=0.18, r=1.0, ceja=(0, 3.2), boca='triste'),
    'enojado':   dict(lid=0.28, r=1.0, ceja=(-1, -4), boca='triste_corta'),
    'sorpresa':  dict(lid=0.0, r=1.28, ceja=(4, 0), boca='o'),
    'pensando':  dict(lid=0.05, r=1.0, ceja=(2, 0), boca='ladeada', ceja_der=3.5, mira_fija=(.45, -.5)),
    'orgulloso': dict(lid=0.46, r=1.0, ceja=(.5, 0), boca='ladeada'),
    'cansado':   dict(lid=0.52, r=1.0, ceja=(-.5, 1.5), boca='linea', bolsas=True),
    'guiño':     dict(lid=0.0, r=1.0, ceja=(1, 0), boca='sonrisa', guino=True),
}


def _lerp(a, b, u): return a + (b - a) * u


def _suave(u):
    u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def _punto(p, L, ang):
    r = math.radians(ang); return (p[0] + L * math.sin(r), p[1] + L * math.cos(r))


def _rot(p, c, deg):
    r = math.radians(deg); dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * math.cos(r) - dy * math.sin(r), c[1] + dx * math.sin(r) + dy * math.cos(r))


def _aplanar(pose):
    r = {}
    for k in ('bi', 'bd', 'pi', 'pd'):
        r[k + '_u'], r[k + '_f'] = pose[k]
    for k in ('incl', 'cab', 'dy'): r[k] = pose[k]
    return r


def pose_en(c, t):
    """Parámetros de pose en el instante t (mezcla suave entre fotogramas clave de c['secuencia'])."""
    seq = c.get('secuencia') or [{'t': 0, 'pose': c.get('pose', 'neutral'), 'expresion': c.get('expresion', 'neutral')}]
    seq = sorted(seq, key=lambda k: k.get('t', 0))
    i = 0
    for j, k in enumerate(seq):
        if t >= k.get('t', 0): i = j
    act = seq[i]; ant = seq[i - 1] if i > 0 else act
    pa = _aplanar(POSES.get(ant.get('pose', 'neutral'), POSES['neutral']))
    pb = _aplanar(POSES.get(act.get('pose', 'neutral'), POSES['neutral']))
    u = _suave((t - act.get('t', 0)) / .38) if i > 0 else 1.0
    p = {k: _lerp(pa[k], pb[k], u) for k in pb}
    return p, act.get('pose', 'neutral'), act.get('expresion', c.get('expresion', 'neutral'))


# ───────────────────────── dibujo ─────────────────────────
class _Lienzo:
    def __init__(self, ancho, alto, k, cx, y0):
        self.im = Image.new('RGBA', (ancho, alto), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
        self.k = k * SS; self.cx = cx; self.y0 = y0

    def P(self, p): return (self.cx + p[0] * self.k, self.y0 + p[1] * self.k)

    def linea(self, pts, w, col=NEGRO):
        q = [self.P(p) for p in pts]; ww = max(1, int(w * self.k))
        self.d.line(q, fill=col + (255,), width=ww, joint='curve')
        for x, y in (q[0], q[-1]): self.d.ellipse((x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2), fill=col + (255,))

    def circ(self, c, r, fill=BLANCO, borde=NEGRO, bw=1.6):
        x, y = self.P(c); rr = r * self.k
        self.d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(fill + (255,)) if fill else None, outline=(borde + (255,)) if borde else None, width=max(1, int(bw * self.k)))

    def elip(self, c, rx, ry, fill, borde=None, bw=1.4):
        x, y = self.P(c)
        self.d.ellipse((x - rx * self.k, y - ry * self.k, x + rx * self.k, y + ry * self.k), fill=(fill + (255,)) if fill else None,
                       outline=(borde + (255,)) if borde else None, width=max(1, int(bw * self.k)))

    def poli(self, pts, fill, borde=NEGRO, bw=1.6):
        q = [self.P(p) for p in pts]
        self.d.polygon(q, fill=fill + (255,))
        if borde: self.d.line(q + [q[0]], fill=borde + (255,), width=max(1, int(bw * self.k)), joint='curve')

    def rect(self, a, b, fill, borde=NEGRO, bw=1.4, r=1.2):
        x0, y0 = self.P(a); x1, y1 = self.P(b)
        self.d.rounded_rectangle((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), radius=max(1, int(r * self.k)),
                                 fill=fill + (255,), outline=(borde + (255,)) if borde else None, width=max(1, int(bw * self.k)))

    def arco(self, c, rx, ry, a0, a1, w=1.6, col=NEGRO):
        x, y = self.P(c)
        self.d.arc((x - rx * self.k, y - ry * self.k, x + rx * self.k, y + ry * self.k), a0, a1, fill=col + (255,), width=max(1, int(w * self.k)))


def _cara(Lz, hc, ex, tilt, habla_abierta, mira, expr, t, parpadeo):
    """Dibuja ojos, cejas y boca en la cabeza de centro hc (unidades)."""
    e = EXPR.get(expr, EXPR['neutral']); lid = 1.0 if parpadeo else e['lid']
    r = 4.3 * e['r']; mx, my = mira if not e.get('mira_fija') else e['mira_fija']
    for s in (-1, 1):
        cx = hc[0] + s * 7.2; cy = hc[1] - 1.5
        c = _rot((cx, cy), hc, tilt)
        if e.get('guino') and s == -1:
            Lz.linea([(c[0] - 3.2, c[1]), (c[0] + 3.2, c[1] - .6)], 1.5); continue
        if e.get('ojos') == 'arco' and not parpadeo:
            Lz.arco((c[0], c[1] + 1.2), 3.6, 3.2, 200, 340, 1.8); continue
        Lz.circ(c, r, fill=BLANCO, bw=1.5)
        Lz.circ((c[0] + mx * 1.7, c[1] + my * 1.7), r * .46, fill=NEGRO, borde=None)
        if lid > .02:
            ly = c[1] - r + 2 * r * lid
            Lz.d.polygon([Lz.P((c[0] - r - .8, c[1] - r - 1.5)), Lz.P((c[0] + r + .8, c[1] - r - 1.5)),
                          Lz.P((c[0] + r + .8, ly)), Lz.P((c[0] - r - .8, ly))], fill=PIEL + (255,))
            Lz.linea([(c[0] - r - .4, ly), (c[0] + r + .4, ly)], 1.5)
        if e.get('bolsas'): Lz.arco((c[0], c[1] + r * .9), r * .85, 1.6, 20, 160, 1.0)
        # cejas (inc > 0: extremo interior hacia arriba = triste; inc < 0: hacia abajo = enojado)
        alto, inc = e['ceja']
        ya = c[1] - r - 3.0 - alto - (e.get('ceja_der', 0) if s == 1 else 0)
        ext, inte = c[0] + s * 3.6, c[0] - s * 3.6
        Lz.linea([_rot((ext, ya + inc * .5), hc, tilt), _rot((inte, ya - inc * .5), hc, tilt)], 1.5)
    m = (hc[0], hc[1] + 9.5); b = e['boca']
    if habla_abierta and b in ('linea', 'sonrisa', 'ladeada', 'grande'): b = 'hablando'
    def R(p): return _rot(p, hc, tilt)
    if b == 'linea': Lz.linea([R((m[0] - 3.6, m[1])), R((m[0] + 3.6, m[1]))], 1.6)
    elif b == 'sonrisa': Lz.arco(R((m[0], m[1] - 3)), 5.2, 4.2, 25, 155, 1.7)
    elif b == 'grande':
        x, y = Lz.P(R((m[0], m[1] - .5))); rr = 5.4 * Lz.k
        Lz.d.pieslice((x - rr, y - rr * .9, x + rr, y + rr * 1.1), 0, 180, fill=(120, 30, 40, 255), outline=NEGRO + (255,), width=max(1, int(1.5 * Lz.k)))
    elif b == 'risa':
        x, y = Lz.P(R((m[0], m[1] - .5))); rr = 6.4 * Lz.k
        Lz.d.pieslice((x - rr, y - rr, x + rr, y + rr * 1.2), 0, 180, fill=(120, 30, 40, 255), outline=NEGRO + (255,), width=max(1, int(1.6 * Lz.k)))
    elif b == 'triste': Lz.arco(R((m[0], m[1] + 4.2)), 5, 4, 205, 335, 1.7)
    elif b == 'triste_corta': Lz.arco(R((m[0], m[1] + 3)), 3.6, 2.6, 205, 335, 1.7)
    elif b == 'o': Lz.elip(R((m[0], m[1] + .6)), 2.6, 3.4, (120, 30, 40), NEGRO, 1.5)
    elif b == 'ladeada': Lz.linea([R((m[0] - 3.4, m[1] + .8)), R((m[0] + 1, m[1] + .4)), R((m[0] + 4.2, m[1] - 1.6))], 1.6)
    elif b == 'hablando':
        ab = .5 + .5 * math.sin(t * 22)
        Lz.elip(R((m[0], m[1] + .4)), 3.2, 1.0 + 3.0 * ab, (120, 30, 40), NEGRO, 1.4)


def _prop(Lz, nombre, mano, ang_f, t):
    d = (math.sin(math.radians(ang_f)), math.cos(math.radians(ang_f))); x, y = mano
    def en(s): return (x + d[0] * s, y + d[1] * s)
    if nombre == 'lapiz':
        a, b = en(-4), en(15); Lz.linea([a, b], 2.6, (240, 190, 40)); Lz.linea([b, en(18.5)], 2.2, (240, 200, 160)); Lz.circ(en(-4.6), 1.4, fill=(240, 120, 150), borde=None)
    elif nombre == 'puntero':
        Lz.linea([en(-6), en(34)], 1.5, (170, 120, 60)); Lz.circ(en(34), 1.2, fill=(255, 80, 80), borde=None)
    elif nombre == 'lupa':
        Lz.linea([en(-4), en(10)], 2.2, (140, 90, 50)); c = en(18); Lz.circ(c, 8, fill=(200, 235, 255), bw=1.8)
        Lz.arco((c[0] - 1.5, c[1] - 1.5), 4.6, 4.6, 200, 260, 1.2, (255, 255, 255))
    elif nombre == 'libro':
        Lz.rect((x - 9, y - 18), (x + 9, y + 3), (60, 90, 170), bw=1.4); Lz.rect((x - 7.5, y - 16.5), (x + 7.5, y + 1.5), (255, 245, 220), bw=.8, r=.6)
        Lz.linea([(x, y - 16.5), (x, y + 1.5)], .8)
    elif nombre == 'regla':
        a, b = en(-6), en(30); Lz.linea([a, b], 3.2, (250, 205, 80))
        for i in range(8): Lz.linea([en(-2 + i * 4), (en(-2 + i * 4)[0] - d[1] * 1.2, en(-2 + i * 4)[1] + d[0] * 1.2)], .5)
    elif nombre == 'bombilla':
        c = (x, y - 14); Lz.circ(c, 7.5, fill=(255, 230, 90), bw=1.6); Lz.rect((c[0] - 3.2, c[1] + 6.6), (c[0] + 3.2, c[1] + 10.8), (170, 170, 180), bw=1.0, r=.6)
        for a in range(-60, 61, 40):
            u = math.radians(a - 90 + 90); Lz.linea([(c[0] + 10.5 * math.sin(math.radians(a)), c[1] - 10.5 * math.cos(math.radians(a))), (c[0] + 14 * math.sin(math.radians(a)), c[1] - 14 * math.cos(math.radians(a)))], 1.1, (255, 200, 60))
    elif nombre == 'calculadora':
        Lz.rect((x - 7, y - 16), (x + 7, y + 3), (60, 64, 80), bw=1.2); Lz.rect((x - 5.5, y - 14.5), (x + 5.5, y - 9.5), (170, 235, 200), bw=.6, r=.5)
        for i in range(3):
            for j in range(3): Lz.circ((x - 3.6 + i * 3.6, y - 6 + j * 3), 1.1, fill=(230, 230, 240), borde=None)
    elif nombre == 'cinta_metrica':
        Lz.circ((x, y - 6), 6.5, fill=(250, 210, 60), bw=1.6); Lz.circ((x, y - 6), 2.4, fill=BLANCO, bw=1.0)
        Lz.linea([(x + 6.5, y - 6), (x + 26, y - 3 + 2 * math.sin(t * 3))], 1.8, (250, 210, 60))
    elif nombre == 'tiza':
        Lz.linea([en(-3), en(8)], 2.4, (245, 245, 250))


def _accesorio(Lz, nombre, hc, tilt, col):
    def R(p): return _rot(p, hc, tilt)
    if nombre == 'gafas':
        for s in (-1, 1): Lz.circ(R((hc[0] + s * 7.2, hc[1] - 1.5)), 6.2, fill=None, bw=1.5)
        Lz.linea([R((hc[0] - 1, hc[1] - 1.5)), R((hc[0] + 1, hc[1] - 1.5))], 1.4)
    elif nombre == 'birrete':
        Lz.poli([R((hc[0] - 22, hc[1] - 17)), R((hc[0], hc[1] - 24)), R((hc[0] + 22, hc[1] - 17)), R((hc[0], hc[1] - 10))], (30, 30, 44), bw=1.4)
        Lz.rect(R((hc[0] - 12, hc[1] - 16)), R((hc[0] + 12, hc[1] - 10)), (30, 30, 44), bw=1.2)
        Lz.linea([R((hc[0] + 16, hc[1] - 18)), R((hc[0] + 19, hc[1] - 8))], 1.2, (240, 190, 40)); Lz.circ(R((hc[0] + 19, hc[1] - 7)), 1.5, fill=(240, 190, 40), borde=None)
    elif nombre == 'banda':
        Lz.poli([R((hc[0] - 18.6, hc[1] - 8)), R((hc[0] + 18.6, hc[1] - 8)), R((hc[0] + 18.6, hc[1] - 13)), R((hc[0] - 18.6, hc[1] - 13))], (230, 60, 90), bw=1.0)
        Lz.linea([R((hc[0] + 18, hc[1] - 10)), R((hc[0] + 27, hc[1] - 5))], 1.8, (230, 60, 90)); Lz.linea([R((hc[0] + 18, hc[1] - 10)), R((hc[0] + 26, hc[1] - 13))], 1.8, (230, 60, 90))
    elif nombre == 'gorro_pico':
        Lz.poli([R((hc[0] - 17, hc[1] - 12)), R((hc[0] + 3, hc[1] - 36)), R((hc[0] + 17, hc[1] - 12))], col, bw=1.4)
    elif nombre == 'bigote':
        Lz.linea([R((hc[0] - 7, hc[1] + 6)), R((hc[0] - 1.5, hc[1] + 4.6)), R((hc[0] - 4, hc[1] + 7.5))], 1.6); Lz.linea([R((hc[0] + 7, hc[1] + 6)), R((hc[0] + 1.5, hc[1] + 4.6)), R((hc[0] + 4, hc[1] + 7.5))], 1.6)


def dibujar_figura(c, t, habla, ss_alto_px):
    """Devuelve la figura (RGBA, con SS) y el punto de los pies dentro de la imagen."""
    k = ss_alto_px / ALTO_U / SS
    ancho = int(150 * k * SS); alto = int(134 * k * SS); cx = ancho / 2; y0 = 126 * k * SS
    Lz = _Lienzo(ancho, alto, k, cx, y0)
    p, pose, expr = pose_en(c, t)
    camisa = _hex(c.get('camisa', '#3fc1ff'), (63, 193, 255)); pant = _hex(c.get('pantalon', '#3b3f58'), (59, 63, 88))
    # animación continua
    resp = math.sin(t * 2.6) * .7; dy = p['dy'] + resp
    f = c.get('frecuencia', 1.6)
    if pose == 'caminar':
        sw = math.sin(2 * math.pi * f * t); p['pi_u'] = -26 * sw; p['pi_f'] = -26 * sw - 10 * max(0, sw); p['pd_u'] = 26 * sw; p['pd_f'] = 26 * sw - 10 * max(0, -sw)
        p['bi_u'] = 22 * sw; p['bi_f'] = 22 * sw + 12; p['bd_u'] = -22 * sw; p['bd_f'] = -22 * sw - 12; dy += -abs(sw) * 1.6
    if pose == 'saludar': p['bd_f'] += 14 * math.sin(t * 9)
    if pose in ('celebrar',): dy -= abs(math.sin(t * 5.5)) * 6; p['bi_f'] += 5 * math.sin(t * 8); p['bd_f'] -= 5 * math.sin(t * 8)
    if pose == 'pensar': p['cab'] += 2 * math.sin(t * 1.4)
    cadera = (0, -32 + dy); hombro_i = (-8, -60 + dy); hombro_d = (8, -60 + dy); cuello = (0, -61 + dy)
    centro_cab = (0, -81 + dy)
    hi, hd = _rot(hombro_i, cadera, p['incl']), _rot(hombro_d, cadera, p['incl']); cu = _rot(cuello, cadera, p['incl']); hc = _rot(centro_cab, cadera, p['incl'])
    # sombra
    Lz.elip((0, 1.5), 24, 3.6, (0, 0, 0)); 
    sombra = Lz.im.getchannel('A').point(lambda v: min(v, 70)); Lz.im.putalpha(sombra)
    # capa (detrás)
    if c.get('capa'):
        cc = _hex(c['capa']); sw = 4 * math.sin(t * 2.0 + 1) + (10 * math.sin(2 * math.pi * f * t) if pose == 'caminar' else 0)
        Lz.poli([(hi[0] - 2, hi[1] + 1), (hd[0] + 2, hd[1] + 1), (hd[0] + 15 + sw * .6, cadera[1] + 14), (hd[0] + 8 + sw, cadera[1] + 26), (0 + sw * .5, cadera[1] + 20), (hi[0] - 8 + sw, cadera[1] + 26), (hi[0] - 15 + sw * .6, cadera[1] + 14)], cc, bw=1.4)
    if 'mochila' in c.get('accesorios', []):
        Lz.rect((-15, -58 + dy), (-5, -34 + dy), (230, 130, 60), bw=1.4, r=2.5)
    # piernas
    for lado, kk in ((-1, 'pi'), (1, 'pd')):
        cad = (lado * 4.5, cadera[1]); rodilla = _punto(cad, 16, p[kk + '_u']); pie = _punto(rodilla, 16, p[kk + '_f'])
        Lz.linea([cad, rodilla, pie], 4.2, NEGRO); Lz.linea([cad, rodilla, pie], 2.2, pant)
        Lz.elip((pie[0] + lado * 2.2, pie[1] + 1.0), 5.2, 2.6, (40, 40, 52), NEGRO, 1.2)
    # torso (camiseta)
    Lz.poli([hi, hd, _rot((6.8, -32 + dy), cadera, p['incl']), _rot((-6.8, -32 + dy), cadera, p['incl'])], camisa, bw=1.7)
    Lz.linea([cu, _rot((0, -66 + dy), cadera, p['incl'])], 2.0, NEGRO)
    # brazos
    manos = {}
    for lado, kk, hom in ((-1, 'bi', hi), (1, 'bd', hd)):
        codo = _punto(hom, 15, p[kk + '_u'] + p['incl']); mano = _punto(codo, 14.5, p[kk + '_f'] + p['incl'])
        Lz.linea([hom, codo, mano], 3.0, NEGRO); manos[kk] = (mano, p[kk + '_f'] + p['incl'])
    # props en mano derecha
    for pr in c.get('props', []):
        _prop(Lz, pr, manos['bd'][0], manos['bd'][1], t)
    for kk in ('bi', 'bd'): Lz.circ(manos[kk][0], 3.0, fill=BLANCO, bw=1.5)
    # cabeza
    Lz.linea([cu, _rot((0, -66 + dy), cadera, p['incl'])], 2.4, NEGRO)
    Lz.circ(hc, 19.5, fill=BLANCO, bw=2.0)
    tilt = p['incl'] + p['cab']
    parp = (t % 3.2) < .12
    mx = {'izq': -.6, 'der': .6, 'centro': 0, 'arriba': 0}.get(c.get('mira_ojos', 'centro'), 0); my = -.6 if c.get('mira_ojos') == 'arriba' else 0
    _cara(Lz, hc, 0, tilt, habla, (mx, my), expr, t, parp)
    for a in c.get('accesorios', []):
        if a != 'mochila': _accesorio(Lz, a, hc, tilt, camisa)
    return Lz.im, (cx, y0)


def capa_palitos(R, L, c, t, dur):
    ok, ini, fin = _activo(c, t, dur)
    if not ok or c.get('ocultar'): return
    a = anim_capa(c, t, dur)
    if a['op'] <= .01 or a['esc'] <= .02: return
    W, H = R.W, R.H
    c3 = getattr(R, '_cam3d', None) if c.get('mundo') else None       # personaje dentro de un mundo 3D: escala y lugar según la cámara
    px3 = None
    if c3:
        import escenario3d as E3
        m = c['mundo']; esc3 = E3.escenario(c3['escenario'])
        if isinstance(m, dict): m = esc3['spots'][m['spot']][::2]
        elif isinstance(m, str): m = esc3['spots'][m][::2]
        mf = c.get('mundo_fin')
        if mf:
            if isinstance(mf, str): mf = esc3['spots'][mf][::2]
            k = min(1.0, max(0.0, (t - ini) / max(.2, c.get('mundo_dur', 2.0)))); m = [m[0] + (mf[0] - m[0]) * k, m[1] + (mf[1] - m[1]) * k]
        pr = E3.proyectar(c3['cam'], (m[0], 0.0, m[1]), W, H)
        if pr is None: return
        px3 = pr; c = {**c, 'altura': c.get('alto_m', 1.25) * pr[3] / pr[2] / H}
    alt_px = c.get('altura', .42) * H * a['esc']
    habla = bool(c.get('habla') and getattr(R, 'palabras', None) and any(p['ini'] <= R._t_abs <= p['fin'] + .05 for p in R.palabras))
    alt_d = min(alt_px, 620.0); up = alt_px / alt_d      # figuras muy grandes: se dibujan a 620 px de alto y se amplían (mucho más rápido; el estilo plano lo tolera)
    im, (fx, fy) = dibujar_figura(c, t, habla, alt_d * SS); ss_u = SS
    if c.get('mira', 'der') == 'izq':
        im = ImageOps.mirror(im); fx = im.width - fx
    w, h = max(1, int(im.width / ss_u * up)), max(1, int(im.height / ss_u * up)); fx *= up; fy *= up
    im = im.resize((w, h), Image.LANCZOS)
    if a['op'] < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * a['op'])))
    x = c.get('x', .5) * W + a['dx'] * W; y = c.get('y', .97) * H + a['dy'] * H
    if px3: x, y = px3[0] + a['dx'] * W, px3[1] + a['dy'] * H
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ov.paste(im, (int(x - fx / ss_u), int(y - fy / ss_u)), im)
    if px3 and c3.get('enfoque'):                                       # profundidad de campo: el personaje se desenfoca si está fuera del foco
        import escenario3d as E3
        pm = E3.proyectar(c3['cam'], (m[0], .65 * c.get('alto_m', 1.25), m[1]), W, H); r = E3.coc(pm[2] if pm else px3[2], c3['enfoque'], c3.get('desenfoque', .5)) * .6   # profundidad del CENTRO del cuerpo, no de los pies
        if r > .2:
            from PIL import ImageFilter; ov = ov.filter(ImageFilter.GaussianBlur(r * W / 55))
    componer(L, ov)


CAPAS = {'palitos': capa_palitos}
