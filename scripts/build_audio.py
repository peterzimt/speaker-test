#!/usr/bin/env python3
"""Páginas de audio gratis para los lectores (lead magnet + vuelta a la web → reseñas).
Lee los audios terminados y los textos de ~/Documents/Libros KDP/infantiles/Anglais_Ainhoa_Sacha/audio
y genera books/audio/<libro>-tome-<n>.html con reproductor + texto de cada lección.
Uso: python3 scripts/build_audio.py"""
import os, json, glob, shutil, html, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.expanduser('~/Documents/Libros KDP/infantiles/Anglais_Ainhoa_Sacha/audio')
E = html.escape
BOOKS = {
  'sacha_t1': {'slug': 'sacha-tome-1', 'title': 'Le carnet de combat de Sacha', 'tome': 'Tome 1 · 6e (A1)', 'asin': 'B0HSLBZHVK', 'cover': 'sacha-1.jpg'},
  'ainhoa_t1': {'slug': 'ainhoa-tome-1', 'title': "Le journal secret d'Ainhoa", 'tome': 'Tome 1 · 6e (A1)', 'asin': 'B0HSLK9DHP', 'cover': 'ainhoa-1.jpg'},
}
HEAD = '''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title} · audios gratuits · Aristotl.es</title>
<meta name="description" content="Les audios gratuits de {title} ({tome}) : chaque personnage avec sa propre voix. Écoute, mets en pause, répète." />
<meta name="theme-color" content="#FFFFFF" />
<link rel="canonical" href="https://aristotl.es/books/audio/{slug}.html" />
<meta property="og:title" content="{title} · audios gratuits" /><meta property="og:description" content="Chaque personnage avec sa propre voix. Écoute, mets en pause, répète." />
<meta property="og:image" content="https://aristotl.es/books/covers/{cover}" />
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css" />
<style>
 .ahero{{display:grid;grid-template-columns:200px 1fr;gap:34px;align-items:center;padding:44px 0 30px;}}
 .ahero img{{box-shadow:0 18px 36px -16px rgba(40,25,10,.5);}}
 .lesson{{border-top:1px solid var(--rule);padding:34px 0;}}
 .lesson audio{{width:100%;margin:14px 0 18px;}}
 .script p{{margin:6px 0;font-size:18px;}}
 .script .who{{font-variant:small-caps;letter-spacing:.04em;color:var(--terra);margin-right:6px;}}
 .script .dir{{color:var(--ink-3);font-style:italic;}}
 .script .intro{{font-style:italic;color:var(--ink-2);margin-bottom:14px;}}
 .tip{{background:var(--paper-2);padding:18px 20px;font-size:17px;margin:10px 0 0;}}
 .review{{border:1px solid var(--terra);padding:24px;margin:40px 0 10px;}}
 @media (max-width:600px){{.ahero{{grid-template-columns:110px 1fr;gap:18px;}}}}
</style>
</head>
<body>
<div class="wrap narrow">
  <nav class="topnav"><a href="/" class="brand">aristotl<i>.es</i></a><div class="navlinks"><a href="/books/languages.html">Les livres</a></div></nav>
  <div class="meander"></div>
'''
def page(key, cfg, lessons, full=False, out=None):
    body = (f'<header class="ahero"><img src="/books/covers/{cfg["cover"]}" alt="{E(cfg["title"])}" width="200" />'
            f'<div><p class="eyebrow">Audios gratuits · {E(cfg["tome"])}</p><h1 style="font-size:clamp(36px,6vw,60px)">{E(cfg["title"])}</h1>'
            '<p class="muted" style="margin:0">Chaque personnage a sa propre voix. Écoute la leçon, mets en pause après chaque réplique et répète à voix haute.</p></div></header>'
            '<p class="tip"><b>Comment s\'en servir :</b> 1) écoute une fois en suivant le texte du livre ; 2) réécoute en répétant chaque phrase ; 3) le lendemain, écoute sans le livre.</p>')
    for L, audio in lessons:
        lines = ''.join(f'<p><span class="who">{E(x["who"])}</span>{E(x["say"])}' + (f' <span class="dir">({E(x["dir"])})</span>' if x.get('dir') else '') + '</p>' for x in L['lines'])
        body += (f'<div class="lesson" id="l{L["lesson"]:02d}"><p class="eyebrow">Leçon {L["lesson"]} · Lesson {L["lesson"]}</p><h2 style="font-size:clamp(30px,4.5vw,44px)">{E(L["title"])} <em style="font-size:.6em">{E(L.get("title_fr", ""))}</em></h2>'
                 f'<audio controls preload="none" src="/books/audio/{cfg["slug"]}/{audio}"></audio>'
                 f'<div class="script">' + (f'<p class="intro">{E(L["intro"])}</p>' if L.get('intro') else '') + lines + '</div></div>')
    if not full:
        body += ('<div class="tip" style="margin-top:30px"><b>Tu as le livre ?</b> Les audios des 70 leçons sont inclus : scanne le QR code de la page 2 '
                 'et tu les auras tous, chaque personnage avec sa voix.</div>')
    rev = f'https://www.amazon.fr/review/create-review?asin={cfg["asin"]}'
    body += (f'<div class="review"><h3>Le livre vous plaît ?</h3><p class="muted" style="margin:0 0 16px">Un petit avis sur Amazon aide énormément : c\'est grâce aux avis que d\'autres familles découvrent la méthode.</p>'
             f'<div class="actions"><a class="btn" href="{rev}" target="_blank" rel="noopener">Laisser un avis sur Amazon →</a>'
             f'<a class="btn ghost" href="https://www.amazon.fr/dp/{cfg["asin"]}" target="_blank" rel="noopener">Voir le livre</a></div></div>')
    foot = '<footer><p><a href="/">La méthode</a> · <a href="/books/">Tous les livres</a></p></footer>\n</div>\n</body>\n</html>\n'
    html_ = HEAD.format(**cfg) + body + foot
    if full: html_ = html_.replace('<meta name="theme-color"', '<meta name="robots" content="noindex, nofollow" />\n<meta name="theme-color"').replace(f'<link rel="canonical" href="https://aristotl.es/books/audio/{cfg["slug"]}.html" />', '')
    open(out or os.path.join(ROOT, 'books', 'audio', cfg['slug'] + '.html'), 'w').write(html_)
os.makedirs(os.path.join(ROOT, 'books', 'audio'), exist_ok=True)
TOKENS = json.load(open(os.path.join(ROOT, 'books', 'audio', 'lectores.json')))
for key, cfg in BOOKS.items():
    les = []
    for m4a in sorted(glob.glob(os.path.join(SRC, 'audios', key + '_L*.m4a'))):
        k = os.path.basename(m4a)[:-4]; n = int(k.split('_L')[1])
        d = os.path.join(ROOT, 'books', 'audio', cfg['slug']); os.makedirs(d, exist_ok=True)
        shutil.copy2(m4a, os.path.join(d, f'L{n:02d}.m4a'))
        les.append((json.load(open(os.path.join(SRC, 'textos', k + '.json'))), f'L{n:02d}.m4a'))
    if les: page(key, cfg, [x for x in les if int(x[1][1:3]) <= 3]); print(cfg['slug'], [x[1] for x in les if int(x[1][1:3]) <= 3])
    tok = TOKENS.get(key)
    if tok and les:
        d = os.path.join(ROOT, 'audio', tok); os.makedirs(d, exist_ok=True)
        page(key, cfg, les, full=True, out=os.path.join(d, 'index.html')); print('  lectores →', f'aristotl.es/audio/{tok}/', len(les), 'lecciones')
