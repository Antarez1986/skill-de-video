#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MOTOR DE VOZ — del guion a una locución latina natural (voz.wav) + tiempos por palabra (tiempos.json).

  python3 scripts/voz.py --guion shorts/x/guion.txt --salida shorts/x/public/voz.wav --tiempos shorts/x/tiempos.json
  python3 scripts/voz.py --guion g.txt --perfil profe --motor edge --voz es-CO-GonzaloNeural --beats shorts/x/beats.json
  python3 scripts/voz.py --listar            # perfiles y voces recomendadas

MOTORES
  edge        (por defecto) voces neuronales de Microsoft Edge: gratis, sin clave, requiere internet.
              pip install edge-tts   · Voces latinas: es-CO-SalomeNeural, es-CO-GonzaloNeural, es-MX-DaliaNeural,
              es-MX-JorgeNeural, es-AR-ElenaNeural, es-US-PalomaNeural, es-US-AlonsoNeural…  Da el tiempo EXACTO de cada palabra.
  kokoro      sin internet (tras descargar el modelo una vez): pip install kokoro-onnx soundfile  ·  python3 scripts/voz.py --instalar-kokoro
              Voces en español: ef_dora (mujer), em_alex y em_santa (hombre). Tiempos por frase (palabras repartidas por sílabas).
  elevenlabs  máxima naturalidad (de pago): export ELEVENLABS_API_KEY=... y --voz <voice_id>. Da tiempos por carácter. (experimental)
  prueba      voz sintética de mentira para probar el flujo sin internet (NO para publicar).

QUÉ HACE PARA SONAR HUMANA (no robótica)
  1. Escribe los números y símbolos como se dicen: «7 × 8 = 56» → «siete por ocho es igual a cincuenta y seis».
  2. Diccionario de pronunciación (data/pronunciacion.json): kunai, shuriken, Sakura…
  3. Sintetiza FRASE POR FRASE y pone pausas reales (coma, punto, antes del giro) en vez de una sola tirada.
  4. Cambia el ritmo y el tono según el momento de la historia (gancho vivo, giro más lento y marcado, remate cálido) con --beats.
  5. Mastering: filtro de graves, compresión suave, realce de calidez y presencia, de-esser y volumen -16 LUFS (estándar de YouTube/móvil).
Los textos de escena del storyboard NO cambian: el JSON de tiempos usa las palabras originales del guion (como alinear_voz.py).
"""
import argparse, asyncio, base64, io, json, math, os, re, subprocess, sys, tempfile, urllib.request
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..')); DATA = os.path.join(RAIZ, 'data')
SR = 48000

# perfil: voz por defecto, ritmo %, tono Hz, pausas (s) coma/punto/giro, calidez
PERFILES = {
    'ninos':    dict(voz='es-CO-SalomeNeural', ritmo=-3, tono=+3, p_coma=.20, p_punto=.45, p_giro=.65, desc='Cálida, clara y alegre: clases para niños (primaria).'),
    'profe':    dict(voz='es-CO-GonzaloNeural', ritmo=-4, tono=-1, p_coma=.20, p_punto=.45, p_giro=.60, desc='Voz masculina cercana, de profe que explica con calma.'),
    'energico': dict(voz='es-MX-DaliaNeural', ritmo=+6, tono=+2, p_coma=.14, p_punto=.32, p_giro=.50, desc='Más viva, para ganchos y retos (shorts de acción).'),
    'misterio': dict(voz='es-MX-JorgeNeural', ritmo=-8, tono=-4, p_coma=.24, p_punto=.55, p_giro=.80, desc='Grave y pausada: historias de intriga.'),
}
KOKORO = {'es-CO-SalomeNeural': 'ef_dora', 'es-MX-DaliaNeural': 'ef_dora', 'es-CO-GonzaloNeural': 'em_alex', 'es-MX-JorgeNeural': 'em_santa'}
# ajuste por momento de la historia: (ritmo %, tono Hz, pausa previa extra s)
MOMENTOS = {'gancho': (+6, +2, 0), 'giro': (-8, +1, .20), 'remate': (-6, 0, .15), 'intento': (-2, -2, 0), 'leyenda': (-4, -3, 0),
            'prueba': (-3, -1, .05), 'mito': (0, 0, 0), 'paso1': (+4, 0, 0), 'paso2': (+2, 0, 0)}


# ───────────────────────── texto → como se dice ─────────────────────────
U = ['cero', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce', 'trece', 'catorce', 'quince',
     'dieciséis', 'diecisiete', 'dieciocho', 'diecinueve', 'veinte', 'veintiuno', 'veintidós', 'veintitrés', 'veinticuatro', 'veinticinco',
     'veintiséis', 'veintisiete', 'veintiocho', 'veintinueve']
D = ['', '', '', 'treinta', 'cuarenta', 'cincuenta', 'sesenta', 'setenta', 'ochenta', 'noventa']
C = ['', 'ciento', 'doscientos', 'trescientos', 'cuatrocientos', 'quinientos', 'seiscientos', 'setecientos', 'ochocientos', 'novecientos']


def num_letras(n):
    if n < 30: return U[n]
    if n < 100: return D[n // 10] + ('' if n % 10 == 0 else ' y ' + U[n % 10])
    if n == 100: return 'cien'
    if n < 1000: return C[n // 100] + ('' if n % 100 == 0 else ' ' + num_letras(n % 100))
    if n < 1000000:
        m, r = divmod(n, 1000)
        mil = 'mil' if m == 1 else num_letras(m).replace('uno', 'un').replace('veintiuno', 'veintiún') + ' mil'
        return mil + ('' if r == 0 else ' ' + num_letras(r))
    m, r = divmod(n, 1000000)
    mi = 'un millón' if m == 1 else num_letras(m) + ' millones'
    return mi + ('' if r == 0 else ' ' + num_letras(r))


DEN = {2: ('medio', 'medios'), 3: ('tercio', 'tercios'), 4: ('cuarto', 'cuartos'), 5: ('quinto', 'quintos'), 6: ('sexto', 'sextos'),
       7: ('séptimo', 'séptimos'), 8: ('octavo', 'octavos'), 9: ('noveno', 'novenos'), 10: ('décimo', 'décimos')}
ORD = {1: 'primero', 2: 'segundo', 3: 'tercero', 4: 'cuarto', 5: 'quinto', 6: 'sexto', 7: 'séptimo', 8: 'octavo', 9: 'noveno', 10: 'décimo'}


def pronunciacion():
    p = os.path.join(DATA, 'pronunciacion.json')
    return json.load(open(p, encoding='utf-8')).get('palabras', {}) if os.path.exists(p) else {}


def como_se_dice(tok, dic):
    """Una palabra del guion (sin espacios) → texto hablado (puede ser varias palabras)."""
    m = re.match(r'^([¿¡(«"“]*)(.*?)([.,;:!?…)»"”]*)$', tok); pre, core, post = m.groups()
    t = core
    ex = re.fullmatch(r'(\d+)/(\d+)', t)
    if ex:
        a, b = int(ex.group(1)), int(ex.group(2))
        if b in DEN: t = (num_letras(a).replace('uno', 'un') + ' ' + DEN[b][0 if a == 1 else 1]) if a != 1 or b != 2 else 'un medio'
        else: t = f'{num_letras(a)} entre {num_letras(b)}'
    elif re.fullmatch(r'\d+(?:[.,]\d+)?%', t):
        n = t[:-1]; t = (num_letras(int(n)) if re.fullmatch(r'\d+', n) else n.replace(',', ' coma ').replace('.', ' coma ')) + ' por ciento'
    elif re.fullmatch(r'\d+[.,]\d+', t) and not re.fullmatch(r'\d{1,3}(?:\.\d{3})+', t):
        a, b = re.split(r'[.,]', t); t = f'{num_letras(int(a))} coma ' + ' '.join(num_letras(int(c)) for c in b)
    elif re.fullmatch(r'\d{1,3}(?:\.\d{3})+', t): t = num_letras(int(t.replace('.', '')))
    elif re.fullmatch(r'\d+', t): t = num_letras(int(t))
    elif re.fullmatch(r'(\d+)\.?[º°o]', t): t = ORD.get(int(re.match(r'\d+', t).group()), num_letras(int(re.match(r'\d+', t).group())))
    elif re.fullmatch(r'\d+°', t): t = num_letras(int(t[:-1])) + ' grados'
    elif t in ('×', '*', '·'): t = 'por'
    elif t in ('÷',): t = 'entre'
    elif t == '+': t = 'más'
    elif t in ('−', '–'): t = 'menos'
    elif t == '=': t = 'es igual a'
    elif t == '≠': t = 'es distinto de'
    elif t == '<': t = 'es menor que'
    elif t == '>': t = 'es mayor que'
    else:
        low = t.lower()
        if low in dic: t = dic[low]
    return pre + t + post


def tokens_y_hablado(texto):
    """Lista de (token_original, texto_hablado, n_palabras_habladas)."""
    dic = pronunciacion(); out = []; tk = texto.split()
    for i, tok in enumerate(tk):
        ant = tk[i - 1] if i else ''; sig = tk[i + 1] if i + 1 < len(tk) else ''
        num = lambda w: bool(re.match(r'^[(¿¡]*\d', w))
        if tok.lower() in ('x', 'por') and tok.lower() == 'x' and num(ant) and num(sig): h = 'por'      # 7 x 8
        elif tok == '-' and num(ant) and num(sig): h = 'menos'                                          # 9 - 4
        elif tok == '/' and num(ant) and num(sig): h = 'entre'
        else: h = como_se_dice(tok, dic)
        n = max(1, len(re.findall(r'[\wáéíóúüñÁÉÍÓÚÜÑ]+', h)))
        out.append((tok, h, n))
    return out


def frases_tokens(texto):
    """Agrupa los tokens en frases (cortan en . ! ? …)."""
    fr = []; cur = []
    for tok in texto.split():
        cur.append(tok)
        if re.search(r'[.!?…]["”»)]*$', tok): fr.append(cur); cur = []
    if cur: fr.append(cur)
    return fr


def silabas(p):
    p = re.sub(r'[^\wáéíóúüñ]', '', p.lower()); return max(1, len(re.findall(r'[aeiouáéíóúü]+', p)))


# ───────────────────────── audio helpers ─────────────────────────
def a_pcm(ruta):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode()[-400:])
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def recortar(x, umbral=0.008, margen=0.03):
    idx = np.where(np.abs(x) > umbral)[0]
    if len(idx) == 0: return x, 0.0
    a = max(0, idx[0] - int(margen * SR)); b = min(len(x), idx[-1] + int(margen * SR))
    return x[a:b], a / SR


def fundido(x, ms=8):
    n = int(SR * ms / 1000)
    if len(x) > 2 * n: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x


def escribir_wav(x, ruta):
    import wave
    y = np.clip(x, -1, 1); y = (y * 32767).astype('<i2')
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())


# ───────────────────────── motores ─────────────────────────
# cada motor: sintetiza(texto_hablado, voz, ritmo, tono, opts) -> (audio_f32, [(ini, fin, palabra_hablada)] o None)
def motor_edge(texto, voz, ritmo, tono, o):
    try: import edge_tts
    except ImportError: sys.exit('Falta edge-tts: pip install edge-tts')

    async def run():
        com = edge_tts.Communicate(texto, voz, rate=f'{ritmo:+d}%', pitch=f'{tono:+d}Hz', boundary='WordBoundary')
        audio = bytearray(); lim = []
        async for ch in com.stream():
            if ch['type'] == 'audio': audio += ch['data']
            elif ch['type'] == 'WordBoundary':
                ini = ch['offset'] / 1e7; lim.append((ini, ini + ch['duration'] / 1e7, ch['text']))
        return bytes(audio), lim
    audio = lim = None
    for intento in range(3):
        try: audio, lim = asyncio.run(run()); break
        except Exception as e:
            if intento == 2: sys.exit(f'No pude usar la voz de Edge ({type(e).__name__}: {e}). ¿Hay internet? Alternativa: --motor kokoro')
    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f: f.write(audio); ruta = f.name
    try: x = a_pcm(ruta)
    finally: os.unlink(ruta)
    return x, lim


def motor_kokoro(texto, voz, ritmo, tono, o):
    try: from kokoro_onnx import Kokoro
    except ImportError: sys.exit('Falta kokoro-onnx: pip install kokoro-onnx soundfile  y luego  python3 scripts/voz.py --instalar-kokoro')
    d = os.path.join(os.path.expanduser('~'), '.cache', 'estudio-shorts', 'kokoro')
    m, v = os.path.join(d, 'kokoro-v1.0.onnx'), os.path.join(d, 'voices-v1.0.bin')
    if not (os.path.exists(m) and os.path.exists(v)): sys.exit('Falta el modelo de Kokoro: python3 scripts/voz.py --instalar-kokoro')
    if 'k' not in o: o['k'] = Kokoro(m, v)
    vz = KOKORO.get(voz, voz if re.match(r'^[ef][fm]_', voz) else 'ef_dora')
    s, sr = o['k'].create(texto, voice=vz, speed=max(.6, min(1.5, 1 + ritmo / 100)), lang='es-419')   # es-419 = fonética latinoamericana (seseo); 'es' sería castellano de España
    x = np.asarray(s, dtype=np.float32)
    if sr != SR:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-ar', str(SR), '-f', 'f32le', '-'], input=x.tobytes(), capture_output=True)
        x = np.frombuffer(r.stdout, dtype=np.float32).copy()
    return x, None


def motor_elevenlabs(texto, voz, ritmo, tono, o):
    clave = os.environ.get('ELEVENLABS_API_KEY')
    if not clave: sys.exit('Falta la variable de entorno ELEVENLABS_API_KEY (no pegues la clave en archivos ni chats).')
    body = json.dumps({'text': texto, 'model_id': o.get('modelo') or 'eleven_multilingual_v2',
                       'voice_settings': {'stability': .45, 'similarity_boost': .8, 'style': .25, 'speed': max(.7, min(1.2, 1 + ritmo / 100))}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps', data=body,
                                 headers={'xi-api-key': clave, 'Content-Type': 'application/json'})
    try: r = json.load(urllib.request.urlopen(req, timeout=90))
    except Exception as e: sys.exit(f'ElevenLabs falló: {e}')
    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f: f.write(base64.b64decode(r['audio_base64'])); ruta = f.name
    try: x = a_pcm(ruta)
    finally: os.unlink(ruta)
    al = r.get('alignment') or {}; ch = al.get('characters', []); a0 = al.get('character_start_times_seconds', []); a1 = al.get('character_end_times_seconds', [])
    lim = []; cur = ''; ini = None
    for c, s, e in zip(ch, a0, a1):
        if c.isspace():
            if cur: lim.append((ini, pe, cur)); cur = ''; ini = None
        else:
            if ini is None: ini = s
            cur += c; pe = e
    if cur: lim.append((ini, pe, cur))
    return x, lim


def motor_prueba(texto, voz, ritmo, tono, o):
    """Voz sintética de mentira (zumbido con sílabas) para probar tiempos y montaje sin internet."""
    f0 = 190 if 'Salome' in voz or 'Dalia' in voz else 120
    seg = []; lim = []; t = 0.0
    for p in texto.split():
        d = silabas(p) * 0.17 * (1 - ritmo / 100); n = int(d * SR); tt = np.arange(n) / SR
        env = np.minimum(1, np.minimum(tt / .02, (d - tt) / .03)) * (0.6 + 0.4 * np.sin(2 * np.pi * silabas(p) / max(d, .1) * tt) ** 2)
        f = f0 * (1 + .05 * np.sin(2 * np.pi * 3 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
        y = (np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * env * .25
        seg.append(y.astype(np.float32)); lim.append((t, t + d, p)); t += d
        g = np.zeros(int(.04 * SR), np.float32); seg.append(g); t += .04
    return np.concatenate(seg), lim


MOTORES = {'edge': motor_edge, 'kokoro': motor_kokoro, 'elevenlabs': motor_elevenlabs, 'prueba': motor_prueba}


# ───────────────────────── tiempos de palabra ─────────────────────────
def repartir(toks_hab, dur):
    """Sin tiempos del motor: reparte por sílabas dentro de la frase."""
    w = [sum(silabas(p) for p in re.findall(r'[\wáéíóúüñ]+', h.lower())) or 1 for _, h, _ in toks_hab]
    tot = sum(w); t = 0; res = []
    for x in w: res.append((t, t + dur * x / tot)); t += dur * x / tot
    return res


def tiempos_frase(toks_hab, lim, lead, dur):
    """toks_hab: [(token, hablado, n)]. lim: [(ini,fin,pal)] del motor (ya desplazados por el recorte) o None."""
    total_n = sum(n for _, _, n in toks_hab)
    if lim and len(lim) == total_n:
        res = []; i = 0
        for _, _, n in toks_hab:
            g = lim[i:i + n]; i += n
            res.append((max(0, g[0][0] - lead), max(0, g[-1][1] - lead)))
        return res, True
    return repartir(toks_hab, dur), False


# ───────────────────────── mastering ─────────────────────────
def masterizar(entrada, salida, calidez=1.0):
    cadena = (f'highpass=f=75,'
              f'acompressor=threshold=-20dB:ratio=2.2:attack=10:release=140:makeup=2,'
              f'equalizer=f=190:t=q:w=1:g={1.6*calidez:.2f},'
              f'equalizer=f=3000:t=q:w=1.2:g={1.8*calidez:.2f},'
              f'equalizer=f=7200:t=q:w=2:g=-3,'
              f'loudnorm=I=-16:TP=-1.5:LRA=9,aresample={SR}')
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', entrada, '-af', cadena, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', salida], capture_output=True, text=True)
    if r.returncode: sys.exit('ffmpeg (mastering) falló: ' + r.stderr[-400:])


def instalar_kokoro():
    d = os.path.join(os.path.expanduser('~'), '.cache', 'estudio-shorts', 'kokoro'); os.makedirs(d, exist_ok=True)
    base = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
    for n in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
        dest = os.path.join(d, n)
        if os.path.exists(dest): print('ya está', n); continue
        print('descargando', n, '(puede tardar)…'); urllib.request.urlretrieve(base + n, dest)
    print('✔ listo en', d, '\nAhora: pip install kokoro-onnx soundfile')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--guion'); ap.add_argument('--salida', default='public/voz.wav'); ap.add_argument('--tiempos', default='tiempos.json')
    ap.add_argument('--motor', default='edge', choices=list(MOTORES)); ap.add_argument('--perfil', default='ninos', choices=list(PERFILES))
    ap.add_argument('--voz'); ap.add_argument('--ritmo', type=int, help='% extra de velocidad (+/-)'); ap.add_argument('--tono', type=int, help='Hz extra (+/-)')
    ap.add_argument('--beats', help='beats.json del motor de historias: ajusta ritmo/tono/pausas por momento'); ap.add_argument('--modelo')
    ap.add_argument('--sin-master', action='store_true'); ap.add_argument('--calidez', type=float, default=1.0)
    ap.add_argument('--listar', action='store_true'); ap.add_argument('--instalar-kokoro', action='store_true'); ap.add_argument('--ver-texto', action='store_true', help='solo muestra cómo se dirá el guion')
    a = ap.parse_args()
    if a.listar:
        for k, v in PERFILES.items(): print(f'{k:9s} {v["voz"]:22s} {v["desc"]}')
        print('\nOtras voces latinas (edge): es-MX-JorgeNeural es-AR-ElenaNeural es-AR-TomasNeural es-US-PalomaNeural es-US-AlonsoNeural es-PE-CamilaNeural es-CL-CatalinaNeural es-VE-PaolaNeural')
        print('Kokoro: ef_dora (mujer) · em_alex · em_santa (hombre)'); return
    if a.instalar_kokoro: return instalar_kokoro()
    if not a.guion: ap.error('falta --guion')
    texto = open(a.guion, encoding='utf-8').read().strip()
    P = PERFILES[a.perfil]; voz = a.voz or P['voz']
    fr = frases_tokens(texto)
    beats = None
    if a.beats and os.path.exists(a.beats):
        b = json.load(open(a.beats, encoding='utf-8'))
        if len(b.get('frases', [])) == len(fr): beats = b['beats']
        else: print(f'⚠ beats.json tiene {len(b.get("frases", []))} frases y el guion {len(fr)}: ignoro el ajuste por momento')
    if a.ver_texto:
        for f in fr: print(' '.join(h for _, h, _ in tokens_y_hablado(' '.join(f))))
        return
    sintetizar = MOTORES[a.motor]; o = {'modelo': a.modelo}
    partes = []; palabras = []; t = 0.0; ant_beat = None; n_aprox = 0
    for i, f in enumerate(fr):
        thb = tokens_y_hablado(' '.join(f)); hablado = ' '.join(h for _, h, _ in thb)
        mom = beats[i] if beats else None
        dr, dt, dp = MOMENTOS.get(mom, (0, 0, 0))
        ritmo = (a.ritmo if a.ritmo is not None else P['ritmo']) + dr; tono = (a.tono if a.tono is not None else P['tono']) + dt
        x, lim = sintetizar(hablado, voz, ritmo, tono, o)
        x, lead = recortar(x); x = fundido(x)
        if lim: lim = [(s - lead, e - lead, w) for s, e, w in lim]
        # pausa ANTES de la frase: tras el punto anterior; mayor si empieza un momento nuevo (antes del giro)
        if i > 0:
            pausa = P['p_giro'] if (mom == 'giro' and ant_beat != 'giro') else P['p_punto']
            pausa += dp if mom != ant_beat else 0
            partes.append(np.zeros(int(pausa * SR), np.float32)); t += pausa
        tw, exacto = tiempos_frase(thb, lim, 0.0, len(x) / SR)
        if not exacto: n_aprox += 1
        # comas: añade micro-pausa dentro de la frase solo si el motor no la trae (se respeta lo que diga el motor)
        for (tok, _, _), (s, e) in zip(thb, tw): palabras.append({'t': tok, 'ini': round(t + s, 3), 'fin': round(t + e, 3)})
        partes.append(x); t += len(x) / SR; ant_beat = mom
    audio = np.concatenate(partes)
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    tmp = a.salida + '.crudo.wav'; escribir_wav(audio, tmp)
    if a.sin_master: os.replace(tmp, a.salida)
    else: masterizar(tmp, a.salida, a.calidez); os.unlink(tmp)
    # la normalización de volumen no mueve el tiempo; el audio mide lo mismo
    dur = len(audio) / SR
    json.dump({'metodo': f'voz.py/{a.motor}' + ('' if not n_aprox else f' (≈ {n_aprox} frases repartidas por sílabas)'), 'voz': voz, 'perfil': a.perfil, 'duracion': round(dur, 3), 'palabras': palabras},
              open(a.tiempos, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'✔ {a.salida}  ({dur:.1f} s, {len(palabras)} palabras, voz {voz}, motor {a.motor})  ·  tiempos → {a.tiempos}')
    if a.motor == 'prueba': print('⚠ motor "prueba": voz de mentira solo para comprobar el flujo; usa edge/kokoro/elevenlabs para publicar.')
    if n_aprox: print('ℹ tiempos repartidos por sílabas en algunas frases; para tiempos exactos usa edge o corre alinear_voz.py con faster-whisper.')


if __name__ == '__main__':
    main()
