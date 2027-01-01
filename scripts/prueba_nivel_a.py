# -*- coding: utf-8 -*-
"""Pruebas automáticas del nivel A (director, palitos, luz, gráficos, audio, ritmo, prompts). Uso: python3 scripts/prueba_nivel_a.py"""
import copy, json, math, os, subprocess, sys, tempfile, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import palitos, luz_escena, graficos_paso, director, audio_pro, medidor_ritmo, prompts_ia
from nivel_a import CAPAS, PRESETS_SUBS

fallos = []
def prueba(nombre, f):
    try: f(); print('✔', nombre)
    except Exception as ex:
        fallos.append(nombre); print('✘', nombre, '→', type(ex).__name__, ex)

class R:
    W = 360; H = 640; s = .333; palabras = [{'ini': 0, 'fin': 9, 't': 'hola'}]; _t_abs = 0
    def fuente(self, px):
        from PIL import ImageFont
        try: return ImageFont.truetype('DejaVuSans-Bold.ttf', max(8, int(px)))
        except Exception: return ImageFont.load_default()

def lienzo(): return Image.new('RGBA', (R.W, R.H), (200, 210, 230, 255))

def t_palitos():
    r = R()
    for pose in palitos.POSES:
        for ex in palitos.EXPR:
            L = lienzo(); palitos.capa_palitos(r, L, dict(tipo='palitos', pose=pose, expresion=ex, habla=True, props=['lapiz'], accesorios=['gafas', 'birrete'], capa='#c0392b'), 1.3, 5)
    for pr in ('lapiz', 'lupa', 'libro', 'regla', 'puntero', 'bombilla', 'calculadora', 'cinta_metrica', 'tiza'):
        palitos.capa_palitos(r, lienzo(), dict(tipo='palitos', props=[pr]), 1.0, 5)
    for ac in ('gafas', 'birrete', 'banda', 'gorro_pico', 'mochila', 'bigote'):
        palitos.capa_palitos(r, lienzo(), dict(tipo='palitos', accesorios=[ac]), 1.0, 5)
    L = lienzo(); palitos.capa_palitos(r, L, dict(tipo='palitos', secuencia=[{'t': 0, 'pose': 'saludar'}, {'t': 1, 'pose': 'celebrar', 'expresion': 'feliz'}]), 1.2, 5)
    assert L.getbbox() and np.asarray(L).std() > 1, 'no dibujó nada'

def t_graficos_luz():
    r = R()
    for tipo, c in [('tarjeta_paso', dict(numero=1, titulo='Hola', detalle='x')), ('pasos', dict(pasos=['a', 'b', 'c'], activo=1)),
                    ('titulo_cine', dict(titulo='Un título largo para varias líneas de prueba', antetitulo='CAP', subtitulo='sub')),
                    ('linea_tiempo', dict(pistas={'VIDEO': [1, 2], 'VOZ': 'onda'}, leyenda='ok')), ('luz_ambiente', dict(preset='noche_azul')), ('foco_luz', dict())]:
        for t in (.1, 1.0, 2.5):
            L = lienzo(); a = np.asarray(L).copy(); CAPAS[tipo](r, L, {**c, 'tipo': tipo}, t, 5)
        assert (np.asarray(L) != a).any(), f'{tipo} no cambió la imagen'
    for p in luz_escena.PRESETS_LUZ: CAPAS['luz_ambiente'](r, lienzo(), dict(preset=p), 1, 5)

def sb_sintetico(n=12):
    esc = []
    for i in range(n):
        capas = [dict(tipo='imagen', ruta='x.png'), dict(tipo='operacion', tokens=['1', '+', '1'], x=.5, y=.3) if i % 3 else dict(tipo='palitos', x=.5, y=.9, altura=.4)]
        if i == n - 2: capas.append(dict(tipo='confeti'))
        esc.append(dict(texto='palabra ' * 5, dur=2.0 + (i % 4), capas=capas))
    return dict(escenas=esc)

def t_director():
    sb = sb_sintetico(14); director.dirigir(sb); pr = director.validar(sb); assert not pr, pr
    assert sb['escenas'][0]['plano'] == 'general' and sb['escenas'][-1]['plano'] in ('medio', 'general')
    assert {e['plano'] for e in sb['escenas']} == set(director.PLANOS), 'faltan tamaños de plano'
    assert all('camara' in e and 'zoom' in e['camara'] for e in sb['escenas'])
    roto = copy.deepcopy(sb); roto['escenas'][4]['plano'] = roto['escenas'][3]['plano']; assert director.validar(roto), 'no detectó plano repetido'
    sb2 = sb_sintetico(8); director.dirigir(sb2, {'3': 'detalle', '5': 'primer_plano'}); assert sb2['escenas'][2]['plano'] == 'detalle' and sb2['escenas'][4]['plano'] == 'primer_plano'
    for n in range(2, 40): s = sb_sintetico(n); director.dirigir(s); assert not director.validar(s), (n, director.validar(s))
    man = sb_sintetico(5); man['escenas'][2]['camara'] = {'zoom': 1.9}; man['escenas'][2]['camara_manual'] = True; director.dirigir(man); assert man['escenas'][2]['camara'] == {'zoom': 1.9}

def t_luz():
    sb = sb_sintetico(10); inf = luz_escena.asignar_luz(sb, 'leccion'); assert len(inf) == 10
    assert all(e.get('momento') and e['look']['preset'] for e in sb['escenas'])
    e = sb['escenas'][0]; tipos = [c['tipo'] for c in e['capas']]
    assert tipos.index('luz_ambiente') > tipos.index('imagen') and tipos.index('luz_ambiente') < tipos.index('operacion' if 'operacion' in tipos else 'palitos'), tipos
    assert sb['escenas'][-2]['momento'] == 'celebra'
    luz_escena.asignar_luz(sb, 'descubrimiento'); assert sum(1 for c in sb['escenas'][0]['capas'] if c['tipo'] == 'luz_ambiente') == 1, 'duplicó capas de luz'

def t_audio():
    pal = [{'ini': 1.0, 'fin': 1.5}, {'ini': 1.55, 'fin': 2.0}, {'ini': 5.0, 'fin': 5.5}]; sr = 24000
    g = audio_pro.ganancia_ducking(pal, 8 * sr, sr, -12)
    assert abs(g[int(1.2 * sr)] - 10 ** (-12 / 20)) < .02, 'no baja en la palabra'
    assert g[int(.3 * sr)] > .99 and g[int(3.5 * sr)] > .97, 'no vuelve a subir en la pausa'
    assert g[int(1.75 * sr)] < .3, 'bombea entre palabras seguidas'
    sb = dict(escenas=[dict(_ini=0, capas=[dict(tipo='operacion')]), dict(_ini=3, capas=[dict(tipo='tarjeta', ini=.5)], transicion=dict(tipo='zoom'))])
    ev = audio_pro.eventos_sfx_auto(sb); assert any(x[1] == 'pop' for x in ev) and any(x[1] == 'whoosh' for x in ev), ev
    d = tempfile.mkdtemp(); w = os.path.join(d, 's.wav'); x = (np.sin(np.arange(3 * 24000) * 2 * np.pi * 440 / 24000) * 12000).astype('<i2')
    with wave.open(w, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(x.tobytes())
    m = audio_pro.medir(w); assert m['lufs'] is not None and m['pico'] is not None, m
    ok, txt = audio_pro.veredicto(dict(lufs=-14.3, pico=-1.6, lra=3), -14); assert ok
    ok, txt = audio_pro.veredicto(dict(lufs=-8.5, pico=-0.1, lra=3), -14); assert not ok and len(txt) == 3

def t_ritmo():
    sb = sb_sintetico(10); director.dirigir(sb); t = 0
    for e in sb['escenas']: e['_ini'] = t; e['_fin'] = t + e['dur']; t = e['_fin']
    p = medidor_ritmo.analizar_plan(sb); assert p['eventos'] > 10 and 0 <= p['puntaje'] <= 100
    d = tempfile.mkdtemp(); v = os.path.join(d, 'v.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=270x480:rate=15:duration=4', v], check=True)
    m = medidor_ritmo.medir_video(v); assert m and m['duracion'] >= 3.5 and m['movimiento'] > 0
    tabla, con = medidor_ritmo.comparar(m, [dict(m, toma_media=m['toma_media'] * 3, archivo='ref.mp4')]); assert 'toma media' in tabla and any('toma media' in c for c in con)

def t_prompts():
    sb = sb_sintetico(5); director.dirigir(sb); luz_escena.asignar_luz(sb); d = tempfile.mkdtemp()
    h1, h2 = prompts_ia.hojas({}); md, datos = prompts_ia.tomas(sb, {}); assert len(datos) == 5 and 'toma_05' in md and 'sin texto' in md
    assert all(x['prompt_imagen'] and x['prompt_clip'] for x in datos) and 'hoja' in h1.lower()
    os.makedirs(os.path.join(d, 'tomas')); Image.new('RGB', (64, 64)).save(os.path.join(d, 'tomas', 'toma_02.png'))
    assert prompts_ia.importar(sb, os.path.join(d, 'tomas')) == 1 and sb['escenas'][1]['capas'][0]['tipo'] == 'imagen'
    assert prompts_ia.importar(sb, os.path.join(d, 'tomas')) == 1 and sum(1 for c in sb['escenas'][1]['capas'] if c.get('_toma')) == 1, 'duplicó la toma'


def t_3d():
    import escenario3d as E3, camara3d, mundo3d
    for nom in E3.ESCENARIOS:
        E = E3.escenario(nom)
        for luz in ('dia_calido', 'noche_azul'):
            im, pr = E3.render(nom, dict(pos=(0, 1.4, 1.0), yaw=0, pitch=-.05, roll=0, fov=62), 96, 160, luz=luz, enfoque=4)
            a = np.asarray(im); assert a.shape == (160, 96, 3) and a.std() > 8 and pr.shape == (160, 96), (nom, luz)
        for sp, p in E['spots'].items():     # los puntos de aparición del personaje deben verse con una cámara razonable
            cm = camara3d.camara3d_para(nom, (p[0], 1.0, p[2]), 'medio', 'empuje', 'nivel', 1)
            pr = E3.proyectar(cm['a'], (p[0], 0, p[2]), 270, 480); assert pr and 0 < pr[0] < 270 and 0 < pr[1] < 480, (nom, sp, pr)
        for ang in camara3d.ANGULOS:
            for mov in ('empuje', 'retirada', 'orbita', 'grua', 'paneo', 'mano', 'deriva'):
                for pl in camara3d.DIST:
                    cm = camara3d.camara3d_para(nom, E['puntos']['centro'], pl, mov, ang, -1); z = E['zona']
                    if ang in camara3d.VISTAS_ANG and E.get('vistas'): S_ = E['sala']; z = dict(x=(S_['x0'], S_['x1']), y=(0, S_['y1']), z=(S_['z0'], S_['z1']))      # las vistas fijas pueden salir de la zona de cámara móvil pero no de la sala
                    for k in ('a', 'b'):
                        px, py, pz = cm[k]['pos']; assert z['x'][0] - 1e-6 <= px <= z['x'][1] + 1e-6 and z['y'][0] - 1e-6 <= py <= z['y'][1] + 1e-6 and z['z'][0] - 1e-6 <= pz <= z['z'][1] + 1e-6, 'cámara fuera del escenario'
    cv = camara3d.camara3d_para('aula', (.3, 1.0, 6.0), 'medio', 'vertigo', 'nivel', 1); assert cv['b']['fov'] < cv['a']['fov'] and cv['enfoque'][1] > cv['enfoque'][0], 'el vértigo debe alejar y cerrar la lente'
    ang = camara3d.elegir_angulos(['general', 'medio', 'medio', 'detalle', 'primer_plano', 'general', 'medio'])
    assert all(x != y for x, y in zip(ang, ang[1:])) and len(set(ang)) >= 4, ang
    sb = dict(escenas=[dict(dur=3, capas=[dict(tipo='mundo3d', escenario='aula'), dict(tipo='palitos', mundo='frente')]) for _ in range(6)])
    director.dirigir(sb); luz_escena.asignar_luz(sb)
    assert all('camara3d' in e['capas'][0] and e['capas'][0].get('luz') for e in sb['escenas']) and not director.validar(sb)
    assert len({e['capas'][0]['angulo'] for e in sb['escenas']}) >= 3 and not any(c['tipo'] == 'luz_ambiente' for e in sb['escenas'] for c in e['capas'])
    r = R(); L = Image.new('RGBA', (r.W, r.H), (0, 0, 0, 255)); c0 = sb['escenas'][1]['capas'][0]; mundo3d.capa_mundo3d(r, L, {**c0, 'res': .3}, 1.0, 3)
    assert r._cam3d['escenario'] == 'aula' and np.asarray(L).std() > 8
    L2 = Image.new('RGBA', (r.W, r.H), (0, 0, 0, 0)); palitos.capa_palitos(r, L2, {**sb['escenas'][1]['capas'][1], 'tipo': 'palitos'}, 1.0, 3); assert L2.getchannel('A').getbbox(), 'el personaje no se dibujó en el mundo'

def t_salones_y_pizarra():
    import escenario3d as E3, pizarra, camara3d, mundo3d
    aulas = ['aula', 'aula_moderna', 'aula_primaria', 'sala_computo', 'aula_grupos']
    for n in aulas:
        E = E3.escenario(n); assert E['pizarra'] and E['vistas'] and len(E['vistas']) == 8 and E['spots'] and len(E['cajas']) > 40, n
        for v in E['vistas'].values():
            S_ = E['sala']; p = v['pos']; assert S_['x0'] <= p[0] <= S_['x1'] and S_['z0'] <= p[2] <= S_['z1'], (n, p)
        im, pr = E3.render(n, dict(pos=E['vistas']['pizarra_frontal']['pos'], yaw=0, pitch=0, fov=56), 90, 160, luz='dia_calido'); assert np.asarray(im).std() > 8, n
    ops = pizarra.plantilla('decimales_recta', numero='2,35') + pizarra.plantilla('decimales_barra', num=5) + pizarra.plantilla('decimales_posicional') + pizarra.plantilla('decimales_cuadricula')
    a0 = pizarra.dibujar(ops, .2); a1 = pizarra.dibujar(ops, 2.0); a2 = pizarra.dibujar(ops, 9.0)
    assert a0[..., 3].sum() < a1[..., 3].sum() < a2[..., 3].sum() and a2.shape == (512, 1024, 4), 'el tablero debe llenarse con el tiempo'
    for op in (dict(op='linea', x0=.1, y0=.1, x1=.9, y1=.5), dict(op='flecha', x0=.1, y0=.1, x1=.9, y1=.5), dict(op='circulo', x=.5, y=.5, rx=.2, ry=.1), dict(op='caja', x0=.2, y0=.2, x1=.8, y1=.8), dict(op='subrayado', x0=.1, x1=.9, y=.5)):
        assert pizarra.dibujar([op], 2.0)[..., 3].sum() > 0, op['op']
    lim = pizarra.dibujar([dict(op='texto', t='hola', x=.1, y=.5, ini=0), dict(op='borrar', ini=2), dict(op='texto', t='b', x=.5, y=.5, ini=2.1)], 3.0)
    solo = pizarra.dibujar([dict(op='texto', t='b', x=.5, y=.5, ini=2.1)], 3.0); assert abs(float(lim[..., 3].sum() - solo[..., 3].sum())) < 1e-3, 'borrar debe limpiar lo anterior'
    # con pizarra el director apunta la cámara al tablero y la textura llega al render
    sb = dict(escenas=[dict(dur=4, capas=[dict(tipo='mundo3d', escenario=n, pizarra=ops), dict(tipo='palitos', mundo='junto_pizarra')]) for n in aulas * 2])
    director.dirigir(sb); luz_escena.asignar_luz(sb); assert not director.validar(sb)
    r = R(); L = Image.new('RGBA', (r.W, r.H), (0, 0, 0, 255)); mundo3d.capa_mundo3d(r, L, {**sb['escenas'][0]['capas'][0], 'res': .3}, 3.0, 4); assert np.asarray(L).std() > 8
    angs = {e['capas'][0]['angulo'] for e in sb['escenas']}; assert len(angs) >= 4, angs

def t_blender():
    import blender_escena as BE, blender_preparar as BP, escenario3d as E3, mundo3d, json as _j
    # 1) la cámara de Blender debe proyectar igual que la del skill
    for cam in (dict(pos=(-1.6, 1.25, .5), yaw=.18, pitch=-.03, roll=0, fov=64), dict(pos=(.9, .3, 2.0), yaw=-.4, pitch=.3, roll=.15, fov=72), dict(pos=(1.4, 2.6, 1.0), yaw=.9, pitch=-.6, roll=-.1, fov=50)):
        M = BE.matriz_camara(cam); inv = np.linalg.inv(M); W, H = 540, 960; f = (W / 2) / math.tan(math.radians(cam['fov']) / 2)
        for p in ((0.7, 0.0, 4.0), (-0.5, 1.2, 5.0), (1.5, 2.0, 6.5)):
            ref = E3.proyectar(cam, p, W, H)
            if ref is None: continue
            q = inv @ np.array([*BE.b(p), 1.0]); x, y, z = q[0], q[1], -q[2]; px, py = W / 2 + x / z * f, H / 2 - y / z * f
            assert abs(px - ref[0]) < .01 and abs(py - ref[1]) < .01 and abs(z - ref[2]) < .01, ('cámara Blender distinta', cam, p, (px, py, z), ref)
    # 2) paredes con huecos de ventana
    seg = BE.segmentos_pared([(1.0, 2.6, 1.0, 2.5), (3.4, 5.0, 1.0, 2.5)], 0, 8.5, 3.0, .95)
    area = sum((u1 - u0) * (v1 - v0) for u0, u1, v0, v1, _ in seg); assert abs(area - (8.5 * 3.0 - 2 * 1.6 * 1.5)) < 1e-6, area
    assert not any(u0 < 2.6 and u1 > 1.0 and v0 < 2.5 and v1 > 1.0 and not (u1 <= 1.0 or u0 >= 2.6) for u0, u1, v0, v1, _ in seg), 'el hueco debe quedar libre'
    # 3) preparar: json + secuencia de pizarra + script de render; aplicar: fondo en el storyboard
    d = tempfile.mkdtemp(); sb = dict(escenas=[dict(texto='uno dos tres', capas=[dict(tipo='mundo3d', escenario='aula', luz='dia_calido', pizarra=__import__('pizarra').plantilla('decimales_barra'), camara3d=dict(a=dict(pos=[0, 1.3, .5], yaw=0, pitch=0, roll=0, fov=60)))]),
                                                  dict(texto='cuatro cinco', capas=[dict(tipo='mundo3d', escenario='patio')])])
    tj = os.path.join(d, 't.json'); _j.dump(dict(palabras=[dict(ini=i * .5, fin=i * .5 + .4) for i in range(5)]), open(tj, 'w'))
    lote = BP.preparar(sb, tj, os.path.join(d, 'tomas'), fps=6); assert lote == [1, 2]
    dat = _j.load(open(os.path.join(d, 'tomas', 'escena_01.json'), encoding='utf-8')); assert dat['frames'] >= 2 and dat['escenario']['sala'] and dat['luz']['sol'] and os.path.isdir(dat['pizarra_frames']) and len(os.listdir(dat['pizarra_frames'])) == dat['frames']
    assert os.path.exists(os.path.join(d, 'tomas', 'render_blender.ps1')) and 'blender_escena.py' in open(os.path.join(d, 'tomas', 'render_blender.sh')).read()
    os.makedirs(os.path.join(d, 'tomas', 'toma_01'), exist_ok=True); Image.new('RGB', (54, 96)).save(os.path.join(d, 'tomas', 'toma_01', '0001.png')); n = BP.aplicar(sb, os.path.join(d, 'tomas'), os.path.join(d, 'sb2.json')); assert n == 1
    # 4) la capa mundo3d usa el fondo externo y sigue exponiendo la cámara para los personajes
    r = R(); fd = os.path.join(d, 'tomas', 'toma_01'); [Image.new('RGB', (54, 96), (200, 30, 30)).save(os.path.join(fd, f'{k:04d}.png')) for k in (2, 3)]
    L = Image.new('RGBA', (r.W, r.H), (0, 0, 0, 255)); mundo3d.capa_mundo3d(r, L, dict(tipo='mundo3d', escenario='aula', fondo=fd, fps=6, camara3d=sb['escenas'][0]['capas'][0]['camara3d']), 0.2, 4)
    assert tuple(np.asarray(L)[10, 10][:3]) == (200, 30, 30) and r._cam3d['escenario'] == 'aula', 'fondo externo no aplicado'

def t_forge():
    import forge_generar as FG, threading, base64 as b64, io, http.server
    png = io.BytesIO(); Image.new('RGB', (16, 16), (10, 120, 200)).save(png, 'PNG'); b = b64.b64encode(png.getvalue()).decode(); vistos = []
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            self.send_response(200); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(json.dumps([{'title': 'sdxl_demo.safetensors', 'model_name': 'sdxl_demo'}]).encode())
        def do_POST(self):
            n = int(self.headers.get('Content-Length', 0)); d = json.loads(self.rfile.read(n)); vistos.append((self.path, d)); self.send_response(200); self.send_header('Content-Type', 'application/json'); self.end_headers()
            self.wfile.write(json.dumps({'images': [b] * int(d.get('n_iter', 1))} if self.path.endswith('txt2img') else {}).encode())
    srv = http.server.HTTPServer(('127.0.0.1', 0), H); th = threading.Thread(target=srv.serve_forever, daemon=True); th.start(); url = f'http://127.0.0.1:{srv.server_port}'
    try:
        assert FG.modelos(url) == ['sdxl_demo.safetensors']
        d = tempfile.mkdtemp(); tj = os.path.join(d, 'tomas.json'); json.dump([dict(escena=1, plano='general', momento='explica', prompt_imagen='aula luminosa'), dict(escena=2, plano='medio', momento='giro', prompt_imagen='profe señalando')], open(tj, 'w'))
        assert FG.main(['--url', url, '--tomas', tj, '--salida', os.path.join(d, 'tomas'), '--ancho', '512', '--alto', '896', '--semilla', '7', '--n', '2', '--modelo', 'sdxl_demo']) == 0
        assert sorted(os.listdir(os.path.join(d, 'tomas'))) == ['toma_01.png', 'toma_01_b.png', 'toma_02.png', 'toma_02_b.png'], os.listdir(os.path.join(d, 'tomas'))
        tx = [p for p in vistos if p[0].endswith('txt2img')]; assert len(tx) == 2 and tx[0][1]['width'] == 512 and tx[0][1]['height'] == 896 and tx[0][1]['seed'] == 7 and 'aula luminosa' in tx[0][1]['prompt'] and tx[0][1]['negative_prompt'], tx[:1]
        assert any(p[0].endswith('/options') and p[1].get('sd_model_checkpoint') == 'sdxl_demo' for p in vistos), 'no cambió el modelo'
        n0 = len(vistos); FG.main(['--url', url, '--tomas', tj, '--salida', os.path.join(d, 'tomas')]); assert len(vistos) == n0, 'debe saltar lo que ya existe'
        FG.main(['--url', url, '--prompt', 'hoja de personaje', '--salida', os.path.join(d, 'hojas'), '--nombre', 'personaje']); assert os.path.exists(os.path.join(d, 'hojas', 'personaje.png'))
        assert np.asarray(Image.open(os.path.join(d, 'tomas', 'toma_01.png')))[0, 0, 2] == 200
    finally: srv.shutdown()
    try: FG.main(['--url', 'http://127.0.0.1:9', '--probar']); assert False, 'debía fallar sin Forge'
    except SystemExit as e: assert 'Forge' in str(e)

def t_carteles():
    import aulas3d, escenario3d as E3, crear_carteles
    pos = aulas3d.carteles_disponibles(); assert len(pos) >= 8, 'faltan los carteles de assets_salon (python3 scripts/crear_carteles.py)'
    for n in ('aula', 'aula_moderna', 'aula_primaria', 'sala_computo', 'aula_grupos'):
        E = E3.escenario(n); im_ = [d for P in E['planos'] if isinstance(P, dict) for d in P.get('deco', []) if d['t'] == 'imagen']; assert im_, (n, 'sin carteles con imagen')
        assert all(E3._img(d['ruta']) is not None for d in im_), (n, 'imagen ilegible')
    d_ = dict(t='imagen', u=(1.0, 1.7), v=(1.2, 2.2), ruta=pos[0]); P = dict(eje='z', zocalo=(.4, .6, .8), arriba=(.9, .9, .8), deco=[d_]); z = np.linspace(1.0, 1.7, 40); y = np.full(40, 1.7); x = np.zeros(40)
    c, e = E3.m_pared_deco(x, y, z, E3._col((1, 1, 1)), P); fondo = np.array([.9, .9, .8]); assert (np.abs(c - fondo).sum(axis=1) > .1).any(), 'el cartel no cambió el color de la pared'
    r = R(); im, _ = E3.render('aula', dict(pos=(0, 1.4, 1.0), yaw=.3, pitch=0, fov=70), 120, 200, luz='dia_calido'); assert np.asarray(im).std() > 8

def t_conectores():
    import conectores as CN
    assert not CN.verificar(), CN.verificar()
    cs = CN.cargar(); assert {'canva', 'elevenlabs', 'blender', 'forge', 'drive', 'vidiq'} <= {c['id'] for c in cs}
    mj = CN.mcp_json(CN.seleccion()); assert mj['mcpServers']['canva'] == {'type': 'http', 'url': 'https://mcp.canva.com/mcp'} and mj['mcpServers']['blender']['command'] == 'uvx' and 'forge' not in mj['mcpServers']
    assert all(x.startswith('claude mcp add') for x in CN.comandos_claude_code(cs)) and len(CN.comandos_claude_code(cs)) == len(mj['mcpServers'])
    assert [c['id'] for c in CN.seleccion(paso='voz')] == ['elevenlabs'] and json.load(open(os.path.join(CN.RAIZ, '.mcp.json'), encoding='utf-8')) == mj, '.mcp.json desactualizado (python3 scripts/conectores.py --mcp-json)'
    d = tempfile.mkdtemp(); dest = os.path.join(d, 'x.json'); assert CN.main(['--mcp-json', dest, '--solo', 'canva', 'drive']) == 0 and list(json.load(open(dest))['mcpServers']) == ['canva', 'drive']

def t_subs():
    assert PRESETS_SUBS['viral']['palabras_por_grupo'] == 1 and PRESETS_SUBS['viral']['color'] == '#ffffff' and PRESETS_SUBS['viral']['color_borde'] == '#000000'

for n, f in [('personaje de palitos (poses × expresiones × props × accesorios)', t_palitos), ('gráficos de producción y luz', t_graficos_luz), ('director de planos', t_director),
             ('guion de luz y color', t_luz), ('audio: ducking, sfx automáticos, medidor', t_audio), ('medidor de ritmo y comparación', t_ritmo),
             ('prompts para IA e importar tomas', t_prompts), ('presets de subtítulos', t_subs), ('mundo 3D: escenarios, cámara, luz, personaje en el mundo', t_3d), ('salones 3D, vistas de cámara y tablero que se dibuja', t_salones_y_pizarra), ('exportar a Blender: cámara, paredes, lote y fondo externo', t_blender), ('Forge: generar tomas por API (servidor simulado)', t_forge), ('carteles con imagen en las paredes de los salones', t_carteles), ('conectores: registro, .mcp.json y comandos', t_conectores)]: prueba(n, f)
print('\n' + ('TODO BIEN' if not fallos else f'FALLARON {len(fallos)}: ' + '; '.join(fallos))); sys.exit(1 if fallos else 0)
