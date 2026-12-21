# Guitar Boutique: come aggiornare e pubblicare il sito

## Prima di pubblicare
Apri `config.json` e completa:
- `url`: l'indirizzo del sito su Netlify (es. `https://guitarboutique.it`)
- `email`: l'indirizzo email completo

Poi rigenera il sito con `python3 build.py` (oppure chiedi a Claude di farlo).

## Pubblicare su Netlify
Carica la cartella `public/` su Netlify (Deploys > trascina la cartella).

## Richieste di informazioni (modulo su ogni strumento)
Ogni pagina strumento ha il pulsante "Chiedi informazioni" con un modulo.
Le richieste arrivano a Netlify, che può inoltrarle alla tua email:
1. Netlify > il tuo sito > Forms: abilita "Form detection" se richiesto, poi ripubblica.
2. Forms > Form notifications > Add notification > Email notification: inserisci la tua email.
Ogni richiesta ti arriva con nome, email, telefono e lo strumento scelto; rispondi direttamente alla mail del cliente.
(Il piano gratuito di Netlify include 100 richieste al mese.)

## Farsi trovare su Google
Il sito genera da solo `sitemap.xml` (con le foto di ogni strumento), `robots.txt`, titoli e descrizioni per ogni pagina e i dati strutturati per Google.
1. Vai su https://search.google.com/search-console e aggiungi la proprietà "Prefisso URL" con `https://guitarboutique.it`.
2. Scegli la verifica con "Tag HTML": copia solo il codice dentro `content="..."` e incollalo in `config.json` nel campo `google_verifica` (oppure mandalo a Claude). Dopo la pubblicazione premi "Verifica".
3. In Search Console > Sitemap scrivi `sitemap.xml` e premi Invia.
4. In "Controllo URL" incolla l'indirizzo della home e premi "Richiedi indicizzazione" (puoi farlo anche per qualche strumento importante).
5. Su Bing Webmaster Tools (https://www.bing.com/webmasters) scegli "Importa da Google Search Console": è il modo più rapido. In alternativa metti il codice di Bing nel campo `bing_verifica`.

Bing (e gli altri motori che usano IndexNow) viene avvisato in automatico: dopo ogni modifica al sito GitHub invia a Bing le pagine nuove o cambiate (GitHub > Actions > "Avvisa Bing delle pagine nuove"). Per reinviare tutte le pagine: Run workflow con "999".

Per più visite:
- Un dominio tuo (es. guitarboutique.it) è più facile da ricordare e da trovare; si collega a Netlify da Domain management.
- Metti il link al sito nel profilo di Mercatino Musicale, su Instagram/Facebook e nei gruppi di chitarristi.
- Crea una scheda Google Business Profile se ricevi su appuntamento.
- Descrizioni più ricche (anno, legni, pickup, storia dello strumento) aiutano Google a mostrare le pagine nelle ricerche.

## Nuovi strumenti da Mercatino Musicale (automatico)
Ogni notte GitHub controlla il tuo profilo Mercatino e aggiunge al sito gli annunci nuovi (foto, titolo, descrizione).
Gli strumenti già in vetrina non vengono mai tolti, anche quando l'annuncio scade o vendi.
Per importare subito senza aspettare la notte: GitHub > repository > Actions > "Importa annunci da Mercatino Musicale" > Run workflow.

## Aggiungere uno strumento a mano
Crea un file in `content/strumenti/` (copia uno esistente) e metti le foto in `img/`.
Campi: titolo, tipo (Elettrica, Semiacustica, Acustica, Amplificatore), marca, descrizione, foto, link_mercatino (facoltativo), ordine.
Per nascondere uno strumento venduto aggiungi `"nascosto": true`.

## Sicurezza
Il sito ha già le protezioni principali: intestazioni di sicurezza (in `netlify.toml`), pannello `/admin` con controllo d'integrità del programma Decap CMS e caratteri ospitati sul sito, senza Google Fonts.
- Se aggiorni la versione di Decap CMS in `admin/index.html`, aggiorna anche il codice `integrity`, altrimenti il pannello non si apre.
- Su GitHub, in Settings > Advanced Security, tieni attivi "Secret Protection" e "Push protection".
- Su GitHub, in Settings (del tuo profilo) > Emails, tieni attivo "Keep my email addresses private".
- Non mettere mai password o chiavi segrete nei file del repository: è pubblico.
