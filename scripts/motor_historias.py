#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MOTOR DE HISTORIAS — convierte un TEMA en la estructura de una historia con giro (y un borrador de guion).

  # ver lo que hay
  python3 scripts/motor_historias.py --listar

  # crear la estructura + borrador de guion para un tema
  python3 scripts/motor_historias.py --tema "la tabla del 7" --arco mision_aprendiz \\
      --protagonista sakura --antagonista mago_del_caos --escenario bambu --lugar "el puente de bambú" \\
      --pregunta "¿Cómo cruzó Sakura un puente de 7 por 8 tablones?" --problema "contar 56 tablones antes del amanecer" \\
      --regla "7 por 8 es 7 por 4, doblado" --hechos "7 por 4 es 28|28 y 28 suman 56|Con el doble se cruza dos veces más rápido" \\
      --remate "Dividir el problema es la mitad de resolverlo." --salida shorts/tabla7

  # revisar un guion (palabras, gancho, cifras, frases largas, marcas sin rellenar)
  python3 scripts/motor_historias.py --validar shorts/tabla7/guion.txt --palabras 115

Salida en --salida: historia.json (ficha), guion-borrador.txt (texto), beats.json (qué frase es de qué momento), brief.md (guía para pulir).
El motor NO inventa datos: usa solo lo que tú pases en --hechos/--regla/--pregunta. Lo que falte queda como «…» para que lo escribas
tú (o el agente) con datos verificados. Luego: generar_storyboard.py convierte guion + beats en storyboard.json.
"""
import argparse, json, os, re, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..'))
DATA = os.path.join(RAIZ, 'data')


def cargar(nombre):
    with open(os.path.join(DATA, nombre), encoding='utf-8') as f:
        return json.load(f)


def palabras(t):
    return re.findall(r"[\wÁÉÍÓÚÜÑáéíóúüñ]+(?:[-'][\wÁÉÍÓÚÜÑáéíóúüñ]+)*", t)


def frases(t):
    t = re.sub(r'\s+', ' ', t.strip())
    return [x.strip() for x in re.split(r'(?<=[.!?…])\s+', t) if x.strip()]


NOMBRES = {'sakura': 'Sakura', 'sakura_hd': 'Sakura', 'kage': 'Kage', 'mago_del_caos': 'el Mago del Caos'}


def nombre_de(p):
    return NOMBRES.get(p, p.replace('_', ' ').title())


def listar():
    arcos = cargar('arcos-narrativos.json')['arcos']; esc = cargar('escenarios.json')['escenarios']
    per = cargar('perspectivas.json')['perspectivas']; pers = cargar('personajes.json')['personajes']
    print('ARCOS:');  [print(f"  {k:20s} {v['nombre']}  → {v['para']}") for k, v in arcos.items()]
    print('ESCENARIOS:', ', '.join(esc)); print('PERSPECTIVAS:', ', '.join(per)); print('PERSONAJES:', ', '.join(pers))


def rellenar(plantilla, slots):
    """Devuelve la frase con slots, o None si falta algún slot."""
    usados = re.findall(r'\{(\w+)\}', plantilla)
    if any(not slots.get(u) for u in usados):
        return None
    t = plantilla.format(**slots).strip()
    t = re.sub(r'\ba el\b', 'al', t); t = re.sub(r'\bde el\b', 'del', t)
    return t[0].upper() + t[1:] if t else t


def construir(args):
    arco = cargar('arcos-narrativos.json')['arcos'][args.arco]
    rnd = random.Random(args.semilla)
    hechos = [h.strip() for h in (args.hechos or '').split('|') if h.strip()]
    slots = dict(prota=nombre_de(args.protagonista), antag=nombre_de(args.antagonista) if args.antagonista else '',
                 tema=args.tema, lugar=args.lugar, pregunta=args.pregunta, problema=args.problema, regla=args.regla,
                 h1=hechos[0] if len(hechos) > 0 else '', h2=hechos[1] if len(hechos) > 1 else '',
                 h3=hechos[2] if len(hechos) > 2 else '', remate=args.remate)
    # quitar el punto final de los slots para no duplicar
    for k in slots: slots[k] = slots[k].rstrip('.') if isinstance(slots[k], str) and k not in ('pregunta', 'remate') else slots[k]
    guion, beats, vacios = [], [], 0
    for b in arco['beats']:
        presupuesto = max(6, round(b['peso'] * args.palabras)); usadas = 0; elegidas = []; slots_usados = set()
        for p in b['plantillas']:  # respeta el orden natural de la plantilla
            ss = set(re.findall(r'\{(\w+)\}', p))
            if ss & slots_usados: continue          # no repetir el mismo dato dentro del momento
            f = rellenar(p, slots)
            if f is None: continue
            slots_usados |= {x for x in ss if x in ('regla', 'h1', 'h2', 'h3', 'remate', 'pregunta', 'problema')}
            if not re.search(r'[.!?…]$', f): f += '.'
            n = len(palabras(f))
            if usadas and usadas + n > presupuesto + 3: continue
            elegidas.append(f); usadas += n
            if usadas >= presupuesto: break
        if not elegidas:
            base = b['plantillas'][0]
            f = re.sub(r'\{\w+\}', '«…»', base.format_map({k: '{' + k + '}' for k in slots})); f = re.sub(r'\{\w+\}', '«…»', f)
            if not re.search(r'[.!?…]$', f): f += '.'
            elegidas = [f]; vacios += 1
        for f in elegidas:
            for sub in frases(f):          # una entrada por frase real (así beats.json coincide con voz.py y generar_storyboard.py)
                guion.append(sub); beats.append(b['id'])
    return arco, guion, beats, vacios


def validar(texto, objetivo=115, tolerancia=6):
    prob = []; avis = []
    fs = frases(texto); n = len(palabras(texto))
    if not fs: return ['❌ el guion está vacío'], []
    if abs(n - objetivo) > tolerancia: (prob if abs(n - objetivo) > 15 else avis).append(f'{"❌" if abs(n-objetivo)>15 else "⚠"} {n} palabras (objetivo {objetivo}±{tolerancia}; ≈{n/2.6:.0f} s de voz)')
    if len(palabras(fs[0])) > 12: prob.append(f'❌ el gancho tiene {len(palabras(fs[0]))} palabras (máx. 12): «{fs[0]}»')
    if re.match(r'\s*(hola|buenas|bienvenid|en este video|hoy vamos)', texto.lower()): prob.append('❌ empieza con saludo/intro: abre directo con el gancho')
    cifras = sorted(set(re.findall(r'\d+(?:[.,]\d+)?', texto)), key=float if False else str)
    if len(cifras) > 3: avis.append(f'⚠ {len(cifras)} cifras distintas ({", ".join(cifras)}): máx. 3 para que se entienda')
    for f in fs:
        if len(palabras(f)) > 16: avis.append(f'⚠ frase larga ({len(palabras(f))} palabras): «{f[:70]}…»')
    if len(palabras(fs[-1])) > 14: avis.append(f'⚠ el remate es largo ({len(palabras(fs[-1]))} palabras): debe poder citarse')
    if '«' in texto or '…»' in texto: prob.append('❌ quedan marcas «…» sin rellenar')
    if not any(re.search(r'[¿?]', f) for f in fs[:2]) and not re.search(r'\b(nadie|nunca|solo|decían|secreto|imposible)\b', ' '.join(fs[:2]).lower()):
        avis.append('⚠ el gancho no abre una pregunta ni una tensión clara')
    ini = [f.split()[0].lower() for f in fs if f.split()]
    for w in set(ini):
        if ini.count(w) >= 4: avis.append(f'⚠ {ini.count(w)} frases empiezan con «{w}»: varía el ritmo')
    return prob, avis


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--listar', action='store_true')
    ap.add_argument('--validar', metavar='GUION.TXT')
    ap.add_argument('--tema'); ap.add_argument('--arco', default='mision_aprendiz')
    ap.add_argument('--protagonista', default='sakura_hd'); ap.add_argument('--antagonista', default='mago_del_caos')
    ap.add_argument('--escenario', default='noche'); ap.add_argument('--lugar', default='')
    ap.add_argument('--pregunta', default=''); ap.add_argument('--problema', default=''); ap.add_argument('--regla', default='')
    ap.add_argument('--hechos', default=''); ap.add_argument('--remate', default='')
    ap.add_argument('--palabras', type=int, default=115); ap.add_argument('--semilla', type=int, default=1)
    ap.add_argument('--salida')
    a = ap.parse_args()
    if a.listar: return listar()
    if a.validar:
        prob, avis = validar(open(a.validar, encoding='utf-8').read(), a.palabras)
        for x in prob + avis: print(x)
        print('\n' + ('✅ guion listo' if not prob else f'{len(prob)} problema(s) a corregir antes de grabar la voz'))
        return sys.exit(1 if prob else 0)
    if not a.tema: ap.error('falta --tema (o usa --listar / --validar)')
    if a.arco not in cargar('arcos-narrativos.json')['arcos']: ap.error('arco desconocido; usa --listar')
    arco, guion, beats, vacios = construir(a)
    texto = ' '.join(guion)
    prob, avis = validar(texto, a.palabras)
    out = a.salida or os.path.join('shorts', re.sub(r'[^a-z0-9]+', '-', a.tema.lower()).strip('-'))
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'guion-borrador.txt'), 'w', encoding='utf-8').write(texto + '\n')
    json.dump(dict(frases=guion, beats=beats), open(os.path.join(out, 'beats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ficha = dict(tema=a.tema, arco=a.arco, arco_nombre=arco['nombre'], giro=arco['giro'], protagonista=a.protagonista, antagonista=a.antagonista,
                 escenario=a.escenario, lugar=a.lugar, palabras_objetivo=a.palabras, palabras_borrador=len(palabras(texto)),
                 beats=[dict(id=b['id'], funcion=b['funcion'], guia=b['guia'], palabras=round(b['peso'] * a.palabras), planos=b['planos']) for b in arco['beats']])
    json.dump(ficha, open(os.path.join(out, 'historia.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    md = [f'# Brief — {a.tema}', f'Arco: **{arco["nombre"]}** · giro: {arco["giro"]}', f'Objetivo: ~{a.palabras} palabras (≈{a.palabras/2.6:.0f} s)', '']
    for b in arco['beats']:
        md.append(f'## {b["id"]} (~{round(b["peso"]*a.palabras)} palabras) — {b["funcion"]}')
        md.append(f'- Guía: {b["guia"]}'); md.append(f'- Planos sugeridos: {", ".join(b["planos"])}')
        md.append('- Borrador: ' + ' '.join(f for f, bb in zip(guion, beats) if bb == b['id'])); md.append('')
    md += ['## Pendiente', '- Rellenar las marcas «…» con datos verificados (2 fuentes) y anotarlas en NOTAS.md.', '- Pulir el borrador a voz natural, frases cortas; ejecutar `--validar`.']
    open(os.path.join(out, 'brief.md'), 'w', encoding='utf-8').write('\n'.join(md))
    print(f'Creado en {out}/: historia.json · guion-borrador.txt · beats.json · brief.md')
    print(f'Borrador: {len(palabras(texto))} palabras · marcas por rellenar: {vacios} beat(s)')
    for x in prob + avis: print(' ', x)
    print('\n' + texto)
    print('\nSiguiente: pule el borrador → guion.txt, graba voz.wav, y ejecuta generar_storyboard.py')


if __name__ == '__main__':
    main()
