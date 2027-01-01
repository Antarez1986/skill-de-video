# -*- coding: utf-8 -*-
"""BLENDER · construye y renderiza UNA escena (salón + luz + cámara animada + tablero que se escribe) a partir de tomas/escena_NN.json
(lo genera blender_preparar.py). Se ejecuta DENTRO de Blender 5.1+ (probado el cálculo de cámara; el resto hay que verlo en tu Blender):

  blender -b -P scripts/blender_escena.py -- tomas/escena_03.json --salida tomas/toma_03 [--res .5] [--muestras 32] [--motor auto|eevee|cycles] [--solo 1] [--sin-reanudar]
  Desde Claude (servidor MCP de Blender), ejecutando este archivo con Python en Blender y definiendo antes:
        ARGS = ["tomas/escena_03.json", "--salida", "tomas/toma_03", "--res", "0.5"]

Salida: tomas/toma_NN/0001.png, 0002.png… (un PNG por fotograma, 1080x1920 × res). Si el render se corta, al repetir el comando continúa donde quedó.
Coordenadas: el skill usa x derecha, y arriba, z adelante; Blender usa x derecha, y adelante, z arriba → b(p) = (x, z, y).
"""
import json, math, os, sys
import numpy as np
try:
    import bpy, bmesh
    from mathutils import Matrix, Vector
except ImportError:      # permite probar la parte de cálculo fuera de Blender
    bpy = None


# ───────────────────────── cálculo puro (sin Blender) ─────────────────────────
def b(p): return (float(p[0]), float(p[2]), float(p[1]))


def base_cam(yaw, pitch, roll):
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    fwd = np.array([sy * cp, sp, cy * cp]); der = np.cross([0, 1, 0], fwd); der /= np.linalg.norm(der); arr = np.cross(fwd, der); cr, sr = math.cos(roll), math.sin(roll)
    return der * cr + arr * sr, -der * sr + arr * cr, fwd


def matriz_camara(cam):
    """Matriz 4x4 de mundo de la cámara de Blender (mira hacia -Z local, arriba = +Y local) equivalente a la cámara del skill."""
    der, arr, fwd = base_cam(cam.get('yaw', 0), cam.get('pitch', 0), cam.get('roll', 0)); X, Y, Z = np.array(b(der)), np.array(b(arr)), -np.array(b(fwd))
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, Z, np.array(b(cam['pos'])); return M


def _suave(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def _lerp(a, c, k): return a + (c - a) * k


def camara_en(cm, t, dur):
    """Misma interpolación que la capa mundo3d del skill (a → b con suavizado + cámara en mano)."""
    a = cm.get('a') or dict(pos=(0, 1.3, .5), yaw=0, pitch=0, roll=0, fov=62); bb = cm.get('b') or a; k = _suave(t / max(.2, dur))
    cam = dict(pos=[_lerp(a['pos'][i], bb['pos'][i], k) for i in range(3)], yaw=_lerp(a['yaw'], bb['yaw'], k), pitch=_lerp(a['pitch'], bb['pitch'], k), roll=_lerp(a.get('roll', 0), bb.get('roll', 0), k), fov=_lerp(a['fov'], bb['fov'], k))
    m = cm.get('mano', 0.0)
    if m: cam['yaw'] += m * (math.sin(t * 2.7) + .5 * math.sin(t * 6.3 + 1)); cam['pitch'] += m * .8 * (math.sin(t * 2.1 + 2) + .5 * math.sin(t * 5.1)); cam['roll'] += m * .35 * math.sin(t * 1.7)
    return cam, k


def punto_pared(idx, S, u, v, off=0.0):
    """Punto del mundo (sistema del skill) en la pared idx (0: x0, 1: x1, 4: z0, 5: z1) con coordenada horizontal u y altura v, desplazado `off` hacia adentro."""
    if idx == 0: return (S['x0'] + off, v, u)
    if idx == 1: return (S['x1'] - off, v, u)
    if idx == 4: return (u, v, S['z0'] + off)
    return (u, v, S['z1'] - off)


def segmentos_pared(huecos, umin, umax, y1, zh):
    """Rectángulos (u0,u1,v0,v1,es_zocalo) que cubren la pared dejando libres las ventanas (huecos = [(u0,u1,v0,v1)…])."""
    us = sorted({umin, umax, *[min(umax, max(umin, h[i])) for h in huecos for i in (0, 1)]}); out = []
    for ua, ub in zip(us, us[1:]):
        bloq = sorted((h[2], h[3]) for h in huecos if h[0] <= ua + 1e-6 and ub <= h[1] + 1e-6); cortes = [0.0]
        for v0, v1 in bloq: cortes += [v0, v1]
        cortes += [y1]; ci = [(cortes[i], cortes[i + 1]) for i in range(0, len(cortes), 2) if cortes[i + 1] - cortes[i] > 1e-6]
        for v0, v1 in ci:
            if v0 < zh < v1: out += [(ua, ub, v0, zh, True), (ua, ub, zh, v1, False)]
            else: out.append((ua, ub, v0, v1, v1 <= zh + 1e-6))
    return out


# ───────────────────────── Blender ─────────────────────────
def _rgb(c): return (float(c[0]), float(c[1]), float(c[2]), 1.0)


def material(nombre, color, rough=.6, metal=0.0, emi=0.0, emi_col=None, alpha=None):
    m = bpy.data.materials.get(nombre) or bpy.data.materials.new(nombre); m.use_nodes = True; bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = _rgb(color); bsdf.inputs['Roughness'].default_value = rough; bsdf.inputs['Metallic'].default_value = metal
    if emi > 0:
        bsdf.inputs['Emission Color'].default_value = _rgb(emi_col or color); bsdf.inputs['Emission Strength'].default_value = emi
    if alpha is not None: bsdf.inputs['Alpha'].default_value = alpha
    return m


def _nodo_textura(m, tipo, **kw):
    nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']; tex = nt.nodes.new(tipo)
    for k, v in kw.items(): setattr(tex, k, v) if hasattr(tex, k) else None
    coord = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(coord.outputs['Object'], tex.inputs['Vector']); return tex, bsdf


def material_piso(nombre):
    if nombre == 'piso_baldosa':
        m = material('piso_baldosa', (.7, .7, .66), .35); tex, bsdf = _nodo_textura(m, 'ShaderNodeTexChecker'); tex.inputs['Scale'].default_value = 2.5
        tex.inputs['Color1'].default_value = (.70, .69, .64, 1); tex.inputs['Color2'].default_value = (.58, .62, .58, 1); m.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color']); return m
    if nombre == 'piso_madera':
        m = material('piso_madera', (.6, .4, .25), .45); tex, bsdf = _nodo_textura(m, 'ShaderNodeTexWave'); tex.inputs['Scale'].default_value = 3.5; tex.inputs['Distortion'].default_value = 2.5
        rampa = m.node_tree.nodes.new('ShaderNodeValToRGB'); rampa.color_ramp.elements[0].color = (.40, .24, .12, 1); rampa.color_ramp.elements[1].color = (.68, .46, .27, 1)
        m.node_tree.links.new(tex.outputs['Color'], rampa.inputs['Fac']); m.node_tree.links.new(rampa.outputs['Color'], bsdf.inputs['Base Color']); return m
    return material(nombre, (.55, .56, .58) if nombre == 'piso_cemento' else (.3, .55, .25), .8)


def malla(nombre, caras, mat):
    verts, faces = [], []
    for q in caras: base = len(verts); verts += [b(p) for p in q]; faces.append(tuple(range(base, base + len(q))))
    me = bpy.data.meshes.new(nombre); me.from_pydata(verts, [], faces); me.update(); ob = bpy.data.objects.new(nombre, me); bpy.context.collection.objects.link(ob); ob.data.materials.append(mat); return ob


def caras_caja(c, s):
    x0, x1, y0, y1, z0, z1 = c[0] - s[0] / 2, c[0] + s[0] / 2, c[1], c[1] + s[1], c[2] - s[2] / 2, c[2] + s[2] / 2
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    return [(p[0], p[1], p[2], p[3]), (p[5], p[4], p[7], p[6]), (p[4], p[0], p[3], p[7]), (p[1], p[5], p[6], p[2]), (p[3], p[2], p[6], p[7]), (p[4], p[5], p[1], p[0])]


PROPS_MAT = dict(madera=(.55, 0), metal=(.3, .7), color=(.5, 0), libros=(.7, 0), tela=(1.0, 0), hojas=(.8, 0), valla=(.7, 0), fachada=(.8, 0), pantalla=(.2, 0))


def construir(datos, salida_dir):
    E = datos['escenario']; S = E['sala']; planos = E['planos']
    if S:
        zh_default = .95
        for idx in (0, 1, 4, 5):
            P = planos[idx]
            if not isinstance(P, dict): P = dict(m='pared', eje='z' if idx < 2 else 'x', arriba=(.96, .89, .74), zocalo=(.44, .66, .77), deco=[])
            umin, umax = (S['z0'], S['z1']) if idx < 2 else (S['x0'], S['x1']); zh = P.get('zocalo_h', zh_default)
            huecos = [(d['u'][0], d['u'][1], d['v'][0], d['v'][1]) for d in P.get('deco', []) if d['t'] == 'ventana']
            mz = material(f'zocalo_{idx}', P['zocalo'], .7); ma = material(f'pared_{idx}', P['arriba'], .8)
            for ua, ub, v0, v1, es_z in segmentos_pared(huecos, umin, umax, S['y1'], zh):
                malla(f'pared_{idx}', [(punto_pared(idx, S, ua, v0), punto_pared(idx, S, ub, v0), punto_pared(idx, S, ub, v1), punto_pared(idx, S, ua, v1))], mz if es_z else ma)
            for d in P.get('deco', []): decorado(datos, idx, S, d, P)
        # piso y techo
        mp = material_piso(planos[2]['m'] if isinstance(planos[2], dict) else planos[2]); malla('piso', [((S['x0'], 0, S['z0']), (S['x1'], 0, S['z0']), (S['x1'], 0, S['z1']), (S['x0'], 0, S['z1']))], mp)
        mt = material('techo', (.93, .93, .9), .9); malla('techo', [((S['x0'], S['y1'], S['z0']), (S['x1'], S['y1'], S['z0']), (S['x1'], S['y1'], S['z1']), (S['x0'], S['y1'], S['z1']))], mt)
        me = material('panel_luz', (1, 1, 1), 1, 0, 6.0)
        for (xa, xb, za, zb) in (planos[3].get('paneles', []) if isinstance(planos[3], dict) else []): malla('panel', [((xa, S['y1'] - .004, za), (xb, S['y1'] - .004, za), (xb, S['y1'] - .004, zb), (xa, S['y1'] - .004, zb))], me)
    else:
        malla('suelo', [((-30, 0, -10), (30, 0, -10), (30, 0, 30), (-30, 0, 30))], material_piso('cesped'))
    grupos = {}
    for bx in E['cajas']:
        k = (bx['mat'], tuple(round(v, 3) for v in bx.get('col', (.8, .8, .8))), bx.get('emi', 0)); grupos.setdefault(k, []).extend(caras_caja(bx['c'], bx['s']))
        if bx.get('top') and bx['top'] != bx['mat']: pass
    for (mt_, col, emi), caras in grupos.items():
        r, me_ = PROPS_MAT.get(mt_, (.6, 0)); emis = (2.0 if mt_ == 'pantalla' else emi) if (mt_ == 'pantalla' or emi) else 0
        malla(f'cajas_{mt_}', caras, material(f'm_{mt_}_{col}_{emi}', (.35, .62, .95) if mt_ == 'pantalla' else col, r, me_, emis, (.35, .62, .95) if mt_ == 'pantalla' else None))


def decorado(datos, idx, S, d, P):
    t = d['t']; off = .004
    def quad(u0, u1, v0, v1, mat, o=off): malla(f'{t}', [(punto_pared(idx, S, u0, v0, o), punto_pared(idx, S, u1, v0, o), punto_pared(idx, S, u1, v1, o), punto_pared(idx, S, u0, v1, o))], mat)
    if t == 'ventana':
        a, c_ = d['u']; v0, v1 = d['v']; cielo = material('cielo_ventana', (.59, .8, 1.0), 1, 0, 2.0)
        # cielo detrás del hueco (no proyecta sombra, así el sol entra)
        ob = malla('cielo', [(punto_pared(idx, S, a - .3, v0 - .3, -.4), punto_pared(idx, S, c_ + .3, v0 - .3, -.4), punto_pared(idx, S, c_ + .3, v1 + .3, -.4), punto_pared(idx, S, a - .3, v1 + .3, -.4))], cielo)
        try: ob.visible_shadow = False
        except Exception: pass
        mc = material('marco_ventana', (.97, .97, .95), .5); uc = (a + c_) / 2; vc = (v0 + v1) / 2
        quad(uc - .025, uc + .025, v0, v1, mc, .02); quad(a, c_, vc - .022, vc + .022, mc, .02)
        for u0, u1, w0, w1 in ((a - .06, a, v0 - .06, v1 + .06), (c_, c_ + .06, v0 - .06, v1 + .06), (a, c_, v0 - .06, v0), (a, c_, v1, v1 + .06)): quad(u0, u1, w0, w1, mc, .02)
    elif t in ('rect', 'cartel', 'puerta', 'corcho', 'proyeccion'):
        a, c_ = d['u']; v0, v1 = d['v']; col = d.get('col', (.95, .95, .95))
        if t == 'cartel': quad(a - .03, c_ + .03, v0 - .03, v1 + .03, material('cartel_borde', (.95, .95, .92), .8))
        if t == 'puerta': quad(a - .05, c_ + .05, 0, v1 + .05, material('puerta_marco', (.45, .3, .2), .6))
        if t == 'corcho': col = (.78, .58, .36)
        if t == 'proyeccion': col = (.97, .97, .97)
        quad(a, c_, v0, v1, material(f'{t}_{col}', col, .8, 0, d.get('emi', 0) if t in ('rect', 'proyeccion') else 0))
    elif t == 'franjas':
        a, c_ = d['u']; v0, v1 = d['v']; n = len(d['cols'])
        for k, col in enumerate(d['cols']): quad(a, c_, v1 - (k + 1) * (v1 - v0) / n, v1 - k * (v1 - v0) / n, material(f'franja_{col}', col, .8))
    elif t == 'abecedario':
        a, c_ = d['u']; v0, v1 = d['v']; w = (c_ - a) / 26
        for k in range(26): col = (.4 + .6 * ((k * 37) % 17) / 17, .4 + .55 * ((k * 53) % 13) / 13, .4 + .6 * ((k * 29) % 11) / 11); quad(a + k * w + .01, a + (k + 1) * w - .01, v0, v1, material(f'abc_{k}', col, .8))
    elif t == 'mapa':
        a, c_ = d['u']; v0, v1 = d['v']; quad(a - .03, c_ + .03, v0 - .03, v1 + .03, material('mapa_borde', (.9, .9, .85), .8)); quad(a, c_, v0, v1, material('mapa_mar', (.55, .78, .95), .8))
        for fx, fy, fw, fh in ((.1, .3, .35, .35), (.5, .45, .3, .4), (.25, .65, .2, .2)): quad(a + (c_ - a) * fx, a + (c_ - a) * (fx + fw), v0 + (v1 - v0) * fy, v0 + (v1 - v0) * (fy + fh), material('mapa_tierra', (.45, .72, .4), .9))
    elif t == 'imagen':
        a, c_ = d['u']; v0, v1 = d['v']; quad(a - .03, c_ + .03, v0 - .03, v1 + .03, material('marco_cartel', (.96, .95, .9), .8))
        if os.path.exists(d['ruta']):
            m = material('cartel_' + os.path.basename(d['ruta']), (1, 1, 1), .8); nt = m.node_tree; tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(d['ruta']); nt.links.new(tex.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
            ob = malla('cartel', [(punto_pared(idx, S, a, v0, .008), punto_pared(idx, S, c_, v0, .008), punto_pared(idx, S, c_, v1, .008), punto_pared(idx, S, a, v1, .008))], m); uv = ob.data.uv_layers.new(name='UV')
            for loop, coord in zip(ob.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[loop.index].uv = coord
    elif t == 'circ':
        u, v, r = d['u'], d['v'], d['r']; pts = [punto_pared(idx, S, u + r * math.cos(2 * math.pi * k / 24), v + r * math.sin(2 * math.pi * k / 24), off) for k in range(24)]; malla('reloj', [tuple(pts)], material('reloj', (.98, .98, .98), .6))
        quad(u - .01, u + .01, v, v + r * .8, material('manecilla', (.1, .1, .1), .6), .008); quad(u, u + r * .6, v - .01, v + .01, material('manecilla', (.1, .1, .1), .6), .008)
    elif t == 'pizarra':
        a, c_ = d['u']; v0, v1 = d['v']; ver = d.get('tipo', 'verde') == 'verde'
        quad(a - .06, c_ + .06, v0 - .06, v1 + .06, material('pizarra_marco', (.62, .42, .25) if ver else (.8, .8, .82), .5)); quad(a, c_, v0, v1, material('pizarra_base', (.13, .31, .24) if ver else (.96, .96, .95), .9))
        quad(a, c_, v0 - .06, v0 - .012, material('bandeja', (.55, .55, .58), .5), .02)
        if datos.get('pizarra_frames') and os.path.isdir(datos['pizarra_frames']):
            primero = sorted(os.listdir(datos['pizarra_frames']))[0]; img = bpy.data.images.load(os.path.join(datos['pizarra_frames'], primero)); img.source = 'SEQUENCE'
            m = material('pizarra_texto', (1, 1, 1), .9, 0, 0, None, 1.0); nt = m.node_tree; tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
            tex.image_user.frame_start = 1; tex.image_user.frame_duration = datos['frames']; tex.image_user.use_auto_refresh = True; bsdf = nt.nodes['Principled BSDF']
            nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color']); nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
            try: m.blend_method = 'BLEND'
            except Exception: pass
            ob = malla('pizarra_texto', [(punto_pared(idx, S, a, v0, .008), punto_pared(idx, S, c_, v0, .008), punto_pared(idx, S, c_, v1, .008), punto_pared(idx, S, a, v1, .008))], m)
            uv = ob.data.uv_layers.new(name='UV')
            for loop, coord in zip(ob.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[loop.index].uv = coord
            nt.links.new(nt.nodes.new('ShaderNodeUVMap').outputs['UV'], tex.inputs['Vector']) if False else None


def luces(datos):
    E = datos['escenario']; LZ = datos['luz']; si, sc = LZ['sol']; si *= E.get('sol_k', 1.0)
    sol = np.array(E['sol_dir'], float); sol /= np.linalg.norm(sol)
    if si > 0:
        d = bpy.data.lights.new('sol', 'SUN'); d.energy = 4.0 * si; d.color = tuple(sc); d.angle = math.radians(2.0); ob = bpy.data.objects.new('sol', d); bpy.context.collection.objects.link(ob)
        ob.rotation_euler = Vector(b(sol)).to_track_quat('Z', 'Y').to_euler()          # el eje Z de la luz apunta hacia el sol
    li, lc = LZ['lamp']; n = max(1, len(E['lamparas'])); li = li * min(1.0, 4.0 / n)
    for k, p in enumerate(E['lamparas']):
        d = bpy.data.lights.new(f'lampara{k}', 'AREA'); d.energy = 260.0 * li; d.color = tuple(lc); d.shape = 'RECTANGLE'; d.size = .9; d.size_y = .25
        ob = bpy.data.objects.new(f'lampara{k}', d); bpy.context.collection.objects.link(ob); ob.location = b(p)
    mundo = bpy.data.worlds.new('mundo'); bpy.context.scene.world = mundo; mundo.use_nodes = True; fondo = mundo.node_tree.nodes['Background']
    cen, hor = LZ['cielo']; fondo.inputs['Color'].default_value = _rgb(hor); fondo.inputs['Strength'].default_value = .6 if E['sala'] else 1.2
    if not E['sala']:
        try:
            sky = mundo.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = math.asin(max(.05, min(1.0, sol[1]))); sky.sun_rotation = math.atan2(sol[0], sol[2])
            mundo.node_tree.links.new(sky.outputs['Color'], fondo.inputs['Color'])
        except Exception: pass


def configurar_render(res, muestras, motor, salida):
    sc = bpy.context.scene; motores = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    eevee = next((m for m in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE') if m in motores), None)
    sc.render.engine = eevee if (motor in ('auto', 'eevee') and eevee) else 'CYCLES'
    if sc.render.engine == 'CYCLES': sc.cycles.samples = muestras; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
    else:
        try: sc.eevee.taa_render_samples = muestras
        except Exception: pass
    sc.render.resolution_x = int(1080 * res) // 2 * 2; sc.render.resolution_y = int(1920 * res) // 2 * 2; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.use_file_extension = True
    for vt in ('AgX', 'Filmic', 'Standard'):
        try: sc.view_settings.view_transform = vt; break
        except Exception: continue
    print('motor de render:', sc.render.engine, '·', sc.render.resolution_x, 'x', sc.render.resolution_y)


def renderizar(datos, salida, res=.5, muestras=32, motor='auto', solo=None, reanudar=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(salida, exist_ok=True)
    construir(datos, salida); luces(datos); configurar_render(res, muestras, motor, salida)
    sc = bpy.context.scene; fps = datos['fps']; n = datos['frames']; sc.render.fps = fps; sc.frame_start = 1; sc.frame_end = n
    cdat = bpy.data.cameras.new('cam'); cdat.sensor_fit = 'HORIZONTAL'; cam = bpy.data.objects.new('cam', cdat); bpy.context.collection.objects.link(cam); sc.camera = cam
    cdat.dof.use_dof = bool(datos.get('enfoque') or (datos['camara3d'] or {}).get('enfoque')); cdat.dof.aperture_fstop = max(1.4, 6.0 - datos['desenfoque'] * 6.0)
    cm = datos['camara3d'] or {}; enf = datos.get('enfoque') or cm.get('enfoque')
    for f in range(1, n + 1):
        if solo and f != solo: continue
        ruta = os.path.join(salida, f'{f:04d}.png')
        if reanudar and os.path.exists(ruta): continue
        t = (f - 1) / fps; c, k = camara_en(cm, t, datos['dur']); sc.frame_set(f); cam.matrix_world = Matrix(matriz_camara(c).tolist()); cdat.angle = math.radians(c['fov'])
        if cdat.dof.use_dof: cdat.dof.focus_distance = float(_lerp(enf[0], enf[1], k) if isinstance(enf, (list, tuple)) else enf)
        sc.render.filepath = os.path.join(salida, f'{f:04d}'); bpy.ops.render.render(write_still=True)
        if f % 10 == 0 or f == n: print(f'fotograma {f}/{n}', flush=True)
    print('listo →', salida)


def main(argv=None):
    import argparse
    if argv is None: argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else (globals().get('ARGS') or [])
    ap = argparse.ArgumentParser(); ap.add_argument('escena'); ap.add_argument('--salida', required=True); ap.add_argument('--res', type=float, default=.5); ap.add_argument('--muestras', type=int, default=32)
    ap.add_argument('--motor', default='auto', choices=['auto', 'eevee', 'cycles']); ap.add_argument('--solo', type=int); ap.add_argument('--sin-reanudar', action='store_true')
    a = ap.parse_args(argv); datos = json.load(open(a.escena, encoding='utf-8')); renderizar(datos, a.salida, a.res, a.muestras, a.motor, a.solo, not a.sin_reanudar)


if bpy is not None and (('--' in sys.argv) or globals().get('ARGS')):
    main()
