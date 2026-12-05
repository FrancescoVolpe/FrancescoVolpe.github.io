# Movimento: hero "stampata" e micro-interazioni

Data: 2026-12-02 · Stato: approvato da Francesco ("Sì, vai con B")

## Perché

La versione prima del redesign era animata ma sembrava fatta in serie: ogni sezione saliva in dissolvenza, le card si sollevavano al passaggio del mouse, il logo ruotava. Il redesign Lovelace è elegante ma un po' piatto, perché la spec ammetteva solo cambi di colore. Serve una via di mezzo: il sito deve sembrare vivo senza tornare a quell'effetto.

## Obiettivi, non-obiettivi, anti-obiettivi

- **Obiettivo**: un solo momento d'identità all'apertura della home, legato al tema terminale, e movimenti piccoli che rispondono a quello che fa il visitatore.
- **Non-obiettivo**: animare le sezioni durante lo scroll e cambiare layout, colori o contenuti.
- **Anti-obiettivo**: tutto ciò che ricorda la versione vecchia, cioè comparse dal basso su ogni blocco, elementi che si sollevano, ombre, rotazioni e scale. Fallirebbe anche un'animazione che ritarda il nome o che continua a muoversi dopo pochi secondi.

## Vincoli

- WCAG 2.2 AA. Niente che lampeggi per più di 5 secondi (2.2.2). Con "riduci movimento" attivo niente si sposta: la scheda dell'hero compare subito e i cursori restano fermi.
- Il sito funziona senza JavaScript: l'apertura è solo CSS.
- Il nome e il ruolo (`h1` e `.hero__role`) non sono mai ritardati.
- `tools/check_site.py` vieta `@keyframes`, `gradient(` e `box-shadow`. Le eccezioni per `@keyframes` passano da `terminal.css` al nuovo `components/motion.css`.

## Approcci considerati

- **A. Comparsa sobria**: dissolvenze sulle righe durante lo scroll e linee che si disegnano. Scartato: è lo schema più comune, cioè proprio quello che rendeva anonima la versione vecchia.
- **B. Terminale + micro-interazioni**: scelto da Francesco.
- **C. Solo micro-interazioni**: scartato perché al primo sguardo resta piatto.

## Design (B)

**Apertura della home** (`.hero`, una volta a ogni caricamento, circa 0,7 s in tutto):
- un cursore a blocco (`.hero__cursor`, colore cursore Lovelace `#c574dd`, stesso stile del terminale in Contact) chiude la riga del ruolo. Lampeggia 5 volte e poi sparisce (con "riduci movimento" non c'è);
- le righe della scheda (`.hero__spec .spec__row`) si "stampano" una dopo l'altra con una tendina da sinistra a destra (`clip-path`, ~0,22 s ciascuna, sfalsate di ~60 ms, dopo ~150 ms dall'apertura). Le loro linee compaiono con loro;
- per ultima compare la riga dei link (`.hero__links`);
- tutto dentro `@media (prefers-reduced-motion: no-preference)`. Fill mode `backwards`, così a fine animazione non resta un `clip-path` che taglierebbe gli outline di focus.

**Micro-interazioni** (su tutto il sito, ~0,2 s, in `motion.css` salvo il menu):
- le frecce `→` avanzano di 3px e le `↗` vanno di 2px in su a destra quando il loro link è sotto il mouse o ha il focus. Si usa `position: relative` e non `transform`, perché gli span sono inline e `.ext` contiene uno spazio iniziale da conservare;
- nei link di navigazione (menu, footer, link dell'hero e dei contatti, "All work →") la sottolineatura cresce da sinistra (`::after` con `scaleX`). Prende il posto del cambio di sottolineatura di `.link-more`;
- sulle righe con un titolo-link (`.row`) compare a sinistra una barretta arancione di 2px (`.row__main::before`, `scaleY` dall'alto), solo quando il link del titolo è sotto il mouse o ha il focus: la barretta non promette un clic dove non c'è;
- nel menu mobile il pannello scende (opacità + 6px) e le tre barre dell'hamburger si trasformano in X con una transizione invece che di scatto.

**Da aggiornare insieme**: la frase sul movimento in `accessibility.html`, la sezione "Movimento" della spec del redesign, il commento `--transition-fast` in `variables.css`, l'allowlist di `check_site.py`, la versione cache (`?v=6` → `?v=7`, anche `EXPECTED_VERSION`).

## Lasciato a chi costruisce

Le durate e lo sfasamento esatti si regolano guardando il risultato nel browser, restando sotto ~0,8 s per l'apertura.

**Aggiornamento 2026-12-04**: su richiesta di Francesco l'apertura della home dura circa 1 s, come il terminale di Contact. Le righe si stampano sempre in 0,22 s, ma partono a 160 ms l'una dall'altra (150, 310, 470, 630 ms; i link a 790 ms). Dettagli nella spec dei progetti, 6.5.
