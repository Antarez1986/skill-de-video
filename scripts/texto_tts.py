#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prepara el texto del guion para que una voz sintética lo lea bien en español.

  python3 scripts/texto_tts.py guion.txt                 # muestra el texto normalizado
  python3 scripts/texto_tts.py guion.txt --salida guion_voz.txt

Hace: números → palabras («1964» → «mil novecientos sesenta y cuatro», «3,5» → «tres coma cinco»),
símbolos («a² + b² = c²» → «a al cuadrado más b al cuadrado igual a c al cuadrado», «%», «×», «°»),
unidades («5 m» → «cinco metros»), siglos en romanos («siglo XIX»), abreviaturas («EE. UU.», «a. C.»)
y pronunciaciones propias (archivo `pronunciaciones.json` del proyecto: {"Jalón": "Jalón", "Wi-Fi": "guifi"}).
Marcas de dirección que entiende generar_voz.py:  [pausa 0.5]  (silencio exacto)  ·  [lento] / [rapido] (para esa frase).
"""
import argparse, json, os, re, sys

U = ['cero', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce', 'trece',
     'catorce', 'quince', 'dieciséis', 'diecisiete', 'dieciocho', 'diecinueve', 'veinte', 'veintiuno', 'veintidós',
     'veintitrés', 'veinticuatro', 'veinticinco', 'veintiséis', 'veintisiete', 'veintiocho', 'veintinueve']
D = {3: 'treinta', 4: 'cuarenta', 5: 'cincuenta', 6: 'sesenta', 7: 'setenta', 8: 'ochenta', 9: 'noventa'}
C = {1: 'ciento', 2: 'doscientos', 3: 'trescientos', 4: 'cuatrocientos', 5: 'quinientos', 6: 'seiscientos',
     7: 'setecientos', 8: 'ochocientos', 9: 'novecientos'}


def _menos_mil(n):
    if n < 30: return U[n]
    if n < 100:
        d, u = divmod(n, 10); return D[d] + ('' if u == 0 else ' y ' + U[u])
    if n == 100: return 'cien'
    c, r = divmod(n, 100); return C[c] + ('' if r == 0 else ' ' + _menos_mil(r))


def entero(n):
    if n < 0: return 'menos ' + entero(-n)
    if n < 1000: return _menos_mil(n)
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        pre = 'mil' if m == 1 else _menos_mil(m).replace('uno', 'un').replace('veintiuno', 'veintiún') + ' mil'
        return pre + ('' if r == 0 else ' ' + _menos_mil(r))
    if n < 10 ** 12:
        m, r = divmod(n, 1_000_000)
        pre = 'un millón' if m == 1 else entero(m).replace('uno', 'un') + ' millones'
        return pre + ('' if r == 0 else ' ' + entero(r))
    return str(n)


UNIDADES = {'km': ('kilómetro', 'kilómetros'), 'm': ('metro', 'metros'), 'cm': ('centímetro', 'centímetros'),
            'mm': ('milímetro', 'milímetros'), 'kg': ('kilo', 'kilos'), 'g': ('gramo', 'gramos'),
            's': ('segundo', 'segundos'), 'min': ('minuto', 'minutos'), 'h': ('hora', 'horas'),
            '€': ('euro', 'euros'), '$': ('dólar', 'dólares')}
ROMANOS = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}


def romano(s):
    t = 0
    for i, ch in enumerate(s):
        v = ROMANOS[ch]; t += -v if i + 1 < len(s) and ROMANOS[s[i + 1]] > v else v
    return t


def _num(m):
    txt = m.group(0)
    sig = m.string[m.end():m.end() + 1]
    if re.fullmatch(r'\d{1,3}(\.\d{3})+', txt): return entero(int(txt.replace('.', '')))
    if re.fullmatch(r'\d+[,.]\d+', txt):
        a, b = re.split(r'[,.]', txt); return entero(int(a)) + ' coma ' + ' '.join(entero(int(c)) if c != '0' else 'cero' for c in b) if len(b) == 1 else entero(int(a)) + ' coma ' + entero(int(b))
    return entero(int(txt))


def normalizar(t, pron=None):
    # pronunciaciones propias
    for k, v in (pron or {}).items():
        if not k.startswith('_') and isinstance(v, str): t = re.sub(r'(?<!\w)' + re.escape(k) + r'(?!\w)', v, t, flags=re.IGNORECASE)
    # abreviaturas
    t = re.sub(r'\bEE\.?\s?UU\.?', 'Estados Unidos', t)
    t = re.sub(r'\ba\.\s?C\.?', 'antes de Cristo', t); t = re.sub(r'\bd\.\s?C\.?', 'después de Cristo', t)
    for a, b in (('Dr.', 'doctor'), ('Dra.', 'doctora'), ('Sr.', 'señor'), ('Sra.', 'señora'), ('etc.', 'etcétera'), ('aprox.', 'aproximadamente')):
        t = t.replace(a, b)
    # siglos
    t = re.sub(r'\b([Ss]iglo)\s+([IVXLCDM]+)\b', lambda m: f'{m.group(1)} {entero(romano(m.group(2)))}', t)
    # símbolos matemáticos
    t = t.replace('²', ' al cuadrado').replace('³', ' al cubo').replace('×', ' por ').replace('÷', ' entre ')
    t = re.sub(r'\s*\+\s*', ' más ', t); t = re.sub(r'(?<=\w)\s*=\s*(?=\w)', ' igual a ', t)
    t = re.sub(r'(\d)\s*°', r'\1 grados', t); t = t.replace('%', ' por ciento')
    # unidades tras número
    def unidad(m):
        n = m.group(1); u = m.group(2); sing = re.fullmatch(r'1', n) is not None
        return f"{n} {UNIDADES[u][0 if sing else 1]}"
    t = re.sub(r'(\d+(?:[.,]\d+)?)\s?(km|kg|cm|mm|min|m|g|s|h|€|\$)(?![A-Za-zÁ-ú])', unidad, t)
    # números
    t = re.sub(r'\d{1,3}(?:\.\d{3})+|\d+[,.]\d+|\d+', _num, t)
    # «uno/veintiuno» delante de un sustantivo → «un/veintiún» (salvo palabras de enlace)
    enlace = r'(?:y|o|más|menos|por|entre|igual|coma|al|de|a|es|son|mil|en|con|para|que|cuando|como)\b'
    t = re.sub(r'\b(veintiuno)\b(?=\s+(?!' + enlace + r')[a-záéíóúñ])', 'veintiún', t)
    t = re.sub(r'\b(uno)\b(?=\s+(?!' + enlace + r')[a-záéíóúñ])', 'un', t)
    return re.sub(r'[ \t]+', ' ', t).strip()


def cargar_pron(ruta=None):
    """Une el diccionario de la skill (data/pronunciacion.json → "palabras") con el de tu proyecto
    (pronunciaciones.json, plano: {"palabra": "cómo suena"}). El del proyecto manda."""
    out = {}
    aqui = os.path.dirname(os.path.abspath(__file__))
    base = os.path.join(aqui, '..', 'data', 'pronunciacion.json')
    if os.path.exists(base):
        try: out.update(json.load(open(base, encoding='utf-8')).get('palabras', {}))
        except Exception: pass
    for p in (ruta, 'pronunciaciones.json'):
        if p and os.path.exists(p):
            try: out.update({k: v for k, v in json.load(open(p, encoding='utf-8')).items() if not k.startswith('_')})
            except Exception: pass
    return out


def dividir_frases(texto):
    """Una frase por línea si el guion ya viene así; si no, divide por puntuación final."""
    lineas = [l.strip() for l in texto.splitlines() if l.strip()]
    if len(lineas) > 1: return lineas
    return [f.strip() for f in re.split(r'(?<=[.!?…])\s+', texto.strip()) if f.strip()]


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('guion'); ap.add_argument('--salida'); ap.add_argument('--pron')
    a = ap.parse_args()
    txt = open(a.guion, encoding='utf-8').read()
    out = '\n'.join(normalizar(f, cargar_pron(a.pron)) for f in dividir_frases(txt)) + '\n'
    if a.salida: open(a.salida, 'w', encoding='utf-8').write(out); print('→', a.salida)
    else: print(out)
