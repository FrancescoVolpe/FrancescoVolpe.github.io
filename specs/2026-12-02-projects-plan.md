# Projects: piano di implementazione

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** pagina Projects con card dei case study (screenshot e diagrammi), card compatte in home, Work solo esperienze, e animazione d'apertura su ogni pagina.

**Architecture:** HTML/CSS statici scritti a mano. Un nuovo `components/projects.css` per `.project` e `.flow`. Le animazioni nuove stanno in `components/motion.css`, e `main.js` aggiunge solo l'osservatore dei diagrammi. Screenshot catturati una volta con Chrome headless e salvati in WebP.

**Tech Stack:** HTML, CSS, JS vanilla, Python 3 + Pillow (solo per convertire gli screenshot), `tools/check_site.py` come test.

**Spec:** `specs/2026-12-02-projects-design.md`

## Global Constraints

- Nessuna classe `card*`: il componente si chiama `project`.
- Niente `border-radius` (solo `terminal.css`), `box-shadow`, `gradient(`. `@keyframes` solo in `motion.css`.
- Ogni animazione tranne `blink` sta in `@media (prefers-reduced-motion: no-preference)`.
- Diagrammi nascosti solo sotto `html.flow-ready`, che mette `main.js`; sempre visibili in `@media print`.
- Menu: `index.html, projects.html, work.html, education.html, about.html, contact.html, https://github.com/FrancescoVolpe`.
- Versione cache `?v=8`.
- Testi: quelli della sezione 7 della spec, alla lettera.

## Review Focus

- JS assente o rotto: diagrammi e prime righe visibili. Le aperture sono solo CSS e i diagrammi dipendono da `flow-ready`.
- Tastiera sulle card compatte: un solo link per card, l'outline di focus visibile, il bordo arancione con `:focus-within`.
- Telefono a 375px: niente scroll orizzontale; layout B in colonna (media, testo, diagramma); diagrammi in verticale con `↓`.
- Link vecchi: `work.html#treenkin` e `#core` non esistono più (si arriva in cima a Work, accettabile); `#plastic-jumper` esiste in entrambe le pagine.
- Contact: le righe del terminale che si stampano non devono ritardare il pulsante "Copy" né l'annuncio `aria-live`.

---

### Task 1: checker (RED)

**Files:** Modify `tools/check_site.py`

- [ ] `NAV_HREFS` con `projects.html` dopo `index.html`; `NAV_PAGES` con `projects.html`; `EXPECTED_VERSION = "8"`.
- [ ] Nuovo controllo `projects`: `projects.html` non ha `http-equiv="refresh"`; ogni `img` dentro `.project__media` ha `alt`, `width` e `height` non vuoti; ogni `ol.flow` ha `aria-label`; `projects.html` ha `#plastic-jumper`, `#treenkin`, `#core`; `index.html` ha esattamente 3 `.project--compact`.
- [ ] Il parser registra le `img` con i loro attributi e la classe del genitore più vicino che contiene `project__media`, e le `ol` con classe `flow`.
- [ ] Esegui `python3 tools/check_site.py --redesign`. Atteso: FAIL `nav`, `version`, `projects`.

### Task 2: screenshot

**Files:** Create `docs/images/projects/treenkin.webp`, `docs/images/projects/core.webp`

- [ ] Chrome headless 1280×800 @2x su https://treenkin.com/ e https://corecento.it/ (nella scratchpad). Poi Pillow: ridimensiona a 1600px di larghezza, WebP qualità 80. Annota le dimensioni per `width`/`height`.
- [ ] Controlla a occhio che non ci siano banner dei cookie o pagine vuote.

### Task 3: projects.css e projects.html

**Files:** Create `docs/css/components/projects.css`; Modify `docs/css/style.css` (import prima di motion), `docs/projects.html` (pagina vera)

- [ ] `projects.css`: `.project`, `.project--top`, `.project--side`, `.project--compact`, `.projects-grid`, `.project__media`, `.project__body`, `.project__main`, `.project__side`, `.project__title`, `.project__sub`, `.project__label`, `.project__links`, `.project__meta`, `.project__flow-below`, `.mini-flow`, `.flow-wrap`, `.flow`, `.flow__step`, `.flow__step--zone`, `.flow__n`, `.flow__label`, `.flow__meta`. Valori come nel mockup approvato, con il fix della posizione nel layout B (`grid-column`/`grid-row` espliciti).
- [ ] `projects.html`: `<head>` completo come `work.html` (title "Projects | Francesco Volpe", description, canonical `https://francescovolpe.com/projects.html`, OG), menu con `aria-current` su Projects, `.page-head` + sezione Built (3 card) + sezione Earlier (righe di Fisica spostate da `work.html`) + footer.

### Task 4: menu, home, Work

**Files:** Modify tutti i `docs/*.html` (menu, `?v=8`), `docs/index.html`, `docs/work.html`, `docs/about.html`, `docs/css/style.css`

- [ ] Menu con Projects su tutte le pagine (in `404.html` con href assoluti `/projects.html`). `?v=8` ovunque.
- [ ] Home: la sezione Work diventa Projects ("built end to end") con le 3 card compatte e "All projects →". Hero: Latest → `projects.html#plastic-jumper`, Building → `projects.html#treenkin` con freccia interna.
- [ ] Work: nuova intro, tolte le sezioni Projects e Physics, "Case study →" nella riga dello stage.
- [ ] About: la riga "Looking for…" aggiunge Projects.
- [ ] Esegui il checker. Atteso: `OK (10 pages)` (o il numero di pagine corretto).

### Task 5: movimento

**Files:** Modify `docs/css/components/motion.css`, `docs/js/main.js`, `docs/css/components/projects.css`

- [ ] Apertura delle pagine (in `no-preference`, `print-line`, `backwards`): `.page-head + .sec .rows > .row:nth-child(-n+4)` e `.page-head + .sec .spec > .spec__row:nth-child(-n+4)`, con ritardo 150 ms + 60 ms per riga. In Projects `.project:first-child`, a 150 ms. In Contact `.terminal__line` e `.terminal__output` in ordine, con ~120 ms ciascuna.
- [ ] Diagrammi: `html.flow-ready .flow:not(.is-in) .flow__step { clip-path: inset(0 100% 0 0) }`, `.flow.is-in .flow__step` con `print-line` sfalsato di 180 ms, tutto in `no-preference`; `@media print` li mostra.
- [ ] `main.js`: se c'è IntersectionObserver, mette `flow-ready` su `<html>` e osserva ogni `.flow` (soglia 0.4); all'ingresso aggiunge `is-in` e smette di osservare.
- [ ] Checker verde. Nel browser: diagrammi nascosti prima, visibili dopo; con JS spento, visibili.

### Task 6: metadati, testi, verifica

**Files:** Modify `docs/sitemap.xml`, `docs/llms.txt`, `docs/accessibility.html`, `docs/404.html` (testo se cita Work)

- [ ] Sitemap con `projects.html`. In `llms.txt` la riga Projects, e Work diventa "professional experience".
- [ ] Accessibility: la frase sul movimento cita l'apertura delle pagine, i diagrammi e il terminale.
- [ ] Checker in entrambe le modalità verde. Nel browser (desktop 1440 e telefono 375): home, Projects, Work, Contact, hover/focus delle card, nessuno scroll orizzontale, nessun errore in console.
