#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENERADOR DE STORYBOARD — guion + arco + escenario + personajes  →  storyboard.json listo para renderizar.

  python3 scripts/generar_storyboard.py --guion shorts/tabla7/guion.txt --historia shorts/tabla7/historia.json \\
        --beats shorts/tabla7/beats.json --salida shorts/tabla7/storyboard.json

  # sin historia.json: indica arco/escenario/personajes a mano
  python3 scripts/generar_storyboard.py --guion guion.txt --arco villano_ridiculo --escenario noche \\
        --protagonista sakura_hd --antagonista mago_del_caos --salida storyboard.json

Qué decide por ti (y tú puedes retocar el JSON después):
  · corta el guion en escenas de 2-4 s (nunca cruza de un momento de la historia a otro)
  · elige perspectiva/plano por escena (15 tipos, ver data/perspectivas.json) sin repetir plano ni tamaño seguidos
  · monta fondo, suelo, niebla, props y partículas del escenario (data/escenarios.json), variante «oscuro» en tensión
  · pone el objeto de la palabra clave (data/palabras-imagen.json) y las cifras/años en texto grande
  · cámara, golpes, flash, sonidos y transiciones según el momento (gancho, giro, remate…)
Después: render --borrador → mirar → ajustar el JSON → render final (ver references/06).
"""
import argparse, json, os, random, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from lib_referencias import resolver, normalizar

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..')); DATA = os.path.join(RAIZ, 'data')
AURA = {'sakura': '#ff4fd8', 'sakura_hd': '#ff4fd8', 'kage': '#4fd8ff', 'mago_del_caos': '#c070ff'}


def cargar(n):
    with open(os.path.join(DATA, n), encoding='utf-8') as f:
        return json.load(f)


def contar(t):
    return len(re.findall(r"[\wÁÉÍÓÚÜÑáéíóúüñ]+(?:[-'][\wÁÉÍÓÚÜÑáéíóúüñ]+)*", t))


def frases(t):
    t = re.sub(r'\s+', ' ', t.strip())
    return [x.strip() for x in re.split(r'(?<=[.!?…])\s+', t) if x.strip()]


def asignar_beats(fs, arco, beats_json):
    if beats_json and len(beats_json.get('frases', [])) == len(fs):
        return list(beats_json['beats'])
    total = sum(contar(f) for f in fs) or 1
    lim = []; acc = 0
    for b in arco['beats']:
        acc += b['peso']; lim.append((acc, b['id']))
    res = []; vistas = 0
    for f in fs:
        mid = (vistas + contar(f) / 2) / total; vistas += contar(f)
        for l, i in lim:
            if mid <= l + 1e-6: res.append(i); break
        else: res.append(lim[-1][1])
    return res


def cortar_escenas(fs, bs, objetivo=6, maximo=11):
    escenas = []; cur = None
    for f, b in zip(fs, bs):
        n = contar(f)
        if cur and cur['beat'] == b and cur['n'] < objetivo and cur['n'] + n <= maximo:
            cur['fs'].append(f); cur['n'] += n
        else:
            cur = dict(beat=b, fs=[f], n=n); escenas.append(cur)
    # fusionar escenas minúsculas (<4 palabras) con la vecina del mismo momento
    out = []
    for e in escenas:
        if out and e['n'] < 4 and out[-1]['beat'] == e['beat'] and out[-1]['n'] + e['n'] <= maximo + 3:
            out[-1]['fs'] += e['fs']; out[-1]['n'] += e['n']
        else: out.append(e)
    return out


RESERVA = ['medio_3_4', 'contrapicado', 'salto', 'espalda', 'medio_frente', 'general_lado', 'picado', 'persecucion_diagonal']


def elegir_plano(beat, previos, per, rnd, tiene_objeto, tiene_antag):
    def ok(p):
        if p not in per: return False
        if p == 'detalle_objeto' and not tiene_objeto: return False
        if p in ('antagonista_cerca', 'duelo') and not tiene_antag: return False
        return True
    ult = previos[-1] if previos else None
    ult_tam = per[ult]['tamano'] if ult else None
    for pool in ([p for p in beat['planos'] if ok(p)], [p for p in RESERVA if ok(p)]):
        # 1) distinto plano Y distinto tamaño, que no se haya usado hace poco; 2) solo distinto plano
        for filtro in (lambda p: p != ult and per[p]['tamano'] != ult_tam and p not in previos[-3:],
                       lambda p: p != ult and per[p]['tamano'] != ult_tam,
                       lambda p: p != ult and p not in previos[-2:]):
            c = [p for p in pool if filtro(p)]
            if c: return rnd.choice(c)
    return rnd.choice([p for p in per if p != ult and ok(p)])


LOOKS = {'alegre': dict(vineta=.18, grano=.01, brillo_bloom=.28, saturacion=1.22), 'cine': dict(vineta=.5, grano=.04, brillo_bloom=.15, saturacion=.96),
         'limpio': dict(vineta=.08, grano=0.0, brillo_bloom=.1, saturacion=1.08), 'suave': dict(vineta=.25, grano=.02, brillo_bloom=.4, saturacion=1.05)}
TOMAS = {'gancho': ['revelacion', 'empuje'], 'giro': ['impacto', 'reaccion'], 'remate': ['retirada', 'grua'], 'default': ['empuje', 'deriva', 'paneo_der', 'paneo_izq', 'grua', 'seguimiento']}
INTENTOS = [('pregunta', r'¿|\bpregunt'), ('celebrar', r'¡|cuadra|lo lograste|felicidades'), ('idea', r'\bidea\b|truco|descubr|\bentonces\b|\bregla\b'),
            ('confusión', r'\bpero\b|sobr|problema|error|difícil|enred'), ('sorpresa', r'sorpr|nadie|secreto|increíble'),
            ('pizarra', r'comprobar|multiplica|\bsuma|resta|\bpor\b|dividendo|divisor|cociente|residuo'), ('aprobar', r'\bbien\b|correcto|perfecto|excelente')]
EMO_CARA = {'pregunta': 'duda', 'celebrar': 'celebrar', 'idea': 'feliz', 'confusión': 'duda', 'sorpresa': 'sorpresa', 'pizarra': 'neutral', 'aprobar': 'feliz'}
ROTA = ['explicar', 'señalar', 'presentar']


def intento(texto, rnd_i):
    t = texto.lower()
    for k, rx in INTENTOS:
        if re.search(rx, t): return k
    return ROTA[rnd_i % len(ROTA)]


def poses_ok(pers, claves):
    """Solo las etiquetas que ese personaje realmente tiene (si no, 'explicar')."""
    from presentadora import elegir
    out = []
    for k in claves:
        try: elegir(pers, k); out.append(k)
        except FileNotFoundError: out.append('explicar')
    return out


def capas_presentadora(pers, i, n_esc, b, texto, dur, mate, ult_modo):
    """Devuelve (capas, camara, modo) para una escena en modo presentadora."""
    it = intento(texto, i); modo = 'cuerpo'
    if mate: modo = 'mate'
    elif i == n_esc - 1: modo = 'cuerpo'
    elif i > 0 and ult_modo != 'cara' and (b['id'] in ('gancho', 'giro') or i % 3 == 1): modo = 'cara'
    if modo == 'cara':
        emo = EMO_CARA.get(it, 'neutral')
        return ([dict(tipo='cara', personaje=pers, emocion=emo, habla=emo in ('neutral', 'feliz'), x=.5, y=1.0, altura=.58)], {'zoom': [1.0, 1.06], 'foco': [.5, .5]}, modo)
    primero = 'saludar' if i == 0 else ('celebrar' if i == n_esc - 1 else it)
    segundo = 'gracias' if i == n_esc - 1 else ROTA[(i + 1) % len(ROTA)] if primero in ROTA else 'explicar'
    seq = poses_ok(pers, [primero, segundo])
    secuencia = [{'t': 0, 'pose': seq[0]}] + ([{'t': round(dur * .55, 2), 'pose': seq[1]}] if dur >= 2.4 else [])
    if modo == 'mate':
        return ([dict(tipo='pose', personaje=pers, secuencia=secuencia, x=.5, y=.96, altura=.30, semilla=i)], {'zoom': [1.0, 1.03], 'foco': [.5, .5]}, modo)
    return ([dict(tipo='pose', personaje=pers, secuencia=secuencia, x=.5, y=.94, altura=.52, semilla=i, entrada='izquierda' if i == 0 else None)], {'zoom': [1.0, 1.06], 'foco': [.5, .62]}, modo)


def capa_personaje(nombre, anim, p, per, pers, espejo=False, aura=None, x=None, altura=None, y=None):
    info = pers.get(nombre, {}); anims = info.get('animaciones', {})
    if anim not in anims: anim = 'idle' if 'idle' in anims else (next(iter(anims)) if anims else anim)
    c = dict(tipo='personaje', personaje=nombre, anim=anim, x=x if x is not None else p.get('x', .5),
             y=y if y is not None else p.get('y', .82), altura=altura if altura is not None else p.get('altura', .4), sombra=True)
    if espejo: c['espejo'] = True
    if aura: c['aura'] = aura; c['aura_fuerza'] = .38
    if 'salto' in p: c['salto'] = p['salto']
    return c


def palabra_clave(texto, mapa, usadas):
    toks = normalizar(texto)
    for t in toks:
        for k in (t, t[:-1] if t.endswith('s') else t, t[:-2] if t.endswith('es') else t):
            if k in mapa and k not in usadas: return k
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--guion', required=True); ap.add_argument('--historia'); ap.add_argument('--beats')
    ap.add_argument('--arco'); ap.add_argument('--escenario'); ap.add_argument('--protagonista'); ap.add_argument('--antagonista')
    ap.add_argument('--titulo'); ap.add_argument('--semilla', type=int, default=7)
    ap.add_argument('--transiciones', default='divertidas', choices=['sobrias', 'amigables', 'divertidas', 'cine'], help='sobrias: solo corte/flash/fundido; amigables: deslizar/cortina; divertidas: iris, persiana, pop…')
    ap.add_argument('--barra-progreso', action='store_true', help='barrita de avance arriba (útil en clases)')
    ap.add_argument('--presentadora', nargs='?', const='sakura', metavar='PERSONAJE', help='modo presentadora: poses con movimiento, primeros planos con sincronización de labios (sakura por defecto)')
    ap.add_argument('--intro', metavar='"TITULO|SUBTITULO"', help='tarjeta de título animada sobre la primera escena (con logo del juego)')
    ap.add_argument('--cierre', metavar='"PREGUNTA|PIE"', help='tarjeta de cierre con confeti sobre la última escena (alarga la cola del video)')
    ap.add_argument('--rotulo', metavar='"NOMBRE|DETALLE"', help='rótulo de presentadora (tercio inferior) tras el título')
    ap.add_argument('--aula', nargs='?', const='calido', choices=['calido', 'frio'], help='fondo de aula ilustrado en vez del escenario ninja')
    ap.add_argument('--look', choices=['alegre', 'cine', 'limpio', 'suave'], help='etiqueta de color del canal (viñeta, grano, saturación, brillo)')
    ap.add_argument('--camara', choices=['auto', 'estatica'], default='estatica', help='auto: tomas de cámara variadas por momento de la historia (empuje, paneo, grúa, revelación…)')
    ap.add_argument('--efectos', choices=['auto', 'ninguno'], default='ninguno', help='auto: onda/líneas de velocidad en el giro, glitch en el error, destello en el cierre')
    ap.add_argument('--sin-mates', action='store_true', help='no añadir operación/matriz/fracción automáticas')
    ap.add_argument('--salida', default='storyboard.json'); ap.add_argument('--escena-objetivo', type=int, default=6, help='palabras por escena (≈ 2,6 palabras/s)')
    a = ap.parse_args()

    hist = json.load(open(a.historia, encoding='utf-8')) if a.historia and os.path.exists(a.historia) else {}
    arco_id = a.arco or hist.get('arco') or 'mision_aprendiz'
    arcos = cargar('arcos-narrativos.json')['arcos']
    if arco_id not in arcos: sys.exit(f'Arco desconocido: {arco_id} (usa motor_historias.py --listar)')
    arco = arcos[arco_id]
    esc_id = a.escenario or hist.get('escenario') or 'noche'
    escs = cargar('escenarios.json')['escenarios']
    if esc_id not in escs: sys.exit(f'Escenario desconocido: {esc_id}. Disponibles: {", ".join(escs)}')
    esc = escs[esc_id]
    prota = a.protagonista or hist.get('protagonista') or 'sakura_hd'; antag = a.antagonista or hist.get('antagonista') or 'mago_del_caos'
    pers = cargar('personajes.json')['personajes']; per = cargar('perspectivas.json')['perspectivas']; pal = cargar('palabras-imagen.json')['palabras']
    for q in (prota, antag):
        if q and q not in pers: sys.exit(f'Personaje desconocido: {q}. Disponibles: {", ".join(pers)}')
    es_hd = prota == 'sakura_hd'
    beats_json = None
    bp = a.beats or os.path.join(os.path.dirname(a.guion), 'beats.json')
    if os.path.exists(bp): beats_json = json.load(open(bp, encoding='utf-8'))

    texto = open(a.guion, encoding='utf-8').read()
    fs = frases(texto)
    if not fs: sys.exit('El guion está vacío.')
    bs = asignar_beats(fs, arco, beats_json)
    escenas = cortar_escenas(fs, bs, a.escena_objetivo)
    beat_por_id = {b['id']: b for b in arco['beats']}
    rnd = random.Random(a.semilla)
    avisos = []; previos = []; usadas_pal = set(); resultado = []; plan = []; ult_modo = None; tomas_prev = None
    vil = resolver('assets/characters/villain/portrait.png') if antag == 'mago_del_caos' else None

    for i, e in enumerate(escenas):
        b = beat_por_id[e['beat']]; t = ' '.join(e['fs'])
        k = palabra_clave(t, pal, usadas_pal); tiene_obj = bool(k)
        tiene_antag = bool(antag)
        mm = None if a.sin_mates else re.search(r'(\d{1,2})\s*(?:por|×|x)\s*(\d{1,2})\b', t)
        if mm and not (1 <= int(mm.group(1)) <= 10 and 1 <= int(mm.group(2)) <= 12): mm = None
        fr_m = None if (a.sin_mates or mm) else re.search(r'\b(\d{1,2})/(\d{1,2})\b', t)
        pid = 'general_quieto' if (mm or fr_m) else elegir_plano(b, previos, per, rnd, tiene_obj, tiene_antag)
        if i == 0 and pid in ('detalle_objeto',): pid = 'primer_plano'
        p = per[pid]; previos.append(pid)
        oscuro = b['paleta'] == 'oscuro' or p.get('oscuro')
        cielo = esc.get('cielo_oscuro') if oscuro and esc.get('cielo_oscuro') else esc['cielo']
        capas = []
        if oscuro: capas.append(dict(tipo='rayos', cantidad=3, opacidad=.10, color='#c070ff'))
        # fondo + niebla + suelo + props
        if esc.get('fondo'):
            capas.append(dict(tipo='imagen', ruta=esc['fondo'], ancho=2.6, x=.5, y=.66, ancla='abajo', parallax=.15,
                              **({'tinte': '#14061f', 'tinte_fuerza': .35} if oscuro else {})))
        if esc.get('niebla'): capas.append(dict(tipo='niebla', y=.62, alto=.18, opacidad=.3, color=esc['niebla']))
        if p['tamano'] != 'primer':
            capas.append(dict(tipo='suelo', y=.80, alto=.20, **esc['suelo']))
            if p['tamano'] != 'detalle':
                for ruta, x, h in esc.get('props', [])[:2]:
                    if '/sky/' in ruta: capas.append(dict(tipo='imagen', ruta=ruta, ancho=.3, x=x, y=h, parallax=.03))
                    else: capas.append(dict(tipo='imagen', ruta=ruta, altura=h, x=x, y=.80, ancla='abajo', parallax=.6))
        if a.aula: capas = [c for c in capas if c['tipo'] == 'rayos'] + [dict(tipo='aula', estilo=a.aula)]   # fondo de aula en lugar del escenario
        # objeto de la palabra clave
        if tiene_obj:
            ruta, tam, y = pal[k]; usadas_pal.add(k)
            if pid == 'detalle_objeto': capas.append(dict(tipo='imagen', ruta=ruta, ancho=min(.9, tam + .25), x=.5, y=.82, ancla='abajo', flotar=dict(amp=.01, vel=.5), ini=.0))
            else:
                lado = .78 if (p.get('x', .5) if isinstance(p.get('x', .5), (int, float)) else p['x'][0]) < .5 else .22
                capas.append(dict(tipo='imagen', ruta=ruta, ancho=min(.5, tam), x=lado, y=min(.84, y), ancla='abajo', flotar=dict(amp=.008, vel=.6)))
        # personajes
        aura = AURA.get(prota) if b['id'] in ('giro', 'remate', 'victoria') else None
        pres_cam = None
        if a.presentadora:
            cp, pres_cam, ult_modo = capas_presentadora(a.presentadora, i, len(escenas), b, t, max(1.8, e['n'] / 2.6), bool(mm or fr_m), ult_modo)
            capas += cp
        elif p.get('retrato_antagonista') and vil:
            capas.append(dict(tipo='imagen', ruta='assets/characters/villain/portrait.png', altura=p['altura'], x=p['x'], y=p['y'], parallax=.05))
        elif not p.get('sin_personaje'):
            anim = p['hd'] if es_hd else p['basico']
            capas.append(capa_personaje(prota, anim, p, per, pers, aura=aura or p.get('aura')))
            if 'antagonista' in p and antag:
                ad = p['antagonista']; aa = 'idle' if 'idle' in pers[antag]['animaciones'] else None
                capas.append(capa_personaje(antag, aa or 'idle', p, per, pers, espejo=ad.get('espejo', False), x=ad['x'], altura=ad['altura']))
        # matemáticas: operación animada + matriz de estrellas / fracción (se activan solos al detectar «a por b» o «a/b»)
        if mm:
            fa, fb = int(mm.group(1)), int(mm.group(2)); de = max(1.8, e['n'] / 2.6)       # duración estimada de la escena
            op_paso = min(.4, de * .1); m_ini = .3 + 4 * op_paso
            m_paso = max(.01, min(.05, (de * .6 - m_ini) / (fa * fb)))
            capas.append(dict(tipo='operacion', tokens=[str(fa), '×', str(fb), '=', str(fa * fb)], x=.5, y=.20, tam=120, ini=.2, paso=round(op_paso, 2)))
            capas.append(dict(tipo='matriz', filas=fa, columnas=fb, x=.5, y=.42, ancho=.78, alto=.30, forma='estrella', ini=round(m_ini, 2), paso=round(m_paso, 3)))
        elif fr_m and int(fr_m.group(2)) in range(2, 13) and int(fr_m.group(1)) <= int(fr_m.group(2)):
            capas.append(dict(tipo='fraccion', num=int(fr_m.group(1)), den=int(fr_m.group(2)), x=.5, y=.32, radio=.22, ini=.3, paso=.22))
        # cifras/años
        m = None if (mm or fr_m) else re.search(r'\d[\d.,]*', t)
        if m and pid not in ('detalle_objeto', 'primer_plano', 'contrapicado', 'antagonista_cerca'):  # en planos con cara grande el número no tapa: lo dicen los subtítulos
            capas.append(dict(tipo='texto', t=m.group(0).rstrip('.,'), x=.5, y=.26, tam=150, ini=.3, fin=3.0, color='#ffe14a', color_borde='#1a0b2e', borde=12, rebote=True, mayus=True))
        capas.append(dict(tipo='particulas', estilo=('chispas' if oscuro else esc['particulas']['estilo']), cantidad=25 if oscuro else 30, color=esc['particulas']['color'], semilla=3 + i))
        cam = json.loads(json.dumps(p['camara']))
        if pres_cam: cam = pres_cam
        elif mm or fr_m: cam = {'zoom': [1.0, 1.03], 'foco': [.5, .5]}   # las capas de mates no deben desplazarse con un zoom fuerte
        if b['energia'] == 'alta': cam['shake'] = max(cam.get('shake', 0), .006)
        if a.camara == 'auto' and not (mm or fr_m):
            pool = [x for x in TOMAS.get(b['id'], TOMAS['default']) if x != tomas_prev] or TOMAS['default']
            tomas_prev = pool[(i + len(previos)) % len(pool)]; cam = {'preset': tomas_prev}
            if 'cara' in str(pres_cam) or (pres_cam and pres_cam.get('foco') == [.5, .5]): cam = {'preset': 'latido' if b['id'] != 'giro' else 'empuje'}
        elif a.camara == 'auto': tomas_prev = None
        escena = dict(texto=t, dur=round(max(1.8, e['n'] / 2.6), 2), cielo=cielo, capas=capas, camara=cam)
        # primer escena de un momento: transición y sonido; giro: golpe
        primera_del_beat = i == 0 or escenas[i - 1]['beat'] != e['beat']
        if i > 0:
            if primera_del_beat:
                tr = b['transicion']
                if tr == 'corte' and a.transiciones != 'sobrias': tr = rnd.choice(('cortina', 'deslizar', 'iris', 'persiana', 'pop') if a.transiciones == 'divertidas' else ('cruce_zoom', 'luz', 'diagonal', 'tinta', 'reloj', 'estrellas') if a.transiciones == 'cine' else ('deslizar', 'cortina'))
            else: tr = 'latigazo' if b['energia'] == 'alta' and i % 2 == 0 else 'corte'
            dur_t = {'corte': 0.0, 'latigazo': .18, 'flash': .2, 'fundido': .45}.get(tr, .42)
            escena['transicion'] = dict(tipo=tr, dur=dur_t, sfx=tr in ('latigazo', 'flash', 'cortina', 'deslizar', 'iris', 'persiana', 'pop'))
        if primera_del_beat and b.get('sfx'): escena['sfx'] = [dict(t=.3, tipo=b['sfx'], vol=.45)]
        if b['id'] == 'giro' and primera_del_beat: escena['golpes'] = [dict(t=.25, fuerza=.12, shake=.014, aberracion=10, sfx='impacto', dur=.22)]
        if not (mm or fr_m):   # efectos de cámara v2 (ver references/04): sutiles y sin tocar las escenas con capas de mates
            cam = escena['camara']
            if b['energia'] == 'alta': cam.setdefault('motion_blur', .3)      # golpes y giros con estela
            else: cam.setdefault('mano', .002)                                # leve respiración de cámara en calma
            if b['id'] in ('intento', 'prueba', 'leyenda'): cam.setdefault('profundidad', .35)   # fondo y primer plano ligeramente fuera de foco
        if a.efectos == 'auto':
            efs = []
            if b['id'] == 'giro' and primera_del_beat: efs = [dict(tipo='onda', ini=.1, fin=.9, x=.5, y=.45), dict(tipo='lineas_velocidad', ini=0, fin=.45, fuerza=.8)]
            elif intento(t, i) == 'confusión' and primera_del_beat: efs = [dict(tipo='glitch', ini=.1, fin=.5, fuerza=.7)]
            elif i == len(escenas) - 1: efs = [dict(tipo='destello', ini=.3, fin=1.6, x=.8, y=.18)]
            if efs: escena['efectos'] = efs
        resultado.append(escena)
        plan.append((i + 1, e['beat'], pid, p['tamano'], round(e['n'] / 2.6, 1), t))

    # verificar imágenes
    faltan = set()
    for es in resultado:
        for c in list(es['capas']):
            if c.get('tipo') == 'imagen' and not resolver(c['ruta']): faltan.add(c['ruta']); es['capas'].remove(c)
    for f in sorted(faltan): avisos.append(f'⚠ falta la imagen {f} (capa omitida; busca otra con buscar_referencias.py o ejecuta sincronizar_repo.py)')

    base = json.load(open(os.path.join(RAIZ, 'plantillas', 'historia-ejemplo.json'), encoding='utf-8'))
    sb = {k: base[k] for k in base if k != 'escenas'}
    sb['titulo'] = a.titulo or hist.get('tema') or sb.get('titulo', 'Short'); sb['escenas'] = resultado
    if a.intro:
        tt, _, st = a.intro.partition('|')
        resultado[0]['capas'].append(dict(tipo='titulo', titulo=tt, subtitulo=st or None, logo='assets/logo-ninja-x/logo_completo.webp', ini=.1, fin=2.5))
    if a.rotulo:
        nn, _, dd = a.rotulo.partition('|')
        resultado[0]['capas'].append(dict(tipo='rotulo', nombre=nn, detalle=dd or None, ini=2.8 if a.intro else .6, fin=5.8 if a.intro else 4.0, y=.56))
    if a.cierre:
        pq, _, pie = a.cierre.partition('|'); sb['cola'] = max(sb.get('cola', .9), 3.2)
        resultado[-1]['capas'] = [c for c in resultado[-1]['capas'] if c['tipo'] not in ('tarjeta',)] + [dict(tipo='cierre', pregunta=pq, pie=pie or None, desde_fin=3.0, y=.34)]
    if a.look: sb['look'] = dict(sb.get('look', {}), **LOOKS[a.look])
    if a.barra_progreso: sb['barra_progreso'] = True
    if a.presentadora: sb['subtitulos'] = dict(sb.get('subtitulos', {}), y=.80)
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    json.dump(sb, open(a.salida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ruta_plan = os.path.splitext(a.salida)[0] + '-plan.txt'
    with open(ruta_plan, 'w', encoding='utf-8') as f:
        f.write(f'Arco: {arco["nombre"]} · escenario: {esc["nombre"]} · protagonista: {prota} · antagonista: {antag}\n\n')
        for n, bid, pid, tam, seg, t in plan: f.write(f'{n:>2} | {bid:11s} | {pid:20s} | {tam:8s} | ~{seg:>3}s | {t}\n')
    print(f'✔ {a.salida}  ({len(resultado)} escenas, ≈{sum(contar(" ".join(e["fs"])) for e in escenas)/2.6:.0f} s)  ·  plan de planos: {ruta_plan}')
    for n, bid, pid, tam, seg, t in plan: print(f'{n:>2} {bid:11s} {pid:20s} ~{seg:>3}s  {t[:60]}')
    for x in avisos: print(x)
    if len(set(previos)) < 5: print('⚠ poca variedad de planos: añade más palabras clave/cambia de arco o semilla (--semilla N)')


if __name__ == '__main__':
    main()
