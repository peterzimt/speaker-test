#!/usr/bin/env python3
"""Genera la biblioteca /books a partir de books/catalogue.json (base en inglés; las traducciones vendrán después).
Uso: python3 scripts/build_books.py"""
import json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, 'books', 'catalogue.json')))
E = html.escape
HEAD = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title}</title>
<meta name="description" content="{desc}" />
<meta name="theme-color" content="#FFFFFF" />
<link rel="canonical" href="https://aristotl.es/books/{path}" />
<meta property="og:site_name" content="Aristotl.es" /><meta property="og:title" content="{title}" /><meta property="og:description" content="{desc}" />
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css" />
</head>
<body>
<div class="wrap">
  <nav class="topnav">
    <a href="/" class="brand">aristotl<i>.es</i></a>
    <div class="navlinks">
      <a href="/books/" aria-current="page">Books</a>
      <a href="/speaker-profile-quiz.html">Speaker test</a>
      <a href="/coaching.html">Coaching</a>
      <a href="/meetup.html">Madrid meetup</a>
    </div>
  </nav>
  <div class="meander"></div>
'''
FOOT = '''  <footer>
    <p><a href="/">The method</a> · <a href="/books/">The library</a> · <a href="/speaker-profile-quiz.html">Speaker test</a> · <a href="/privacy.html">Privacy</a></p>
    <p>Preparing a selection exam? <a href="/psicotecnicos/" hreflang="es">Test psicotécnico gratis</a> (in Spanish) · Air traffic control: <a href="https://www.atco.academy" rel="noopener">atco.academy</a> · Spanish National Police: <a href="https://policia.academy" rel="noopener">policia.academy</a></p>
  </footer>
</div>
</body>
</html>
'''
SECTIONS = {
  'languages': {'file': 'languages.html', 'color': 'var(--c-lang)', 'kicker': 'Languages', 'h1': 'Learn a language <em>like a story</em>',
    'sub': 'Courses written as a diary you want to keep reading: short daily lessons in dialogues, the translation opposite, and audio to listen and repeat.',
    'desc': 'Language courses written as stories: 15-minute lessons in dialogues, translation opposite, corrected exercises and free audio.'},
  'aviation': {'file': 'aviation.html', 'color': 'var(--c-avia)', 'kicker': 'Aviation', 'h1': 'Read the sky <em>at a glance</em>',
    'sub': 'Spotter guides for the big airports, an aviation alphabet for little pilots, and aviation English for controllers and pilots.',
    'desc': 'Spotter guides to recognise airliners at 17 airports, an aviation ABC for children and aviation English books.'},
  'aptitude': {'file': 'aptitude-tests.html', 'color': 'var(--c-apt)', 'kicker': 'Aptitude tests', 'h1': 'Aptitude tests, <em>one pattern at a time</em>',
    'sub': 'Every question type named, explained and drilled from level 1 to exam level, then full timed papers. In Spanish, English, French, German and Italian.',
    'desc': 'Aptitude and psychometric test books: the method, graded drills and full timed exams, in five languages.',
    'cta': ('<a class="card" href="/psicotecnicos/" hreflang="es" style="display:block;max-width:560px;margin-top:26px;text-decoration:none;border-color:var(--terra)">'
            '<span class="num">Free · in Spanish · no account</span><h3 style="font-size:26px">Test psicotécnico gratis <span class="badge soon">try it →</span></h3>'
            '<p>12 questions: number and letter series, analogies, logic and figures, each answer explained by its pattern. Then the books and apps for each Spanish exam.</p></a>')},
}
EXTRA = {
  'audio': ('Listen', '3 free audio lessons', 'Each character with their own voice. Listen, pause, repeat.'),
  'sample': ('Read', 'The first 3 lessons (PDF)', 'Download them and try the method before you buy.'),
  'game': ('Play', 'Which airliner is it?', 'A free photo quiz in 8 languages. Readers unlock every level and the deduction game.'),
  'tails': ('Play', 'Whose tail is this?', 'You only see the tail: name the airline. 8 languages. Readers unlock 61 airlines, by region or by airport.'),
}
def amazon(store, asin): return f'https://www.amazon.{store}/dp/{asin}'
def book_card(b, store, coll):
    st = b.get('store', store)
    links = ''.join(f'<a href="{amazon(st, a)}" target="_blank" rel="noopener">{E(k)}</a>' for k, a in b['f'].items())
    if b.get('supp'): links += f'<a class="free" href="{b["supp"]}" rel="noopener">Free supplement</a>'
    if not b['f']: links = '<span class="badge soon">coming soon</span>'  # sin ASIN todavía (en revisión en KDP)
    cover = (f'<div class="cover has"><img src="/books/covers/{b["cover"]}" alt="{E(b["t"])}" loading="lazy" /></div>' if b.get('cover')
             else f'<div class="cover"><span>{E(coll)}<br><i style="color:var(--terra)">{E(b["t"])}</i></span></div>')
    return f'<div class="book">{cover}<div class="t">{E(b["t"])}</div><div class="m">amazon.{st}</div><div class="links">{links}</div></div>'
def collection(c):
    def extra(x):
        if x in ('game', 'tails') and c.get(x + '_page'):
            return f'<a class="card" href="{c[x + "_page"]}" style="text-decoration:none;border-color:var(--terra)"><span class="num">{E(EXTRA[x][0])}</span><h3 style="font-size:24px">{E(EXTRA[x][1])} <span class="badge soon">play now →</span></h3><p>{E(EXTRA[x][2])}</p></a>'
        if x == 'audio' and c.get('audio_page'):
            return f'<a class="card" href="{c["audio_page"]}" style="text-decoration:none;border-color:var(--terra)"><span class="num">{E(EXTRA[x][0])}</span><h3 style="font-size:24px">{E(EXTRA[x][1])} <span class="badge soon">listen now →</span></h3><p>{E(EXTRA[x][2])}</p></a>'
        return f'<div class="card"><span class="num">{E(EXTRA[x][0])}</span><h3 style="font-size:24px">{E(EXTRA[x][1])} <span class="badge soon">soon</span></h3><p>{E(EXTRA[x][2])}</p></div>'
    extras = ''.join(extra(x) for x in c.get('extras', []) if x in EXTRA)
    site = f' · <a href="{c["site"]}" rel="noopener" style="color:var(--terra)">{E(c["site"].split("//")[1].replace("www.", ""))}</a>' if c.get('site') else ''
    native = f' <span class="muted" style="font-style:italic;font-size:.6em">{E(c["native"])}</span>' if c.get('native') else ''
    return (f'<div class="coll"><div class="coll-head"><div><p class="lang">{E(c["lang"])}{site}</p><h2 style="font-size:clamp(32px,4vw,48px);margin-bottom:10px">{E(c["name"])}{native}</h2>'
            f'<p class="muted" style="max-width:40em;margin:0">{E(c["blurb"])}</p></div></div>'
            + (f'<div class="extras">{extras}</div>' if extras else '')
            + '<div class="books">' + ''.join(book_card(b, c.get('store', 'com'), c['name']) for b in c['books']) + '</div></div>')
def page(key):
    S = SECTIONS[key]
    body = (f'  <header class="hero solo" style="padding-bottom:30px"><p class="eyebrow"><a href="/books/" style="text-decoration:none">The library</a> · {E(S["kicker"])}</p>'
            f'<h1 style="font-size:clamp(48px,7vw,92px)">{S["h1"]}</h1><p class="sub">{E(S["sub"])}</p>{S.get("cta", "")}</header>\n  <main>' + ''.join(collection(c) for c in C[key]) + '</main>\n')
    out = HEAD.format(title=f'{S["kicker"]} · Books · Aristotl.es', desc=E(S['desc']), path=S['file']) + body + FOOT
    open(os.path.join(ROOT, 'books', S['file']), 'w').write(out)
def first_covers(key, n=3):
    return [b['cover'] for c in C[key] for b in c['books'] if b.get('cover')][:n]
def hub():
    n = {k: sum(len(c['books']) for c in C[k]) for k in SECTIONS}
    doors = ''
    for k, S in SECTIONS.items():
        cv = ''.join(f'<img src="/books/covers/{x}" alt="" />' for x in first_covers(k))
        doors += (f'<a class="door" href="/books/{S["file"]}" style="--dc:{S["color"]}"><span class="kicker">{E(S["kicker"])} · {n[k]} books</span>'
                  + (f'<div class="covers">{cv}</div>' if cv else '') + f'<h3>{S["h1"]}</h3><p>{E(S["sub"])}</p><span class="go">Browse →</span></a>')
    doors += ('<div class="door" style="--dc:var(--c-speak)"><span class="kicker">Public speaking <span class="badge soon">coming soon</span></span><h3>Speak with <em>clarity</em></h3>'
              '<p>The method of the Madrid sessions, in book form. Meanwhile: the free speaker test and the technique sheets.</p>'
              '<a class="go" href="/speaker-profile-quiz.html">Take the test →</a></div>')
    body = ('  <header class="hero solo"><p class="eyebrow">The library</p><h1>Books that teach <em>the way people learn</em></h1>'
            '<p class="sub">Name the pattern, practise a little every day, learn through stories and dialogue, correct and go again. '
            '<a href="/" style="color:var(--terra)">The method →</a></p></header>\n'
            f'  <main><div class="grid">{doors}</div>\n'
            '  <section style="margin-top:70px;border-top:1px solid var(--ink)"><div class="chap"><div class="letter">+<small>Free extras</small></div><div><h2>Come back for <em>the extras</em></h2>'
            '<p class="muted" style="max-width:40em">Every collection gets free material on this site: three audio lessons to listen to and repeat, '
            'the first three chapters to download, and supplements with extra exercises. Readers come back for them; newcomers try the method before they buy.</p></div></div></section></main>\n')
    open(os.path.join(ROOT, 'books', 'index.html'), 'w').write(
        HEAD.format(title='Books · Aristotl.es', desc='Books on languages, aviation, aptitude tests and public speaking, built on one learning method. With free audio and sample chapters.', path='') + body + FOOT)
for k in SECTIONS: page(k)
hub()
print('ok', ', '.join(SECTIONS[k]['file'] for k in SECTIONS), '+ index.html')
