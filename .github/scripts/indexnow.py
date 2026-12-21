#!/usr/bin/env python3
"""Avvisa Bing (e gli altri motori IndexNow) delle pagine modificate negli ultimi giorni.
Legge la sitemap pubblicata e invia solo gli indirizzi con lastmod recente."""
import datetime, json, re, sys, time, urllib.request

C = json.load(open('config.json', encoding='utf-8'))
BASE = C['url'].rstrip('/')
KEY = C.get('indexnow_key')
GIORNI = int(sys.argv[1]) if len(sys.argv) > 1 else 2
if not KEY:
    sys.exit('indexnow_key mancante in config.json')


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode('utf-8')


# Aspetta che Netlify abbia pubblicato il file chiave (al massimo ~10 minuti)
for _ in range(20):
    try:
        if get(f'{BASE}/{KEY}.txt').strip() == KEY:
            break
    except Exception:
        pass
    time.sleep(30)
else:
    sys.exit('Il file chiave IndexNow non è ancora online')

limite = (datetime.date.today() - datetime.timedelta(days=GIORNI)).isoformat()
urls = [loc for loc, lm in re.findall(r'<loc>([^<]+)</loc>(?:<lastmod>([^<]+)</lastmod>)?', get(f'{BASE}/sitemap.xml'))
        if not lm or lm >= limite]
if not urls:
    print('Nessuna pagina modificata di recente')
    sys.exit()
body = json.dumps({'host': BASE.split('://')[1], 'key': KEY, 'keyLocation': f'{BASE}/{KEY}.txt', 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body,
                             headers={'Content-Type': 'application/json; charset=utf-8'})
with urllib.request.urlopen(req, timeout=30) as r:
    print(f'IndexNow: {r.status}, inviati {len(urls)} indirizzi')
    print('\n'.join(urls))
