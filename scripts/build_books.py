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
<meta name="theme-color" content="#1B1426" />
<link rel="canonical" href="https://aristotl.es/books/{path}" />
<meta property="og:site_name" content="Aristotl.es" /><meta property="og:title" content="{title}" /><meta property="og:description" content="{desc}" />
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;1,9..144,500&family=Inter:wght@400;500;600&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css" />
</head>
<body>
<div class="wrap">
  <nav class="topnav">
    <a href="/" class="brand">aristotl.es</a>
    <div class="navlinks">
      <a href="/speaker-profile-quiz.html">The test</a>
      <a href="/coaching.html">Coaching</a>
      <a href="/meetup.html">Madrid meetup</a>
      <a href="/books/" aria-current="page">Books</a>
    </div>
  </nav>
'''
FOOT = '''  <footer>
    <p><a href="/">The method</a> · <a href="/books/">All books</a> · <a href="/speaker-profile-quiz.html">Speaker test</a> · <a href="/privacy.html">Privacy</a></p>
    <p>Preparing a selection exam? Air traffic control: <a href="https://www.atco.academy" rel="noopener">atco.academy</a> · Spanish National Police: <a href="https://policia.academy" rel="noopener">policia.academy</a></p>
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
    'desc': 'Spotter guides to recognise airliners at 13 airports, an aviation ABC for children and aviation English books.'},
  'aptitude': {'file': 'aptitude-tests.html', 'color': 'var(--c-apt)', 'kicker': 'Aptitude tests', 'h1': 'Aptitude tests, <em>one pattern at a time</em>',
    'sub': 'Every question type named, explained and drilled from level 1 to exam level, then full timed papers. In Spanish, English, French, German and Italian.',
    'desc': 'Aptitude and psychometric test books: the method, graded drills and full timed exams, in five languages.'},
}
EXTRA = {
  'audio': ('Listen', '3 free audio lessons', 'Each character with their own voice. Listen, pause, repeat.'),
  'sample': ('Read', 'The first 3 lessons (PDF)', 'Download them and try the method before you buy.'),
}
def amazon(store, asin): return f'https://www.amazon.{store}/dp/{asin}'
def book_card(b, store):
    st = b.get('store', store)
    links = ''.join(f'<a href="{amazon(st, a)}" target="_blank" rel="noopener">{E(k)} →</a>' for k, a in b['f'].items())
    if b.get('supp'): links += f'<a href="{b["supp"]}" rel="noopener">Free supplement →</a>'
    return f'<div class="book"><div class="t">{E(b["t"])}</div><div class="m">amazon.{st}</div><div class="links">{links}</div></div>'
def collection(c):
    extras = ''.join(f'<div class="card"><span class="num">{E(EXTRA[x][0]).upper()}</span><h3>{E(EXTRA[x][1])} <span class="badge soon">soon</span></h3><p>{E(EXTRA[x][2])}</p></div>' for x in c.get('extras', []) if x in EXTRA)
    site = f' · <a href="{c["site"]}" rel="noopener" style="color:var(--gold)">{E(c["site"].split("//")[1].replace("www.", ""))}</a>' if c.get('site') else ''
    native = f'<div class="lang">{E(c["native"])}</div>' if c.get('native') else ''
    return (f'<div class="coll"><h2 style="font-size:clamp(24px,3.6vw,32px)">{E(c["name"])}</h2>{native}<p class="lang">{E(c["lang"])}{site}</p>'
            f'<p class="muted" style="max-width:64ch">{E(c["blurb"])}</p>'
            + (f'<div class="extras">{extras}</div>' if extras else '')
            + '<div class="books">' + ''.join(book_card(b, c.get('store', 'com')) for b in c['books']) + '</div></div>')
def page(key):
    S = SECTIONS[key]
    body = (f'  <header class="hero" style="padding-bottom:20px"><p class="eyebrow" style="color:{S["color"]}"><a href="/books/" style="text-decoration:none">Books</a> · {E(S["kicker"])}</p>'
            f'<h1>{S["h1"]}</h1><p class="sub">{E(S["sub"])}</p></header>\n  <main>' + ''.join(collection(c) for c in C[key]) + '</main>\n')
    out = HEAD.format(title=f'{S["kicker"]} · Books · Aristotl.es', desc=E(S['desc']), path=S['file']) + body + FOOT
    open(os.path.join(ROOT, 'books', S['file']), 'w').write(out)
def hub():
    n = {k: sum(len(c['books']) for c in C[k]) for k in SECTIONS}
    doors = ''.join(f'<a class="card door" href="/books/{S["file"]}" style="--dc:{S["color"]}"><span class="kicker">{E(S["kicker"])}</span><h3>{S["h1"].replace("<em>", "").replace("</em>", "")}</h3><p>{E(S["sub"])}</p><span class="go">{n[k]} books →</span></a>' for k, S in SECTIONS.items())
    doors += ('<div class="card door" style="--dc:var(--c-speak)"><span class="kicker">Public speaking</span><h3>Speak with clarity and confidence</h3>'
              '<p>The method of the Madrid sessions, in book form. Meanwhile: the free speaker test and the technique sheets.</p>'
              '<span class="go"><span class="badge soon">coming soon</span> · <a href="/speaker-profile-quiz.html">Take the test →</a></span></div>')
    body = ('  <header class="hero"><p class="eyebrow">The library</p><h1>Books that teach <em>the way people learn</em></h1>'
            '<p class="sub">Name the pattern, practise a little every day, learn through stories and dialogue, correct and go again. '
            '<a href="/" style="color:var(--gold)">The method →</a></p></header>\n'
            f'  <main><div class="grid">{doors}</div>\n'
            '  <section style="margin-top:56px"><p class="eyebrow">Free with every book</p><h2>Come back for <em>the extras</em></h2>'
            '<p class="muted" style="max-width:64ch">Every collection gets free material on this site: three audio lessons to listen to and repeat, '
            'the first three chapters to download, and supplements with extra exercises. Readers come back for them; newcomers try the method before they buy.</p></section></main>\n')
    open(os.path.join(ROOT, 'books', 'index.html'), 'w').write(
        HEAD.format(title='Books · Aristotl.es', desc='Books on languages, aviation, aptitude tests and public speaking, built on one learning method. With free audio and sample chapters.', path='') + body + FOOT)
for k in SECTIONS: page(k)
hub()
print('ok', ', '.join(SECTIONS[k]['file'] for k in SECTIONS), '+ index.html')
