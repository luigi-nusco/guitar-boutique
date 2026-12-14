# Guitar Boutique: come aggiornare e pubblicare il sito

## Prima di pubblicare
Apri `config.json` e completa:
- `url`: l'indirizzo del sito su Netlify (es. `https://guitarboutique.netlify.app`)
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
1. Vai su https://search.google.com/search-console e aggiungi il sito (tipo "Prefisso URL", con l'indirizzo Netlify).
2. Verifica la proprietà con il "tag HTML": manda a Claude il codice e lo aggiungiamo al sito.
3. In "Sitemap" inserisci `sitemap.xml` e invia.
4. Fai lo stesso su Bing Webmaster Tools (https://www.bing.com/webmasters), che può importare tutto da Search Console.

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
