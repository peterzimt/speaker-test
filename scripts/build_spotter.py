#!/usr/bin/env python3
"""Juego «¿Qué avión es?» de los libros spotter, en 8 idiomas, a dos bandas:
  1) gancho gratis   → /books/aviation/game/<lang>/        (nivel fácil, 5 preguntas, botones a las guías)
  2) lectores        → /spot/<token>/<lang>/                (todos los niveles + juego de deducción; sin indexar)
     se pide por WhatsApp: QR del libro → /spotter?l=<lang>&a=<IATA> → wa.me con mensaje en su idioma (código SPOT-<IATA>)
Y el juego de las colas «¿De quién es esta cola?» → /books/aviation/tails/<lang>/ (gratis: una zona) y tercera pestaña de la página de lectores.
Los HTML de los juegos se montan en ~/Documents/Libros KDP/aviones/_juego (build_juegos.py; las colas, en _juego/colas/build_colas.py). Uso: python3 scripts/build_spotter.py"""
import os, json, shutil, secrets, html, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAMES = os.path.expanduser('~/Documents/Libros KDP/aviones/_juego/out')
E = html.escape
WA = '34654837524'
tokf = os.path.join(ROOT, 'books', 'aviation', 'spot.json')
os.makedirs(os.path.dirname(tokf), exist_ok=True)
TOKEN = json.load(open(tokf))['token'] if os.path.exists(tokf) else 'p' + secrets.token_hex(3)
json.dump({'token': TOKEN}, open(tokf, 'w'))
IATA = {'Madrid': 'MAD', 'Paris-Orly': 'ORY', 'London Heathrow': 'LHR', 'Manchester': 'MAN', 'New York': 'JFK', 'Los Angeles': 'LAX', 'Amsterdam': 'AMS',
        'Frankfurt': 'FRA', 'Rome': 'FCO', 'Lisbon': 'LIS', 'Rio de Janeiro': 'GIG', 'Montréal': 'YUL', 'Tokyo': 'HND',
        'Barcelona': 'BCN', 'Paris-Charles de Gaulle': 'CDG', 'Paris-CDG': 'CDG', 'München': 'MUC', 'Munich': 'MUC', 'Atlanta': 'ATL', 'Bordeaux': 'BOD', 'Nantes': 'NTE', 'Strasbourg': 'SXB', 'Valencia': 'VLC'}
# guías impresas con QR que aún no están en catalogue.json (sin ASIN todavía): su dirección corta /s/<IATA>/ ya tiene que funcionar
PENDIENTES = {'BCN': ('es', 'Barcelona-El Prat'), 'CDG': ('fr', 'Paris-Charles de Gaulle'), 'MUC': ('de', 'München'), 'ATL': ('en', 'Atlanta'),
              'BOD': ('fr', 'Bordeaux-Mérignac'), 'NTE': ('fr', 'Nantes Atlantique'), 'SXB': ('fr', 'Strasbourg'), 'VLC': ('es', 'Valencia')}
LNAME = {'Spanish': 'es', 'French': 'fr', 'English': 'en', 'Dutch': 'nl', 'German': 'de', 'Italian': 'it', 'Portuguese': 'pt', 'Japanese': 'ja'}
T = {
 'es': dict(name='Español', title='¿Qué avión es?', sub='Una foto, cuatro respuestas: ¿lo reconoces? Juega gratis (nivel fácil, 5 preguntas) y aprende las claves de cada modelo.', guides='Las guías en español', buy='Ver en Amazon', have='¿Tienes la guía?', unlock='El juego completo (todos los niveles y «Deduce el avión») es para los lectores: escanea el QR de la página 2 de tu libro y te lo enviamos por WhatsApp.', full='Juego completo · lectores', quiz='¿Qué avión es?', deduce='Deduce el avión', note='Todos los niveles, sin límite. Gracias por leer la guía.', wa='¡Hola! Tengo la guía spotter de {apt} y quiero el juego completo de aviones (código SPOT-{iata}).', wabtn='Pedir por WhatsApp', wahead='Tu juego completo de aviones', walead='Se abre WhatsApp con el mensaje ya escrito: envíalo y te mandamos el enlace en el mismo chat.'),
 'fr': dict(name='Français', title='Quel est cet avion ?', sub='Une photo, quatre réponses : le reconnais-tu ? Joue gratuitement (niveau facile, 5 questions) et apprends les clés de chaque modèle.', guides='Les guides en français', buy='Voir sur Amazon', have='Tu as le guide ?', unlock='Le jeu complet (tous les niveaux et « Déduis l’avion ») est réservé aux lecteurs : scanne le QR de la page 2 de ton livre et on te l’envoie par WhatsApp.', full='Jeu complet · lecteurs', quiz='Quel est cet avion ?', deduce='Déduis l’avion', note='Tous les niveaux, sans limite. Merci de lire le guide.', wa='Bonjour ! J’ai le guide spotter de {apt} et je voudrais le jeu complet des avions (code SPOT-{iata}).', wabtn='Demander sur WhatsApp', wahead='Ton jeu complet des avions', walead='WhatsApp s’ouvre avec le message déjà écrit : envoie-le et on te répond avec le lien dans la même conversation.'),
 'en': dict(name='English', title='Which airliner is it?', sub='One photo, four answers: can you tell? Play for free (easy level, 5 questions) and learn the giveaway features of each model.', guides='The guides in English', buy='See on Amazon', have='Got the guide?', unlock='The full game (every level plus “Deduce the aircraft”) is for readers: scan the QR code on page 2 of your book and we’ll send it to you on WhatsApp.', full='Full game · readers', quiz='Which airliner is it?', deduce='Deduce the aircraft', note='Every level, no limits. Thanks for reading the guide.', wa='Hi! I have the {apt} spotter guide and I’d like the full aircraft game (code SPOT-{iata}).', wabtn='Ask on WhatsApp', wahead='Your full aircraft game', walead='WhatsApp opens with the message already written: send it and we’ll reply with the link in the same chat.'),
 'nl': dict(name='Nederlands', title='Welk vliegtuig is het?', sub='Eén foto, vier antwoorden: herken je hem? Speel gratis (makkelijk niveau, 5 vragen) en leer de kenmerken van elk type.', guides='De gidsen in het Nederlands', buy='Bekijk op Amazon', have='Heb je de gids?', unlock='Het volledige spel (alle niveaus en ‘Raad het vliegtuig’) is voor lezers: scan de QR-code op pagina 2 van je boek en we sturen het je via WhatsApp.', full='Volledig spel · lezers', quiz='Welk vliegtuig is het?', deduce='Raad het vliegtuig', note='Alle niveaus, zonder limiet. Bedankt voor het lezen van de gids.', wa='Hallo! Ik heb de spottersgids van {apt} en wil graag het volledige vliegtuigspel (code SPOT-{iata}).', wabtn='Vraag het via WhatsApp', wahead='Je volledige vliegtuigspel', walead='WhatsApp opent met het bericht al ingevuld: stuur het en we antwoorden met de link in hetzelfde gesprek.'),
 'de': dict(name='Deutsch', title='Welches Flugzeug ist das?', sub='Ein Foto, vier Antworten: Erkennst du es? Spiel gratis (leichtes Level, 5 Fragen) und lerne die Erkennungsmerkmale jedes Typs.', guides='Die Guides auf Deutsch', buy='Bei Amazon ansehen', have='Hast du den Guide?', unlock='Das volle Spiel (alle Level und „Errate das Flugzeug“) ist für Leser: Scanne den QR-Code auf Seite 2 deines Buchs und wir schicken es dir per WhatsApp.', full='Volles Spiel · Leser', quiz='Welches Flugzeug ist das?', deduce='Errate das Flugzeug', note='Alle Level, ohne Limit. Danke, dass du den Guide liest.', wa='Hallo! Ich habe den Spotter-Guide {apt} und möchte das volle Flugzeugspiel (Code SPOT-{iata}).', wabtn='Per WhatsApp anfragen', wahead='Dein volles Flugzeugspiel', walead='WhatsApp öffnet sich mit der fertigen Nachricht: Schick sie ab und wir antworten im selben Chat mit dem Link.'),
 'it': dict(name='Italiano', title='Che aereo è?', sub='Una foto, quattro risposte: lo riconosci? Gioca gratis (livello facile, 5 domande) e impara i dettagli che svelano ogni modello.', guides='Le guide in italiano', buy='Vedi su Amazon', have='Hai la guida?', unlock='Il gioco completo (tutti i livelli e «Deduci l’aereo») è per i lettori: scansiona il QR a pagina 2 del libro e te lo mandiamo su WhatsApp.', full='Gioco completo · lettori', quiz='Che aereo è?', deduce='Deduci l’aereo', note='Tutti i livelli, senza limiti. Grazie per aver letto la guida.', wa='Ciao! Ho la guida spotter di {apt} e vorrei il gioco completo degli aerei (codice SPOT-{iata}).', wabtn='Chiedi su WhatsApp', wahead='Il tuo gioco completo degli aerei', walead='Si apre WhatsApp con il messaggio già scritto: invialo e ti rispondiamo con il link nella stessa chat.'),
 'pt': dict(name='Português', title='Que avião é?', sub='Uma foto, quatro respostas: consegue reconhecê-lo? Jogue grátis (nível fácil, 5 perguntas) e aprenda os detalhes de cada modelo.', guides='Os guias em português', buy='Ver na Amazon', have='Tem o guia?', unlock='O jogo completo (todos os níveis e «Deduza o avião») é para leitores: digitalize o QR da página 2 do livro e enviamos por WhatsApp.', full='Jogo completo · leitores', quiz='Que avião é?', deduce='Deduza o avião', note='Todos os níveis, sem limite. Obrigado por ler o guia.', wa='Olá! Tenho o guia spotter de {apt} e queria o jogo completo dos aviões (código SPOT-{iata}).', wabtn='Pedir pelo WhatsApp', wahead='O seu jogo completo dos aviões', walead='O WhatsApp abre com a mensagem já escrita: envie-a e respondemos com o link na mesma conversa.'),
 'ja': dict(name='日本語', title='この飛行機は何？', sub='写真1枚、答えは4択。見分けられますか？無料で遊べます（やさしいレベル・5問）。機種ごとの見分け方も覚えられます。', guides='日本語のガイド', buy='Amazonで見る', have='ガイドをお持ちですか？', unlock='完全版（全レベル＋「推理ゲーム」）は読者限定です。本の2ページ目のQRコードを読み取ると、WhatsAppでお送りします。', full='完全版・読者限定', quiz='この飛行機は何？', deduce='推理ゲーム', note='全レベル、制限なし。ガイドをお読みいただきありがとうございます。', wa='こんにちは！{apt}のスポッターガイドを持っています。飛行機ゲームの完全版をお願いします（コード SPOT-{iata}）。', wabtn='WhatsAppでリクエスト', wahead='飛行機ゲーム完全版', walead='メッセージ入力済みのWhatsAppが開きます。送信すると、同じチャットでリンクをお送りします。'),
}
# juego de las colas: título, entrada, texto de lectores, pestaña y enlace entre los dos juegos gratis
TAILS = {
 'es': dict(title='¿De quién es esta cola?', sub='Ves solo la cola del avión: ¿de qué compañía es? Juega gratis con las compañías europeas (5 preguntas) y aprende el truco para reconocer cada una.', unlock='El juego completo (61 compañías de todo el mundo, por zona o por aeropuerto) es para los lectores: escanea el QR de la página 2 de tu libro y te lo enviamos por WhatsApp.', tab='¿De quién es esta cola?', other='Prueba también:'),
 'fr': dict(title='À qui est cette dérive ?', sub='Tu ne vois que la dérive : c’est quelle compagnie ? Joue gratuitement avec les compagnies européennes (5 questions) et apprends l’astuce pour reconnaître chacune.', unlock='Le jeu complet (61 compagnies du monde entier, par région ou par aéroport) est réservé aux lecteurs : scanne le QR de la page 2 de ton livre et on te l’envoie par WhatsApp.', tab='À qui est cette dérive ?', other='Essaie aussi :'),
 'en': dict(title='Whose tail is this?', sub='You only see the tail: which airline is it? Play for free with the European airlines (5 questions) and learn the trick to recognise each one.', unlock='The full game (61 airlines from around the world, by region or by airport) is for readers: scan the QR code on page 2 of your book and we’ll send it to you on WhatsApp.', tab='Whose tail is this?', other='Try this one too:'),
 'nl': dict(title='Van wie is deze staart?', sub='Je ziet alleen de staart: welke maatschappij is het? Speel gratis met de Europese maatschappijen (5 vragen) en leer de truc om ze te herkennen.', unlock='Het volledige spel (61 maatschappijen uit de hele wereld, per regio of per luchthaven) is voor lezers: scan de QR-code op pagina 2 van je boek en we sturen het je via WhatsApp.', tab='Van wie is deze staart?', other='Probeer ook:'),
 'de': dict(title='Wem gehört dieses Leitwerk?', sub='Du siehst nur das Leitwerk: Welche Airline ist das? Spiel gratis mit den europäischen Airlines (5 Fragen) und lerne, woran man jede erkennt.', unlock='Das volle Spiel (61 Airlines aus aller Welt, nach Region oder Flughafen) ist für Leser: Scanne den QR-Code auf Seite 2 deines Buchs und wir schicken es dir per WhatsApp.', tab='Wem gehört dieses Leitwerk?', other='Probier auch:'),
 'it': dict(title='Di chi è questa coda?', sub='Vedi solo la coda: di che compagnia è? Gioca gratis con le compagnie europee (5 domande) e impara il trucco per riconoscere ognuna.', unlock='Il gioco completo (61 compagnie di tutto il mondo, per zona o per aeroporto) è per i lettori: scansiona il QR a pagina 2 del libro e te lo mandiamo su WhatsApp.', tab='Di chi è questa coda?', other='Prova anche:'),
 'pt': dict(title='De quem é esta cauda?', sub='Só vê a cauda do avião: de que companhia é? Jogue grátis com as companhias europeias (5 perguntas) e aprenda o truque para reconhecer cada uma.', unlock='O jogo completo (61 companhias de todo o mundo, por zona ou por aeroporto) é para leitores: digitalize o QR da página 2 do livro e enviamos por WhatsApp.', tab='De quem é esta cauda?', other='Experimente também:'),
 'ja': dict(title='この尾翼はどの航空会社？', sub='見えるのは尾翼だけ。どの航空会社かわかりますか？アジア・オセアニアの航空会社で無料で遊べます（5問）。見分け方のコツも覚えられます。', unlock='完全版（世界の61社、地域別・空港別）は読者限定です。本の2ページ目のQRコードを読み取ると、WhatsAppでお送りします。', tab='この尾翼はどの航空会社？', other='こちらもどうぞ：'),
}
C = json.load(open(os.path.join(ROOT, 'books', 'catalogue.json')))
GUIDES = {l: [] for l in T}
for b in C['aviation'][0]['books']:
    if not b['f']: continue  # sin ASIN todavía: queda en PENDIENTES hasta tener enlace
    m = re.match(r'(.+?) \((\w+)\)', b['t']); lang = LNAME[m.group(2)]; apt = m.group(1)
    iata = next(v for k, v in IATA.items() if apt.startswith(k))
    asin = b['f'].get('Paperback') or b['f'].get('Hardcover') or b['f'].get('Kindle')
    GUIDES[lang].append({'apt': apt, 'iata': iata, 'url': f"https://www.amazon.{b['store']}/dp/{asin}", 'cover': b.get('cover')})
HEAD = '''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title} · Aristotl.es</title><meta name="description" content="{desc}" />{robots}
<meta name="theme-color" content="#FFFFFF" />
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css" />
<style>.game{{width:100%;height:max(760px,88vh);border:1px solid var(--rule);background:#0b1220;display:block;margin:10px 0 0}} .langs{{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}} .langs a{{font-family:var(--mono);font-size:11px;text-decoration:none;padding:5px 9px;border:1px solid var(--rule)}} .langs a[aria-current]{{border-color:var(--terra);color:var(--terra)}} .tabs{{display:flex;gap:8px;margin:18px 0 0}}</style>
</head><body><div class="wrap">
<nav class="topnav"><a href="/" class="brand">aristotl<i>.es</i></a><div class="navlinks"><a href="/books/aviation.html">Books</a></div></nav><div class="meander"></div>
'''
FOOT = '<footer><p><a href="/books/aviation.html">Aristotl.es · Aviation</a></p></footer></div></body></html>\n'
def langs(cur, base):
    return '<div class="langs">' + ''.join(f'<a href="{base}/{l}/"' + (' aria-current="page"' if l == cur else '') + f'>{E(T[l]["name"])}</a>' for l in T) + '</div>'
def write(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(s)
# pestañas de la página de lectores: carga el juego, marca la pestaña y cambia el título
VER = '''<script>function ver(a){document.getElementById('g').src=a.getAttribute('href');document.querySelector('h1').textContent=a.textContent;a.parentNode.querySelectorAll('a').forEach(function(x){x.classList.toggle('ghost',x!==a)});return false}</script>'''
def solo_gratis(f, zona):
    """El juego gratis no puede llevar dentro compañías de otras zonas: si las lleva, no se publica."""
    h = open(f).read(); tails = json.JSONDecoder().raw_decode(h, h.index('const TAILS=') + len('const TAILS='))[0]
    mal = [t['n'] for t in tails if t['g'] != [zona]]
    if mal or len(tails) < 10: raise SystemExit(f'{f}: el juego gratis lleva compañías de pago o le faltan: {mal[:5]} ({len(tails)})')
def otro(l, base, title): return f'<p style="margin:14px 0 0">{E(TAILS[l]["other"])} <a href="/books/aviation/{base}/{l}/" style="color:var(--terra)">{E(title)}</a></p>'
for l, t in T.items():
    # 1) público
    d = os.path.join(ROOT, 'books', 'aviation', 'game', l)
    os.makedirs(d, exist_ok=True); shutil.copy2(os.path.join(GAMES, l, 'quiz-free.html'), os.path.join(d, 'quiz-free.html'))
    guides = ''.join(f'<div class="book"><a class="cover has" href="{g["url"]}" target="_blank" rel="noopener"><img src="/books/covers/{g["cover"]}" alt="{E(g["apt"])}" loading="lazy" /></a><div class="t">{E(g["apt"])}</div><div class="links"><a href="{g["url"]}" target="_blank" rel="noopener">{E(t["buy"])}</a></div></div>' for g in GUIDES[l])
    body = (f'<header class="hero solo" style="padding:30px 0 6px"><p class="eyebrow">Aristotl.es · spotters</p><h1 style="font-size:clamp(40px,6vw,72px)">{E(t["title"])}</h1><p class="sub">{E(t["sub"])}</p>{langs(l, "/books/aviation/game")}</header>'
            f'<iframe class="game" src="quiz-free.html" title="{E(t["title"])}" loading="lazy"></iframe>{otro(l, "tails", TAILS[l]["title"])}'
            f'<section style="border-top:none;padding-top:40px"><h2 style="font-size:clamp(30px,4vw,44px)">{E(t["have"])}</h2><p class="muted" style="max-width:40em">{E(t["unlock"])}</p>'
            + (f'<h3 style="margin-top:30px">{E(t["guides"])}</h3><div class="books">{guides}</div>' if guides else '') + '</section>')
    write(os.path.join(d, 'index.html'), HEAD.format(lang=l, title=E(t['title']), desc=E(t['sub']), robots='') + body + FOOT)
    # 1 bis) público: el juego de las colas
    c = TAILS[l]; dc = os.path.join(ROOT, 'books', 'aviation', 'tails', l)
    solo_gratis(os.path.join(GAMES, l, 'tail-free.html'), 'as' if l == 'ja' else 'eu')
    os.makedirs(dc, exist_ok=True); shutil.copy2(os.path.join(GAMES, l, 'tail-free.html'), os.path.join(dc, 'tail-free.html'))
    bodyc = (f'<header class="hero solo" style="padding:30px 0 6px"><p class="eyebrow">Aristotl.es · spotters</p><h1 style="font-size:clamp(40px,6vw,72px)">{E(c["title"])}</h1><p class="sub">{E(c["sub"])}</p>{langs(l, "/books/aviation/tails")}</header>'
             f'<iframe class="game" src="tail-free.html" title="{E(c["title"])}" loading="lazy"></iframe>{otro(l, "game", t["title"])}'
             f'<section style="border-top:none;padding-top:40px"><h2 style="font-size:clamp(30px,4vw,44px)">{E(t["have"])}</h2><p class="muted" style="max-width:40em">{E(c["unlock"])}</p>'
             + (f'<h3 style="margin-top:30px">{E(t["guides"])}</h3><div class="books">{guides}</div>' if guides else '') + '</section>')
    write(os.path.join(dc, 'index.html'), HEAD.format(lang=l, title=E(c['title']), desc=E(c['sub']), robots='') + bodyc + FOOT)
    # 2) lectores (sin indexar)
    d2 = os.path.join(ROOT, 'spot', TOKEN, l); os.makedirs(d2, exist_ok=True)
    for f in ('quiz.html', 'deduce.html', 'tail.html'): shutil.copy2(os.path.join(GAMES, l, f), os.path.join(d2, f))
    body2 = (f'<header class="hero solo" style="padding:30px 0 6px"><p class="eyebrow">{E(t["full"])}</p><h1 style="font-size:clamp(40px,6vw,72px)">{E(t["title"])}</h1><p class="sub">{E(t["note"])}</p>{langs(l, "/spot/" + TOKEN)}'
             + '<div class="tabs" style="flex-wrap:wrap">' + ''.join(f'<a class="btn small{"" if k == 0 else " ghost"}" href="{src}" onclick="return ver(this)">{E(n)}</a>' for k, (src, n) in enumerate([('quiz.html', t['quiz']), ('deduce.html', t['deduce']), ('tail.html', TAILS[l]['tab'])])) + '</div></header>'
             f'<iframe id="g" class="game" src="quiz.html" title="{E(t["title"])}"></iframe>' + VER)
    write(os.path.join(d2, 'index.html'), HEAD.format(lang=l, title=E(t['full']), desc='', robots='<meta name="robots" content="noindex, nofollow" />') + body2 + FOOT)
# 3) petición por WhatsApp (destino del QR de los libros): /spotter?l=xx&a=IATA
WAJS = json.dumps({l: {'wa': t['wa'], 'btn': t['wabtn'], 'h': t['wahead'], 'p': t['walead']} for l, t in T.items()}, ensure_ascii=False)
_apts = {g['iata']: g['apt'] for gs in GUIDES.values() for g in gs}
for _i, (_l, _a) in PENDIENTES.items(): _apts.setdefault(_i, _a)
APTS = json.dumps(_apts, ensure_ascii=False)
page = HEAD.format(lang='en', title='Spotter', desc='', robots='<meta name="robots" content="noindex, nofollow" />') + f'''<header class="hero solo" style="padding:40px 0"><p class="eyebrow">Aristotl.es · spotters</p><h1 id="h" style="font-size:clamp(36px,5vw,60px)"></h1><p class="sub" id="p"></p>
<p style="margin-top:26px"><a class="btn" id="wa" href="https://wa.me/{WA}" rel="noopener" style="background:#25D366;border-color:#25D366;color:#06130a"></a></p></header>
<script>(function(){{var T={WAJS},A={APTS};var q=new URLSearchParams(location.search),l=(q.get('l')||'en').toLowerCase(),a=(q.get('a')||'').toUpperCase();var t=T[l]||T.en;document.documentElement.lang=l;
document.getElementById('h').textContent=t.h;document.getElementById('p').textContent=t.p;var w=document.getElementById('wa');w.textContent=t.btn;
w.href='https://wa.me/{WA}?text='+encodeURIComponent(t.wa.replace('{{apt}}',A[a]||a||'?').replace('{{iata}}',a||'?'));setTimeout(function(){{location.href=w.href;}},700);}})();</script>''' + FOOT
write(os.path.join(ROOT, 'spotter.html'), page)
# direcciones cortas impresas en los libros: /s/<IATA>/ → misma página con idioma y aeropuerto fijados
for l, gs in GUIDES.items():
    for g in gs:
        short = page.replace("var q=new URLSearchParams(location.search),l=(q.get('l')||'en').toLowerCase(),a=(q.get('a')||'').toUpperCase();", f"var l='{l}',a='{g['iata']}';")
        write(os.path.join(ROOT, 's', g['iata'], 'index.html'), short)
_hechas = {g['iata'] for gs in GUIDES.values() for g in gs}
for _i, (_l, _a) in PENDIENTES.items():
    if _i in _hechas: continue
    short = page.replace("var q=new URLSearchParams(location.search),l=(q.get('l')||'en').toLowerCase(),a=(q.get('a')||'').toUpperCase();", f"var l='{_l}',a='{_i}';")
    write(os.path.join(ROOT, 's', _i, 'index.html'), short)
print('token lectores:', TOKEN, '· guías por idioma:', {l: [g['iata'] for g in v] for l, v in GUIDES.items()})
