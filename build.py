#!/usr/bin/env python3
"""Genera il sito statico in public/ a partire da content/strumenti/*.json e config.json.
Uso: python3 build.py
"""
import json, os, shutil, glob, subprocess, urllib.parse
from html import escape as e

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'public')
C = json.load(open(os.path.join(ROOT, 'config.json'), encoding='utf-8'))
C['whatsapp'] = ''.join(c for c in str(C.get('whatsapp') or '') if c.isdigit())
BASE = C['url'].rstrip('/')
TIPI = [('elettriche', 'Chitarre elettriche', 'Elettrica'), ('semiacustiche', 'Chitarre semiacustiche', 'Semiacustica'),
        ('acustiche', 'Chitarre acustiche', 'Acustica'), ('amplificatori', 'Amplificatori', 'Amplificatore')]
CHITARRE = {'Elettrica', 'Semiacustica', 'Acustica'}


def load():
    items = []
    for f in glob.glob(os.path.join(ROOT, 'content', 'strumenti', '*.json')):
        x = json.load(open(f, encoding='utf-8'))
        x['slug'] = os.path.splitext(os.path.basename(f))[0]
        x.setdefault('foto', [])
        x.setdefault('descrizione', '')
        if x.get('nascosto'):
            continue
        items.append(x)
    pos = {}
    f = os.path.join(ROOT, 'content', 'ordine.json')
    if os.path.exists(f):
        # la lista contiene i titoli (o, nelle versioni vecchie, gli slug)
        pos = {v: i for i, v in enumerate(json.load(open(f, encoding='utf-8')).get('ordine') or [])}
    def p(x):
        return pos.get(x['titolo'], pos.get(x['slug']))
    # Gli strumenti non ancora nella lista (appena aggiunti) vanno per primi.
    return sorted(items, key=lambda x: (p(x) is not None, p(x) or 0, x.get('ordine', 9999), x['titolo']))


TIPO_IT = {'Elettrica': 'chitarra elettrica', 'Semiacustica': 'chitarra semiacustica', 'Acustica': 'chitarra acustica',
           'Amplificatore': 'amplificatore'}


def taglia(testo, n=155):
    """Accorcia il testo a n caratteri senza spezzare le parole."""
    testo = ' '.join(testo.split())
    if len(testo) <= n:
        return testo
    return testo[:n - 1].rsplit(' ', 1)[0].rstrip(' ,.;:·-') + '…'


def head(title, desc, path, image=None, extra='', og_type='website', image_alt=''):
    url = BASE + path
    img = BASE + image if image else ''
    verifica = ''.join(f'<meta name="{n}" content="{e(C[k])}">\n' for k, n in
                       (('google_verifica', 'google-site-verification'), ('bing_verifica', 'msvalidate.01')) if C.get(k))
    og_img = (f'<meta property="og:image" content="{e(img)}">\n<meta property="og:image:alt" content="{e(image_alt or title)}">\n'
              f'<meta name="twitter:image" content="{e(img)}">') if img else ''
    return f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(taglia(desc, 155))}">
<link rel="canonical" href="{e(url)}">
{verifica}<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="it_IT">
<meta property="og:site_name" content="{e(C['nome'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(taglia(desc, 200))}">
<meta property="og:url" content="{e(url)}">
{og_img}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(taglia(desc, 200))}">
<link rel="stylesheet" href="/style.css">
{extra}
</head>
<body>
<header class="top"><div class="wrap"><a class="logo" href="/">Guitar <b>Boutique</b></a><nav><a href="/#elettriche">Chitarre</a><a href="/#amplificatori">Amplificatori</a><a href="/#contatti">Contatti</a></nav></div></header>
'''


WA_SVG = ('<svg viewBox="0 0 32 32" width="30" height="30" aria-hidden="true"><path fill="#fff" d="M16 3C8.8 3 3 8.7 3 15.8c0 2.5.7 4.9 2 6.9L3 29l6.5-2c1.9 1 4.1 1.6 6.5 1.6 7.2 0 13-5.7 13-12.8S23.2 3 16 3zm0 23.3c-2.1 0-4.1-.6-5.8-1.7l-.4-.2-3.9 1.2 1.2-3.7-.3-.4c-1.2-1.8-1.8-3.8-1.8-5.9C5 10 9.9 5.2 16 5.2S27 10 27 15.9s-4.9 10.4-11 10.4z"/>'
          '<path fill="#fff" d="M21.9 18.6c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-.9 1.2-.3.2-.6.1c-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.2s0-.5.1-.6l.5-.5c.1-.2.2-.3.3-.5s0-.4 0-.5l-1-2.3c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4s-1 1-1 2.5 1.1 2.9 1.2 3.1 2.1 3.2 5.1 4.5c.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.9-.8 2.1-1.5s.3-1.3.2-1.5c0-.2-.2-.3-.5-.5z"/></svg>')


def link_sicuro(u):
    return isinstance(u, str) and urllib.parse.urlsplit(u.strip()).scheme in ('http', 'https')


def wa_link(testo):
    return f"https://wa.me/{C['whatsapp']}?text=" + urllib.parse.quote(testo)


def foot(testo_wa='Buongiorno, vi contatto dal sito Guitar Boutique.'):
    em = e(C['email'])
    wa = ''
    if C.get('whatsapp'):
        num = C['whatsapp']
        vis = f'+{num[:2]} {num[2:5]} {num[5:]}'
        wa = (f'<p class="wa-line"><a class="wa-inline" href="{e(wa_link(testo_wa))}" rel="noopener">{WA_SVG}<span>WhatsApp {e(vis)}</span></a></p>')
        fab = f'<a class="wa-fab" href="{e(wa_link(testo_wa))}" rel="noopener" aria-label="Scrivici su WhatsApp">{WA_SVG}</a>'
    else:
        fab = ''
    return f'''<footer id="contatti"><div class="wrap">
<div><h2>Contatti</h2><p>Per informazioni su uno strumento scrivi a<br><a class="mail" href="mailto:{em}">{em}</a></p>{wa}</div>
<div><p>{e(C['nome'])} · Collezione privata</p><p>Annunci su <a href="{e(C['mercatino'])}" rel="noopener">Mercatino Musicale</a></p></div>
</div></footer>
{fab}
'''


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def card(x):
    img = x['foto'][0] if x['foto'] else ''
    u = f'/strumenti/{e(x["slug"])}/'
    return (f'<div class="card" data-k="{e(x["tipo"])}" data-b="{e(x["marca"])}"><a class="cl" href="{u}">'
            f'<img loading="lazy" src="{e(img)}" alt="{e(x["titolo"])}, {e(TIPO_IT.get(x["tipo"], x["tipo"].lower()))} {e(x["marca"])}" width="600" height="800">'
            f'<div><small>{e(x["marca"])}</small><h3>{e(x["titolo"])}</h3></div></a>'
            f'</div>')


def home(items):
    ng = sum(1 for x in items if x['tipo'] in CHITARRE)
    na = len(items) - ng
    marche = sorted({x['marca'] for x in items})
    hx = next((x for x in items if x['foto'] and 'beano' in x['slug']), next((x for x in items if x['foto']), None))
    hero = hx['foto'][0] if hx else ''
    hero_alt = hx['titolo'] if hx else 'Chitarra della collezione Guitar Boutique'
    groups = ''
    for gid, name, k in TIPI:
        xs = [x for x in items if x['tipo'] == k]
        if xs:
            groups += f'<div class="grp" id="{gid}" data-k="{k}"><h2>{name}<small>{len(xs)}</small></h2><div class="grid">{"".join(map(card, xs))}</div></div>'
    org = {"@context": "https://schema.org", "@type": "Organization", "@id": BASE + '/#org', "name": C['nome'], "url": BASE + '/',
           "email": C['email'], "description": C['descrizione']}
    if C.get('mercatino'):
        org["sameAs"] = [C['mercatino']]
    if C.get('whatsapp'):
        org["telephone"] = '+' + C['whatsapp']
    data = ld([{"@context": "https://schema.org", "@type": "WebSite", "name": C['nome'], "url": BASE + '/', "inLanguage": "it-IT",
                "description": C['descrizione'], "publisher": {"@id": BASE + '/#org'}},
               org,
               {"@context": "https://schema.org", "@type": "ItemList", "name": "Collezione Guitar Boutique", "itemListElement": [
                   {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/strumenti/{x['slug']}/", "name": x['titolo']} for i, x in enumerate(items)]}])
    opts = ''.join(f'<option>{e(b)}</option>' for b in marche)
    return head(f"{C['nome']} · Chitarre Custom Shop, vintage e amplificatori a valvole", C['descrizione'], '/', hero, data, image_alt=hero_alt) + f'''<section class="quote"><div class="wrap"><blockquote><p>“Il blues? È la madre della musica americana. Ecco cos’è: la sorgente.”</p><footer>B.B. King <span lang="en">· “The blues? It’s the mother of American music. That’s what it is, the source.”</span></footer></blockquote></div></section>
<section class="hero"><div class="wrap">
<div>
<h1>Guitar Boutique<span>Collezione privata</span></h1>
<p>Custom Shop, Masterbuilt e pezzi d'epoca: Fender, Gibson, PRS, Gretsch, Martin e amplificatori a valvole Fender, Marshall, Mesa Boogie e Carr. Clicca su uno strumento per vedere foto e scheda.</p>
<div class="stats"><div><b>{ng}</b>chitarre</div><div><b>{na}</b>amplificatori</div><div><b>{len(marche)}</b>marche</div></div>
</div>
<figure><img src="{e(hero)}" alt="{e(hero_alt)}" width="600" height="800" fetchpriority="high"></figure>
</div></section>
<div class="bar"><div class="wrap" id="bar">
<button class="chip" data-k="" aria-pressed="true">Tutti</button>
<button class="chip" data-k="Elettrica" aria-pressed="false">Elettriche</button>
<button class="chip" data-k="Semiacustica" aria-pressed="false">Semiacustiche</button>
<button class="chip" data-k="Acustica" aria-pressed="false">Acustiche</button>
<button class="chip" data-k="Amplificatore" aria-pressed="false">Amplificatori</button>
<select class="chip" id="brand" aria-label="Marca"><option value="">Tutte le marche</option>{opts}</select>
</div></div>
<main class="list"><div class="wrap" id="list">{groups}</div></main>
''' + foot() + '''<script>
{
let fk='',fb='';
const apply=()=>{document.querySelectorAll('.grp').forEach(g=>{let n=0;g.querySelectorAll('.card').forEach(c=>{const ok=(!fk||c.dataset.k===fk)&&(!fb||c.dataset.b===fb);c.hidden=!ok;if(ok)n++});g.hidden=!n;g.querySelector('small').textContent=n})};
document.getElementById('bar').addEventListener('click',ev=>{const b=ev.target.closest('button[data-k]');if(!b)return;fk=b.dataset.k;document.querySelectorAll('#bar button').forEach(c=>c.setAttribute('aria-pressed',c===b));apply()});
document.getElementById('brand').addEventListener('change',ev=>{fb=ev.target.value;apply()});
}
</script>
</body>
</html>
'''


def page(x, items):
    tipo = TIPO_IT.get(x['tipo'], x['tipo'].lower())
    gid, gname = next((g, n) for g, n, k in TIPI if k == x['tipo'])
    url = f"{BASE}/strumenti/{x['slug']}/"
    # La descrizione arriva spesso da Mercatino (a volte in inglese): la apro con una frase in italiano.
    intro = f"{x['titolo']}: {tipo} {x['marca']} della collezione privata {C['nome']}."
    dettagli = ' · '.join(r.strip() for r in x['descrizione'].splitlines() if r.strip())
    desc = intro + (' ' + dettagli if dettagli else ' Foto e scheda dello strumento.')
    first = x['foto'][0] if x['foto'] else None
    pagina = {"@context": "https://schema.org", "@type": "WebPage", "@id": url, "url": url, "name": x['titolo'], "inLanguage": "it-IT",
              "description": taglia(desc, 300), "isPartOf": {"@type": "WebSite", "name": C['nome'], "url": BASE + '/'},
              "about": {"@type": "Thing", "name": x['titolo'], "description": x['descrizione'] or x['titolo']}}
    if x['foto']:
        pagina["primaryImageOfPage"] = {"@type": "ImageObject", "url": BASE + first}
        pagina["image"] = [BASE + p for p in x['foto']]
    data = ld([pagina,
               {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                   {"@type": "ListItem", "position": 1, "name": "Collezione", "item": BASE + '/'},
                   {"@type": "ListItem", "position": 2, "name": x['titolo'], "item": url}]}])
    slides = ''.join(f'<img src="{e(p)}" alt="{e(x["titolo"])}, {e(tipo)} {e(x["marca"])}, foto {i + 1} di {len(x["foto"])}" width="600" height="800"{" fetchpriority=high" if i == 0 else " loading=lazy"}>' for i, p in enumerate(x['foto']))
    thumbs = ''.join(f'<button data-i="{i}" aria-label="Foto {i + 1}"><img src="{e(p)}" alt="" loading="lazy"></button>' for i, p in enumerate(x['foto']))
    same = [y for y in items if y['tipo'] == x['tipo'] and y['slug'] != x['slug']][:4]
    more = f'<section class="list"><div class="wrap"><div class="grp" data-k="{e(x['tipo'])}"><h2>Altri strumenti</h2><div class="grid">{"".join(map(card, same))}</div></div></div></section>' if same else ''
    # Solo indirizzi web veri (http/https): un link "javascript:" inserito per errore dal pannello non finisce sul sito.
    link = f'<a class="ext" href="{e(x["link_mercatino"])}" rel="noopener">Vedi l\'annuncio su Mercatino Musicale</a>' if link_sicuro(x.get('link_mercatino')) else ''
    return head(f"{x['titolo']} · {tipo.capitalize()} | {C['nome']}", desc, f"/strumenti/{x['slug']}/", first, data,
                og_type='article', image_alt=x['titolo']) + f'''<main class="detail"><div class="wrap">
<p class="crumb"><a href="/">Collezione</a> › <a href="/#{gid}">{e(gname)}</a></p>
<div class="dlg">
<div class="gal"><div class="track" id="track">{slides}</div><button class="nav prev" id="pv" aria-label="Foto precedente">‹</button><button class="nav next" id="nx" aria-label="Foto successiva">›</button><span class="count" id="cnt"></span></div>
<div class="info"><small>{e(x['marca'])} · {e(x['tipo'])}</small><h1>{e(x['titolo'])}</h1><div class="desc">{e(x['descrizione'])}</div><div class="thumbs" id="th">{thumbs}</div><div class="acts"><a class="ext info-btn" href="#richiesta" data-m="Informazioni">Chiedi informazioni</a>''' + (f'<a class="ext wa-btn" href="{e(wa_link("Buongiorno, sono interessato a " + x["titolo"] + "."))}" rel="noopener">{WA_SVG}WhatsApp</a>' if C.get('whatsapp') else '') + f'''</div>{link}
<form class="req" id="richiesta" name="richiesta" method="POST" action="/grazie/" data-netlify="true" netlify-honeypot="bot-field">
<span id="acquista"></span><h2 id="ftitle">Chiedi informazioni</h2>
<input type="hidden" name="form-name" value="richiesta">
<input type="hidden" name="motivo" id="motivo" value="Informazioni">
<input type="hidden" name="strumento" value="{e(x['titolo'])}">
<p hidden><label>Non compilare <input name="bot-field"></label></p>
<label>Nome<input name="nome" required autocomplete="name"></label>
<label>Email<input type="email" name="email" required autocomplete="email"></label>
<label>Telefono (facoltativo)<input type="tel" name="telefono" autocomplete="tel"></label>
<label>Messaggio<textarea name="messaggio" id="msg" rows="4" required data-t="{e(x['titolo'])}">Buongiorno, vorrei avere informazioni su {e(x['titolo'])}.</textarea></label>
<p class="note" id="bnote" hidden>Lasciami i tuoi dati: ti ricontatto io per prezzo e modalità di acquisto.</p>
<button class="ext" type="submit">Invia la richiesta</button>
<p class="ask">Oppure scrivi a <a href="mailto:{e(C['email'])}?subject={e(x['titolo'])}">{e(C['email'])}</a></p>
</form></div>
</div></div></main>
{more}
''' + foot(f"Buongiorno, sono interessato a {x['titolo']}.") + '''<script>
{
const tr=document.getElementById('track'),n=tr.children.length,th=document.getElementById('th');
const idx=()=>Math.round(tr.scrollLeft/tr.clientWidth);
const upd=()=>{const i=idx();document.getElementById('cnt').textContent=n?`${i+1} / ${n}`:'';th.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-current',j===i))};
const go=i=>{i=Math.max(0,Math.min(n-1,i));tr.scrollTo({left:i*tr.clientWidth,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})};
document.getElementById('pv').addEventListener('click',()=>go(idx()-1));
document.getElementById('nx').addEventListener('click',()=>go(idx()+1));
th.addEventListener('click',ev=>{const b=ev.target.closest('button');if(b)go(+b.dataset.i)});
let t;tr.addEventListener('scroll',()=>{clearTimeout(t);t=setTimeout(upd,80)});
document.addEventListener('keydown',ev=>{if(ev.key==='ArrowLeft')go(idx()-1);if(ev.key==='ArrowRight')go(idx()+1)});
upd();
const msg=document.getElementById("msg"),nm=msg.dataset.t;
const mode=m=>{const buy=m==='Acquisto';document.getElementById('motivo').value=m;document.getElementById('ftitle').textContent=buy?'Acquista questo strumento':'Chiedi informazioni';document.getElementById('bnote').hidden=!buy;msg.value=buy?`Buongiorno, sono interessato ad acquistare ${nm}. Potete ricontattarmi?`:`Buongiorno, vorrei avere informazioni su ${nm}.`};
document.querySelectorAll('[data-m]').forEach(a=>a.addEventListener('click',()=>mode(a.dataset.m)));
if(location.hash==='#acquista')mode('Acquisto');
}
</script>
</body>
</html>
'''


def ultima_modifica(*files):
    """Data dell'ultima modifica (da git) dei file indicati; None se git non è disponibile."""
    try:
        out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', *files], cwd=ROOT,
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return out or None
    except Exception:
        return None


def sitemap(items):
    """sitemap.xml con le foto di ogni strumento (aiuta Google Immagini) e la data reale di modifica."""
    def url(loc, lastmod, foto, titolo):
        imgs = ''.join(f'<image:image><image:loc>{e(BASE + f)}</image:loc></image:image>' for f in foto)
        lm = f'<lastmod>{lastmod}</lastmod>' if lastmod else ''
        return f'<url><loc>{e(loc)}</loc>{lm}{imgs}</url>\n'
    files = [os.path.join('content', 'strumenti', x['slug'] + '.json') for x in items]
    righe = url(BASE + '/', ultima_modifica('content', 'build.py', 'config.json', 'style.css'),
                [x['foto'][0] for x in items if x['foto']], C['nome'])
    righe += ''.join(url(f"{BASE}/strumenti/{x['slug']}/", ultima_modifica(f, 'build.py'), x['foto'], x['titolo'])
                     for x, f in zip(items, files))
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + righe + '</urlset>\n')


def main():
    items = load()
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(ROOT, 'style.css'), OUT)
    shutil.copytree(os.path.join(ROOT, 'img'), os.path.join(OUT, 'img'))
    shutil.copytree(os.path.join(ROOT, 'fonts'), os.path.join(OUT, 'fonts'))
    if os.path.isdir(os.path.join(ROOT, 'admin')):
        shutil.copytree(os.path.join(ROOT, 'admin'), os.path.join(OUT, 'admin'))
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(home(items))
    for x in items:
        d = os.path.join(OUT, 'strumenti', x['slug'])
        os.makedirs(d)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page(x, items))
    os.makedirs(os.path.join(OUT, 'grazie'))
    open(os.path.join(OUT, 'grazie', 'index.html'), 'w', encoding='utf-8').write(
        head(f"Richiesta inviata · {C['nome']}", 'Richiesta inviata', '/grazie/', extra='<meta name="robots" content="noindex">')
        + '<main class="detail thanks"><div class="wrap"><h1>Grazie, richiesta inviata</h1><p>Ti risponderò al più presto all\'indirizzo email che hai indicato.</p><a class="ext" href="/">Torna alla collezione</a></div></main>\n'
        + foot() + '</body>\n</html>\n')
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(
        head(f"Pagina non trovata · {C['nome']}", 'Pagina non trovata', '/404.html', extra='<meta name="robots" content="noindex">')
        + '<main class="detail thanks"><div class="wrap"><h1>Pagina non trovata</h1><p>Lo strumento che cercavi potrebbe essere stato tolto dalla vetrina.</p><a class="ext" href="/">Guarda la collezione</a></div></main>\n'
        + foot() + '</body>\n</html>\n')
    sitemap(items)
    if C.get('indexnow_key'):
        # File di verifica per IndexNow (Bing e altri motori vengono avvisati quando cambia una pagina)
        open(os.path.join(OUT, C['indexnow_key'] + '.txt'), 'w').write(C['indexnow_key'])
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {BASE}/sitemap.xml\n')
    print(f'Generati {len(items)} strumenti in {OUT}')


if __name__ == '__main__':
    main()
