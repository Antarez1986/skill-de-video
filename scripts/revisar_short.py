#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONTROL DE CALIDAD del short ya renderizado. Úsalo SIEMPRE antes de dar el video por terminado.

  python3 scripts/revisar_short.py --video salida/short.mp4 --storyboard storyboard.json --guion guion.txt --salida revision

Hace:
  1) Datos técnicos (1080x1920, fps, duración, audio) y sonoridad (objetivo ≈ -14 LUFS, pico < -1 dB)
  2) Detecta fotogramas negros y trozos congelados
  3) Revisa el GUION (palabras, ritmo, cifras, frases largas, frase final) y el STORYBOARD (duración de planos, cámara, variedad)
  4) Saca fotogramas de cada escena y crea hojas de contacto JPG en <salida>/  → ABRE las hojas y MÍRALAS (colisiones, cortes, texto fuera de zona segura, personajes flotando)
  5) Escribe <salida>/informe.md con ✅ / ⚠ / ❌
Código de salida 1 si hay ❌.
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True); ap.add_argument('--storyboard'); ap.add_argument('--guion')
    ap.add_argument('--tiempos'); ap.add_argument('--salida', default='revision')
    ap.add_argument('--leccion', action='store_true', help='short educativo (mates, ciencia): no avisa por muchas cifras ni por pocos fondos distintos')
    ap.add_argument('--palabras-min', type=int, default=100); ap.add_argument('--palabras-max', type=int, default=130)
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    ok, avisos, errores = [], [], []

    # 1) técnico
    pr = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,r_frame_rate',
              '-of', 'json', a.video])
    info = json.loads(pr.stdout or '{}'); dur = float(info.get('format', {}).get('duration', 0))
    v = next((s for s in info.get('streams', []) if s['codec_type'] == 'video'), {}); au = next((s for s in info.get('streams', []) if s['codec_type'] == 'audio'), None)
    w, h = v.get('width', 0), v.get('height', 0)
    if h > w and abs(w / h - 9 / 16) < .01: ok.append(f'Formato vertical 9:16 ({w}x{h})')
    else: errores.append(f'Formato {w}x{h}: un Short debe ser vertical 9:16 (1080x1920)')
    if w and w < 1000: avisos.append(f'Resolución baja ({w}x{h}): parece un borrador. Renderiza sin --borrador para publicar')
    if dur > 180: errores.append(f'Dura {dur:.0f}s: Shorts permite hasta 3 min, pero los de historia rinden mejor entre 25 y 60 s')
    elif dur > 60: avisos.append(f'Dura {dur:.0f}s: más de 60 s. Si es posible, recorta (retención)')
    else: ok.append(f'Duración {dur:.1f}s')
    if not au: errores.append('El video NO tiene audio')
    else:
        r = run(['ffmpeg', '-i', a.video, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
        m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr); pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r.stderr)
        if m:
            lufs = float(m[-1]); (ok if -17 <= lufs <= -11 else avisos).append(f'Sonoridad {lufs:.1f} LUFS (objetivo ≈ -14)')
        if pk and float(pk[-1]) > -0.5: avisos.append(f'Pico de audio {pk[-1]} dBFS: riesgo de saturación')

    # 2) negro / congelado
    r = run(['ffmpeg', '-i', a.video, '-vf', 'blackdetect=d=0.15:pix_th=0.06,freezedetect=n=-55dB:d=1.2', '-an', '-f', 'null', '-'])
    negros = re.findall(r'black_start:([\d.]+).*?black_end:([\d.]+)', r.stderr)
    cong = re.findall(r'freeze_start: ([\d.]+)', r.stderr)
    if negros: avisos.append('Fotogramas negros en: ' + ', '.join(f'{float(x):.1f}-{float(y):.1f}s' for x, y in negros))
    else: ok.append('Sin fotogramas negros')
    if cong: avisos.append('Imagen congelada ≥1.2 s desde: ' + ', '.join(f'{float(x):.1f}s' for x in cong) + ' → añade cámara/animación')
    else: ok.append('Sin tramos congelados')

    # 2b) ritmo visual: cortes, zonas sin movimiento
    try:
        import analisis_visual as AV
        rv = AV.analizar(a.video)
        if rv:
            AV.grafica(rv, os.path.join(a.salida, 'ritmo.png'))
            (ok if 14 <= rv['planos_por_min'] <= 50 else avisos).append(f"Pulso de montaje: {len(rv['cortes'])} cambios bruscos (cortes, golpes de cámara, flashes) = {rv['planos_por_min']:.0f}/min; ideal 14-50 en un short narrado")
            if rv['zonas_muertas']: avisos.append('Zonas con poco movimiento (≥1,8 s): ' + ', '.join(f'{x:.1f}-{y:.1f}s' for x, y in rv['zonas_muertas']) + ' → añade cámara, entrada animada o cambia de plano')
            else: ok.append('Sin zonas muertas: siempre pasa algo en pantalla')
    except Exception as ex:
        avisos.append(f'No pude analizar el ritmo visual ({type(ex).__name__})')

    # 3) guion
    if a.guion and os.path.exists(a.guion):
        t = open(a.guion, encoding='utf-8').read().strip(); pal = t.split()
        n = len(pal)
        (ok if a.palabras_min <= n <= a.palabras_max else avisos).append(f'Guion: {n} palabras (ideal {a.palabras_min}-{a.palabras_max} para ~45-50 s)')
        if dur > 0:
            ritmo = n / max(1, dur - .9); (ok if 2.0 <= ritmo <= 3.4 else avisos).append(f'Ritmo de locución ≈ {ritmo:.1f} palabras/s (ideal 2.2–3.2)')
        frases = [f.strip() for f in re.split(r'(?<=[.!?…])\s+', t) if f.strip()]
        largas = [f for f in frases if len(f.split()) > 14]
        (avisos if largas else ok).append(f'{len(largas)} frases de más de 14 palabras: «{largas[0][:60]}…»' if largas else 'Frases cortas (≤14 palabras)')
        cifras = re.findall(r'\d[\d.,]*|\b(?:uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|cien|mil|millones?)\b', t.lower())
        if not a.leccion: (ok if len(cifras) <= 3 else avisos).append(f'{len(cifras)} cifras/números en el guion (máx. 3, si no se olvidan)')
        if frases and len(frases[-1].split()) > 12: avisos.append('La última frase es larga: debe ser corta y citable')
        else: ok.append('Última frase corta')
        if frases and len(frases[0].split()) > 12: avisos.append('La primera frase (gancho) es larga: ≤ 12 palabras')

    # 4) storyboard
    if a.storyboard and os.path.exists(a.storyboard):
        sb = json.load(open(a.storyboard, encoding='utf-8')); es = sb['escenas']
        t0 = 0.0; planos = []
        for i, e in enumerate(es):
            d = e.get('_dur')
            planos.append((i, e))
        sin_mov = [i + 1 for i, e in planos if not e.get('camara') and not any(c.get('x') is not None and isinstance(c.get('x'), list) for c in e.get('capas', [])) and not e.get('golpes')]
        (avisos if sin_mov else ok).append(('Escenas sin cámara ni movimiento: ' + ', '.join(map(str, sin_mov))) if sin_mov else 'Todas las escenas tienen cámara o movimiento')
        fondos = {tuple(c.get('ruta', '') for c in e.get('capas', []) if c.get('parallax', 1) < .5 and c.get('tipo', 'imagen') == 'imagen') for e in es}
        if not a.leccion: (ok if len(fondos) >= max(2, len(es) // 3) else avisos).append(f'{len(fondos)} fondos distintos en {len(es)} escenas (varía para que no se vea repetido)')
        def tipo_cam(e):
            cm = e.get('camara', {}) or {}
            if cm.get('preset'): return cm['preset']
            z = cm.get('zoom')
            if isinstance(z, list) and len(z) == 2 and all(isinstance(v, (int, float)) for v in z): return 'zoom_in' if z[1] > z[0] else 'zoom_out'
            if cm.get('x') or cm.get('y'): return 'paneo'
            return 'estatica'
        tcs = [tipo_cam(e) for e in es]
        if len(es) >= 5:
            top = max(set(tcs), key=tcs.count)
            (avisos if tcs.count(top) / len(es) > .6 else ok).append(f'Movimientos de cámara: {dict((k, tcs.count(k)) for k in sorted(set(tcs)))} — varía (empuje, retirada, paneo, mano, vértigo…)')
        trans = {e.get('transicion', {}).get('tipo', 'corte') for e in es[1:]}
        (ok if len(trans) >= 2 else avisos).append('Transiciones: ' + ', '.join(sorted(trans)))
        if len(es) < 5: avisos.append(f'Solo {len(es)} escenas: un short de 45 s suele tener 10-18 planos (cambia de plano cada 2-4 s)')
        ys = sb.get('subtitulos', {}).get('y', .70)
        (ok if .5 <= ys <= .76 else avisos).append(f'Subtítulos a y={ys}: zona segura = 0.50-0.76 (la interfaz de YouTube tapa abajo y arriba)')

    # 5) fotogramas
    from PIL import Image, ImageDraw
    n_pts = max(8, int(dur // 2.5)); tiempos = [min(dur - .05, 0.35)] + [dur * (i + .5) / n_pts for i in range(n_pts)] + [max(0, dur - .4)]
    arch = []
    for i, tt in enumerate(tiempos):
        p = os.path.join(a.salida, f'_f{i:02d}.jpg')
        run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{tt:.2f}', '-i', a.video, '-frames:v', '1', '-vf', 'scale=360:-1', p])
        if os.path.exists(p): arch.append((tt, p))
    hojas = []
    for k in range(0, len(arch), 8):
        grp = arch[k:k + 8]; im0 = Image.open(grp[0][1]); W, H = im0.size
        hoja = Image.new('RGB', (W * 4, H * 2), (0, 0, 0)); d = ImageDraw.Draw(hoja)
        for j, (tt, p) in enumerate(grp):
            hoja.paste(Image.open(p), ((j % 4) * W, (j // 4) * H)); d.rectangle(((j % 4) * W, (j // 4) * H, (j % 4) * W + 70, (j // 4) * H + 16), fill=(0, 0, 0))
            d.text(((j % 4) * W + 3, (j // 4) * H + 3), f't={tt:.1f}s', fill=(255, 225, 74))
        ruta = os.path.join(a.salida, f'hoja_{k // 8 + 1}.jpg'); hoja.save(ruta, quality=85); hojas.append(ruta)
    for _, p in arch: os.remove(p)

    # informe
    L = ['# Informe de revisión', '', f'Video: `{a.video}` · {dur:.1f} s', '']
    L += [f'- ✅ {x}' for x in ok] + [f'- ⚠ {x}' for x in avisos] + [f'- ❌ {x}' for x in errores]
    L += ['', '## Ritmo visual', 'Gráfica: `' + os.path.join(a.salida, 'ritmo.png') + '` (amarillo = movimiento, verde = cortes, rojo = zonas muertas).']
    L += ['', '## Revisión visual (obligatoria)', 'Abre estas hojas y comprueba: personajes con los pies en el suelo, nada cortado, subtítulos legibles y dentro de la zona segura, '
          'sin objetos tapando la cara, cambios de plano con sentido, ningún fondo repetido seguido.', ''] + [f'- `{h}`' for h in hojas]
    open(os.path.join(a.salida, 'informe.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    sys.exit(1 if errores else 0)


if __name__ == '__main__':
    main()
