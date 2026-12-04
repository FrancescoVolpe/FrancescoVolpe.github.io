# Projects: far capire che è il portfolio di uno sviluppatore

Data: 2026-12-02 · Base: branch `motion` (usa `components/motion.css`) · Stato: approvato da Francesco, con i testi Context

> Fuori da `docs/`, quindi non viene pubblicato. Le altre spec: `2026-12-02-portfolio-redesign-design.md` (linguaggio visivo) e `2026-12-02-motion-design.md` (movimento).

## 1. Intento e perché

Il sito oggi si legge come un CV online o un elenco: tutto usa lo stesso componente `.row`, quindi uno stage, un lavoro da rider e un progetto pesano uguale. In Work i progetti vengono dopo le esperienze, il menu ricalca le sezioni di un CV e da nessuna parte si *vede* il lavoro. Francesco vuole che sia chiaro in pochi secondi che questo è **il portfolio di uno sviluppatore**: non un sito elenco, non un e-commerce, non il sito di un'azienda.

Pubblico (dalla spec del redesign): sviluppatori e recruiter. Da febbraio 2027 Francesco cerca lavoro come backend/AI developer, ma la disponibilità non compare sul sito.

## 2. Obiettivi, non-obiettivi, anti-obiettivi

**Obiettivi**
- I progetti diventano l'unità principale: una pagina Projects e card che si distinguono a colpo d'occhio dalle righe del CV.
- Ogni progetto mostra una **prova**: uno screenshot, un diagramma di come funziona, o entrambi. I repository sono privati, quindi il codice non si linka.
- L'animazione si estende a tutto il sito con una regola unica, senza tornare all'effetto "gaming" della versione vecchia.

**Non-obiettivi**
- Una pagina per ogni progetto (scelto da Francesco: tutto in Projects).
- Unire Work ed Education (scelto da Francesco: restano separate).
- Riscrivere i testi lunghi: lo fa Francesco. Questo lavoro sposta i testi esistenti e scrive solo le righe nuove brevi (sezione 7).
- Blog, filtri, tag cliccabili, galleria di immagini, lightbox.

**Anti-obiettivi** (se succede, il lavoro è fallito anche se "funziona")
- Card da template: angoli arrotondati, ombre, card che si sollevano o si ingrandiscono, tag a pillola, gradienti, immagini che zoomano al passaggio del mouse.
- Animazione su ogni blocco durante lo scroll. Durante lo scroll si animano solo i diagrammi, perché lì il movimento spiega un flusso.
- Fatti inventati: ruoli, risultati, numeri o affermazioni che non siano nel sito attuale, nel CV o nei siti live dei progetti.
- Contenuti nascosti se JavaScript non parte: senza JS, o con "riduci movimento", tutto è visibile subito.

## 3. Vincoli

Gli stessi della spec del redesign: sito statico scritto a mano in `docs/`, GitHub Pages senza build, menu e footer copiati in ogni pagina, nessuna richiesta a terze parti (quindi anche gli screenshot stanno sul sito), WCAG 2.2 AA, testi in inglese. `tools/check_site.py --redesign` deve passare. Versione cache da `?v=7` a `?v=8`.

## 4. Approcci considerati

| Decisione | Opzioni | Scelta |
|---|---|---|
| Dove vivono i dettagli dei progetti | A. una pagina per progetto · B. tutto in `projects.html` | **B**, scelta di Francesco: meno pagine da mantenere a mano, coerente con "una pagina per sezione" |
| Work ed Education | A. unite in Experience · B. separate | **B**, scelta di Francesco |
| Layout delle card espanse | A. media sopra · B. media a lato · A+B. dipende dal media | **A+B**, scelta di Francesco dopo il mockup: diagramma → sopra, screenshot → a lato |
| Come disegnare i diagrammi | SVG · ASCII in `<pre>` · lista `<ol>` disegnata con il CSS | **`<ol>` + CSS**: è una lista vera per i lettori di schermo, si adatta al telefono (orizzontale → verticale) e Francesco la modifica come testo. L'SVG va ridisegnato per il telefono, e l'ASCII non è responsive né accessibile |

Il mockup approvato è `.superpowers/brainstorm/59147-1796211669/content/projects-mockup.html` (locale, ignorato da git): vale come riferimento visivo, non come codice da copiare.

## 5. Struttura del sito

- **Menu** (tutte le pagine, 404 compresa): `home · projects · work · education · about · contact · github ↗`.
- **`projects.html`**: oggi è un redirect a `work.html` e diventa la pagina vera, con il `<head>` completo come le altre pagine: title "Projects | Francesco Volpe", description, canonical, Open Graph, e la voce nella sitemap. Struttura: `.page-head` (h1 "Projects" + lead) → sezione con etichetta **Built** / "end to end" (le tre card espanse) → sezione **Earlier** / "from my Physics studies".
- **`work.html`**: solo esperienze (stage, ripetizioni, rider). Le sezioni Projects e Physics si spostano in `projects.html`. L'intro diventa: "Professional experience, most recent first. What I built is on the Projects page." La riga dello stage resta con `id="plastic-jumper"` e chiude `.row__main` con un `p.link-more` "Case study →" verso `projects.html#plastic-jumper`.
- **Home**: hero → **Projects** (etichetta "Projects" / "built end to end", tre card compatte) → Education → About → Contact. La sezione Work esce dalla home: lo stage è già nella card di Plastic Jumper e nella riga Latest della hero.
- **Hero**: Latest → `projects.html#plastic-jumper`. Building → `projects.html#treenkin` (non più il sito esterno, che resta raggiungibile dalla card).
- **Altri link da aggiornare**: `about.html` (riga "Looking for experience or education?", aggiunge Projects), `llms.txt` (pagina Projects; Work diventa "experience"), `sitemap.xml`, `404.html`.

## 6. Componenti

### 6.1 Card progetto espansa (`.project`, in `projects.html`)

Si usa per i tre progetti costruiti da zero, nell'ordine Plastic Jumper, Treenkin, CORE. Ogni card è un `<article class="project" id="…">`.

- **Cornice**: bordo da 1px `--color-rule`, angoli vivi, sfondo `--color-bg`, nessuna ombra. Card staccate di ~2.5em.
- **Media** (`.project__media`): sfondo `--color-surface`.
  - **Layout A, `.project--top`** (il media principale è un diagramma, quindi Plastic Jumper): il media sta sopra, a tutta larghezza, separato da una linea.
  - **Layout B, `.project--side`** (il media principale è uno screenshot, quindi Treenkin e CORE): due colonne, testo a sinistra e screenshot a destra (~1fr / 0.95fr), separate da una linea verticale. Lo screenshot è in 16:10, allineato in alto, con un bordo da 1px. Se c'è anche un diagramma (Treenkin), va sotto a tutta larghezza (`.project__flow-below`).
  - Sotto 860px tutto va in colonna: media, testo, diagramma.
- **Corpo** (`.project__body`): due colonne, come le righe.
  - A sinistra: titolo (`h2.project__title`, ~1.5rem), sottotitolo (`.project__sub`, `--color-text-2`), poi le etichette mono in accento **Context** e **What I built** (`h3.project__label`, aspetto da `.sec__label h2`), con un paragrafo e un elenco puntato a trattino (riusa `.row__bullets`).
  - A destra (~17em): una `.spec` compatta (etichetta sopra il valore) con **When**, **Role**, **Stack**, **Code** ("private"). Sotto, i link (`.project__links`, mono, accento): `live ↗` dove esiste un sito.
  - Nel layout B la spec va sotto il testo, su due colonne.
- **Niente hover** sulle card espanse: non sono link.

### 6.2 Card compatta (`.project--compact`, in home)

- Tre card affiancate (`.projects-grid`, 3 colonne, gap ~1.25em). Sotto 860px vanno in colonna.
- **Media in 16:10**: lo screenshot per Treenkin e CORE. Per Plastic Jumper un mini-schema testuale in mono su `--color-surface` (`aria-hidden`, perché le stesse informazioni stanno nel testo della card).
- **Corpo**: titolo con link e `→` verso `projects.html#id`, una riga di descrizione (quelle attuali della home), una riga mono `--color-text-3` con committente/date e stack.
- **Tutta la card è cliccabile**: il link del titolo si allarga con `::before { inset: 0 }`. Un solo link per card, nessun link annidato.
- **Hover e focus** (`:hover`, `:focus-within`): il bordo diventa `--color-accent` e la `→` avanza (regola già in `motion.css`). Niente sollevamento, ombre o zoom.
- Sotto le card: "All projects →" verso `projects.html`.

### 6.3 Diagramma di flusso (`.flow`)

```html
<figure class="flow-wrap">
  <ol class="flow" aria-label="How the internal knowledge system works">
    <li class="flow__step"><span class="flow__n">01</span><span class="flow__label">Sources</span><span class="flow__meta">Discord · WhatsApp Business · Gmail · CRM</span></li>
    …
  </ol>
  <figcaption>…</figcaption>
</figure>
```

- **Desktop**: una riga di riquadri uguali (bordo 1px, sfondo `--color-bg`) con una `→` in accento tra uno e l'altro. Il numero è mono in accento, l'etichetta in sans 600, i metadati mono `--color-text-3`.
- **Sotto 860px**: in colonna, con una `↓`.
- **Zona** (`.flow__step--zone`): bordo tratteggiato `--color-text-3` per i passaggi dentro un confine. La didascalia lo spiega con un trattino tratteggiato davanti.
- **Plastic Jumper**: 01 Sources (Discord · WhatsApp Business · Gmail · CRM) → 02 Connectors (Python, one per source) → 03 Normalize & index (deterministic → Markdown / YAML) → 04 Local LLM (summarize · retrieve · llama.cpp) → 05 Answer (staff ask in natural language). La zona copre 02–04, con la didascalia "runs on-premise, in rootless Podman containers: data never leaves the company".
- **Treenkin**: 01 Request (web app → FastAPI) → 02 Task analysis (LLM · OpenAI) → 03 Planning (LLM) → 04 Refinement (contextual · LLM). Didascalia: "REST API in FastAPI · SQLAlchemy · PostgreSQL for auth, sessions and data". I metadati vengono dai fatti del CV: non si dice quale passaggio usa il database, perché non lo sappiamo. Se Francesco vuole rifinire 03 e 04, li sistema lui.
- **CORE**: nessun diagramma, basta lo screenshot.

### 6.4 Progetti di Fisica

In `projects.html`, sezione **Earlier** con sotto-etichetta "from my Physics studies": le tre righe attuali (`.rows`) spostate da `work.html` così come sono, compreso il paragrafo introduttivo e "more on GitHub ↗". La differenza di peso rispetto alle card è voluta.

## 6.5 Movimento (estende la spec del movimento)

Regola: **ogni pagina si apre stampando il suo primo blocco, una volta; durante lo scroll si stampano solo i diagrammi.** Tutto dentro `@media (prefers-reduced-motion: no-preference)`, con lo stesso keyframe `print-line`, fill `backwards`, durate ~0,22–0,25 s e sfasamento ~60 ms per le righe e ~180 ms per i passaggi dei diagrammi. Ogni apertura sta sotto ~0,8 s.

**Aggiornamento 2026-12-04** (scelta di Francesco): ogni apertura e ogni diagramma durano **circa 1 s**, come il terminale di Contact. La velocità di una riga resta quella (0,22 s, 0,25 s per i passaggi dei diagrammi). Cambia lo sfasamento: si parte a 150 ms (200 ms per i diagrammi) e l'ultima riga parte a 790 ms (760 ms per i diagrammi), così tutto finisce a ~1,01 s. Hero 160 ms (5 righe), prime righe 213 ms (4), Contact 80 ms (9), diagrammi 140 ms (5 passi) o 187 ms (4 passi, con `:nth-last-child`). In Projects la card si stampa in 0,22 s e il suo diagramma chiude l'apertura a ~1 s.

- **Home**: come oggi (scheda della hero).
- **Work, Education, About**: le prime righe (fino a 4) della prima sezione dopo `.page-head`, siano `.row` o `.spec__row`, appena caricata la pagina.
- **Projects**: si stampa solo la prima card (`.project:first-child`) come blocco unico. Il suo diagramma, visibile già all'apertura, si stampa subito dopo grazie alla regola dei diagrammi. Le card più in basso non si animano.
- **Contact**: le righe del terminale (`.terminal__line`, `.terminal__output`) si stampano in ordine, come se i comandi girassero davvero. Il cursore finale resta com'è.
- **Diagrammi**: i passaggi si stampano uno dopo l'altro quando il diagramma entra per il ~40% nello schermo, una volta sola (IntersectionObserver in `main.js`). **Sicurezza**: il CSS nasconde i passaggi solo sotto una classe che `main.js` mette su `<html>` (`flow-ready`) *prima* di osservare. Se il JS non parte, o manca IntersectionObserver, i diagrammi restano visibili. In stampa sono sempre visibili.
- **Card compatte**: hover/focus come in 6.2.

## 6.6 Screenshot

- Si catturano dai siti live con Chrome headless a 1280×800 con fattore 2 (`google-chrome --headless=new --hide-scrollbars --window-size=1280,800 --force-device-scale-factor=2 --screenshot=…`). Poi si convertono in WebP 1600px di larghezza, qualità ~80, con Pillow.
- File: `docs/images/projects/treenkin.webp` e `docs/images/projects/core.webp`.
- In HTML: `width`/`height` reali, `loading="lazy"` (non sulla prima card di Projects), `decoding="async"`, alt descrittivo (per esempio "Treenkin home page: “Inizia a studiare, un passo alla volta”").
- Francesco può sostituire quello di Treenkin con una schermata dell'app dopo il login, a parità di nome file e proporzioni.

**Aggiornamento 2026-12-04** (la colonna dello screenshot era molto più bassa del testo, quindi restava tanto spazio vuoto):
- Le immagini 16:10 sopra restano solo per le card compatte della home. In Projects ogni media sta in un `figure.project__shot` con le sue proporzioni (niente ritaglio), un bordo da 1px e una didascalia mono. La colonna è un flex verticale centrato: il margine sopra e sotto è uguale.
- **Treenkin**: due screenshot forniti da Francesco, uno sotto l'altro: `treenkin-home.webp` (1311×644, "Home page") e `treenkin-session.webp` (1233×717, "A study session: one step at a time").
- **CORE**: la registrazione dello schermo di Francesco, `core.webm` (VP9, 1200×992, 9,4 s, ~0,9 MB, tagliata ai lati e senza audio) con `core-poster.webp` (primo fotogramma). Ricodificata con GStreamer (`vp9enc`), perché ffmpeg non c'è. Niente MP4: dove WebM non va, resta il poster.
- Il video parte da solo una volta, quando è visibile al 60% (`main.js`), e si ferma sull'ultimo fotogramma, senza `loop`. Il pulsante `[ pause ]` / `[ play ]` / `[ replay ]` nella didascalia lo ferma (WCAG 2.2.2: dura più di 5 s). Con "riduci movimento" non parte da solo. Senza JS restano i controlli nativi. `check_site.py` controlla questi attributi.

## 6.7 Checker, metadati, pulizia

- `check_site.py`: `NAV_HREFS` e `NAV_PAGES` con `projects.html` dopo `index.html`; `EXPECTED_VERSION = "8"`. Nuovi controlli: ogni `img` dentro `.project__media` ha `alt`, `width` e `height`; ogni `ol.flow` ha `aria-label`; `projects.html` non è più un redirect (niente `http-equiv="refresh"`). I controlli `motion` esistenti valgono anche per le nuove animazioni.
- `accessibility.html`: la frase sul movimento cita l'apertura delle pagine, i diagrammi e il terminale.
- `llms.txt`, `sitemap.xml`, `404.html` aggiornati.
- Le classi `card*` restano vietate: il componente si chiama `project`.

## 7. Testi

- **Spostati così come sono**: i punti di "What I built" (da `work.html`), le righe brevi delle card compatte (dalla home attuale) e i progetti di Fisica.
- **Nuovi e brevi, da confermare** (parafrasi dei fatti esistenti, nessun fatto nuovo):
  - Plastic Jumper, Context: "Company knowledge was spread across chats, emails and CRM records. Staff needed to ask questions about it in plain language, without any data leaving the company."
  - Treenkin, Context: "A study companion that breaks the work down into one small action at a time." (dal claim di treenkin.com).
  - CORE: niente Context; il sottotitolo basta.
  - Intro di Projects: "Three things I built end to end: the problem, how it works and what I used. Below, earlier projects from my Physics studies."
- **Role** (confermato da Francesco): Plastic Jumper "Programming intern"; Treenkin "Founder: idea and development" (Francesco l'ha ideato, lo sviluppa ed è il fondatore); CORE "Commissioned work" (un sito su commissione per il bar di un amico: l'amicizia non va scritta sul sito).
- **Code**: "private" per tutti e tre.

## 8. Scelte fatte da me (da controllare)

1. Work esce dalla home.
2. La riga Building della hero porta al case study, non a treenkin.com.
3. Diagrammi come `<ol>` + CSS.
4. Animazione d'apertura sulle prime 4 righe della prima sezione di ogni pagina.
5. Context di CORE omesso (i ruoli invece li ha dati Francesco, vedi sezione 7).
6. Screenshot WebP a 1600px.
7. Mini-schema testuale al posto dello screenshot nella card compatta di Plastic Jumper.
8. In Projects si anima all'apertura solo la prima card; le altre compaiono già pronte.
9. Diagramma di Treenkin senza il database dentro un passaggio: PostgreSQL va nella didascalia, perché non sappiamo quale passaggio lo usa.
10. Etichette delle sezioni: "Projects / built end to end" in home, "Built / end to end" e "Earlier / from my Physics studies" in Projects.

## 9. Lasciato a chi costruisce

Spaziature fini, durate esatte entro i limiti della 6.5, testo degli alt, ordine delle classi nei file CSS (nuovo file `components/projects.css` per `.project` e `.flow`, importato prima di `motion.css`).
