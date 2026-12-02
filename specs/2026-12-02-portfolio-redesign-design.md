# Redesign del portfolio: stile "scheda tecnica", palette Lovelace

Data: 2026-12-02 · Sito: francescovolpe.com (GitHub Pages, cartella `docs/`)

> Questo file sta in `specs/`, fuori da `docs/`, così non viene pubblicato sul sito.

## 1. Intento e perché

Oggi il portfolio sembra fatto da un'AI con le impostazioni di default: sfondo blu notte con aloni arancioni, piccole etichette maiuscole sopra ogni titolo, bottoni a pillola con la freccia, griglie di card piene di tag, il box "Let's build something together" e animazioni di comparsa ovunque. Francesco vuole un sito **minimal**, che non sembri un template, e soprattutto una **hero che in pochi secondi colpisca sia un dev sia un recruiter**.

Contesto che guida le scelte: lo stage a Plastic Jumper è finito (11/2026), il corso IFTS finisce a 02/2027 e **da febbraio 2027 cerca lavoro** come backend/AI developer. La disponibilità però **non compare sul sito**: è una scelta di Francesco. Francesco usa il tema **Lovelace** nel terminale (iTerm2 su Mac, Ghostty su Linux), e il sito ne riprende la palette. I testi del sito vengono da un CV compatto: Francesco li allungherà lui più avanti, quindi il design deve reggere paragrafi più lunghi senza cambiare.

## 2. Obiettivi, non-obiettivi, anti-obiettivi

**Obiettivi**
- Un linguaggio visivo unico e sobrio ("scheda tecnica"), uguale su tutte le pagine.
- Una hero che nella prima schermata dica: chi è, ruolo, ultimo lavoro, cosa sta costruendo, stack, formazione e città.
- Colori presi dalla palette Lovelace, così il sito "sembra" il terminale di Francesco.
- In home solo descrizioni brevi; gli approfondimenti stanno in pagine dedicate per sezione.
- Un layout che regga testi più lunghi di quelli attuali.

**Non-obiettivi** (fuori da questo lavoro)
- Riscrivere o allungare i testi delle pagine interne: lo farà Francesco. Gli unici testi nuovi sono quelli della hero e le righe brevi della home (sezione 7), presi dai fatti del CV.
- Strumenti di build, generatori di siti statici, tema chiaro, blog, download del CV in PDF, analytics.

**Anti-obiettivi** (se succede, il lavoro è fallito anche se "funziona")
- Qualsiasi sfumatura, alone, ombra, card con angoli arrotondati, tag a pillola, etichetta sopra ogni titolo, animazione d'ingresso, emoji. Il terminale finto è ammesso **solo** nella pagina Contact (vedi 7.5), non usato come decorazione altrove.
- Inventare fatti: niente numeri, risultati o affermazioni che non siano nel CV o nel sito attuale.
- Richieste a terze parti mentre si naviga (font, CDN, script esterni): il sito promette nella privacy notice di non farne.
- Peggiorare l'accessibilità attuale (WCAG 2.2 AA, tastiera, reduced motion).

## 3. Vincoli

- Sito statico in `docs/`, pubblicato da GitHub Pages, **senza build**: HTML, CSS e un `main.js` scritti a mano. Barra di navigazione e footer sono copiati in ogni pagina.
- Font **ospitati sul sito stesso** (GDPR, vedi `privacy.html`).
- Il form di contatto resta su Formspree (`https://formspree.io/f/xaqploan`), come descritto nella privacy notice.
- Cache busting: ogni CSS/JS ha `?v=N`. Si passa da `v=5` a `v=6` ovunque: nel `<head>` di ogni pagina e negli `@import` di `css/style.css`.
- Il sito è solo in inglese; i testi restano in inglese.

## 4. Approcci considerati

| | Approccio | Pro | Contro |
|---|---|---|---|
| **A (scelto)** | Tenere l'organizzazione dei CSS (`base/ layout/ components/ pages/` + `style.css` con gli `@import`) e riscriverne da zero i contenuti | Rispetta la divisione in file scelta da Francesco per la manutenibilità; l'aspetto da template sta nei contenuti, non nella struttura | Gli `@import` restano a catena (impatto trascurabile su un sito così piccolo) |
| B | Un unico `style.css` nuovo | Più semplice, una sola richiesta | Perde la divisione in file voluta da Francesco |
| C (scartato) | Generatore di siti statici (Eleventy/Astro) per non duplicare barra e footer | Niente copie a mano | Serve una build e un deploy diverso: va oltre "solo la parte UI" |

Francesco ha scelto **A**.

## 5. Decisioni prese da Francesco

- Direzione visiva **B "scheda tecnica"** (scelta tra editoriale chiaro, scheda tecnica scura e "prima le prove"): fondo scuro uniforme, nome grande, scheda chiave/valore in monospace.
- Testi della hero riscritti, **solo con dati reali**.
- **Nessuna riga STATUS** nella hero e nessuna menzione della disponibilità sul sito.
- Il resto del sito nello stesso linguaggio (approvato sul mockup della home e della pagina About).
- **Home con descrizioni brevi, approfondimenti in pagine dedicate per sezione** (una pagina per sezione, non una per ogni lavoro).
- **Il terminale dei contatti resta**, ridisegnato nello stile nuovo (sezione 7.5).
- **Palette Lovelace** (https://terminalthemes.com/themes/lovelace) per tutto il sito.

I mockup approvati sono in `.superpowers/brainstorm/*/content/` (`hero-b-v2.html`, `site-b.html`, `lovelace.html`; quest'ultimo vale per colori e terminale). Sono file locali, ignorati da git: servono come riferimento visivo, non come codice da copiare.

## 6. Linguaggio visivo

### Colori (token in `css/base/variables.css`)

Palette **Lovelace**. Fonte: terminalthemes.com; i nomi ANSI sono quelli standard 0–15. Tutti i colori del testo sono stati verificati per almeno 4.5:1 sullo sfondo su cui vengono usati.

| Token | Valore | Origine Lovelace | Uso | Contrasto |
|---|---|---|---|---|
| `--color-bg` | `#1d1f28` | background | sfondo di tutto il sito, header e barra del terminale compresi | — |
| `--color-surface` | `#282a36` | ANSI 0 black | sfondo della finestra del terminale (solo lì) | — |
| `--color-text` | `#fdfdfd` | foreground | titoli, testo principale | ~16:1 su bg |
| `--color-text-2` | `#bebec1` | ANSI 15 bright white | testo secondario, lead, paragrafi lunghi, output del terminale | ~8.9:1 su bg, ~7.7:1 su surface |
| `--color-text-3` | `#8a8ca0` | derivato (tra ANSI 8 e ANSI 15) | metadati, date, nav non attiva, footer, titolo della barra del terminale | ~4.9:1 su bg. **Non usarlo su surface** (4.3:1) |
| `--color-rule` | `#363949` | derivato da ANSI 0/8 | linee di separazione (decorative, non testo) | — |
| `--color-accent` | `#ff8037` | ANSI 11 bright yellow (è un arancione, vicino al colore della volpe) | etichette della scheda e delle sezioni, frecce dei link, focus, bordo degli input al focus | ~6.6:1 su bg |
| `--color-error` | `#ff4971` | ANSI 9 bright red | errori del form | ~5.0:1 su bg |
| `--color-success` | `#5adecd` | ANSI 2 green | conferme (form, "copied") | ~9:1 su bg |

Colori in più **solo dentro il terminale** (sezione 7.5), tutti sopra 4.5:1 su `--color-surface`:
- `#5adecd` (green): `user@host` del prompt;
- `#8897f4` (blue): il percorso `:~` e le "cartelle" di `ls`;
- `#f2a272` (yellow): le opzioni `--email` e `--current`;
- `#79e6f3` (cyan): il link email;
- `#c574dd` (magenta, il colore del cursore di Lovelace): il cursore a blocco;
- `#f37f97`, `#f2a272` e `#5adecd`: i tre pallini della barra.

**Accento**: Francesco ha scelto l'**arancione `#ff8037`** (scartato il lilla `#c574dd`). È quasi il colore della volpe, quindi logo e sito restano coerenti; il lilla resta solo per il cursore del terminale.

Regole:
- **nessun** testo più scuro di `--color-text-3`;
- niente `border-radius` (tranne i pallini del terminale), `box-shadow` o `gradient`, da nessuna parte;
- `meta theme-color` = `#1d1f28`; resta `color-scheme: dark`.

La pagina Lovelace segnala che la palette "non passa AA", ma la coppia che non passa è ANSI 0 su background, che qui non si usa mai per il testo.

### Tipografia

- **IBM Plex Sans** (testo, titoli) e **IBM Plex Mono** (etichette, metadati, nav, stack, date), entrambi sotto licenza OFL e ospitati in `docs/fonts/` in formato woff2 con il solo set latino. Pesi necessari: Sans 400, 600 e 700; Mono 400. Si tolgono Montserrat e il suo `@font-face`; `OFL-LICENSE.txt` va aggiornato con il copyright di IBM Plex. Va fatto il preload del Sans 400 e del 700 (quello del nome nella hero).
- Scala:
  - nome nella hero: `clamp(3.2rem, 8.5vw, 6.4rem)`, peso 700, `letter-spacing: -0.045em`, `line-height: 0.92`;
  - h1 delle pagine interne: `clamp(2.2rem, 5vw, 3.6rem)`, peso 700, `letter-spacing: -0.03em`;
  - titoli delle righe (h3): 1.2–1.3rem, peso 600;
  - testo: 1rem, interlinea 1.55;
  - mono: 0.8–0.88rem;
  - etichette: mono maiuscolo, `letter-spacing: 0.04em`, in accento.

### Spazi e griglia

- Contenitore fluido (opzione B scelta da Francesco dopo il confronto a 1920px): `--container: 1680px`, `--gutter: clamp(16px, 6vw, 120px)`. Sopra i 1280px il testo cresce appena: `html { font-size: clamp(16px, 0.15vw + 14.1px, 17px) }` (16px a 1280, 17px da ~1920). Una prima versione arrivava a 19px e sembrava "per ipovedenti": lo spazio largo si riempie con righe più lunghe (paragrafi fino a 48em, lead fino a 44em), non con caratteri più grandi. Titoli delle righe e sottotitolo della hero a 1.15rem, testo dell'About a 1rem.
- Su mobile più respiro verticale: 56px tra le sezioni, ~1.9em tra le righe.
- **Griglia di sezione**, uguale su ogni pagina:
  - colonna etichetta da ~14em + colonna contenuto, `gap` ~2em;
  - ogni sezione è separata dalla precedente da una linea `1px solid var(--color-rule)`, con padding verticale ~4.5em;
  - nella colonna etichetta c'è l'`h2` della sezione (mono, maiuscolo, accento, per esempio "WORK") con sotto, opzionale, una riga mono in `--color-text-3` (per esempio "selected").
- Sotto 860px (il breakpoint attuale) la griglia diventa una colonna sola, con l'etichetta sopra il contenuto.

### Movimento

> Aggiornato il 2026-12-02: il movimento ora segue `specs/2026-12-02-motion-design.md` (hero "stampata" e micro-interazioni). I punti sotto restano come storia della prima versione.

- Nessuna animazione d'ingresso. Si tolgono i keyframe `fade-up` e `logo-in`, la classe `.reveal`, `data-stagger`, `.hover-lift` e il relativo codice in `main.js`.
- L'unica animazione rimasta è il cursore del terminale (keyframe `blink`, spostato in `terminal.css`), che lampeggia 5 volte e poi si ferma, come oggi (WCAG 2.2.2).
- Le uniche transizioni sono i cambi di colore all'hover (~150ms). Resta il blocco `prefers-reduced-motion` in `global.css`.

### Componenti (nuovi o riscritti)

| Componente | Descrizione |
|---|---|
| Header | Sticky, sfondo `--color-bg` pieno, linea in basso sempre visibile (niente ombra allo scroll: il codice JS dell'ombra va tolto). A sinistra il logo della volpe (~22px) e "Francesco Volpe" in mono, con le iniziali maiuscole; a destra la nav in mono minuscolo: `home · work · education · about · contact · github ↗` (Home aggiunta su richiesta di Francesco, anche se logo e nome portano già alla home). La pagina corrente usa `--color-text` + `aria-current="page"`, le altre `--color-text-3`. Il menu mobile tiene la logica JS attuale (toggle, Esc, click fuori), con il pannello restilizzato a righe separate da linee. |
| Scheda chiave/valore (`.spec`) | `<dl>` con un `<div>` per riga: `dt` in accento a sinistra (~7.5em), `dd` a destra, metadati in `--color-text-3`, linee tra le righe. Su mobile l'etichetta va sopra il valore. Si usa nella hero e nelle liste di skill e lingue. |
| Lista di righe (`.rows`) | Ogni voce ha a sinistra titolo (h3, con un link se esiste una pagina o un sito), sottotitolo e corpo (paragrafo e/o elenco puntato con trattino), e a destra una colonna mono (~15em) con date, luogo e stack. Linee tra le voci. Su mobile la colonna mono diventa una riga di metadati sopra il titolo. Si usa per lavori, formazione, progetti di Fisica e certificati. |
| Link | Testo in `--color-text` o `--color-text-2`, senza sottolineatura di base. La freccia (`→` interno, `↗` esterno) è in accento. All'hover il testo diventa accento e compare la sottolineatura. I link esterni tengono `target="_blank" rel="noopener noreferrer"` e lo span nascosto " (opens in a new tab)". |
| Bottone | Uno solo, per l'invio del form e il "copy": bordo `1px` `--color-text-2`, sfondo trasparente, mono; all'hover sfondo `--color-text` e testo `--color-bg`. Niente pillole, niente bottone "ghost". |
| Footer | Una riga mono in `--color-text-3`: `© 2026 Francesco Volpe` a sinistra; a destra `github ↗ · linkedin ↗ · x ↗ · privacy · accessibility`. Al posto delle icone PNG dei social ci sono link di testo. |
| Focus | `:focus-visible` con outline `2px solid var(--color-accent)`, offset 3px. Restano lo skip link e `.visually-hidden`. |
| Terminale (`.terminal`) | Solo nella pagina Contact. Finestra con sfondo `--color-surface`, bordo `1px` `--color-rule`, niente raggio né ombra. Barra in alto con sfondo `--color-bg` e linea sotto, tre pallini Lovelace e titolo `fox43@portfolio: ~` in `--color-text-3`. Corpo in IBM Plex Mono con i colori ANSI della sezione 6. Larghezza massima ~44em. |

## 7. Struttura delle pagine e contenuti

```
index.html      hero · work (breve) · education (breve) · about (breve) · contact
work.html       NUOVA – esperienza + progetti, testi lunghi
education.html  NUOVA – formazione, certificati, lingue
about.html      CAMBIA – da "Experience & education" a storia personale + foto + skill complete
contact.html    restyle – il terminale resta, ridisegnato
privacy.html, accessibility.html   restyle, testi aggiornati dove citano cose rimosse
projects.html   diventa una pagina di rinvio a work.html
```

### 7.1 Home (`index.html`)

**Hero**: due colonne su desktop (1.05fr / 1fr, `gap` ~5em), alta circa uno schermo (`min-height: min(720px, 100svh - header)`); su mobile è una colonna sola, ad altezza naturale.

- `h1`: "Francesco Volpe" (va a capo tra nome e cognome su desktop).
- Ruolo: "**Backend & AI developer.** Python services, REST APIs and LLM pipelines, in the cloud or fully local." ("cloud" = OpenAI API in Treenkin; "local" = llama.cpp a Plastic Jumper.)
- Scheda `.spec`:

| dt | dd | link |
|---|---|---|
| LATEST | On-prem LLM knowledge system → / *Plastic Jumper · internship · 10–11/2026* | `work.html#plastic-jumper` |
| BUILDING | Treenkin, AI-powered study app ↗ / *treenkin.com · since 04/2026* | `https://treenkin.com/` (nuova scheda) |
| STACK | Python · FastAPI · PostgreSQL · SQLAlchemy · llama.cpp · OpenAI API · Docker · Podman | — |
| TRAINING | IFTS Backend & AI Developer · 800 h → / *04/2026 – 02/2027* | `education.html#ifts` |
| BASED IN | Ferrara, Italy · *Italian · English C1* | — |

- Sotto la hero, una riga mono di link: `github ↗ · linkedin ↗ · email` (mailto).

**WORK** (etichetta "WORK", sotto "selected"): tre righe brevi, ognuna con il titolo che porta all'àncora in `work.html`, una riga di descrizione e la colonna mono con date e stack. In fondo, "all work →".

| Titolo | Riga breve | Date | Stack |
|---|---|---|---|
| Internal knowledge system · Plastic Jumper | Natural-language search over company chats, emails and CRM records, answered by a local LLM. | 10/2026 – 11/2026 | Python · llama.cpp · Podman |
| Treenkin | AI-powered study web app: FastAPI backend and an LLM pipeline for task planning. | 04/2026 – now | FastAPI · PostgreSQL · OpenAI API |
| CORE | Showcase website for a bar in Cento (FE), delivered end to end. | 07/2026 – 08/2026 | Sanity · Cloudflare |

**EDUCATION**: due righe brevi con il link "education →".
- IFTS Backend & AI Developer · Futura: 800-hour program, 04/2026 – 02/2027.
- Physics BSc studies · University of Ferrara: 108 ECTS, 09/2017 – present.

**ABOUT**: foto quadrata (`images/profile_picture.jpg`, senza cerchio né anello) da ~11em, accanto a un testo breve preso da quello attuale: "I'm Francesco, class '98, from Ferrara. I've always loved whatever has some complexity in itself: Math, Physics and coding. Today I'm focused on backend development and AI integration." Sotto, "more about me →" che porta ad `about.html`.

**CONTACT** (solo l'etichetta, senza sotto-etichetta):
- l'indirizzo email grande (~2.6rem, peso 600) come link mailto, con accanto il bottone "copy" (riusa `data-copy` e la logica già presente in `main.js`, compreso lo stato `aria-live`);
- sotto, una riga mono: `linkedin ↗ · github ↗ · x ↗ · message form →` (l'ultimo porta a `contact.html#contact-form`).

Si tolgono dalla home: la sezione Skills con le card, il box CTA, il logo grande nella hero e l'etichetta "Hi, I'm".

### 7.2 Work (`work.html`, nuova)

Titolo della pagina: "Work". Lead: "Experience and projects, from an on-premise LLM system to websites for local businesses, plus a few projects from my Physics studies." Sezioni con la griglia standard e lista `.rows`:

1. **EXPERIENCE**
   - `#plastic-jumper`: Programming Internship · Plastic Jumper. Testo e quattro punti presi **identici** da `about.html`; colonna mono: 10/2026 – 11/2026 · Ferrara, Italy · Python · Local LLMs · llama.cpp · Podman.
   - Private Math Tutor · Self-employed e Pizza Rider & Services · Europizza2: testi presi da `about.html`, in forma più compatta (stessa lista, senza elenco puntato).
2. **PROJECTS**
   - `#treenkin` e `#core`: testi, punti e stack presi da `projects.html`; il titolo apre il sito in una nuova scheda.
3. **PHYSICS** (sotto: "from my studies"): i tre repository (Primordial Nucleosynthesis, Experimental Astrophysics Notes, C Lessons) come righe compatte, con testi presi da `projects.html`. Il titolo apre GitHub; gli argomenti vanno nella colonna mono. **Le immagini di anteprima si tolgono.** In fondo, "more on GitHub ↗".

### 7.3 Education (`education.html`, nuova)

Titolo: "Education". Lead preso da quello attuale di `about.html`, adattato ("…my education, certificates and the languages I speak.").
1. **EDUCATION**: `#ifts` (IFTS course · Futura), `#physics` (con il `<details>` "Main subjects" esistente, restilizzato in modo sobrio) e il liceo. Testi presi identici da `about.html`.
2. **CERTIFICATES**: Workplace Health and Safety Training, come riga.
3. **LANGUAGES**: `.spec` con Italian → Native ed English → Fluent · C1. **Si tolgono le barre di livello.**

### 7.4 About (`about.html`, cambia contenuto)

Titolo: "About". Foto più grande (~18em, quadrata), accanto ai due paragrafi completi che oggi stanno nella home ("I'm Francesco, class '98…" e "I'm passionate about AI…").
1. **SKILLS**: `.spec` con le quattro categorie e le liste attuali (AI & Automations, Backend & Data, Programming, DevOps & Tools).
2. Una riga finale: "Looking for experience or education? → work · education".

Il vecchio URL `about.html` portava a esperienza e formazione: la riga finale serve a chi arriva da link vecchi.

### 7.5 Contact (`contact.html`)

Titolo: "Contact". Lead: "Write me an email, find me on social media or send me a message with the form."
1. **CHANNELS** (sotto: "the terminal way"): **il terminale resta**, con lo stesso contenuto di oggi e lo stile del componente Terminale (sezione 6):
   - prompt: `fox43@portfolio` in green, `:~` in blue, `$` in `--color-text`. Il prompt resta `aria-hidden` come oggi;
   - `whoami` → "Francesco Volpe, Backend & AI Developer" (output in `--color-text-2`);
   - `contact --email` (opzione in yellow) → l'email come link mailto in cyan sottolineato, con il bottone "copy" e lo stato `aria-live` di oggi;
   - `location --current` → "Ferrara, Italy";
   - `ls ./social_links` → `linkedin/  github/  x/` in fila, come cartelle in blue: sono link di testo, ciascuno con lo span nascosto " (opens in a new tab)". **Le icone PNG si tolgono.**
   - ultima riga: il prompt con il cursore a blocco in magenta, che lampeggia 5 volte e si ferma.

   L'`h2` "Contact details", nascosto a video, resta per gli screen reader. Su mobile il terminale occupa tutta la larghezza e le righe lunghe vanno a capo (`overflow-wrap: anywhere`).
2. **MESSAGE** (`id="contact-form"` sulla sezione o sul form): il form attuale con la stessa logica, gli stessi campi, il campo honeypot e la checkbox della privacy, restilizzato. Label in mono piccolo; input e textarea con bordo `1px` `--color-rule`, nessun raggio, sfondo trasparente, bordo in accento al focus. Gli errori restano in `--color-error` sotto il campo; il bottone di invio è quello unico della sezione 6.

### 7.6 Pagine legali

`privacy.html` e `accessibility.html`: intestazione della pagina + prosa con larghezza massima ~68ch, titoli h2 nello stile delle etichette delle sezioni o come h2 semplici (a scelta di chi costruisce). Testi invariati tranne:
- `accessibility.html` riga 93: l'unica animazione rimasta è il cursore del terminale. Diventa per esempio "The only animation is the terminal cursor on the contact page: it stops blinking after a few seconds and is turned off when "reduce motion" is enabled. Hover effects are limited to colour changes."
- I commenti nel `<head>` che citano Montserrat vanno aggiornati.

### 7.7 Rinvio `projects.html` → `work.html`

`projects.html` diventa una pagina minima con:
- `<meta http-equiv="refresh" content="0; url=work.html">`;
- `<link rel="canonical" href="https://francescovolpe.com/work.html">`;
- `<meta name="robots" content="noindex">`;
- un link visibile "This page moved to Work".

Tutti i link interni a `projects.html` vanno aggiornati a `work.html`.

### 7.8 Metadati

Ogni pagina nuova o cambiata ha `<title>`, `description`, `canonical` e Open Graph coerenti con il suo contenuto (stesso schema delle pagine attuali). La disponibilità non va citata in nessun metadato. In `images/favicon_logo/site.webmanifest` i colori del tema e dello sfondo passano a `#1d1f28`.

### 7.9 Dettagli di comportamento

- I link della nav portano sempre alle pagine (`work.html`, `education.html`…), anche dalla home, non alle sezioni della home.
- Le etichette delle sezioni sono scritte in minuscolo/normale nell'HTML ("Work") e rese maiuscole con `text-transform`, così gli screen reader le leggono come parole.
## 8. Responsive

- Breakpoint principale a 860px:
  - hero su una colonna, con il nome a ~3.4rem su 375px;
  - nella `.spec` l'etichetta va sopra il valore;
  - la griglia di sezione diventa una colonna;
  - nelle `.rows` i metadati salgono sopra il titolo.
- Nessuno scroll orizzontale a 320px: lo stack e l'email devono andare a capo (`overflow-wrap: anywhere` sull'email grande).
- La nav mobile usa il pannello esistente.

## 9. Accessibilità (resta tutto quello che c'è)

- Un solo `h1` per pagina e gerarchia h2/h3 corretta (le etichette delle sezioni sono h2).
- Skip link, focus visibile, `aria-current` sulla nav, testo nascosto per i link esterni e `alt` sulla foto ("Portrait of Francesco Volpe"); il logo nella barra resta decorativo.
- Contrasti come da tabella in sezione 6. I pallini del terminale e il cursore sono decorativi (`aria-hidden`).
- Form: validazione, messaggi d'errore e `aria-describedby` restano quelli attuali.

## 10. JavaScript (`js/main.js`)

- **Resta**: menu mobile, copia dell'email, validazione e invio del form.
- **Si toglie**: reveal allo scroll, stagger, ombra dell'header allo scroll.
- Il sito deve funzionare senza JS come oggi: il bottone "copy" resta `hidden` finché il JS non lo attiva.

## 11. Pulizia

- **CSS**:
  - si eliminano i file dei componenti che spariscono (`cards.css`, `tags.css`, `timeline.css`, `animations.css`);
  - `terminal.css` resta ma si riscrive (colori Lovelace, keyframe `blink` spostato qui, senza gli stili `.social-links` con le icone);
  - si aggiungono i nuovi (per esempio `spec.css`, `rows.css`);
  - `style.css` si aggiorna di conseguenza, insieme al commento con la palette.
- **Immagini**: si eliminano **solo se non più referenziate da nessuna pagina**: `images/socials_logo/*`, `images/projects_preview/*`, `images/languages_icons/*`, `images/logo_mockup.png`. Si tengono `logo.png`, `profile_picture.jpg` e `favicon_logo/*`.
- **Font**: via `montserrat-latin-wght-normal.woff2`, dentro i file IBM Plex.
- I file `.DS_Store` tracciati non fanno parte di questo lavoro.

## 12. Lasciato a chi costruisce

- Valori esatti di spazi e dimensioni dentro le indicazioni date, e piccoli aggiustamenti dei breakpoint.
- Dove procurarsi i woff2 di IBM Plex (release ufficiale IBM o Fontsource) e se usare la versione variabile o quella statica, purché la licenza OFL sia inclusa.
- Lo stile del `<details>` "Main subjects" e dei titoli nelle pagine legali.
- Nomi delle classi e dei nuovi file CSS, seguendo le convenzioni esistenti (BEM-like, commenti in inglese in testa ai file).
- Come verificare: anteprima con `.claude/launch.json` (`python3 -m http.server 8765 --directory docs`), controllo a 1440, 860 e 375px, navigazione da tastiera, contrasti.
