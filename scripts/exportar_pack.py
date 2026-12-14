#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PACK DE ENTREGA: deja todo listo para subir (y reutilizar en otras plataformas).

  python3 scripts/exportar_pack.py --video salida/short.mp4 --tiempos tiempos.json --salida entrega \\
      --titulo "El truco ninja de las escaleras" --descripcion "…" --hashtags "#shorts,#matematicas" --portada-texto "5 METROS" --formatos 1x1,16x9

Crea en --salida:
  short.mp4 (copia)  ·  subtitulos.srt / subtitulos.vtt (para subirlos como subtítulos reales a YouTube: accesibilidad + SEO)
  portada_1080x1920.jpg (el mejor fotograma)  ·  miniatura_1280x720.jpg (con título, fondo desenfocado)
  short_1x1.mp4 / short_16x9.mp4 (fondo desenfocado; para Instagram/Facebook/YouTube horizontal)  ·  publicacion.md (título, descripción, etiquetas, lista de comprobación)
"""
import argparse, json, os, re, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def tc(t, vtt=False):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d}{"." if vtt else ","}{ms:03d}'


def cues(palabras, max_pal=7, max_seg=2.8, max_car=42):
    out = []; cur = []
    for p in palabras:
        cur.append(p); txt = ' '.join(x['t'] for x in cur)
        fin = p['t'].rstrip()[-1:] in '.!?…' or len(cur) >= max_pal or p['fin'] - cur[0]['ini'] > max_seg or len(txt) > max_car
        if fin: out.append(cur); cur = []
    if cur: out.append(cur)
    return [(g[0]['ini'], g[-1]['fin'] + .12, ' '.join(x['t'] for x in g)) for g in out]


def mejor_fotograma(video, dur, salida):
    """Elige el fotograma más «interesante» (contraste + color) entre el 5 % y el 80 % del video."""
    mejor = (-1, 0.5)
    for k in range(14):
        t = dur * (.05 + .75 * k / 13)
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', video, '-frames:v', '1', '-vf', 'scale=144:-1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        a = np.frombuffer(r.stdout, dtype=np.uint8)
        if a.size < 100: continue
        a = a.reshape(-1, 3).astype(np.float32); sat = (a.max(axis=1) - a.min(axis=1)).mean(); con = a.mean(axis=1).std()
        v = con + sat * .7
        if v > mejor[0]: mejor = (v, t)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{mejor[1]:.2f}', '-i', video, '-frames:v', '1', '-q:v', '2', salida], check=True)
    return mejor[1]


def miniatura(portada, salida, texto):
    p = Image.open(portada).convert('RGB'); W, H = 1280, 720
    bg = p.resize((W, int(p.height * W / p.width))).crop((0, (int(p.height * W / p.width) - H) // 2, W, (int(p.height * W / p.width) - H) // 2 + H)).filter(ImageFilter.GaussianBlur(22))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (10, 6, 30)), .35)
    fg = p.resize((int(p.width * H / p.height), H)); bg.paste(fg, ((W - fg.width) // 2 + 250, 0))
    if texto:
        d = ImageDraw.Draw(bg); f = ImageFont.truetype(os.path.join(RAIZ, 'fuentes', 'LilitaOne-Regular.ttf'), 150)
        palabras = texto.upper().split(); lineas = [texto.upper()] if len(palabras) < 3 else [' '.join(palabras[:len(palabras) // 2 + 1]), ' '.join(palabras[len(palabras) // 2 + 1:])]
        y = H / 2 - len(lineas) * 85
        for l in lineas:
            while d.textlength(l, font=f) > 640 and f.size > 60: f = ImageFont.truetype(os.path.join(RAIZ, 'fuentes', 'LilitaOne-Regular.ttf'), f.size - 8)
            d.text((60, y), l, font=f, fill=(255, 225, 74), stroke_width=12, stroke_fill=(26, 11, 46)); y += f.size * 1.05
    bg.save(salida, quality=92)


def formato(video, salida, w, h):
    vf = (f'[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=28:6,eq=brightness=-.08[bg];'
          f'[0:v]scale=-2:{h}[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-filter_complex', vf, '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'copy', '-movflags', '+faststart', salida], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True); ap.add_argument('--tiempos'); ap.add_argument('--salida', default='entrega')
    ap.add_argument('--titulo', default=''); ap.add_argument('--descripcion', default=''); ap.add_argument('--hashtags', default='#shorts')
    ap.add_argument('--portada-texto', default=''); ap.add_argument('--formatos', default='', help='1x1,16x9 (separados por comas)')
    a = ap.parse_args(); os.makedirs(a.salida, exist_ok=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', a.video], capture_output=True, text=True).stdout.strip())
    hechos = []
    shutil.copy(a.video, os.path.join(a.salida, 'short.mp4')); hechos.append('short.mp4')
    if a.tiempos and os.path.exists(a.tiempos):
        pal = json.load(open(a.tiempos, encoding='utf-8'))['palabras']; cs = cues(pal)
        open(os.path.join(a.salida, 'subtitulos.srt'), 'w', encoding='utf-8').write(''.join(f'{i}\n{tc(x)} --> {tc(y)}\n{t}\n\n' for i, (x, y, t) in enumerate(cs, 1)))
        open(os.path.join(a.salida, 'subtitulos.vtt'), 'w', encoding='utf-8').write('WEBVTT\n\n' + ''.join(f'{tc(x, True)} --> {tc(y, True)}\n{t}\n\n' for x, y, t in cs))
        hechos += ['subtitulos.srt', 'subtitulos.vtt']
    p = os.path.join(a.salida, 'portada_1080x1920.jpg'); t = mejor_fotograma(a.video, dur, p); hechos.append(f'portada_1080x1920.jpg (fotograma a {t:.1f} s)')
    miniatura(p, os.path.join(a.salida, 'miniatura_1280x720.jpg'), a.portada_texto); hechos.append('miniatura_1280x720.jpg')
    for f in [x for x in a.formatos.split(',') if x]:
        w, h = {'1x1': (1080, 1080), '16x9': (1920, 1080), '4x5': (1080, 1350)}.get(f, (None, None))
        if w: formato(a.video, os.path.join(a.salida, f'short_{f}.mp4'), w, h); hechos.append(f'short_{f}.mp4')
    pub = ['# Publicación', '', f'**Título** ({len(a.titulo)} car., ideal ≤ 60): {a.titulo or "_escríbelo: gancho claro, sin clickbait falso_"}', '',
           '**Descripción**', a.descripcion or '_2-3 líneas + fuentes de los datos + frase final citable_', '', f'**Etiquetas:** {a.hashtags.replace(",", " ")}', '',
           f'**Duración:** {dur:.1f} s', '', '## Antes de subir', '- [ ] Subir como Short (vertical, ≤ 3 min) y adjuntar `subtitulos.srt` como subtítulos',
           '- [ ] Portada: `portada_1080x1920.jpg`  ·  Miniatura (si la plataforma la pide): `miniatura_1280x720.jpg`',
           '- [ ] ¿Voz sintética muy realista o imágenes realistas? → marcar «contenido alterado o sintético» al subir',
           '- [ ] ¿Dirigido a niños? → marcar «contenido para niños»', '- [ ] Fuentes verificadas en la descripción', '', '## Archivos'] + [f'- {h}' for h in hechos]
    open(os.path.join(a.salida, 'publicacion.md'), 'w', encoding='utf-8').write('\n'.join(pub) + '\n')
    print('✔ Pack en', a.salida); [print('  ·', h) for h in hechos]


if __name__ == '__main__':
    main()
