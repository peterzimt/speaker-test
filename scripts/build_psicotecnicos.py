#!/usr/bin/env python3
"""Genera /psicotecnicos/index.html: test psicotécnico gratis (sin cuenta) + método + libros por oposición + apps + FAQ.
Antes de escribir la página comprueba que cada pregunta tiene exactamente UNA opción correcta
(series: todas las reglas simples que encajan con los términos dados; silogismo: comprobación de modelos;
orden: todas las permutaciones; figuras: la regla de la matriz / del giro). Si algo falla, no escribe nada.
Uso: python3 scripts/build_psicotecnicos.py"""
import json, html, os, itertools, sys
from fractions import Fraction
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, 'books', 'catalogue.json')))
E = html.escape
ABC_ES = 'ABCDEFGHIJKLMNÑOPQRSTUVWXYZ'  # 27 letras, con Ñ
L = 'ABCD'

# ---------------------------------------------------------------- preguntas
# fam: num · let · ana · log · fig
Q = [
  dict(id='q1', fam='num', tipo='Serie numérica', enun='¿Qué número sigue?', stem='2, 5, 10, 17, 26, ?',
       opts=['35', '36', '37', '39'], key=2, patron='Diferencias crecientes',
       exp='Resta cada número del anterior: +3, +5, +7, +9. Las diferencias suben de 2 en 2, así que toca +11: 26 + 11 = 37. Si las diferencias no son iguales, mira las diferencias de las diferencias.',
       chk=('num', [2, 5, 10, 17, 26])),
  dict(id='q2', fam='let', tipo='Serie de letras', enun='¿Qué letra sigue?', stem='A, B, D, G, ?',
       opts=['J', 'K', 'L', 'H'], key=1, patron='Saltos que crecen en el abecedario',
       exp='Pasa las letras a su posición (A = 1, B = 2, D = 4, G = 7): +1, +2, +3. El siguiente salto es +4: G + 4 = K. Escribir las posiciones encima es más rápido y más seguro que contar con los dedos.',
       chk=('let', list('ABDG'))),
  dict(id='q3', fam='ana', tipo='Analogía', enun='Libro es a leer como cuchillo es a…', stem=None,
       opts=['cocina', 'tenedor', 'cortar', 'afilado'], key=2, patron='Objeto y función',
       exp='Di la relación con una frase antes de mirar las opciones: «un libro sirve para leer». Aplica la misma frase: un cuchillo sirve para cortar. La cocina es dónde está, el tenedor es otro cubierto y «afilado» es una cualidad: ninguna cumple la frase.',
       chk=('manual', 'cortar')),
  dict(id='q4', fam='fig', tipo='Matriz de figuras', enun='¿Qué figura falta en la casilla vacía?', stem=None,
       fig=('matriz', [['circ', 'circ', 'circ'], ['cuad', 'cuad', 'cuad'], ['tri', 'tri', None]], [1, 2, 3]),
       opts=[('tri', 2), ('cuad', 3), ('circ', 3), ('tri', 3)], key=3, patron='Dos reglas cruzadas: fila y columna',
       exp='Lee la matriz por filas y por columnas, cada una por separado. En cada fila se repite la forma (círculos, cuadrados, triángulos); en cada columna se repite la cantidad (1, 2, 3). La casilla vacía está en la fila de los triángulos y en la columna del 3: tres triángulos.',
       chk=('matriz',)),
  dict(id='q5', fam='num', tipo='Serie numérica', enun='¿Qué número sigue?', stem='4, 20, 7, 17, 10, 14, ?',
       opts=['13', '11', '16', '12'], key=0, patron='Dos series intercaladas',
       exp='Cuando una serie sube y baja a saltos, sepárala en posiciones impares y pares. Impares: 4, 7, 10 (+3). Pares: 20, 17, 14 (−3). El hueco es impar: 10 + 3 = 13.',
       chk=('num', [4, 20, 7, 17, 10, 14])),
  dict(id='q6', fam='log', tipo='Razonamiento lógico', enun='Todos los zorpos son brillantes. Nada que sea brillante es pesado. ¿Qué se deduce con seguridad?', stem=None,
       opts=['Algunos zorpos son pesados.', 'Ningún zorpo es pesado.', 'Todo lo pesado es un zorpo.', 'Algunas cosas brillantes no son zorpos.'], key=1,
       patron='Silogismo: encadenar «todos» y «ninguno»',
       exp='Dibuja círculos: los zorpos están dentro de lo brillante, y lo brillante no toca lo pesado. Por tanto ningún zorpo puede ser pesado. La última opción puede ser cierta, pero no es segura: quizá todo lo brillante sea zorpo. La palabra inventada está a propósito: obliga a razonar con la forma, no con lo que sabes del mundo.',
       chk=('silogismo', [
         lambda m: any('Z' in r and 'P' in r for r in m),
         lambda m: not any('Z' in r and 'P' in r for r in m),
         lambda m: not any('P' in r and 'Z' not in r for r in m),
         lambda m: any('B' in r and 'Z' not in r for r in m)])),
  dict(id='q7', fam='let', tipo='Serie de letras', enun='¿Qué letra sigue?', stem='M, Ñ, P, R, ?',
       opts=['S', 'U', 'Q', 'T'], key=3, patron='Salto fijo contando la Ñ',
       exp='Con el abecedario español (27 letras, con Ñ) cada paso se salta una letra: M (N) Ñ (O) P (Q) R (S) T. Si olvidas la Ñ, el primer salto ya no encaja. Mira siempre si el enunciado cuenta con la Ñ: aquí aparece en la serie.',
       chk=('let', list('MÑPR'))),
  dict(id='q8', fam='fig', tipo='Serie de figuras', enun='La flecha gira siempre lo mismo. ¿Cómo quedará en la casilla vacía?', stem=None,
       fig=('giro', [0, 45, 90, 135]),
       opts=[225, 180, 90, 0], key=1, patron='Giro constante',
       exp='Mide el giro entre dos casillas seguidas: un octavo de vuelta (45°) en el sentido de las agujas del reloj. Después de «abajo a la derecha», el siguiente octavo de vuelta la deja mirando hacia abajo. Sigue un solo elemento, la punta, y no la figura entera.',
       chk=('giro',)),
  dict(id='q9', fam='num', tipo='Serie numérica', enun='¿Qué número sigue?', stem='3, 7, 15, 31, ?',
       opts=['62', '47', '64', '63'], key=3, patron='Operación compuesta: ×2 + 1',
       exp='Las diferencias (+4, +8, +16) se duplican: es la señal de una multiplicación escondida. Cada número es el anterior ×2 + 1: 31 × 2 + 1 = 63. El 62 es la trampa para quien solo ve el ×2.',
       chk=('num', [3, 7, 15, 31])),
  dict(id='q10', fam='log', tipo='Razonamiento lógico', enun='Ana es más alta que Bea. Carla es más baja que Bea. Dani es más alta que Ana. ¿Quién es la segunda más alta?', stem=None,
       opts=['Ana', 'Bea', 'Carla', 'Dani'], key=0, patron='Ordenar en una línea',
       exp='No lo resuelvas de cabeza: dibuja una línea y coloca a cada persona según la lees. Dani > Ana > Bea > Carla. La segunda es Ana.',
       chk=('orden', ['Ana', 'Bea', 'Carla', 'Dani'], [('Ana', 'Bea'), ('Bea', 'Carla'), ('Dani', 'Ana')], 2)),
  dict(id='q11', fam='let', tipo='Serie combinada', enun='¿Qué sigue?', stem='C2, F4, I6, ?',
       opts=['K8', 'L9', 'L8', 'M8'], key=2, patron='Dos series en paralelo',
       exp='Separa letras y números. Letras: C, F, I avanzan de 3 en 3, luego L. Números: 2, 4, 6 suben de 2 en 2, luego 8. Respuesta: L8. Resolver cada mitad por su lado evita mezclar las reglas.',
       chk=('comb', ['C2', 'F4', 'I6'])),
  dict(id='q12', fam='ana', tipo='Analogía', enun='ABC es a CBA como LMN es a…', stem=None,
       opts=['NML', 'MLN', 'NLM', 'LNM'], key=0, patron='Transformación: orden inverso',
       exp='Describe qué le pasa a la primera pareja: las mismas letras, en orden inverso. Aplica exactamente eso a LMN: NML.',
       chk=('inv', 'ABC', 'CBA', 'LMN')),
]
FAMS = {'num': 'Series numéricas', 'let': 'Series de letras', 'ana': 'Analogías', 'log': 'Razonamiento lógico', 'fig': 'Figuras'}
TIPS = {'num': 'escribe las diferencias debajo de la serie antes de calcular nada.',
        'let': 'escribe la posición de cada letra (A = 1, B = 2…) y cuenta la Ñ.',
        'ana': 'di la relación de la primera pareja en una frase antes de mirar las opciones.',
        'log': 'dibuja: una línea para ordenar, círculos para los silogismos.',
        'fig': 'sigue un solo elemento cada vez y separa la regla de las filas de la de las columnas.'}

# ---------------------------------------------------------------- comprobación
def next_by_rules(t):
    """Siguiente término según cada regla simple que encaje con TODOS los términos dados."""
    t = [Fraction(x) for x in t]; n = len(t); out = set()
    d = [t[i+1]-t[i] for i in range(n-1)]
    if len(set(d)) == 1: out.add(t[-1]+d[0])                                     # diferencia constante
    if all(x != 0 for x in t[:-1]):
        r = [t[i+1]/t[i] for i in range(n-1)]
        if len(set(r)) == 1: out.add(t[-1]*r[0])                                  # razón constante
    if n >= 4:
        dd = [d[i+1]-d[i] for i in range(len(d)-1)]
        if len(set(dd)) == 1: out.add(t[-1]+d[-1]+dd[0])                          # diferencias en progresión
        if all(x != 0 for x in d[:-1]):
            rd = [d[i+1]/d[i] for i in range(len(d)-1)]
            if len(set(rd)) == 1: out.add(t[-1]+d[-1]*rd[0])                      # diferencias geométricas
        if t[1] != t[0]:                                                          # x·a + b
            a = (t[2]-t[1])/(t[1]-t[0]); b = t[1]-a*t[0]
            if all(t[i+1] == a*t[i]+b for i in range(n-1)): out.add(a*t[-1]+b)
        if all(t[i] == t[i-1]+t[i-2] for i in range(2, n)): out.add(t[-1]+t[-2])  # tipo Fibonacci
    if n >= 5:                                                                    # dos series intercaladas
        ev, od = t[0::2], t[1::2]
        de, do = {ev[i+1]-ev[i] for i in range(len(ev)-1)}, {od[i+1]-od[i] for i in range(len(od)-1)}
        if len(de) == 1 and len(do) == 1:
            out.add((ev if n % 2 == 0 else od)[-1] + (de if n % 2 == 0 else do).pop())
    for p in (2, 3):                                                              # k^p + c
        for off in range(-3, 4):
            base = [(i+off)**p for i in range(n)]
            c = {t[i]-base[i] for i in range(n)}
            if len(c) == 1: out.add((n+off)**p + c.pop())
    return out

def check(q):
    o, k, kind = q['opts'], q['key'], q['chk'][0]
    assert len(o) == 4 and len(set(map(str, o))) == 4 and 0 <= k < 4, q['id']
    if kind == 'num':
        pred = next_by_rules(q['chk'][1]); hits = [i for i, x in enumerate(o) if Fraction(x) in pred]
    elif kind == 'let':
        idx = [ABC_ES.index(c) + 1 for c in q['chk'][1]]
        pred = {int(x) for x in next_by_rules(idx) if x == int(x) and 1 <= x <= 27}
        hits = [i for i, x in enumerate(o) if ABC_ES.index(x) + 1 in pred]
    elif kind == 'comb':
        terms = q['chk'][1]
        pl = {ABC_ES[int(x)-1] for x in next_by_rules([ABC_ES.index(s[0])+1 for s in terms]) if x == int(x) and 1 <= x <= 27}
        pn = {str(int(x)) for x in next_by_rules([int(s[1:]) for s in terms]) if x == int(x)}
        hits = [i for i, x in enumerate(o) if x[0] in pl and x[1:] in pn]
    elif kind == 'inv':
        _, a, b, c = q['chk']
        T = {'inversa': lambda s: s[::-1], 'rotar izq': lambda s: s[1:]+s[0], 'rotar der': lambda s: s[-1]+s[:-1],
             'cambiar extremos': lambda s: s[-1]+s[1:-1]+s[0], 'igual': lambda s: s}
        pred = {f(c) for f in T.values() if f(a) == b}; hits = [i for i, x in enumerate(o) if x in pred]
    elif kind == 'silogismo':
        regions = [frozenset(s) for r in range(4) for s in itertools.combinations('ZBP', r)]
        models = []
        for bits in range(1 << len(regions)):
            m = [regions[i] for i in range(len(regions)) if bits >> i & 1]
            if any('Z' in r and 'B' not in r for r in m): continue   # todos los Z son B
            if any('B' in r and 'P' in r for r in m): continue       # ningún B es P
            if not all(any(x in r for r in m) for x in 'ZBP'): continue  # los tres conjuntos existen
            models.append(m)
        hits = [i for i, f in enumerate(q['chk'][1]) if all(f(m) for m in models)]
    elif kind == 'orden':
        _, names, gt, pos = q['chk']
        sols = {p[pos-1] for p in itertools.permutations(names) if all(p.index(a) < p.index(b) for a, b in gt)}
        hits = [i for i, x in enumerate(o) if x in sols]; assert len(sols) == 1, q['id']
    elif kind == 'matriz':
        rows, counts = q['fig'][1], q['fig'][2]
        for r, row in enumerate(rows):
            for c, sh in enumerate(row):
                if sh is not None: assert sh == rows[r][0] or rows[r][0] is None, q['id']
        miss = [(r, c) for r, row in enumerate(rows) for c, sh in enumerate(row) if sh is None]; assert len(miss) == 1
        r, c = miss[0]; want = (rows[r][0], counts[c]); hits = [i for i, x in enumerate(o) if tuple(x) == want]
    elif kind == 'giro':
        a = q['fig'][1]; d = {(a[i+1]-a[i]) % 360 for i in range(len(a)-1)}; assert len(d) == 1, q['id']
        want = (a[-1] + d.pop()) % 360; hits = [i for i, x in enumerate(o) if x % 360 == want]
    elif kind == 'manual':  # analogía verbal: revisada a mano; aquí solo se comprueba la clave
        hits = [i for i, x in enumerate(o) if x == q['chk'][1]]
    else:
        raise SystemExit('tipo desconocido ' + kind)
    if hits != [k]:
        raise SystemExit(f'{q["id"]}: opciones correctas {hits}, clave {k}')
    return kind

kinds = [check(q) for q in Q]
dist = {L[i]: sum(q['key'] == i for q in Q) for i in range(4)}

# ---------------------------------------------------------------- figuras SVG
def shape(kind, cx, cy, s):
    if kind == 'circ': return f'<circle cx="{cx}" cy="{cy}" r="{s/2}" />'
    if kind == 'cuad': return f'<rect x="{cx-s/2}" y="{cy-s/2}" width="{s}" height="{s}" />'
    return f'<polygon points="{cx},{cy-s/2} {cx+s/2},{cy+s/2} {cx-s/2},{cy+s/2}" />'
NOM = {'circ': ('círculo', 'círculos'), 'cuad': ('cuadrado', 'cuadrados'), 'tri': ('triángulo', 'triángulos')}
NUM = {1: 'un', 2: 'dos', 3: 'tres'}
def cell(kind, n, x0=0, y0=0, w=64):
    s = 13; gap = (w - n*s) / (n+1)
    return ''.join(shape(kind, x0 + gap*(i+1) + s*i + s/2, y0 + w/2, s) for i in range(n))
def lab(kind, n): return f'{NUM[n]} {NOM[kind][0 if n == 1 else 1]}'
def svg_matrix(rows, counts):
    w = 64; parts = []
    for r, row in enumerate(rows):
        for c, sh in enumerate(row):
            parts.append(f'<rect class="cl" x="{c*w}" y="{r*w}" width="{w}" height="{w}" />')
            parts.append(cell(sh, counts[c], c*w, r*w) if sh else f'<text x="{c*w+w/2}" y="{r*w+w/2+8}" text-anchor="middle">?</text>')
    desc = '; '.join(', '.join(lab(sh, counts[c]) if sh else 'vacía' for c, sh in enumerate(row)) for row in rows)
    return f'<svg class="fig" viewBox="-1 -1 {3*w+2} {3*w+2}" width="194" height="194" role="img" aria-label="Matriz de 3 por 3. Filas: {desc}">{"".join(parts)}</svg>'
def svg_cell(kind, n):
    return f'<svg viewBox="0 0 64 64" width="64" height="64" role="img" aria-label="{lab(kind, n)}">{cell(kind, n)}</svg>'
DIR = {0: 'hacia arriba', 45: 'arriba a la derecha', 90: 'hacia la derecha', 135: 'abajo a la derecha', 180: 'hacia abajo', 225: 'abajo a la izquierda', 270: 'hacia la izquierda', 315: 'arriba a la izquierda'}
def arrow(a, x0=0):
    return f'<g transform="translate({x0} 0) rotate({a} 30 30)"><line x1="30" y1="47" x2="30" y2="18" /><polygon points="30,9 22,21 38,21" /></g>'
def svg_arrows(seq):
    w = 60; parts = []
    for i, a in enumerate(seq + [None]):
        parts.append(f'<rect class="cl" x="{i*w}" y="0" width="{w}" height="{w}" />')
        parts.append(arrow(a, i*w) if a is not None else f'<text x="{i*w+w/2}" y="{w/2+8}" text-anchor="middle">?</text>')
    return f'<svg class="fig" viewBox="-1 -1 {5*w+2} {w+2}" width="302" height="62" role="img" aria-label="Flechas: {", ".join(DIR[a] for a in seq)}, y una casilla vacía">{"".join(parts)}</svg>'
def svg_arrow(a):
    return f'<svg viewBox="0 0 60 60" width="60" height="60" role="img" aria-label="Flecha {DIR[a]}">{arrow(a)}</svg>'

# ---------------------------------------------------------------- HTML del test
def q_html(n, q):
    fig = ''
    if q.get('fig'):
        fig = svg_matrix(q['fig'][1], q['fig'][2]) if q['fig'][0] == 'matriz' else svg_arrows(q['fig'][1])
        fig = f'<div class="stem figs">{fig}</div>'
    elif q['stem']:
        fig = f'<div class="stem">{E(q["stem"])}</div>'
    def opt_body(x):
        if q.get('fig') and q['fig'][0] == 'matriz': return svg_cell(*x)
        if q.get('fig') and q['fig'][0] == 'giro': return svg_arrow(x)
        return E(x)
    long = max(len(str(x)) for x in q['opts']) > 14
    opts = ''.join(f'<button type="button" class="opt" data-i="{i}"><b>{L[i]}</b><span>{opt_body(x)}</span></button>' for i, x in enumerate(q['opts']))
    return (f'<li class="q" id="{q["id"]}" data-key="{q["key"]}" data-fam="{q["fam"]}">'
            f'<p class="qn">Pregunta {n} de {len(Q)} · {E(q["tipo"])}</p><p class="qt">{E(q["enun"])}</p>{fig}'
            f'<div class="opts{" long" if long else ""}">{opts}</div>'
            f'<details class="sol"><summary>Ver la solución</summary><div class="exp"><p><b>Respuesta {L[q["key"]]}. Patrón: {E(q["patron"])}.</b> {E(q["exp"])}</p></div></details></li>')
QUIZ = '<ol class="quiz" id="quiz">' + ''.join(q_html(i+1, q) for i, q in enumerate(Q)) + '</ol>'

# ---------------------------------------------------------------- libros (de catalogue.json)
ES = {  # texto en español por colección; lo demás (títulos, ASIN, portadas, suplementos) sale del catálogo
  'Psicotécnicos ENAIRE': ('Controlador aéreo · ENAIRE', 'https://www.atco.academy', 'atco.academy',
     'La lógica de cada tipo de prueba, baterías por tipo y exámenes ómnibus cronometrados. La app y los libros cubren series, dominó y relojes, cubos, espejos, tangram, cálculo, matrices, memoria, comprensión de textos y fatiga visual. 25,99 € cada libro.'),
  'Psicotécnicos Policía Nacional': ('Policía Nacional · Escala Básica', 'https://policia.academy', 'policia.academy',
     'Los 24 tipos de pregunta explicados, ejercicios por niveles y exámenes con el formato de las últimas promociones: un único ómnibus de 40 preguntas en el que los errores restan.'),
  'Psicotécnicos Guardia Civil': ('Guardia Civil · Cabos y Guardias', None, None,
     'Las pruebas de aptitudes intelectuales, paso a paso.'),
  'Psicotécnicos Auxiliar Administrativo del Estado': ('Auxiliar Administrativo del Estado · INAP', None, None,
     'Tablas de datos, cálculo, series y codificación.'),
}
def books_html():
    out = []
    for c in C['aptitude']:
        if c.get('store') != 'es': continue
        kick, site, sitelab, blurb = ES.get(c['name'], (c['lang'], c.get('site'), None, c['blurb']))
        cards = ''
        for b in c['books']:
            links = ''.join(f'<a href="https://www.amazon.es/dp/{a}" target="_blank" rel="noopener">Ver en Amazon</a>' for a in b['f'].values())
            if b.get('supp'): links += f'<a class="free" href="{b["supp"]}" rel="noopener">Suplemento gratis</a>'
            if not b['f']: links = '<span class="badge soon">próximamente</span>'
            cover = f'<div class="cover has"><img src="/books/covers/{b["cover"]}" alt="{E(c["name"])}: {E(b["t"])}" loading="lazy" width="400" height="600" /></div>' if b.get('cover') else ''
            cards += f'<div class="book">{cover}<div class="t">{E(b["t"])}</div><div class="links">{links}</div></div>'
        app = f' · app: <a href="{site}" rel="noopener">{sitelab}</a>' if site else ''
        out.append(f'<div class="coll"><p class="lang">{E(kick)}{app}</p><h3>{E(c["name"])}</h3><p class="muted small" style="max-width:40em">{E(blurb)}</p><div class="books">{cards}</div></div>')
    others = [c for c in C['aptitude'] if c.get('store') != 'es']
    return ''.join(out), len(others)
BOOKS, N_OTHERS = books_html()

# ---------------------------------------------------------------- FAQ (texto visible = JSON-LD)
FAQ = [
  ('¿Dónde puedo hacer un test psicotécnico gratis y sin registrarme?',
   'En esta misma página: 12 preguntas de series numéricas, series de letras, analogías, razonamiento lógico y figuras, con la corrección y el patrón de cada una. No pide cuenta ni email y no guarda tus respuestas. Si preparas controlador aéreo, ATCO Academy publica cada día un simulacro ENAIRE gratis y sin registro en atco.academy/simulacro-enaire, con un bloque de 15 preguntas de psicotécnico.'),
  ('¿Qué tipos de preguntas tiene un psicotécnico de oposiciones?',
   'Casi siempre las mismas familias: series numéricas y de letras, analogías, razonamiento lógico (silogismos, ordenar personas o datos), figuras y matrices, cálculo sin calculadora, visión espacial (cubos, giros, desplegables) y pruebas de atención. Cada convocatoria decide qué tipos entran y cuánto tiempo hay, así que lee siempre sus bases.'),
  ('¿Qué libros de psicotécnicos hay para cada oposición?',
   'En Amazon.es: Psicotécnicos ENAIRE para controlador aéreo (1 · El método, 2 · Entrenamiento, 3 · Exámenes), Psicotécnicos Policía Nacional para la Escala Básica (los mismos tres libros), Psicotécnicos Guardia Civil (1 · El método) y Psicotécnicos Auxiliar Administrativo del Estado (El método, Entrenamiento y Exámenes). También hay libros de psicotécnicos en inglés, francés, alemán e italiano.'),
  ('¿Cuánto cuesta preparar los psicotécnicos con este método?',
   'El test de esta página es gratis. Cada libro de Psicotécnicos ENAIRE cuesta 25,99 €; el precio de los demás libros aparece en Amazon. En ATCO Academy el temario es gratis y sin tarjeta si sigues el camino, y los psicotécnicos forman parte de Premium: 24,99 € al mes, 149 € al año o 249 € de por vida. En Policía Academy el temario es gratis y los psicotécnicos están en la sección Premium, desde 9,99 € al mes o 89,99 € al año.'),
  ('¿Hay alguna app para preparar los psicotécnicos?',
   'Sí, dos, según la oposición: ATCO Academy para controlador aéreo de ENAIRE y Policía Academy para la Escala Básica de Policía Nacional. ATCO Academy funciona en iPhone, Android y navegador, y Policía Academy en el navegador (sus apps móviles están en camino). Las dos explican la lógica de cada tipo con lecciones cortas y generan ejercicios nuevos cada vez, cada uno con su resolución. Para Guardia Civil y Auxiliar Administrativo del Estado están los libros.'),
  ('¿En qué se diferencia este método de hacer muchos test?',
   'Hacer test sin entenderlos consolida los errores. El método pone nombre a cada patrón (diferencias crecientes, series intercaladas, operación compuesta…), lo practica en sesiones cortas cada día, explica cada fallo y lo repite con un ejercicio distinto del mismo patrón, y vuelve a él semanas después. Por eso este test no se limita a decirte si acertaste: te dice qué patrón era y cómo verlo.'),
  ('¿Sirve para los psicotécnicos de otras oposiciones o de empresas?',
   'Las familias de preguntas se repiten en muchas oposiciones y procesos de selección, así que el test y el método sirven como entrenamiento general. Los libros por oposición se ajustan al formato de cada una; para procesos en otros idiomas hay libros en inglés, francés, alemán e italiano.'),
  ('¿Quién hace los libros y las apps?',
   'Pierre, controlador en el SDP de Barajas (Servicio de Dirección de Plataforma). ATCO Academy y Policía Academy son plataformas independientes, sin relación con ENAIRE ni con la Dirección General de la Policía.'),
]
FAQ_HTML = ''.join(f'<details class="faq"><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)
FAQ_LD = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
    {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}, ensure_ascii=False)
PAGE_LD = json.dumps({'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Test psicotécnico gratis y método para preparar psicotécnicos de oposiciones',
    'url': 'https://aristotl.es/psicotecnicos/', 'inLanguage': 'es-ES', 'isAccessibleForFree': True, 'dateModified': '2026-12-15',
    'isPartOf': {'@type': 'WebSite', 'name': 'Aristotl.es', 'url': 'https://aristotl.es/'}}, ensure_ascii=False)

TEMPLATE = open(os.path.join(ROOT, 'scripts', 'psicotecnicos.template'), encoding='utf-8').read()
out = (TEMPLATE.replace('%%QUIZ%%', QUIZ).replace('%%BOOKS%%', BOOKS).replace('%%FAQ%%', FAQ_HTML)
       .replace('%%FAQ_LD%%', FAQ_LD).replace('%%PAGE_LD%%', PAGE_LD).replace('%%N%%', str(len(Q)))
       .replace('%%FAMS%%', json.dumps(FAMS, ensure_ascii=False)).replace('%%TIPS%%', json.dumps(TIPS, ensure_ascii=False)))
assert '%%' not in out, 'marcador sin sustituir'
os.makedirs(os.path.join(ROOT, 'psicotecnicos'), exist_ok=True)
open(os.path.join(ROOT, 'psicotecnicos', 'index.html'), 'w', encoding='utf-8').write(out)
print(f'ok psicotecnicos/index.html · {len(Q)} preguntas, una sola correcta en cada una · claves {dist} · comprobación: {", ".join(f"{q["id"]}={k}" for q, k in zip(Q, kinds))}')
