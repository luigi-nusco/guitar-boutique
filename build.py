#!/usr/bin/env python3
"""Genera il sito statico in public/ a partire da content/strumenti/*.json e config.json.
Uso: python3 build.py
"""
import json, os, shutil, glob, datetime, urllib.parse
from html import escape as e

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'public')
C = json.load(open(os.path.join(ROOT, 'config.json'), encoding='utf-8'))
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


def head(title, desc, path, image=None, extra=''):
    url = BASE + path
    img = BASE + image if image else ''
    return f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc[:160])}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(C['nome'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc[:200])}">
<meta property="og:url" content="{e(url)}">
{f'<meta property="og:image" content="{e(img)}">' if img else ''}
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
{extra}
</head>
<body>
<header class="top"><div class="wrap"><a class="logo" href="/">Guitar <b>Boutique</b></a><nav><a href="/#elettriche">Chitarre</a><a href="/#amplificatori">Amplificatori</a><a href="/#contatti">Contatti</a></nav></div></header>
'''


WA_SVG = ('<svg viewBox="0 0 32 32" width="30" height="30" aria-hidden="true"><path fill="#fff" d="M16 3C8.8 3 3 8.7 3 15.8c0 2.5.7 4.9 2 6.9L3 29l6.5-2c1.9 1 4.1 1.6 6.5 1.6 7.2 0 13-5.7 13-12.8S23.2 3 16 3zm0 23.3c-2.1 0-4.1-.6-5.8-1.7l-.4-.2-3.9 1.2 1.2-3.7-.3-.4c-1.2-1.8-1.8-3.8-1.8-5.9C5 10 9.9 5.2 16 5.2S27 10 27 15.9s-4.9 10.4-11 10.4z"/>'
          '<path fill="#fff" d="M21.9 18.6c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-.9 1.2-.3.2-.6.1c-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.2s0-.5.1-.6l.5-.5c.1-.2.2-.3.3-.5s0-.4 0-.5l-1-2.3c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4s-1 1-1 2.5 1.1 2.9 1.2 3.1 2.1 3.2 5.1 4.5c.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.9-.8 2.1-1.5s.3-1.3.2-1.5c0-.2-.2-.3-.5-.5z"/></svg>')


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
            f'<img loading="lazy" src="{e(img)}" alt="{e(x["titolo"])}" width="600" height="800">'
            f'<div><small>{e(x["marca"])}</small><h3>{e(x["titolo"])}</h3></div></a>'
            f'</div>')


def home(items):
    ng = sum(1 for x in items if x['tipo'] in CHITARRE)
    na = len(items) - ng
    marche = sorted({x['marca'] for x in items})
    hero = next((x['foto'][0] for x in items if x['foto'] and 'beano' in x['slug']), items[0]['foto'][0] if items and items[0]['foto'] else '')
    groups = ''
    for gid, name, k in TIPI:
        xs = [x for x in items if x['tipo'] == k]
        if xs:
            groups += f'<div class="grp" id="{gid}" data-k="{k}"><h2>{name}<small>{len(xs)}</small></h2><div class="grid">{"".join(map(card, xs))}</div></div>'
    data = ld([{"@context": "https://schema.org", "@type": "WebSite", "name": C['nome'], "url": BASE + '/'},
               {"@context": "https://schema.org", "@type": "Organization", "name": C['nome'], "url": BASE + '/', "email": C['email']},
               {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
                   {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/strumenti/{x['slug']}/", "name": x['titolo']} for i, x in enumerate(items)]}])
    opts = ''.join(f'<option>{e(b)}</option>' for b in marche)
    return head(f"{C['nome']} · Collezione di chitarre e amplificatori", C['descrizione'], '/', hero, data) + f'''<section class="quote"><div class="wrap"><blockquote><p>“Il blues? È la madre della musica americana. Ecco cos’è: la sorgente.”</p><footer>B.B. King <span lang="en">· “The blues? It’s the mother of American music. That’s what it is, the source.”</span></footer></blockquote></div></section>
<section class="hero"><div class="wrap">
<div>
<h1>Guitar Boutique<span>Collezione privata</span></h1>
<p>Custom Shop, Masterbuilt e pezzi d'epoca: Fender, Gibson, PRS, Gretsch, Martin e amplificatori a valvole Fender, Marshall, Mesa Boogie e Carr. Clicca su uno strumento per vedere foto e scheda.</p>
<div class="stats"><div><b>{ng}</b>chitarre</div><div><b>{na}</b>amplificatori</div><div><b>{len(marche)}</b>marche</div></div>
</div>
<figure><img src="{e(hero)}" alt="Chitarra della collezione Guitar Boutique" width="600" height="800"></figure>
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
    desc = (x['descrizione'].replace('\n', ' · ') or f"{x['titolo']}, {x['tipo'].lower()} {x['marca']} della collezione Guitar Boutique.")
    first = x['foto'][0] if x['foto'] else None
    data = ld({"@context": "https://schema.org", "@type": "Product", "name": x['titolo'], "brand": {"@type": "Brand", "name": x['marca']},
               "category": x['tipo'], "description": x['descrizione'] or x['titolo'], "image": [BASE + p for p in x['foto']],
               "url": f"{BASE}/strumenti/{x['slug']}/"})
    slides = ''.join(f'<img src="{e(p)}" alt="{e(x["titolo"])}, foto {i + 1}" width="600" height="800"{"" if i == 0 else " loading=lazy"}>' for i, p in enumerate(x['foto']))
    thumbs = ''.join(f'<button data-i="{i}" aria-label="Foto {i + 1}"><img src="{e(p)}" alt="" loading="lazy"></button>' for i, p in enumerate(x['foto']))
    same = [y for y in items if y['tipo'] == x['tipo'] and y['slug'] != x['slug']][:4]
    more = f'<section class="list"><div class="wrap"><div class="grp" data-k="{e(x['tipo'])}"><h2>Altri strumenti</h2><div class="grid">{"".join(map(card, same))}</div></div></div></section>' if same else ''
    link = f'<a class="ext" href="{e(x["link_mercatino"])}" rel="noopener">Vedi l\'annuncio su Mercatino Musicale</a>' if x.get('link_mercatino') else ''
    return head(f"{x['titolo']} · {C['nome']}", desc, f"/strumenti/{x['slug']}/", first, data) + f'''<main class="detail"><div class="wrap">
<p class="crumb"><a href="/">Collezione</a> › <a href="/#{[g for g, _, k in TIPI if k == x['tipo']][0]}">{e(x['tipo'])}</a></p>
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


def main():
    items = load()
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(ROOT, 'style.css'), OUT)
    shutil.copytree(os.path.join(ROOT, 'img'), os.path.join(OUT, 'img'))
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
    today = datetime.date.today().isoformat()
    urls = [BASE + '/'] + [f"{BASE}/strumenti/{x['slug']}/" for x in items]
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'<url><loc>{e(u)}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {BASE}/sitemap.xml\n')
    print(f'Generati {len(items)} strumenti in {OUT}')


if __name__ == '__main__':
    main()
