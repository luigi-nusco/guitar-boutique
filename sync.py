#!/usr/bin/env python3
"""Importa i nuovi annunci dal profilo Mercatino Musicale in content/strumenti/.
Aggiunge solo strumenti nuovi: non cancella né modifica quelli già presenti,
così gli strumenti venduti restano in vetrina (per toglierne uno: "nascosto": true).
Uso: python3 sync.py
"""
import json, os, re, glob, html, time, unicodedata, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(ROOT, 'config.json'), encoding='utf-8'))
SITE = 'https://www.mercatinomusicale.com'
UA = {'User-Agent': 'Mozilla/5.0 (GuitarBoutique sync)'}
MAX_FOTO = 8
TIPI = {'Chitarre Elettriche': 'Elettrica', 'Chitarre Semiacustiche': 'Semiacustica', 'Chitarre Acustiche': 'Acustica'}
MARCHE = {'Fender Custom Shop': 'Fender', 'Gibson Custom Shop': 'Gibson', 'PRS Guitars': 'PRS', 'Paul Reed Smith': 'PRS',
          'Gretsch Guitars': 'Gretsch', 'Martin & Co.': 'Martin', 'Carr Amplifiers': 'Carr'}
TOGLI = re.compile(r'^(valuto|valgo|vendo$|max(ima)? (serietà|professionalità)|spedisco|valuto permute)', re.I)


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def text(url):
    b = get(url)
    try:
        s = b.decode('cp1252')
    except UnicodeDecodeError:
        s = b.decode('iso-8859-1')
    return s


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def known_ids():
    ids = set()
    for f in glob.glob(os.path.join(ROOT, 'content', 'strumenti', '*.json')):
        x = json.load(open(f, encoding='utf-8'))
        if x.get('mercatino_id'):
            ids.add(str(x['mercatino_id']))
    return ids


def foto_sicura(u):
    """Accetta solo foto https dai server di Mercatino Musicale."""
    p = urllib.parse.urlsplit(u if isinstance(u, str) else '')
    return p.scheme == 'https' and (p.hostname == 'mercatinomusicale.com' or (p.hostname or '').endswith('.mercatinomusicale.com'))


def is_strumento(cat):
    parts = cat.split(' > ')
    return len(parts) >= 2 and (parts[1] in TIPI or parts[1].startswith('Amplificatori'))


def importa(path, lid):
    page = text(SITE + path)
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    if not m:
        print('  nessun dato strutturato, salto', path)
        return False
    p = json.loads(m.group(1), strict=False)['@graph'][0]
    cat = p.get('category', '')
    if not is_strumento(cat):
        print('  categoria non gestita, salto:', cat)
        return False
    parts = cat.split(' > ')
    tipo = TIPI.get(parts[1], 'Amplificatore')
    marca = parts[2] if len(parts) > 2 else (p.get('brand') or {}).get('name', '')
    marca = MARCHE.get(marca, marca)
    h1 = re.search(r'<h1>(.*?)</h1>', page[page.find('ann_head'):], re.S)
    titolo = re.sub(r'\s+', ' ', html.unescape(h1.group(1) if h1 else p['name'])).strip()
    righe = [r.strip() for r in html.unescape(p.get('description', '')).split('\n')]
    descr = '\n'.join(r for r in righe if r and not TOGLI.match(r) and 'guitarboutique.it' not in r.lower())
    s = slug(titolo) or lid
    if os.path.exists(os.path.join(ROOT, 'content', 'strumenti', s + '.json')):
        s = f'{s}-{lid}'
    foto = []
    imgs = p.get('image') or []
    if isinstance(imgs, str):
        imgs = [imgs]
    # Se i dati strutturati hanno poche foto, prendo quelle della galleria dell'annuncio
    galleria = re.findall(r'<a href="(https://pics\.mercatinomusicale\.com/p_hr/[^"]+\.jpg)" class="ann_prvw_lg_link"', page)
    if len(galleria) > len(imgs):
        imgs = galleria
    imgs = list(dict.fromkeys(imgs))
    for i, u in enumerate(imgs[:MAX_FOTO]):
        fn = f'{lid}_{i}.jpg'
        dest = os.path.join(ROOT, 'img', fn)
        if not foto_sicura(u):
            print('  foto da un indirizzo non previsto, salto', u)
            continue
        try:
            data = get(u.replace('/p_hr/', '/p_z/'))
            # Salvo solo vere foto JPEG (i file JPEG iniziano sempre con FF D8 FF)
            if len(data) > 2000 and data[:3] == b'\xff\xd8\xff':
                open(dest, 'wb').write(data)
                foto.append('/img/' + fn)
        except Exception as ex:
            print('  foto non scaricata', u, ex)
        time.sleep(0.3)
    x = {'titolo': titolo, 'tipo': tipo, 'marca': marca, 'descrizione': descr, 'foto': foto,
         'link_mercatino': SITE + path, 'mercatino_id': lid, 'ordine': -int(lid)}
    json.dump(x, open(os.path.join(ROOT, 'content', 'strumenti', s + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('  aggiunto:', titolo)
    return True


def main():
    profilo = text(C['mercatino'])
    links = sorted(set(re.findall(r'href="(/mm/a_[^"]*_id(\d+)\.html)"', profilo)))
    if not links:
        raise SystemExit('Nessun annuncio trovato nel profilo: la pagina potrebbe essere cambiata.')
    gia = known_ids()
    nuovi = [(p, i) for p, i in links if i not in gia]
    print(f'{len(links)} annunci nel profilo, {len(nuovi)} nuovi')
    n = 0
    for path, lid in nuovi:
        try:
            n += importa(path, lid)
        except Exception as ex:
            print('  errore su', path, ex)
        time.sleep(1)
    print(f'Importati {n} strumenti')


if __name__ == '__main__':
    main()
