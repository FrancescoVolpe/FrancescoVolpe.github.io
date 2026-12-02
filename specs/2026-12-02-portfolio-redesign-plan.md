# Redesign del portfolio (scheda tecnica, Lovelace): piano di implementazione

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rifare l'aspetto e la struttura delle pagine di francescovolpe.com nello stile "scheda tecnica" con la palette Lovelace, senza inventare contenuti.

**Architecture:** Sito statico in `docs/` (GitHub Pages, nessuna build). Si tengono le cartelle CSS `base/ layout/ components/ pages/` importate da `css/style.css`, riscrivendone i contenuti. Ogni pagina è HTML scritto a mano con header e footer copiati. Uno script Python (solo libreria standard), `tools/check_site.py`, fuori da `docs/`, fa da test: controlla i link, le richieste esterne e gli invarianti del redesign.

**Tech Stack:** HTML, CSS, JavaScript vanilla; IBM Plex Sans/Mono (woff2 da Fontsource, ospitati sul sito); Python 3 (stdlib) per il controllo; anteprima con `.claude/launch.json` → `portfolio` (porta 8765).

**Spec:** `specs/2026-12-02-portfolio-redesign-design.md`. Tutti i testi esatti, i valori e le regole vengono da lì: questo piano rimanda alle sue sezioni (§) invece di ripeterle.

## Global Constraints

- Nessuna build: HTML, CSS e JS scritti a mano in `docs/`; header e footer copiati identici in ogni pagina (snippet nel Task 2).
- Zero richieste a terze parti durante la navigazione: `<link>`, `<script>`, `<img>` e `url()` nei CSS solo relativi. Sono ammessi solo i link `<a>` esterni e `action` del form Formspree `https://formspree.io/f/xaqploan` (invariato).
- Cache busting: `?v=6` su ogni CSS/JS, sia nel `<head>` di ogni pagina sia negli `@import` di `css/style.css`.
- Testi del sito in inglese; commenti nel codice in inglese; classi in stile BEM come quelle esistenti.
- `EMAIL` in questo piano indica l'indirizzo già usato nei link `mailto:` delle pagine attuali (per esempio il footer di `docs/index.html`): va copiato da lì, invariato.
- Token (in `css/base/variables.css`), esatti:
  - `--color-bg: #1d1f28`
  - `--color-surface: #282a36`
  - `--color-text: #fdfdfd`
  - `--color-text-2: #bebec1`
  - `--color-text-3: #8a8ca0`
  - `--color-rule: #363949`
  - `--color-accent: #ff8037`
  - `--color-error: #ff4971`
  - `--color-success: #5adecd`
- Colori ANSI solo dentro il terminale (§6): `#5adecd`, `#8897f4`, `#f2a272`, `#79e6f3`, `#c574dd`, `#f37f97`.
- Mai `box-shadow`, mai `gradient(`; `border-radius` solo per i pallini in `components/terminal.css`.
- Nessun testo più scuro di `--color-text-3`, e `--color-text-3` mai su `--color-surface`.
- Animazioni:
  - unica animazione: il cursore del terminale (`blink`, 5 iterazioni);
  - transizioni solo sul colore (~150ms);
  - resta il blocco `prefers-reduced-motion` di `global.css`.
- Focus: `outline: 2px solid var(--color-accent); outline-offset: 3px`. Restano lo skip link e `.visually-hidden`.
- Link esterni: `target="_blank" rel="noopener noreferrer"` + `<span class="visually-hidden"> (opens in a new tab)</span>`.
- Testi:
  - etichette di sezione, voci di nav e `dt` in maiuscolo/minuscolo normale nell'HTML ("Work"), trasformate via CSS;
  - nessuna menzione della disponibilità ("open to…", "available from…") in nessuna pagina o metadato;
  - nessun fatto che non sia in §7 o nelle pagine attuali.
- Responsive: breakpoint 860px; nessuno scroll orizzontale a 320px.

## Review Focus

1. **Link vecchi**: chi arriva su `/projects.html` o `/about.html` da LinkedIn o dal CV deve atterrare su contenuti utili → il checker verifica il rinvio di `projects.html` (Task 3) e i link di ritorno in `about.html` (Task 6).
2. **Schermi da 320px con stringhe lunghe** (email, righe di stack, comandi del terminale): niente scroll orizzontale → `document.documentElement.scrollWidth <= 320` in ogni task che crea una pagina (Task 3–8), su tutte le pagine nel Task 9.
3. **Àncore sotto l'header sticky**: `work.html#plastic-jumper` ed `education.html#ifts` devono mostrare il titolo sotto la barra → controllo con `getBoundingClientRect` (Task 3 e 4).
4. **Senza JavaScript**: la nav mobile resta visibile e il bottone "copy" resta nascosto → con la classe `js` rimossa a 375px (Task 2) e `hidden` sul bottone nell'HTML (Task 5 e 7).
5. **Navigazione da tastiera sullo sfondo scuro**: il focus è visibile su link della scheda, righe, link `ls` del terminale e campi del form → giro di Tab con screenshot (Task 5 e 7).

---

### Task 1: Controllo automatico del sito e branch

**Files:**
- Create: `tools/check_site.py`
- Commit anche: `.gitignore` (già modificato: ignora `.superpowers/`), `specs/2026-12-02-portfolio-redesign-design.md`, `specs/2026-12-02-portfolio-redesign-plan.md`

**Interfaces:**
- Produces: `python3 tools/check_site.py [--redesign] [--page FILE.html]`.
  - Stampa una riga `FAIL [<check>] <path>: <message>` per ogni problema ed esce con 1, altrimenti stampa `OK (<n> pages)` ed esce con 0.
  - `--page` limita i controlli per pagina a quel file e salta quelli su tutto il sito (`tokens`, `banned-css`, `montserrat`, `version`).
  - Check sempre attivi: `links`, `external`, `h1`, `version`.
  - Check aggiunti da `--redesign`: `tokens`, `banned-css`, `banned-html`, `montserrat`, `nav`, `theme-color`, `redirect`, `about-backlinks`, `availability`.
  - I task successivi lo usano come test.

- [ ] **Step 1: Crea il branch**

```bash
git switch -c redesign-lovelace
```

- [ ] **Step 2: Scrivi i check di base in `tools/check_site.py`**

  Pagine: `docs/*.html`. Parsing con `html.parser.HTMLParser`.
  - `links`:
    - ogni `href`/`src` relativo di `a`, `link`, `script`, `img` e `source` (esclusi `mailto:`, `tel:`, `http(s):`, `//`) deve puntare a un file esistente sotto `docs/`, dopo aver tolto `?…`;
    - ogni `#frammento` deve corrispondere a un `id` della pagina di destinazione (o della pagina stessa per `#x`).
  - `external`:
    - nessun `href` di `<link>` e nessun `src` di `script`, `img` e `source` assoluto (`http`, `https`, `//`);
    - in `docs/css/**/*.css` nessun `url(` o `@import` assoluto.
  - `h1`: esattamente un `<h1>` per pagina.
  - `version`: tutti i `?v=N` in HTML e CSS uguali tra loro; con `--redesign` devono valere `6`.

- [ ] **Step 3: Esegui sul sito attuale**

  Run: `python3 tools/check_site.py`
  Expected: `OK (6 pages)`. Se escono FAIL, sono problemi già presenti oggi: annotali nel messaggio di commit e non correggerli in questo task.

- [ ] **Step 4: Aggiungi i check `--redesign`**

  - `tokens`: `docs/css/base/variables.css` definisce i 9 token delle Global Constraints con quel valore esatto (hex senza distinzione maiuscole/minuscole).
  - `banned-css`: in `docs/css/**/*.css`:
    - nessun `box-shadow` né `gradient(`;
    - `border-radius` e `@keyframes` ammessi solo in `components/terminal.css`.
  - `banned-html`:
    - nessuna di queste classi in nessuna pagina: `reveal`, `card`, `card--interactive`, `tag`, `tag-list`, `eyebrow`, `btn--primary`, `btn--ghost`, `page-hero`, `section`, `section__header`, `section__footer`, `meter`, `social-list`, `social-links`, `hero__visual`, `project-visual`;
    - nessun attributo `data-stagger`.
  - `montserrat`: la stringa `montserrat` (senza distinzione maiuscole/minuscole) non compare in nessun file `.html`/`.css`/`.js`/`.txt`/`.webmanifest` sotto `docs/` né in alcun nome di file.
  - `nav`:
    - in ogni pagina tranne `projects.html`, i link dentro `nav#site-menu` hanno, in ordine, `href` = `work.html`, `education.html`, `about.html`, `contact.html`, `https://github.com/FrancescoVolpe`;
    - `aria-current="page"` compare una volta, sul link verso la pagina stessa, in `work`, `education`, `about` e `contact`, e zero volte nelle altre.
  - `theme-color`: `<meta name="theme-color" content="#1d1f28">` in ogni pagina; `theme_color` e `background_color` = `#1d1f28` in `docs/images/favicon_logo/site.webmanifest`.
  - `redirect`:
    - `projects.html` ha `<meta http-equiv="refresh" content="0; url=work.html">`, `<link rel="canonical" href="https://francescovolpe.com/work.html">` e `<meta name="robots" content="noindex">`;
    - nessun'altra pagina ha link a `projects.html`.
  - `about-backlinks`: il `<main>` di `about.html` contiene un `<a href="work.html">` e un `<a href="education.html">`.
  - `availability`: nessuna pagina contiene (regex, senza distinzione maiuscole/minuscole) `open to (work|backend)|available from`.

- [ ] **Step 5: Verifica che `--redesign` fallisca sul sito attuale**

  Run: `python3 tools/check_site.py --redesign`
  Expected: exit 1, con FAIL almeno in `tokens`, `banned-css`, `banned-html`, `montserrat`, `nav`, `theme-color`, `redirect`, `about-backlinks`, `version`.

- [ ] **Step 6: Commit**

```bash
git add .gitignore specs/ tools/check_site.py
git commit -m "Add design spec, plan and a static site checker"
```

---

### Task 2: Fondamenta (font, token, base, header/footer, pagine guscio)

**Files:**
- Create: `docs/fonts/ibm-plex-sans-latin-400-normal.woff2`, `docs/fonts/ibm-plex-sans-latin-600-normal.woff2`, `docs/fonts/ibm-plex-sans-latin-700-normal.woff2`, `docs/fonts/ibm-plex-mono-latin-400-normal.woff2`
- Create: `docs/work.html`, `docs/education.html` (gusci)
- Delete: `docs/fonts/montserrat-latin-wght-normal.woff2`
- Modify:
  - `docs/fonts/OFL-LICENSE.txt`;
  - `docs/css/base/fonts.css`, `variables.css`, `global.css`, `typography.css`;
  - `docs/css/layout/header.css`, `footer.css`;
  - `docs/css/components/sections.css` (aggiunge solo `.page-head`);
  - `docs/css/style.css`;
  - `docs/js/main.js`;
  - `docs/images/favicon_logo/site.webmanifest`;
  - `<head>`, header e footer di tutte le pagine `docs/*.html`.

**Interfaces:**
- Produces:
  - i token delle Global Constraints, più `--font-sans: "IBM Plex Sans", system-ui, sans-serif;`, `--font-mono: "IBM Plex Mono", ui-monospace, monospace;` e `--header-height` (si tiene);
  - gli snippet di head, header e footer qui sotto, che ogni task successivo copia identici;
  - `.page-head`: `<header class="page-head container"><h1 id="page-title">…</h1><p class="lead">…</p></header>` come primo figlio di `<main>`.

- [ ] **Step 1: Scarica i font e la licenza**

```bash
cd docs/fonts
for f in ibm-plex-sans@5.2.8/files/ibm-plex-sans-latin-400-normal.woff2 ibm-plex-sans@5.2.8/files/ibm-plex-sans-latin-600-normal.woff2 ibm-plex-sans@5.2.8/files/ibm-plex-sans-latin-700-normal.woff2 ibm-plex-mono@5.2.7/files/ibm-plex-mono-latin-400-normal.woff2; do curl -fsSLO "https://cdn.jsdelivr.net/npm/@fontsource/$f"; done
curl -fsSL https://cdn.jsdelivr.net/npm/@fontsource/ibm-plex-sans@5.2.8/LICENSE -o OFL-LICENSE.txt
git rm montserrat-latin-wght-normal.woff2
```

  Expected: quattro `.woff2` (circa 15–25 KB ciascuno) e `OFL-LICENSE.txt` con "IBM Plex" e senza "Montserrat".

- [ ] **Step 2: Riscrivi i CSS di base**
  - `fonts.css`: quattro `@font-face` (Sans 400, 600, 700 e Mono 400), con `font-display: swap` e URL relativi `../../fonts/…`.
  - `variables.css`:
    - i token esatti e i due font;
    - via `--color-navy`, `--color-surface-2`, `--color-accent-*`, i colori dei pallini e `--shadow-card`;
    - `--radius*` a 0 o eliminati.
  - `global.css`:
    - `body` con `background: var(--color-bg)` pieno (via i `radial-gradient`) e `font-family: var(--font-sans)`;
    - `line-height` 1.55;
    - link in `--color-text`, senza sottolineatura; all'hover colore accento e sottolineatura; transizione solo sul colore;
    - focus come da Global Constraints;
    - lo skip link senza raggio.
  - `typography.css`:
    - scala di §6: h1 delle pagine interne `clamp(2.2rem, 5vw, 3.6rem)`, peso 700, `letter-spacing -0.03em`; h3 1.2rem, peso 600;
    - `.lead` in `--color-text-2`;
    - `.mono` = `font-family: var(--font-mono)`;
    - via `.eyebrow` e `.accent`.
  - `sections.css`: aggiungi `.page-head` (padding verticale ~4em/3em, `.lead` con max 36em). Le regole vecchie restano fino al Task 9.

- [ ] **Step 3: Riscrivi header e footer**

  Snippet da copiare identico in tutte le pagine. Sostituisce l'header attuale (la struttura del bottone `menu-toggle` resta uguale, perché `main.js` usa `#menu-toggle` e `#site-menu`):

```html
<header class="site-header">
    <div class="container site-header__inner">
        <a class="brand" href="index.html">
            <img src="images/logo.png" alt="" width="22" height="23">
            <span>Francesco Volpe</span>
        </a>
        <button class="menu-toggle" id="menu-toggle" type="button" aria-expanded="false" aria-controls="site-menu">
            <span class="menu-toggle__bar"></span>
            <span class="menu-toggle__bar"></span>
            <span class="menu-toggle__bar"></span>
            <span class="visually-hidden">Menu</span>
        </button>
        <nav class="site-nav" id="site-menu" aria-label="Main">
            <ul class="menu">
                <li><a href="work.html">Work</a></li>
                <li><a href="education.html">Education</a></li>
                <li><a href="about.html">About</a></li>
                <li><a href="contact.html">Contact</a></li>
                <li><a href="https://github.com/FrancescoVolpe" target="_blank" rel="noopener noreferrer">GitHub<span class="menu__ext" aria-hidden="true"> ↗</span><span class="visually-hidden"> (opens in a new tab)</span></a></li>
            </ul>
        </nav>
    </div>
</header>
```

  Nelle pagine `work`, `education`, `about` e `contact`, aggiungi `aria-current="page"` al link della pagina stessa.

```html
<footer class="site-footer">
    <div class="container site-footer__inner">
        <p class="site-footer__copy">&copy; 2026 Francesco Volpe</p>
        <nav aria-label="Footer">
            <ul class="footer-links">
                <li><a href="https://github.com/FrancescoVolpe" target="_blank" rel="noopener noreferrer">GitHub<span class="ext" aria-hidden="true"> ↗</span><span class="visually-hidden"> (opens in a new tab)</span></a></li>
                <li><a href="https://www.linkedin.com/in/francesco-volpe-a74a031b6/" target="_blank" rel="noopener noreferrer">LinkedIn<span class="ext" aria-hidden="true"> ↗</span><span class="visually-hidden"> (opens in a new tab)</span></a></li>
                <li><a href="https://x.com/TheFox_43" target="_blank" rel="noopener noreferrer">X<span class="ext" aria-hidden="true"> ↗</span><span class="visually-hidden"> (opens in a new tab)</span></a></li>
                <li><a href="privacy.html">Privacy</a></li>
                <li><a href="accessibility.html">Accessibility</a></li>
            </ul>
        </nav>
    </div>
</footer>
```

  - `header.css`:
    - sticky, sfondo `--color-bg`, `border-bottom: 1px solid var(--color-rule)` sempre (via `.is-scrolled`);
    - brand e menu in `--font-mono` minuscolo (`text-transform: lowercase`), ~0.85rem;
    - link della nav in `--color-text-3`, `[aria-current="page"]` in `--color-text`, `.menu__ext` in accento;
    - pannello mobile (le regole `.js …` esistenti sotto 860px) a righe separate da `--color-rule`, senza raggio né ombra.
  - `footer.css`: una riga in mono ~0.8rem, `--color-text-3`, `border-top` rule, `.ext` in accento; sotto 860px va a capo.

- [ ] **Step 4: Aggiorna `<head>`, `style.css`, manifest e `main.js` in tutte le pagine**

  - In ogni `<head>`, al posto del preload di Montserrat e dei tag attuali:

```html
<meta name="theme-color" content="#1d1f28">
<meta name="color-scheme" content="dark">
<!-- Fonts hosted on this site: no requests to third parties (GDPR) -->
<link rel="preload" href="fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/ibm-plex-sans-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/style.css?v=6">
<script src="js/main.js?v=6" defer></script>
```

  - `style.css`: tutti gli `@import` a `?v=6`; commento della palette aggiornato ai token Lovelace.
  - `site.webmanifest`: `theme_color` e `background_color` a `#1d1f28`.
  - `main.js`: elimina i blocchi "Header shadow while scrolling" e "Reveal on scroll" (righe 55–87 di oggi); il resto resta invariato. Aggiorna il commento in testa.
  - Crea `docs/work.html` e `docs/education.html` come gusci: head (title `Work | Francesco Volpe` / `Education | Francesco Volpe`, description provvisoria, canonical `https://francescovolpe.com/work.html` / `…/education.html`), header con `aria-current`, `<main id="main" tabindex="-1">` con solo `.page-head` (h1 "Work" / "Education"), footer.

- [ ] **Step 5: Verifica con il checker**

  Run: `python3 tools/check_site.py`
  Expected: `OK (8 pages)`

  Run: `python3 tools/check_site.py --redesign | grep -E '\[(tokens|montserrat|nav|theme-color|version)\]'`
  Expected: nessun output.

- [ ] **Step 6: Verifica nel browser** (preview `portfolio`)
  - A 1440px: `getComputedStyle(document.body).backgroundColor === "rgb(29, 31, 40)"` e `document.fonts.check('16px "IBM Plex Sans"') === true`.
  - Header e footer come da §6 su `index.html` e `contact.html`.
  - A 375px: il menu si apre e si chiude con il bottone e con Esc.
  - Senza JS (Review Focus 4): `document.documentElement.classList.remove("js")` → tutti i link della nav sono visibili senza toccare il bottone.

- [ ] **Step 7: Commit**

```bash
git add -A docs
git commit -m "Lovelace tokens, IBM Plex fonts, new header and footer"
```

---

### Task 3: Pagina Work, griglia di sezione, righe, rinvio da projects.html

**Files:**
- Create: `docs/css/components/rows.css`
- Modify: `docs/css/components/sections.css` (aggiunge `.sec`), `docs/css/style.css` (import di `rows.css?v=6`), `docs/work.html` (contenuto completo), `docs/projects.html` (diventa il rinvio)
- Delete: `docs/css/pages/projects.css` (e il suo import)

**Interfaces:**
- Consumes: gli snippet e `.page-head` del Task 2.
- Produces (usati da tutti i task successivi):

```html
<section class="sec" aria-labelledby="experience-title">
    <div class="container sec__inner">
        <header class="sec__label">
            <h2 id="experience-title">Experience</h2>
            <p>3 entries</p>            <!-- optional sub-label -->
        </header>
        <div class="sec__body">…</div>
    </div>
</section>

<ul class="rows">
    <li class="row" id="treenkin">
        <div class="row__main">
            <h3 class="row__title"><a href="https://treenkin.com/" target="_blank" rel="noopener noreferrer">Treenkin<span class="ext" aria-hidden="true"> ↗</span><span class="visually-hidden"> (opens in a new tab)</span></a></h3>
            <p class="row__sub">AI-powered study web application</p>
            <p>…optional body…</p>
            <ul class="row__bullets"><li>…</li></ul>   <!-- optional -->
        </div>
        <div class="row__side">
            <p class="row__when"><time datetime="2026-04">04/2026</time> – now</p>
            <p>FastAPI · Pydantic · SQLAlchemy · PostgreSQL · OpenAI API</p>
        </div>
    </li>
</ul>

<p class="link-more"><a href="…">All work <span class="arrow" aria-hidden="true">→</span></a></p>
```

  Valori CSS (§6):
  - `.sec__inner`: griglia `12em 1fr`, `gap 2em`, padding verticale ~4.5em, `border-top: 1px solid var(--color-rule)` su `.sec`;
  - `.sec__label h2`: mono ~0.85rem, accento, `text-transform: uppercase`, `letter-spacing .04em`; il `p` sotto in `--color-text-3`;
  - `.row`: griglia `1fr 15em`, `gap 3em`, linee tra le voci;
  - `.row__side`: mono ~0.8rem, `--color-text-3`, con `.row__when` in `--color-text-2`;
  - `.row__bullets`: trattino `–` come marcatore;
  - `.arrow`/`.ext`: accento;
  - `.link-more`: mono, accento;
  - sotto 860px: `.sec__inner` su una colonna e `.row__side` sopra `.row__main` (`order: -1`), su una riga.

- [ ] **Step 1: Test che fallisce**

  Run: `python3 tools/check_site.py --redesign | grep -E '\[redirect\]'`
  Expected: FAIL `[redirect] projects.html: …`

- [ ] **Step 2: Scrivi `.sec` in `sections.css` e `rows.css`** con i valori qui sopra; aggiungi l'import in `style.css`.

- [ ] **Step 3: Scrivi `work.html`** come da §7.2.
  - Lead: quella di §7.2.
  - Sezione Experience: la riga `#plastic-jumper` usa il paragrafo e i quattro punti **copiati identici** da `about.html` (ancora nella versione vecchia); seguono le righe compatte per Math Tutor e Pizza Rider.
  - Sezione Projects: `#treenkin` e `#core` con sottotitolo, punti e stack da `projects.html`.
  - Sezione Physics (sotto-etichetta "from my studies"): i tre repository senza immagini; gli argomenti vanno in `.row__side`.
  - In fondo, `link-more` "More on GitHub ↗" verso `https://github.com/FrancescoVolpe`.
  - Metadati: description "Experience and projects by Francesco Volpe: an on-premise LLM knowledge system, an AI-powered study app and websites for local businesses."; `og:*` coerenti.

- [ ] **Step 4: Trasforma `projects.html` nel rinvio**

  Head minimo con charset, viewport, `<title>Moved to Work | Francesco Volpe</title>`, `<meta http-equiv="refresh" content="0; url=work.html">`, `<link rel="canonical" href="https://francescovolpe.com/work.html">`, `<meta name="robots" content="noindex">` e lo stylesheet `?v=6`. Body: un `<main>` con `<h1>This page moved</h1><p><a href="work.html">Go to Work →</a></p>`. Niente header e niente footer.

- [ ] **Step 5: Verifica con il checker**

  Run: `python3 tools/check_site.py && python3 tools/check_site.py --redesign --page work.html && python3 tools/check_site.py --redesign | grep -E '\[redirect\]'`
  Expected: `OK (8 pages)`, poi `OK (1 pages)`, poi nessun output da grep.

- [ ] **Step 6: Verifica nel browser**
  - `work.html` a 1440, 860 e 375px come nel mockup `site-b.html`.
  - A 320px: `document.documentElement.scrollWidth <= 320` (Review Focus 2).
  - Apri `work.html#plastic-jumper`: `document.getElementById("plastic-jumper").getBoundingClientRect().top >= document.querySelector(".site-header").offsetHeight` (Review Focus 3).
  - Apri `projects.html`: arrivi su `work.html`.

- [ ] **Step 7: Commit**

```bash
git add -A docs
git commit -m "Add Work page with section grid and rows; redirect projects.html"
```

---

### Task 4: Pagina Education e scheda chiave/valore

**Files:**
- Create: `docs/css/components/spec.css`
- Modify: `docs/css/style.css` (import di `spec.css?v=6`), `docs/education.html` (contenuto completo), `docs/css/components/rows.css` (stile di `<details>` dentro `.row`)

**Interfaces:**
- Consumes: `.sec`, `.rows` e `.row` dal Task 3.
- Produces (usata da Home, About e Contact):

```html
<dl class="spec">
    <div class="spec__row">
        <dt>English</dt>
        <dd>Fluent · C1 <span class="spec__meta">optional second line</span></dd>
    </div>
</dl>
```

  Valori CSS:
  - `.spec`: mono ~0.88rem, `border-top` rule;
  - `.spec__row`: griglia `7.5em 1fr`, `gap 1em`, padding ~0.8em 0, `border-bottom` rule;
  - `dt`: accento, maiuscolo, `letter-spacing .04em`;
  - `dd`: `--color-text`;
  - `.spec__meta`: `display: block`, `--color-text-3`;
  - sotto 860px `.spec__row` su una colonna (`dt` sopra).

- [ ] **Step 1: Test che fallisce**

  Run: `grep -c 'id="ifts"\|id="physics"' docs/education.html`
  Expected: `0` (il guscio non ha ancora le àncore che la home userà nel Task 5).

- [ ] **Step 2: Scrivi `spec.css`** con i valori qui sopra e lo stile di `details`/`summary` in `rows.css`: summary in mono ~0.85rem e accento, senza bordi né sfondi; elenco interno uguale a `.row__bullets`.

- [ ] **Step 3: Scrivi `education.html`** come da §7.3.
  - Sezione Education: righe `#ifts`, `#physics` (con il `<details>` "Main subjects" esistente) e liceo, con testi copiati identici da `about.html`.
  - Sezione Certificates: una riga.
  - Sezione Languages: `.spec` con Italian → Native ed English → Fluent · C1.
  - Lead: quella attuale di `about.html` con "my education, certificates and the languages I speak".
  - Metadati: description "Education of Francesco Volpe: IFTS Backend & AI Developer program, Physics studies at the University of Ferrara, certificates and languages."

- [ ] **Step 4: Verifica**

  Run: `python3 tools/check_site.py && python3 tools/check_site.py --redesign --page education.html && grep -c 'id="ifts"\|id="physics"' docs/education.html`
  Expected: `OK (8 pages)`, `OK (1 pages)`, `2`.

  Browser:
  - a 1440 e 375px il `<details>` si apre e si chiude;
  - a 320px `scrollWidth <= 320`;
  - `education.html#ifts` con il titolo sotto l'header (stesso controllo del Task 3).

- [ ] **Step 5: Commit**

```bash
git add -A docs
git commit -m "Add Education page and key/value spec component"
```

---

### Task 5: Home (hero, sezioni brevi, contatto)

**Files:**
- Create: `docs/css/components/about-intro.css`
- Modify:
  - `docs/css/components/buttons.css` (riscritto);
  - `docs/css/pages/home.css` (riscritto);
  - `docs/css/style.css` (import di `about-intro.css?v=6`);
  - `docs/index.html` (tutto il `<main>` e la description).

**Interfaces:**
- Consumes: `.sec`, `.rows`, `.link-more` (Task 3) e `.spec` (Task 4).
- Produces (usati da About e Contact):
  - `.btn`: bordo `1px` `--color-text-2`, sfondo trasparente, mono ~0.85rem; all'hover sfondo `--color-text` e testo `--color-bg`. Va via tutto il resto di `buttons.css` (`.btn--primary`, `.btn--ghost`, `.link-arrow`); `.arrow` resta in accento.
  - Blocco email con copia. La struttura è vincolata da `main.js`: `.copy-status` deve stare nello stesso genitore del bottone.

```html
<p class="contact-mail">
    <a href="mailto:EMAIL">EMAIL</a>
    <button type="button" class="btn copy-btn" data-copy="EMAIL" hidden>Copy</button>
    <span class="copy-status" role="status" aria-live="polite"></span>
</p>
```

  `.contact-mail a`: ~2.6rem (`clamp(1.4rem, 5vw, 2.6rem)`), peso 600, `overflow-wrap: anywhere`; `.copy-status` `display: block`, `--color-success`, ~0.85rem.
  - `.about-intro`: griglia `11em 1fr`, `gap 2.5em`. `.about-intro--large` porta la foto a ~18em. `.about-intro img`: quadrata (`aspect-ratio: 1; object-fit: cover`), senza raggio e senza bordo. Sotto 860px va su una colonna, con la foto di max 11em.

- [ ] **Step 1: Test che fallisce**

  Run: `python3 tools/check_site.py --redesign --page index.html`
  Expected: FAIL `[banned-html] index.html: …` (`reveal`, `card`, `tag`, `eyebrow`, `section`…)

- [ ] **Step 2: Scrivi `buttons.css`, `about-intro.css` e `home.css`**
  - Hero: `.hero__inner` su due colonne `1.05fr 1fr`, `gap 5em`, `min-height: min(720px, calc(100svh - var(--header-height)))`, centrata verticalmente.
  - `.hero h1`: `clamp(3.2rem, 8.5vw, 6.4rem)`, peso 700, `letter-spacing -0.045em`, `line-height .92`.
  - `.hero__role`: ~1.25rem in `--color-text-2` con `strong` in `--color-text`.
  - `.hero__links`: riga in mono `--color-text-3` con `border-top` rule.
  - Sotto 860px: una colonna, altezza naturale.

- [ ] **Step 3: Scrivi il `<main>` di `index.html`** con i testi esatti di §7.1.
  - Hero: `<h1 id="hero-title">Francesco<br class="hero__br"> Volpe</h1>`; il `br` è visibile solo sopra 860px. Poi il ruolo, la `.spec` con 5 righe (Latest, Building, Stack, Training, Based in; link a `work.html#plastic-jumper`, `https://treenkin.com/` e `education.html#ifts`) e `.hero__links` (GitHub ↗, LinkedIn ↗, Email con `mailto:EMAIL`).
  - Poi le sezioni Work ("selected", tre righe brevi con titoli verso `work.html#plastic-jumper`, `#treenkin` e `#core`, e "All work →"), Education (due righe brevi verso `education.html#ifts` e `#physics`, ed "Education →"), About (`.about-intro` con `images/profile_picture.jpg`, `alt="Portrait of Francesco Volpe"`, testo breve e "More about me →") e Contact (sotto-etichetta "say hi", `.contact-mail`, poi la riga mono LinkedIn ↗ · GitHub ↗ · X ↗ · "Message form →" verso `contact.html#contact-form`).
  - Description e `og:description`: "Francesco Volpe, backend & AI developer in Ferrara, Italy: Python services, REST APIs and LLM pipelines."

- [ ] **Step 4: Verifica con il checker**

  Run: `python3 tools/check_site.py && python3 tools/check_site.py --redesign --page index.html`
  Expected: `OK (8 pages)`, `OK (1 pages)`

- [ ] **Step 5: Verifica nel browser**
  - A 1440×900 la hero sta tutta nella prima schermata e corrisponde al mockup `lovelace.html` (accento arancione).
  - A 860, 375 e 320px: `scrollWidth <= 320` a 320 (Review Focus 2).
  - Copia: il bottone "Copy" è visibile e il clic scrive "Email address copied." nello status.
  - Tastiera (Review Focus 5): dalla cima premi Tab fino al link email; screenshot dei focus su un link della `.spec`, su un titolo di riga e sul bottone Copy, tutti con il contorno arancione visibile.

- [ ] **Step 6: Commit**

```bash
git add -A docs
git commit -m "Rebuild home: spec-sheet hero, short sections, contact block"
```

---

### Task 6: Pagina About

**Files:**
- Modify: `docs/about.html` (`<main>` e metadati), `docs/css/pages/about.css` (riscritto: solo ciò che serve oltre ai componenti; se resta vuoto, elimina il file e il suo import)

**Interfaces:**
- Consumes: `.page-head` (Task 2), `.sec` (Task 3), `.spec` (Task 4), `.about-intro` e `.about-intro--large` (Task 5).

- [ ] **Step 1: Test che fallisce**

  Run: `python3 tools/check_site.py --redesign | grep -E '\[about-backlinks\]'`
  Expected: FAIL `[about-backlinks] about.html: …`

- [ ] **Step 2: Riscrivi `about.html`** come da §7.4.
  - H1 "About".
  - `.about-intro.about-intro--large` con foto e i due paragrafi completi presi dalla vecchia home ("I'm Francesco, class '98…" e "I'm passionate about AI…").
  - Sezione Skills con `.spec`: quattro righe, una per ogni categoria, con le liste attuali separate da " · ".
  - In fondo, `<p class="link-more">Looking for experience or education? <a href="work.html">Work →</a> · <a href="education.html">Education →</a></p>`.
  - Title "About | Francesco Volpe", description "About Francesco Volpe: from Physics to backend development and AI integration, plus the tools he works with.", `og:*` coerenti.

- [ ] **Step 3: Verifica**

  Run: `python3 tools/check_site.py && python3 tools/check_site.py --redesign --page about.html && python3 tools/check_site.py --redesign | grep -E '\[about-backlinks\]'`
  Expected: `OK (8 pages)`, `OK (1 pages)`, nessun output da grep.

  Browser: 1440 e 375px; a 320px `scrollWidth <= 320`.

- [ ] **Step 4: Commit**

```bash
git add -A docs
git commit -m "Turn About into the personal story and skills page"
```

---

### Task 7: Pagina Contact (terminale Lovelace e form)

**Files:**
- Modify:
  - `docs/contact.html` (`<main>`);
  - `docs/css/components/terminal.css` (riscritto, ospita `@keyframes blink`);
  - `docs/css/components/forms.css` (riscritto, stesse classi);
  - `docs/css/pages/contact.css` (riscritto o eliminato se vuoto).

**Interfaces:**
- Consumes: `.sec`, `.spec`, `.btn` e la struttura della copia (`.copy-btn` e `.copy-status` nello stesso genitore) dei task precedenti.
- Classi che restano (`main.js` usa `#contact-form`, `#form-status`, `[required]`, `#<campo>-error` e `data-error-*`): `.form`, `.field`, `.field__error`, `.checkbox`, `.hp-field`, `.form-status`, `.form-status--error`, `.form-status--success`.
- Markup del terminale:

```html
<p class="terminal__line"><span class="terminal__prompt" aria-hidden="true"><span class="terminal__user">fox43@portfolio</span><span class="terminal__path">:~</span>$</span> <span class="terminal__cmd">contact</span> <span class="terminal__flag">--email</span></p>
<p class="terminal__output">…</p>
<ul class="terminal__ls"><li><a href="https://www.linkedin.com/in/francesco-volpe-a74a031b6/" target="_blank" rel="noopener noreferrer">linkedin/<span class="visually-hidden"> (opens in a new tab)</span></a></li>…</ul>
```

  Contenitori: `.terminal`, `.terminal__header` (`aria-hidden`), `.terminal__dot--red|--yellow|--green`, `.terminal__title`, `.terminal__body`, `.terminal__cursor`.

- [ ] **Step 1: Test che fallisce**

  Run: `python3 tools/check_site.py --redesign --page contact.html`
  Expected: FAIL `[banned-html] contact.html: …` (`social-links`, `card`, `eyebrow`, `page-hero`…)

- [ ] **Step 2: Riscrivi `terminal.css`** (§6 e §7.5):
  - `.terminal`: sfondo `--color-surface`, bordo `1px` rule, max-width 44em.
  - `.terminal__header`: sfondo `--color-bg` con linea sotto.
  - Pallini: unici elementi con `border-radius: 50%`, nei colori `#f37f97`, `#f2a272` e `#5adecd`.
  - `.terminal__title`: `--color-text-3`, che sta sull'header, non sulla superficie.
  - Colori del testo:
    - `.terminal__user` `#5adecd`;
    - `.terminal__path` e `.terminal__ls a` `#8897f4`;
    - `.terminal__flag` `#f2a272`;
    - `.terminal__cmd` `--color-text`;
    - `.terminal__output` `--color-text-2`, con i suoi link `#79e6f3` sottolineati;
    - `.terminal__ls`: link in fila, che vanno a capo.
  - `.terminal__cursor`: blocco `#c574dd` con `animation: blink 1s steps(1) 5`.
  - `overflow-wrap: anywhere` sul corpo.

- [ ] **Step 3: Riscrivi `forms.css`**:
  - label in mono ~0.8rem `--color-text-2`;
  - input e textarea con sfondo trasparente, bordo `1px` rule, nessun raggio, testo `--color-text`; al focus bordo accento più l'outline globale;
  - `.field__error` e `.form-status--error` in `--color-error`, `.form-status--success` in `--color-success`;
  - `.hp-field` resta nascosto.

- [ ] **Step 4: Riscrivi il `<main>` di `contact.html`** come da §7.5.
  - `.page-head` con la lead attuale.
  - Sezione Channels ("the terminal way"): il terminale con `<h2 id="details-title" class="visually-hidden">Contact details</h2>` dentro, e i comandi `whoami`, `contact --email` (output: link `mailto:EMAIL` + bottone `btn copy-btn` `hidden` + `.copy-status`, nello stesso `<p class="terminal__output">`), `location --current` e `ls ./social_links` (`linkedin/`, `github/`, `x/`). L'ultima riga è il prompt con `<span class="terminal__cursor"></span>`, tutta `aria-hidden`.
  - Sezione Message ("via form"): il form attuale invariato (stessi attributi, honeypot, checkbox privacy), con il submit `<button type="submit" class="btn">Send message <span class="arrow" aria-hidden="true">→</span></button>`.

- [ ] **Step 5: Verifica con il checker**

  Run: `python3 tools/check_site.py && python3 tools/check_site.py --redesign --page contact.html`
  Expected: `OK (8 pages)`, `OK (1 pages)`

- [ ] **Step 6: Verifica nel browser**
  - A 1440px il terminale corrisponde al mockup `lovelace.html`; il cursore lampeggia 5 volte e si ferma.
  - A 320px `scrollWidth <= 320`, con email e comandi che vanno a capo (Review Focus 2).
  - Invio vuoto del form: compaiono i tre messaggi d'errore in rosso Lovelace sotto i campi e il focus va al primo campo non valido (comportamento attuale di `main.js`).
  - Tastiera (Review Focus 5): screenshot del focus su `github/` dentro `ls` e sul campo email.
  - Il bottone Copy funziona.
  - Senza JS (Review Focus 4): nell'HTML sorgente il bottone ha `hidden`.

- [ ] **Step 7: Commit**

```bash
git add -A docs
git commit -m "Restyle Contact: Lovelace terminal and flat form"
```

---

### Task 8: Pagine legali

**Files:**
- Modify: `docs/privacy.html`, `docs/accessibility.html` (`<main>`: classi e una frase), `docs/css/pages/legal.css`

**Interfaces:**
- Consumes: `.page-head` (Task 2). Le classi `.prose` e `.updated` restano.

- [ ] **Step 1: Test che fallisce**

  Run: `python3 tools/check_site.py --redesign --page accessibility.html`
  Expected: FAIL `[banned-html] accessibility.html: …` (`page-hero`, `eyebrow`, `section`)

- [ ] **Step 2: Aggiorna le due pagine**
  - `.page-hero` diventa `.page-head`; togli `.eyebrow` e `.section` (il contenitore della prosa diventa `<div class="container prose">`).
  - `legal.css`: `.prose` con max 68ch; h2 come h2 semplici (1.3rem, peso 600); liste e link coerenti con `global.css`.
  - In `accessibility.html`, sostituisci la voce dell'elenco sulle animazioni con il testo di §7.6.
  - Il resto dei testi resta invariato.

- [ ] **Step 3: Verifica**

  Run: `python3 tools/check_site.py && python3 tools/check_site.py --redesign --page privacy.html && python3 tools/check_site.py --redesign --page accessibility.html`
  Expected: `OK (8 pages)`, `OK (1 pages)`, `OK (1 pages)`

  Browser: 1440 e 320px (`scrollWidth <= 320`).

- [ ] **Step 4: Commit**

```bash
git add -A docs
git commit -m "Restyle privacy and accessibility pages"
```

---

### Task 9: Pulizia e verifica finale

**Files:**
- Delete:
  - `docs/css/components/cards.css`, `tags.css`, `timeline.css`, `animations.css` (e i loro import);
  - le regole `.page-hero`, `.section`, `.section__header` e `.section__footer` in `sections.css`;
  - le immagini non più referenziate tra `docs/images/socials_logo/*`, `docs/images/projects_preview/*`, `docs/images/languages_icons/*` e `docs/images/logo_mockup.png`.
- Modify: `docs/css/style.css`

- [ ] **Step 1: Test che fallisce**

  Run: `python3 tools/check_site.py --redesign`
  Expected: FAIL solo in `[banned-css]` (gradient, ombre e raggi nei file vecchi). Se compaiono altri check, torna al task che possiede quella pagina.

- [ ] **Step 2: Elimina file e regole**

  Prima di cancellare ogni immagine, verifica che non sia usata:

```bash
cd docs && for f in images/socials_logo/* images/projects_preview/* images/languages_icons/* images/logo_mockup.png; do grep -rqF "$f" --include='*.html' --include='*.css' --include='*.js' . || git rm -q "$f"; done
```

  Poi elimina i quattro CSS e le loro righe in `style.css`, e le regole vecchie in `sections.css`. Infine `grep -rnE 'box-shadow|gradient\(|border-radius' docs/css`: deve restare solo `terminal.css`.

- [ ] **Step 3: Verifica con il checker**

  Run: `python3 tools/check_site.py && python3 tools/check_site.py --redesign`
  Expected: `OK (8 pages)` e `OK (8 pages)`

- [ ] **Step 4: Verifica finale nel browser**

  Per ognuna delle 7 pagine con layout (tutte tranne `projects.html`):
  - a 1440, 860, 375 e 320px nessun errore in console;
  - a 320px `scrollWidth <= 320`;
  - nessuna richiesta di rete verso host diversi da `localhost` (`read_network_requests`).

  Screenshot di home, work, contact (1440) e home (375) da mostrare a Francesco.

- [ ] **Step 5: Commit**

```bash
git add -A docs
git commit -m "Remove legacy components, unused images and old section styles"
```
