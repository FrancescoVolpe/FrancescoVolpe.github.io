# Movimento: piano di implementazione

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** apertura "stampata" della hero in home e micro-interazioni su tutto il sito, senza tornare all'effetto fatto in serie della versione vecchia.

**Architecture:** solo CSS, in un nuovo `docs/css/components/motion.css` (keyframe, frecce, sottolineature, barretta delle righe, apertura della hero) più il pannello del menu in `layout/header.css`. Un solo cambio HTML: il cursore nella hero. JavaScript resta com'è.

**Tech Stack:** HTML/CSS statici su GitHub Pages, `tools/check_site.py` (Python stdlib) come test.

**Spec:** `specs/2026-12-02-motion-design.md`

## Global Constraints

- Tutto ciò che si sposta o compare in ritardo sta dentro `@media (prefers-reduced-motion: no-preference)`.
- Nessun lampeggio oltre 5 secondi: il cursore usa `blink 1s steps(1) 5`.
- `h1` e `.hero__role` non vengono mai animati né ritardati.
- Vietati `box-shadow` e `gradient(`. `border-radius` è ammesso solo in `terminal.css`, `@keyframes` solo in `components/motion.css`.
- Durate: micro-interazioni ~0,2 s. Apertura della hero sotto ~0,8 s in tutto.
- Versione cache `?v=7` ovunque (HTML, `style.css`, `EXPECTED_VERSION`).

## Review Focus

- Focus da tastiera: frecce, sottolineature e barretta devono reagire a `:focus-visible` come a `:hover`, e l'outline di focus non deve essere tagliato dal `clip-path` della hero.
- "Riduci movimento" attivo: la scheda della hero è visibile subito e nessuna freccia si sposta.
- Link `↗` (`.ext`, `.menu__ext`): lo spazio prima della freccia resta.
- Menu mobile (≤860px, JS attivo): il pannello chiuso non è raggiungibile col Tab (`visibility: hidden` dopo la transizione) e Esc/click fuori funzionano come prima.
- Senza JS (menu che va a capo): le sottolineature non escono dal layout a capo.

---

### Task 1: checker e versione cache

**Files:**
- Modify: `tools/check_site.py` (`EXPECTED_VERSION`, regola `banned-css`, nuovo controllo `motion`)
- Modify: tutti i `docs/*.html` e `docs/css/style.css` (`?v=6` → `?v=7`)

- [ ] Nel checker: `EXPECTED_VERSION = "7"`. `@keyframes` ammesso solo in `css/components/motion.css`, `border-radius` solo in `terminal.css`. Nuovo controllo `motion`: `motion.css` esiste, contiene `prefers-reduced-motion: no-preference` ed è importato da `style.css`. In `index.html` c'è un `.hero__cursor` con `aria-hidden="true"`.
- [ ] Esegui `python3 tools/check_site.py --redesign`. Atteso: FAIL `version`, `motion` e `banned-css` (keyframe `blink` ancora in `terminal.css`).
- [ ] Porta `?v=6` a `?v=7` ovunque.

### Task 2: motion.css, apertura della hero e cursore

**Files:**
- Create: `docs/css/components/motion.css`
- Modify: `docs/css/style.css` (import dopo `forms.css`), `docs/css/components/terminal.css` (sposta `@keyframes blink` in `motion.css`), `docs/css/base/variables.css` (token `--color-cursor: #c574dd`, commento del movimento), `docs/index.html` (cursore), `docs/css/pages/home.css` (`.hero__cursor`)

- [ ] `<span class="hero__cursor" aria-hidden="true"></span>` alla fine di `.hero__role`. Stile come `.terminal__cursor` (blocco ~0.55em × 1.1em, `--color-cursor`, `animation: blink 1s steps(1) 5`). `terminal.css` usa il token.
- [ ] Keyframe `print-line` (`clip-path: inset(0 100% 0 0)` → `inset(0)`). `.hero__spec .spec__row:nth-child(n)` con ritardo `150ms + (n-1)·60ms`, durata 0,22 s, fill `backwards`. `.hero__links` per ultimo. Tutto in `no-preference`.

### Task 3: micro-interazioni

**Files:**
- Modify: `docs/css/components/motion.css`, `docs/css/components/sections.css` (togli l'underline al passaggio del mouse da `.link-more a`), `docs/css/layout/header.css`

- [ ] `.arrow`, `.ext`, `.menu__ext`: `position: relative`, transizione su `left`/`top`. `a:hover`/`a:focus-visible` → `.arrow { left: 3px }` e `.ext, .menu__ext { left: 2px; top: -2px }`.
- [ ] Sottolineatura che cresce: `::after` (1px, `currentColor`, `scaleX(0)` → `1`, origine a sinistra) su `.menu a`, `.footer-links a`, `.hero__links a`, `.contact-links a`, `.link-more a`. I link prendono `position: relative`.
- [ ] Barretta delle righe: `.row__main { position: relative }`, `::before` a `left: -0.9em`, 2px, `--color-accent`, `scaleY(0)` → `1` dall'alto, attivata da `.row:has(.row__title a:hover, .row__title a:focus-visible)`. Solo con `(hover: hover)` o focus.
- [ ] Menu mobile in `header.css`: pannello `opacity: 0; transform: translateY(-6px)`, transizione 0,2 s con `visibility 0s linear 0.2s`. Aperto: `opacity: 1; transform: none; visibility: visible` con `transition-delay: 0s`. Le barre dell'hamburger hanno una transizione su `transform`/`opacity`.

### Task 4: testi e verifica

**Files:**
- Modify: `docs/accessibility.html` (riga sul movimento), `specs/2026-12-02-portfolio-redesign-design.md` (sezione Movimento rimanda alla nuova spec)

- [ ] Nuova frase in `accessibility.html`: le animazioni sono brevi e decorative, la scheda della home compare riga per riga in meno di un secondo, i cursori lampeggiano cinque volte e si fermano, i link si muovono di pochi pixel, e con "reduce motion" tutto questo è spento.
- [ ] Esegui `python3 tools/check_site.py --redesign`. Atteso: `OK (9 pages)`.
- [ ] Nel browser (server `portfolio`): apertura della home, hover/focus su frecce, righe e nav, menu a 375px, e "reduce motion" emulato.
