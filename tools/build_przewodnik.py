#!/usr/bin/env python3
"""Generuje artykuły SEO (przewodnik po Krakowie) w 3 językach + sitemap.xml.

Uruchom z katalogu repo:  python3 tools/build_przewodnik.py
Treść artykułów: tools/przewodnik_pl.py, _en.py, _de.py. Po zmianie treści uruchom ponownie.
Wynik: przewodnik/<slug>/index.html (pl), en/guide/..., de/reisefuehrer/..., sitemap.xml.
Adresy artykułów kończą się ukośnikiem, np. /przewodnik/wawel-zwiedzanie/ (pliki .html bez folderu nie działały na Cloudflare).
"""
import html, json, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from przewodnik_pl import PL, PL_UI
from przewodnik_en import EN, EN_UI
from przewodnik_de import DE, DE_UI

SITE = 'https://krakroam.pl'
DATE = '2026-12-01'
LANGS = ['pl', 'en', 'de']
CONTENT = {'pl': PL, 'en': EN, 'de': DE}
UI = {'pl': PL_UI, 'en': EN_UI, 'de': DE_UI}
BASE = {'pl': '/przewodnik/', 'en': '/en/guide/', 'de': '/de/reisefuehrer/'}
DIRS = {'pl': 'przewodnik', 'en': 'en/guide', 'de': 'de/reisefuehrer'}
ORDER = ['co-zobaczyc', 'jeden-dzien', 'wawel', 'legendy', 'kazimierz']
SLUG = {
    'co-zobaczyc': {'pl': 'co-zobaczyc-w-krakowie', 'en': 'things-to-do-in-krakow', 'de': 'krakau-sehenswuerdigkeiten'},
    'jeden-dzien': {'pl': 'krakow-w-jeden-dzien', 'en': 'one-day-in-krakow', 'de': 'krakau-an-einem-tag'},
    'wawel': {'pl': 'wawel-zwiedzanie', 'en': 'visiting-wawel-castle', 'de': 'wawel-besichtigen'},
    'legendy': {'pl': 'legendy-krakowskie', 'en': 'krakow-legends', 'de': 'krakauer-legenden'},
    'kazimierz': {'pl': 'kazimierz-co-zobaczyc', 'en': 'kazimierz-jewish-quarter', 'de': 'kazimierz-krakau'},
}
HERO = {'co-zobaczyc': '1_0_Rynek_Glowny', 'jeden-dzien': '8_1_Brama_Florianska', 'wawel': '18_0_Renesansowy_zamek',
        'legendy': 'Smok_Wawelski', 'kazimierz': '4_0_Ulica_Szeroka'}
NAMES = {'pl': 'Polski', 'en': 'English', 'de': 'Deutsch'}
# strony prawne (treść: tools/build_prawne.py)
LEGAL = {
    'terms': {'pl': '/regulamin/', 'en': '/en/terms/', 'de': '/de/agb/'},
    'privacy': {'pl': '/prywatnosc/', 'en': '/en/privacy/', 'de': '/de/datenschutz/'},
    'refund': {'pl': '/zwroty/', 'en': '/en/refunds/', 'de': '/de/widerruf/'},
}
LEGAL_LABEL = {
    'pl': {'terms': 'Regulamin', 'privacy': 'Prywatność i cookies', 'refund': 'Zwroty'},
    'en': {'terms': 'Terms of Use', 'privacy': 'Privacy & cookies', 'refund': 'Refunds'},
    'de': {'terms': 'AGB', 'privacy': 'Datenschutz', 'refund': 'Widerruf'},
}

# źródła zdjęć (Wikimedia) bierzemy z PHOTO_INFO w app.html
APP = open(os.path.join(ROOT, 'app.html'), encoding='utf-8').read()
def photo_src(name):
    m = re.search(r'"' + re.escape(name) + r'": \{ src: "([^"]+)"', APP)
    if not m:
        raise SystemExit('Brak źródła zdjęcia w PHOTO_INFO: ' + name)
    return m.group(1)
def photo_size(name):
    return Image.open(os.path.join(ROOT, 'foto', name + '.webp')).size

def url(lang, key=None):
    return BASE[lang] + (SLUG[key][lang] + '/' if key else '')
def esc(s):
    return html.escape(s, quote=True)
def fill(lang, s):
    s = re.sub(r'\{a:([a-z-]+)\}', lambda m: url(lang, m.group(1)), s)
    return s.replace('{audio}', '/audio?lang=' + lang)
def slugify(s):
    s = s.lower()
    for a, b in zip('ąćęłńóśźżäöüß', 'acelnoszzaous'):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:50]

CSS = """
:root{--dark:#14110d;--dark-2:#1f1a14;--paper:#fbfaf7;--paper-2:#f2efe8;--ink:#1b1a17;--ink-dim:#6f685c;--line:#e6e1d6;--gold:#f2b01e;--gold-deep:#9c7426}
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
html{-webkit-text-size-adjust:100%}
body{font-family:'Inter',-apple-system,BlinkMacSystemFont,sans-serif;background:var(--paper);color:var(--ink);line-height:1.65;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit}img{display:block;max-width:100%;height:auto}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header{position:sticky;top:0;z-index:20;background:rgba(20,17,13,.96);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);padding-top:env(safe-area-inset-top)}
header .wrap{display:flex;align-items:center;justify-content:space-between;height:62px;gap:12px}
.brand{display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-weight:800;font-size:18px}
.brand img{width:34px;height:34px;border-radius:9px}
.langs{display:flex;gap:6px}
.langs a{color:rgba(255,255,255,.75);text-decoration:none;font-weight:700;font-size:13px;padding:6px 10px;border-radius:999px;background:rgba(255,255,255,.08)}
.langs a.on{background:var(--gold);color:var(--dark)}
.art{max-width:740px;margin:0 auto;padding:22px 20px 40px}
.crumbs{font-size:13.5px;color:var(--ink-dim);display:flex;flex-wrap:wrap;gap:6px}
.crumbs a{text-decoration:none;color:var(--gold-deep);font-weight:600}
h1{font-size:clamp(30px,6.4vw,46px);line-height:1.1;letter-spacing:-.03em;font-weight:800;margin-top:14px}
.lead{font-size:19px;color:#3a362f;margin-top:16px;line-height:1.55}
.meta{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:14px;color:var(--ink-dim);margin-top:16px}
.meta b{color:var(--ink);font-weight:600}
figure{margin:26px 0}
figure img{width:100%;border-radius:18px;background:var(--paper-2)}
figure.hero img{aspect-ratio:16/10;object-fit:cover}
figcaption{font-size:13px;color:var(--ink-dim);margin-top:8px;line-height:1.4}
figcaption a{color:var(--ink-dim)}
.toc{background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px 20px;margin:24px 0}
.toc b{display:block;font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--gold-deep)}
.toc ol{margin:10px 0 0;padding-left:20px;font-size:15.5px;line-height:1.5}
.toc li{margin:5px 0}.toc a{text-decoration:none}.toc a:hover{color:var(--gold-deep)}
.body h2{font-size:clamp(23px,4.4vw,30px);line-height:1.2;letter-spacing:-.02em;font-weight:800;margin-top:38px;scroll-margin-top:76px}
.body p{font-size:17.5px;margin-top:14px}
.body p a{color:var(--gold-deep);font-weight:600;text-underline-offset:3px}
.cta{background:var(--dark);color:#fff;border-radius:24px;padding:28px 24px;margin:38px 0 10px;position:relative;overflow:hidden}
.cta h2{margin-top:0;font-size:24px;line-height:1.2}
.cta p{color:rgba(255,255,255,.75);font-size:16px}
.btn{display:inline-flex;align-items:center;gap:10px;margin-top:20px;background:var(--gold);color:var(--dark);text-decoration:none;font-weight:800;font-size:17px;padding:15px 24px;border-radius:999px;box-shadow:0 10px 26px rgba(242,176,30,.3)}
.btn svg{width:19px;height:19px}
.more{max-width:1120px;margin:0 auto;padding:10px 20px 60px}
.more h2,.list h2{font-size:26px;font-weight:800;letter-spacing:-.02em;margin-bottom:18px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px;list-style:none;padding:0}
.card{display:flex;flex-direction:column;height:100%;background:#fff;border:1px solid var(--line);border-radius:20px;overflow:hidden;text-decoration:none;transition:transform .2s,box-shadow .2s}
.card:hover{transform:translateY(-3px);box-shadow:0 16px 36px rgba(20,17,13,.1)}
.card img{width:100%;aspect-ratio:16/10;object-fit:cover}
.card div{padding:16px 18px 18px}
.card h3{font-size:18px;line-height:1.3;font-weight:800;letter-spacing:-.01em}
.card p{font-size:14.5px;color:var(--ink-dim);margin-top:6px;line-height:1.5}
.card span{display:inline-block;margin-top:10px;font-weight:700;font-size:14px;color:var(--gold-deep)}
.list{max-width:1120px;margin:0 auto;padding:0 20px 60px}
.credits{font-size:13px;color:var(--ink-dim);margin-top:22px}
footer{background:var(--dark);color:rgba(255,255,255,.65);padding:34px 0 calc(26px + env(safe-area-inset-bottom));font-size:14px}
footer .wrap{display:flex;flex-wrap:wrap;justify-content:space-between;gap:14px}
footer nav{display:flex;flex-wrap:wrap;gap:18px}
footer a{text-decoration:none}footer a:hover{color:var(--gold)}
footer nav.legal{flex-basis:100%;gap:6px 18px;font-size:13px;border-top:1px solid rgba(255,255,255,.1);padding-top:14px}
@media (max-width:720px){.wrap,.art,.more,.list{padding-left:16px;padding-right:16px}.lead{font-size:18px}.body p{font-size:17px}.btn{width:100%;justify-content:center}}
"""
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def head(lang, title, desc, canon, alternates, og_img, og_type, ld):
    u = UI[lang]
    alt_links = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">\n' % (l, SITE, alternates[l]) for l in LANGS)
    alt_links += '<link rel="alternate" hreflang="x-default" href="%s%s">\n' % (SITE, alternates['en'])
    og_alt = ''.join('<meta property="og:locale:alternate" content="%s">\n' % UI[l]['locale'] for l in LANGS if l != lang)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{canon}">
{alt_links}<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#14110d">
<link rel="icon" href="/icon-192.png">
<link rel="apple-touch-icon" href="/icon-180.png">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="KrakRoam">
<meta property="og:locale" content="{u['locale']}">
{og_alt}<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{canon}">
<meta property="og:image" content="{SITE}{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
'''

def header(lang, alternates):
    links = ''.join('<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (alternates[l], l, l, ' class="on"' if l == lang else '', l.upper()) for l in LANGS)
    return f'''<header><div class="wrap">
  <a class="brand" href="/?lang={lang}"><img src="/icon-192.png" alt="" width="34" height="34">KrakRoam</a>
  <nav class="langs" aria-label="Language">{links}</nav>
</div></header>
'''

def legal_links(lang):
    return ''.join('<a href="%s">%s</a>' % (LEGAL[k][lang], LEGAL_LABEL[lang][k]) for k in ('terms', 'privacy', 'refund'))

def footer(lang):
    u = UI[lang]
    return f'''<footer><div class="wrap">
  <span>© 2026 KrakRoam · Kraków</span>
  <nav><a href="/?lang={lang}">{u['home']}</a><a href="{BASE[lang]}">{u['guide']}</a><a href="/audio?lang={lang}">{u['menuAudio']}</a><a href="mailto:krakroam@gmail.com">krakroam@gmail.com</a></nav>
  <nav class="legal">{legal_links(lang)}</nav>
</div></footer>
</body>
</html>
'''

def card(lang, key):
    a = CONTENT[lang][key]
    w, h = photo_size(HERO[key])
    return (f'<li><a class="card" href="{url(lang, key)}"><img src="/foto/{HERO[key]}.webp" alt="{esc(a["alt"])}" width="{w}" height="{h}" loading="lazy">'
            f'<div><h3>{esc(a["h1"])}</h3><p>{esc(a["desc"])}</p><span>{UI[lang]["read"]} →</span></div></a></li>')

def figure(lang, name, alt, cls=''):
    w, h = photo_size(name)
    u = UI[lang]
    load = '' if cls == 'hero' else ' loading="lazy"'
    pr = ' fetchpriority="high"' if cls == 'hero' else ''
    return (f'<figure{" class=" + chr(34) + cls + chr(34) if cls else ""}><img src="/foto/{name}.webp" alt="{esc(alt)}" width="{w}" height="{h}"{load}{pr}>'
            f'<figcaption>{esc(alt)} · {u["photo"]}: <a href="{photo_src(name)}" target="_blank" rel="noopener">{u["source"]}</a></figcaption></figure>')

def article(lang, key):
    a, u = CONTENT[lang][key], UI[lang]
    alternates = {l: url(l, key) for l in LANGS}
    canon = alternates[lang]
    words = sum(len(re.sub('<[^>]+>', '', b[1]).split()) for b in a['body'] if b[0] in ('p', 'h2')) + len(a['lead'].split())
    mins = max(2, round(words / 200))
    hero_img = '/foto/%s.webp' % HERO[key]
    imgs = [SITE + hero_img] + [SITE + '/foto/%s.webp' % b[1] for b in a['body'] if b[0] == 'fig']
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', 'headline': a['h1'], 'description': a['desc'], 'image': imgs, 'inLanguage': lang,
         'datePublished': DATE, 'dateModified': DATE, 'mainEntityOfPage': SITE + canon, 'wordCount': words,
         'author': {'@type': 'Person', 'name': 'Roch', 'jobTitle': u['author'].split(', ', 1)[1], 'url': SITE + '/?lang=' + lang},
         'publisher': {'@type': 'Organization', 'name': 'KrakRoam', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/icon-512.png'}},
         'about': {'@type': 'City', 'name': 'Kraków'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': u['home'], 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': u['guide'], 'item': SITE + BASE[lang]},
            {'@type': 'ListItem', 'position': 3, 'name': a['h1'], 'item': SITE + canon}]}]}
    out = [head(lang, a['title'] + ' | KrakRoam', a['desc'], canon, alternates, hero_img, 'article', ld), header(lang, alternates)]
    out.append(f'<main><article class="art">\n<nav class="crumbs" aria-label="breadcrumb"><a href="/?lang={lang}">{u["home"]}</a>›<a href="{BASE[lang]}">{u["guide"]}</a></nav>\n')
    out.append(f'<h1>{esc(a["h1"])}</h1>\n<p class="lead">{esc(a["lead"])}</p>\n')
    out.append(f'<div class="meta"><span><b>{esc(u["author"])}</b></span><span>{u["updated"]}: <time datetime="{DATE}">{u["date"]}</time></span><span>{mins} {u["minutes"]}</span></div>\n')
    out.append(figure(lang, HERO[key], a['alt'], 'hero') + '\n')
    heads = [b[1] for b in a['body'] if b[0] == 'h2']
    out.append('<nav class="toc"><b>%s</b><ol>%s</ol></nav>\n' % (u['toc'], ''.join('<li><a href="#%s">%s</a></li>' % (slugify(h), esc(h)) for h in heads)))
    out.append('<div class="body">\n')
    for b in a['body']:
        if b[0] == 'h2':
            out.append(f'<h2 id="{slugify(b[1])}">{esc(b[1])}</h2>\n')
        elif b[0] == 'p':
            out.append(f'<p>{fill(lang, b[1])}</p>\n')
        elif b[0] == 'fig':
            out.append(figure(lang, b[1], b[2]) + '\n')
        elif b[0] == 'cta':
            out.append(f'<aside class="cta"><h2>{esc(u["ctaH"])}</h2><p>{esc(u["ctaP"])}</p><a class="btn" href="/audio?lang={lang}">{esc(u["ctaBtn"])}{ARROW}</a></aside>\n')
    out.append(f'</div>\n<p class="credits">{esc(u["credits"])}</p>\n</article>\n')
    out.append('<section class="more"><h2>%s</h2><ul class="cards">%s</ul></section>\n</main>\n' % (u['more'], ''.join(card(lang, k) for k in ORDER if k != key)))
    out.append(footer(lang))
    return ''.join(out)

def index(lang):
    u = UI[lang]
    alternates = {l: BASE[l] for l in LANGS}
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': u['guideH1'], 'description': u['guideDesc'],
          'url': SITE + BASE[lang], 'inLanguage': lang,
          'hasPart': [{'@type': 'Article', 'headline': CONTENT[lang][k]['h1'], 'url': SITE + url(lang, k)} for k in ORDER]}
    out = [head(lang, u['guideTitle'], u['guideDesc'], BASE[lang], alternates, '/foto/%s.webp' % HERO['co-zobaczyc'], 'website', ld), header(lang, alternates)]
    out.append(f'<main><div class="art"><nav class="crumbs" aria-label="breadcrumb"><a href="/?lang={lang}">{u["home"]}</a></nav>'
               f'<h1>{esc(u["guideH1"])}</h1><p class="lead">{esc(u["guideLead"])}</p></div>\n')
    out.append('<section class="list"><ul class="cards">%s</ul>\n' % ''.join(card(lang, k) for k in ORDER))
    out.append(f'<aside class="cta"><h2>{esc(u["ctaH"])}</h2><p>{esc(u["ctaP"])}</p><a class="btn" href="/audio?lang={lang}">{esc(u["ctaBtn"])}{ARROW}</a></aside></section>\n</main>\n')
    out.append(footer(lang))
    return ''.join(out)

def sitemap():
    rows = []
    def entry(loc, alts, prio):
        x = '  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n    <priority>%s</priority>\n' % (SITE, loc, DATE, prio)
        if alts:
            x += ''.join('    <xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>\n' % (l, SITE, alts[l]) for l in LANGS)
            x += '    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>\n' % (SITE, alts['en'])
        return x + '  </url>\n'
    rows.append(entry('/', None, '1.0'))
    rows.append(entry('/audio', None, '0.9'))
    for l in LANGS:
        rows.append(entry(BASE[l], {x: BASE[x] for x in LANGS}, '0.7'))
    for k in ORDER:
        for l in LANGS:
            rows.append(entry(url(l, k), {x: url(x, k) for x in LANGS}, '0.8'))
    for k in LEGAL:
        for l in LANGS:
            rows.append(entry(LEGAL[k][l], LEGAL[k], '0.3'))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(rows) + '</urlset>\n')

def write(path, text):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(text)
    print('zapisano', path)

if __name__ == '__main__':
    for l in LANGS:
        write(DIRS[l] + '/index.html', index(l))
        for k in ORDER:
            write('%s/%s/index.html' % (DIRS[l], SLUG[k][l]), article(l, k))
    write('sitemap.xml', sitemap())
    # lista dla strony głównej (www/index.html, obiekt GUIDE) – wypisz do skopiowania
    if '--home' in sys.argv:
        print(json.dumps({l: [[url(l, k), CONTENT[l][k]['h1'], HERO[k]] for k in ORDER] for l in LANGS}, ensure_ascii=False, indent=1))
