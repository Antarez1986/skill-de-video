#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera la VOZ del short frase a frase, con pausas exactas, y los TIEMPOS de cada palabra. Un solo comando.

  python3 scripts/generar_voz.py --guion guion.txt --backend edge --voz es-CO-GonzaloNeural --perfil locucion
  python3 scripts/generar_voz.py --guion guion.txt --backend gemini --voz Charon --estilo "Di con voz grave y cálida, ritmo vivo"
  python3 scripts/generar_voz.py --guion guion.txt --backend elevenlabs --voz <voice_id>
  python3 scripts/generar_voz.py --guion guion.txt --backend piper --modelo es_ES-davefx-medium.onnx
  python3 scripts/generar_voz.py --guion guion.txt --backend kokoro --voz ef_dora          # local, gratis, sin internet (fonética latina)
  python3 scripts/generar_voz.py --guion guion.txt --backend google --voz Charon           # Google Chirp 3 HD, español es-US (GOOGLE_TTS_API_KEY)
  python3 scripts/generar_voz.py --guion guion.txt --backend azure --voz es-CO-SalomeNeural # Azure Speech (AZURE_SPEECH_KEY/REGION)
  python3 scripts/generar_voz.py --guion guion.txt --backend chatterbox --muestra mi_voz.wav # clona TU voz (local, experimental)
  python3 scripts/generar_voz.py --guion guion.txt --backend carpeta --carpeta voces/      # audios hechos en una web de IA, uno por frase
  python3 scripts/generar_voz.py --guion guion.txt --backend comando --comando "mi_tts {texto} {salida}"   # cualquier otro programa
  python3 scripts/generar_voz.py --guion guion.txt --backend espeak          # voz robótica, SOLO para probar el montaje
  python3 scripts/generar_voz.py --listar-voces edge                         # voces en español disponibles

Salidas (en --salida, por defecto public/): voz.wav · ../tiempos.json (también --tiempos) · guion_voz.txt (texto leído)

POR QUÉ FRASE A FRASE: cada frase se sintetiza aparte y se une con pausas que TÚ controlas (punto .30 s, «?» .34 s, «…» .45 s,
o [pausa 0.6] al final de la línea). Así sabemos el instante EXACTO en que empieza cada frase (las escenas cambian justo ahí)
y el ritmo lo decides tú, no la voz. Marcas por línea: [pausa 0.6] (silencio extra) · [lento] · [rapido] · [pausa 0.6] al inicio = silencio previo.

Claves (variables de entorno, nunca en archivos): GEMINI_API_KEY · ELEVENLABS_API_KEY.
Backends de red (edge, gemini, elevenlabs) necesitan internet; edge → pip install edge-tts.
"""
import argparse, asyncio, base64, io, json, os, re, shlex, subprocess, sys, tempfile, urllib.error, urllib.request, wave
from xml.sax.saxutils import escape as _xml_escape
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alinear_voz as A
from texto_tts import normalizar, cargar_pron, dividir_frases

SR = 44100
PAUSAS = {'.': 0.30, '?': 0.34, '!': 0.30, '…': 0.45, ':': 0.25, ';': 0.25, ',': 0.20}


# ───────────── utilidades de audio ─────────────
def decodificar(ruta_o_bytes, sr=SR, formato=None):
    if isinstance(ruta_o_bytes, (bytes, bytearray)):
        cmd = ['ffmpeg', '-v', 'error'] + (['-f', formato] if formato else []) + ['-i', 'pipe:0', '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-']
        r = subprocess.run(cmd, input=bytes(ruta_o_bytes), capture_output=True)
    else:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta_o_bytes, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True)
    if r.returncode != 0 or not r.stdout: raise RuntimeError('No pude decodificar el audio: ' + r.stderr.decode(errors='ignore')[-300:])
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def guardar_wav(x, ruta, sr=SR):
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


# ───────────── backends: devuelven (audio f32 @44.1k, palabras nativas [(txt, ini, fin)] | None) ─────────────
def b_espeak(texto, c):
    wpm = int(150 * c.get('velocidad', 1.0)); tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['espeak-ng', '-v', c.get('idioma', 'es'), '-s', str(wpm), '-p', str(c.get('tono_espeak', 45)), '-w', tmp, texto], check=True)
    x = decodificar(tmp); os.remove(tmp); return x, None


def b_piper(texto, c):
    if not c.get('modelo'): sys.exit('piper necesita --modelo ruta/al/modelo.onnx (descárgalo de los modelos de Piper en español)')
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['piper', '--model', c['modelo'], '--output_file', tmp], input=texto.encode(), check=True)
    x = decodificar(tmp); os.remove(tmp); return x, None


def b_edge(texto, c):
    try: import edge_tts
    except ImportError: sys.exit('Falta edge-tts: pip install edge-tts')
    voz = c.get('voz') or 'es-CO-GonzaloNeural'
    pct = lambda v: f"{int(round((v - 1) * 100)):+d}%"
    kw = dict(rate=pct(c.get('velocidad', 1.0)), pitch=c.get('tono', '+0Hz'), volume='+0%')

    async def go():
        try: com = edge_tts.Communicate(texto, voz, boundary='WordBoundary', **kw)
        except TypeError: com = edge_tts.Communicate(texto, voz, **kw)
        audio = b''; pal = []
        async for ch in com.stream():
            if ch['type'] == 'audio': audio += ch['data']
            elif ch['type'] == 'WordBoundary': pal.append((ch['text'], ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7))
        return audio, pal
    try: audio, pal = asyncio.run(go())
    except Exception as e: sys.exit(f'edge-tts no pudo generar la voz ({type(e).__name__}). ¿Hay internet? ¿La voz «{voz}» existe? (python3 scripts/generar_voz.py --listar-voces edge)')
    if not audio: sys.exit('edge-tts no devolvió audio (¿sin internet o voz inexistente? prueba --listar-voces edge)')
    return decodificar(audio), (pal or None)


def b_gemini(texto, c):
    key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if not key: sys.exit('Define GEMINI_API_KEY (clave de Google AI Studio) en tu terminal.')
    modelo = c.get('modelo') or 'gemini-3.1-flash-tts-preview'
    estilo = c.get('estilo') or 'Di en español, con voz natural, cálida y cercana'
    if c.get('_lento'): estilo += ', más despacio'
    if c.get('_rapido'): estilo += ', más rápido'
    body = {'contents': [{'parts': [{'text': f'{estilo}: {texto}'}]}],
            'generationConfig': {'responseModalities': ['AUDIO'],
                                 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': c.get('voz') or 'Kore'}}}}}
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent'
    d = _post(url, body, {'x-goog-api-key': key})
    try:
        parte = d['candidates'][0]['content']['parts'][0]['inlineData']; pcm = base64.b64decode(parte['data'])
    except Exception: sys.exit('Respuesta inesperada de Gemini: ' + json.dumps(d)[:400])
    return decodificar(pcm, formato='s16le -ar 24000 -ac 1'.split()[0]) if False else _pcm24(pcm), None


def _pcm24(pcm):
    tmp = tempfile.mktemp(suffix='.wav')
    with wave.open(tmp, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    x = decodificar(tmp); os.remove(tmp); return x


def palabras_desde_alineacion(al):
    """ElevenLabs devuelve el tiempo de cada CARÁCTER; aquí los agrupamos en palabras."""
    ch, a, b = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    pal = []; cur = ''; ini = None; fin = None
    for c_, s, e in zip(ch, a, b):
        if c_.isspace():
            if cur: pal.append((cur, ini, fin)); cur = ''; ini = None
        else:
            if ini is None: ini = s
            cur += c_; fin = e
    if cur: pal.append((cur, ini, fin))
    return pal


def b_elevenlabs(texto, c):
    key = os.environ.get('ELEVENLABS_API_KEY')
    if not key: sys.exit('Define ELEVENLABS_API_KEY en tu terminal.')
    if not c.get('voz'): sys.exit('ElevenLabs necesita --voz <voice_id> (cópialo de tu biblioteca de voces).')
    body = {'text': texto, 'model_id': c.get('modelo') or 'eleven_multilingual_v2', 'language_code': 'es',
            'voice_settings': {'stability': c.get('estabilidad', 0.45), 'similarity_boost': 0.8, 'style': c.get('exageracion', 0.25), 'speed': c.get('velocidad', 1.0)}}
    d = _post(f"https://api.elevenlabs.io/v1/text-to-speech/{c['voz']}/with-timestamps?output_format=mp3_44100_128", body, {'xi-api-key': key})
    audio = base64.b64decode(d['audio_base64'])
    al = d.get('alignment') or d.get('normalized_alignment')
    return decodificar(audio), (palabras_desde_alineacion(al) if al else None)


def _post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', **headers})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f'Error {e.code} del servicio de voz: {e.read().decode(errors="ignore")[:400]}')
    except urllib.error.URLError as e:
        sys.exit(f'No pude conectar con el servicio de voz ({e.reason}). ¿Hay internet?')



def _a_sr(x, sr_in):
    """Remuestrea un array float32 mono a 44,1 kHz."""
    if sr_in == SR: return np.asarray(x, dtype=np.float32)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr_in), '-ac', '1', '-i', 'pipe:0', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'],
                       input=np.asarray(x, dtype=np.float32).tobytes(), capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


_KOKORO = None


def b_kokoro(texto, c):
    """Kokoro 82M local (sin internet, Apache-2.0). Usa fonética LATINOAMERICANA (es-419: «cinco» = sinco, no «thinco»)."""
    global _KOKORO
    try: from kokoro_onnx import Kokoro
    except ImportError: sys.exit('Falta kokoro-onnx: python3 scripts/instalar_voces.py --kokoro')
    d = os.path.join(os.path.expanduser('~'), '.cache', 'estudio-shorts', 'kokoro')
    m, v = os.path.join(d, 'kokoro-v1.0.onnx'), os.path.join(d, 'voices-v1.0.bin')
    if not (os.path.exists(m) and os.path.exists(v)): sys.exit('Falta el modelo de Kokoro: python3 scripts/instalar_voces.py --kokoro')
    if _KOKORO is None: _KOKORO = Kokoro(m, v)
    s_, sr_ = _KOKORO.create(texto, voice=c.get('voz') or 'ef_dora', speed=max(.6, min(1.5, c.get('velocidad', 1.0))), lang=c.get('fonetica', 'es-419'))
    return _a_sr(s_, sr_), None


def b_google(texto, c):
    """Google Cloud Text-to-Speech, voces Chirp 3 HD. `es-US` = español neutro latinoamericano. Clave: GOOGLE_TTS_API_KEY."""
    key = os.environ.get('GOOGLE_TTS_API_KEY')
    if not key: sys.exit('Define GOOGLE_TTS_API_KEY (clave de Google Cloud con la API «Cloud Text-to-Speech» activada).')
    voz = c.get('voz') or 'Charon'
    if '-' not in voz: voz = f'es-US-Chirp3-HD-{voz}'
    lang = '-'.join(voz.split('-')[:2])
    body = {'input': {'text': texto}, 'voice': {'languageCode': lang, 'name': voz},
            'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 24000, 'speakingRate': max(.5, min(1.6, c.get('velocidad', 1.0)))}}
    d = _post('https://texttospeech.googleapis.com/v1/text:synthesize', body, {'X-Goog-Api-Key': key})
    if 'audioContent' not in d: sys.exit('Respuesta inesperada de Google TTS: ' + json.dumps(d)[:300])
    return decodificar(base64.b64decode(d['audioContent'])), None


def b_azure(texto, c):
    """Azure Speech (las mismas voces neuronales de Edge, con SSML y estilos). Claves: AZURE_SPEECH_KEY y AZURE_SPEECH_REGION."""
    key, region = os.environ.get('AZURE_SPEECH_KEY'), os.environ.get('AZURE_SPEECH_REGION')
    if not (key and region): sys.exit('Define AZURE_SPEECH_KEY y AZURE_SPEECH_REGION (p. ej. eastus).')
    voz = c.get('voz') or 'es-CO-SalomeNeural'; loc = '-'.join(voz.split('-')[:2])
    rate = f"{int(round((c.get('velocidad', 1.0) - 1) * 100)):+d}%"
    cuerpo = f"<prosody rate='{rate}' pitch='{c.get('tono_azure', '+0%')}'>{_xml_escape(texto)}</prosody>"
    if c.get('azure_estilo'): cuerpo = f'<mstts:express-as style="{c["azure_estilo"]}">{cuerpo}</mstts:express-as>'   # estilo (cheerful, calm…) envuelve a prosody
    ssml = (f"<speak version='1.0' xml:lang='{loc}' xmlns='http://www.w3.org/2001/10/synthesis' xmlns:mstts='https://www.w3.org/2001/mstts'>"
            f"<voice name='{voz}'>{cuerpo}</voice></speak>")
    req = urllib.request.Request(f'https://{region}.tts.speech.microsoft.com/cognitiveservices/v1', data=ssml.encode('utf-8'),
                                 headers={'Ocp-Apim-Subscription-Key': key, 'Content-Type': 'application/ssml+xml',
                                          'X-Microsoft-OutputFormat': 'riff-24khz-16bit-mono-pcm', 'User-Agent': 'estudio-shorts'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return decodificar(r.read()), None
    except urllib.error.HTTPError as e: sys.exit(f'Error {e.code} de Azure Speech: {e.read().decode(errors="ignore")[:300]}')
    except urllib.error.URLError as e: sys.exit(f'No pude conectar con Azure ({e.reason}).')


_CBX = None


def b_chatterbox(texto, c):
    """Chatterbox multilingüe (MIT, local). Clona tu voz con una muestra de 7-10 s (--muestra mi_voz.wav). Necesita torch; mejor con GPU. EXPERIMENTAL."""
    global _CBX
    try:
        import torch
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    except ImportError: sys.exit('Falta chatterbox-tts: pip install chatterbox-tts   (usa torch; revisa su README para tu equipo)')
    if _CBX is None:
        dev = 'cuda' if torch.cuda.is_available() else ('mps' if getattr(torch.backends, 'mps', None) and torch.backends.mps.is_available() else 'cpu')
        _CBX = ChatterboxMultilingualTTS.from_pretrained(device=dev)
    kw = dict(language_id='es', exaggeration=c.get('exageracion', .5), cfg_weight=c.get('cfg', .5))
    if c.get('muestra'): kw['audio_prompt_path'] = c['muestra']
    wav = _CBX.generate(texto, **kw)
    return _a_sr(wav.squeeze().detach().cpu().numpy(), _CBX.sr), None


def b_comando(texto, c):
    """Enchufa CUALQUIER programa de voz: --comando "mi_tts --texto {texto} --salida {salida}" (o sin {texto}: lo recibe por stdin)."""
    tpl = c.get('comando')
    if not tpl: sys.exit('Falta --comando "programa --texto {texto} --salida {salida}"  ({salida} debe ser un .wav/.mp3)')
    salida = tempfile.mktemp(suffix='.wav'); toks = shlex.split(tpl); usa = any('{texto}' in t for t in toks)
    args = [t.replace('{texto}', texto).replace('{salida}', salida) for t in toks]
    r = subprocess.run(args, input=None if usa else texto.encode('utf-8'), capture_output=True)
    if r.returncode != 0 or not os.path.exists(salida): sys.exit('El comando de voz falló:\n' + r.stderr.decode(errors='ignore')[-400:])
    x = decodificar(salida); os.remove(salida); return x, None


def b_carpeta(texto, c):
    """Voz hecha a mano en cualquier web de IA (AI Studio, ElevenLabs…): un audio por frase en una carpeta (01.mp3, 02.mp3… en orden)."""
    carp = c.get('carpeta') or 'voces'
    if not os.path.isdir(carp): sys.exit(f'No existe la carpeta de voces «{carp}». Pon ahí un audio por frase, numerados en orden.')
    arch = sorted(f for f in os.listdir(carp) if f.lower().endswith(('.wav', '.mp3', '.m4a', '.ogg', '.flac', '.aac', '.webm', '.opus')))
    k = c['_indice']
    if k > len(arch): sys.exit(f'Faltan audios en «{carp}»: hay {len(arch)} y el guion tiene al menos {k} frases.')
    return decodificar(os.path.join(carp, arch[k - 1])), None


BACKENDS = {'espeak': b_espeak, 'piper': b_piper, 'edge': b_edge, 'gemini': b_gemini, 'elevenlabs': b_elevenlabs,
            'kokoro': b_kokoro, 'google': b_google, 'azure': b_azure, 'chatterbox': b_chatterbox, 'comando': b_comando, 'carpeta': b_carpeta}


def listar_voces(backend):
    if backend == 'edge':
        import edge_tts
        for v in asyncio.run(edge_tts.list_voices()):
            if v['Locale'].startswith('es-'): print(f"{v['ShortName']:28s} {v['Gender']:7s} {v['Locale']}")
    elif backend == 'gemini':
        print('Voces prediseñadas de Gemini TTS (comprueba la lista vigente en AI Studio): Kore, Puck, Charon, Zephyr, Fenrir, Orus, Leda, Aoede, Enceladus, Algenib…')
    else: print('Sin lista automática para', backend)


# ───────────── marcas por línea ─────────────
def leer_marcas(linea):
    pre = post = 0.0; lento = rapido = False
    for m in re.finditer(r'\[(pausa\s+([\d.]+)|lento|rapido|rápido)\]', linea):
        if m.group(2): 
            if m.start() == 0 or not linea[:m.start()].strip(): pre += float(m.group(2))
            else: post += float(m.group(2))
        elif m.group(1) == 'lento': lento = True
        else: rapido = True
    return re.sub(r'\[[^\]]*\]', '', linea).strip(), pre, post, lento, rapido


def silencio(seg): return np.zeros(int(seg * SR), np.float32)


# ───────────── principal ─────────────
def generar(guion, salida_wav, tiempos_json, cfg, pron=None):
    frases = dividir_frases(open(guion, encoding='utf-8').read())
    pron = pron or {}
    cursor = cfg.get('aire_inicial', 0.25); partes = [silencio(cursor)]
    palabras_all = []; info = []; usados_nativos = 0
    for k, linea in enumerate(frases, 1):
        texto, pre, post, lento, rapido = leer_marcas(linea)
        spoken = normalizar(texto, pron)
        c = dict(cfg); c['_indice'] = k
        if lento: c['velocidad'] = c.get('velocidad', 1.0) * 0.88; c['_lento'] = True
        if rapido: c['velocidad'] = c.get('velocidad', 1.0) * 1.1; c['_rapido'] = True
        print(f'  [{k}/{len(frases)}] {spoken[:70]}', flush=True)
        x, nativas = BACKENDS[cfg['backend']](spoken, c)
        x16 = decodificar_16k(x)
        a, b, _ = A.analizar(x16, 16000)
        ini_rec = max(0.0, a - 0.03); fin_rec = min(len(x) / SR, b + 0.06)
        trozo = x[int(ini_rec * SR):int(fin_rec * SR)].copy()
        f = min(len(trozo) // 4, int(SR * cfg.get('fundido_ms', 12) / 1000))      # fundidos de ~12 ms: sin clics en las uniones
        if f > 1: trozo[:f] *= np.linspace(0, 1, f, dtype=np.float32); trozo[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
        if pre: partes.append(silencio(pre)); cursor += pre
        pal = spoken.split()
        if nativas and len(nativas) >= max(1, len(pal) // 2):
            m = A.mapear_a_guion(pal, nativas); usados_nativos += 1
            tiempos = [(cursor + (s - ini_rec), cursor + (e - ini_rec)) for s, e in m]
            est = [{'t': p, 'ini': round(s, 3), 'fin': round(e, 3)} for p, (s, e) in zip(pal, tiempos)]
        else:
            est = A.estimar_array(pal, x16[int(ini_rec * 16000):int(fin_rec * 16000)], 16000, t0=cursor)
        palabras_all += est
        durac = len(trozo) / SR
        info.append({'texto': spoken, 'ini': round(cursor, 3), 'fin': round(cursor + durac, 3)})
        partes.append(trozo); cursor += durac
        gap = PAUSAS.get(spoken.rstrip()[-1:], 0.25) + post
        if k < len(frases): partes.append(silencio(gap)); cursor += gap
    partes.append(silencio(cfg.get('cola', 0.35))); cursor += cfg.get('cola', 0.35)
    audio = np.concatenate(partes)
    amb = cfg.get('ambiente_db', -62.0)
    if amb and amb < 0:   # «tono de sala»: un soplo casi inaudible evita el silencio digital absoluto entre frases (suena más real)
        rng = np.random.default_rng(3); ruido = np.convolve(rng.standard_normal(len(audio)), np.ones(6) / 6, mode='same').astype(np.float32)
        audio = audio + ruido / (np.sqrt((ruido ** 2).mean()) + 1e-9) * (10 ** (amb / 20))
    pico = float(np.max(np.abs(audio)) or 1)
    if pico > 0.97: audio *= 0.97 / pico
    crudo = salida_wav if not cfg.get('perfil') else os.path.splitext(salida_wav)[0] + '_cruda.wav'
    guardar_wav(audio, crudo)
    if cfg.get('perfil'):
        import mejorar_voz
        mejorar_voz.mejorar(crudo, salida_wav, cfg['perfil'], 1.0, False, cfg.get('sala', 0.0), 0.0, cfg.get('lufs', -16))
    metodo = ('palabras nativas del servicio + frases exactas' if usados_nativos == len(frases) else
              'frases exactas + palabras estimadas por sílabas y pausas') if frases else '-'
    out = {'metodo': metodo, 'duracion': round(len(audio) / SR, 3), 'palabras': palabras_all, 'frases': info}
    json.dump(out, open(tiempos_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(os.path.dirname(os.path.abspath(salida_wav)), 'guion_voz.txt'), 'w', encoding='utf-8').write('\n'.join(i['texto'] for i in info) + '\n')
    return out


def decodificar_16k(x44):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0', '-f', 'f32le', '-ar', '16000', '-ac', '1', '-'],
                       input=x44.astype(np.float32).tobytes(), capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--guion'); ap.add_argument('--backend', choices=sorted(BACKENDS))
    ap.add_argument('--voz'); ap.add_argument('--estilo', help='gemini: cómo debe sonar (p. ej. "Di con voz grave y cálida")')
    ap.add_argument('--modelo'); ap.add_argument('--velocidad', type=float)
    ap.add_argument('--tono', help='edge: p. ej. -20Hz (más grave)')
    ap.add_argument('--perfil', help='mejorar_voz: locucion|energico|calido|grabada|neutro|ninguno (por defecto locucion)')
    ap.add_argument('--sala', type=float)
    ap.add_argument('--salida', default='public/voz.wav'); ap.add_argument('--tiempos', default='tiempos.json')
    ap.add_argument('--carpeta', help='backend carpeta: carpeta con un audio por frase')
    ap.add_argument('--comando', help='backend comando: "programa --texto {texto} --salida {salida}"')
    ap.add_argument('--muestra', help='chatterbox: audio de 7-10 s de TU voz para clonarla (solo con tu permiso)')
    ap.add_argument('--ambiente-db', type=float, dest='ambiente_db', help='tono de sala en dBFS (por defecto -62; 0 = desactivar)')
    ap.add_argument('--pron', help='archivo pronunciaciones.json'); ap.add_argument('--config', help='voz.json con estos mismos ajustes')
    ap.add_argument('--listar-voces', metavar='BACKEND'); ap.add_argument('--probar', action='store_true', help='sintetiza una frase corta para comprobar el servicio')
    a = ap.parse_args()
    if a.listar_voces: listar_voces(a.listar_voces); sys.exit(0)
    # prioridad: opciones de la línea de comandos > --config voz.json > valores por defecto
    cfg = {'backend': 'espeak', 'voz': None, 'estilo': None, 'modelo': None, 'velocidad': 1.0, 'tono': '+0Hz', 'perfil': 'locucion', 'sala': 0.0}
    if a.config and os.path.exists(a.config): cfg.update({k: v for k, v in json.load(open(a.config, encoding='utf-8')).items() if v is not None})
    for k in ('backend', 'voz', 'estilo', 'modelo', 'velocidad', 'tono', 'perfil', 'sala', 'carpeta', 'comando', 'muestra', 'ambiente_db'):
        if getattr(a, k) is not None: cfg[k] = getattr(a, k)
    if cfg.get('perfil') in (None, 'ninguno'): cfg['perfil'] = None
    if a.probar:
        x, nat = BACKENDS[cfg['backend']]('Hola, esta es una prueba de voz para el short.', dict(cfg))
        guardar_wav(x, 'prueba_voz.wav'); print(f'✔ prueba_voz.wav ({len(x) / SR:.1f} s; palabras nativas: {"sí" if nat else "no"})'); sys.exit(0)
    if not a.guion: sys.exit('Falta --guion guion.txt')
    r = generar(a.guion, a.salida, a.tiempos, cfg, cargar_pron(a.pron))
    print(f'✔ {a.salida} ({r["duracion"]} s) · {a.tiempos} · método: {r["metodo"]}\n  Texto leído → guion_voz.txt (si difiere de tu guion, usa ese como guion.txt)')
