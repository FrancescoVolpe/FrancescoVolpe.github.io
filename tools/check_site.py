#!/usr/bin/env python3
"""
Static checks for the portfolio in docs/ (no dependencies, Python 3 stdlib).

    python3 tools/check_site.py                 # links, external, h1, version
    python3 tools/check_site.py --redesign      # + redesign invariants
    python3 tools/check_site.py --redesign --page index.html

Prints one "FAIL [<check>] <path>: <message>" line per problem and exits 1,
otherwise prints "OK (<n> pages)" and exits 0. With --page, page-level checks
run on that file only and site-wide checks (tokens, banned-css, montserrat,
version) are skipped.
"""

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CSS_DIR = DOCS / "css"

EXPECTED_VERSION = "10"

TOKENS = {
    "--color-bg": "#1d1f28",
    "--color-surface": "#282a36",
    "--color-text": "#fdfdfd",
    "--color-text-2": "#bebec1",
    "--color-text-3": "#8a8ca0",
    "--color-rule": "#363949",
    "--color-accent": "#ff8037",
    "--color-error": "#ff4971",
    "--color-success": "#5adecd",
}

BANNED_CLASSES = {
    "reveal", "card", "card--interactive", "tag", "tag-list", "eyebrow",
    "btn--primary", "btn--ghost", "page-hero", "section", "section__header",
    "section__footer", "meter", "social-list", "social-links", "hero__visual",
    "project-visual",
}

NAV_HREFS = [
    "index.html", "projects.html", "experience.html", "contact.html",
    "https://github.com/FrancescoVolpe",
]
NAV_PAGES = {"index.html", "projects.html", "experience.html", "contact.html"}
# Pages that moved: they only send old links on (meta refresh), outside the nav
REDIRECTS = {
    "work.html": ("experience.html#work", "https://francescovolpe.com/experience.html"),
    "education.html": ("experience.html#education", "https://francescovolpe.com/experience.html"),
    "about.html": ("index.html#about", "https://francescovolpe.com/"),
}
THEME_COLOR = "#1d1f28"
AVAILABILITY = re.compile(r"open to (work|backend)|available from", re.I)
ABSOLUTE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.I)


class Page(HTMLParser):
    """Collects what the checks need from one HTML file."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []          # (tag, attr, value)
        self.ids = set()
        self.h1 = 0
        self.classes = set()
        self.hidden_classes = set()   # classes on elements with aria-hidden="true"
        self.class_counts = {}        # class -> number of elements
        self.media_imgs = []          # attrs of <img> inside .project__media
        self.media_videos = []        # attrs of <video> inside .project__media
        self.flows = []             # attrs of <ol class="flow">
        self.refresh = False          # <meta http-equiv="refresh">
        self._class_stack = []        # classes of the open elements
        self.has_stagger = False
        self.metas = []         # attrs dicts
        self.links = []         # <link> attrs dicts
        self.nav_hrefs = None   # hrefs inside nav#site-menu
        self.nav_current = []   # hrefs with aria-current="page" inside the nav
        self.main_hrefs = []    # hrefs inside <main>
        self.text = []
        self.jsonld = []        # contents of <script type="application/ld+json">
        self._in_jsonld = False
        self._nav_depth = 0
        self._main_depth = 0
        self._stack = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in ("br", "img", "meta", "link", "input", "source", "hr"):
            self._stack.append(tag)
            self._class_stack.append((a.get("class") or "").split())
        for cls in (a.get("class") or "").split():
            self.class_counts[cls] = self.class_counts.get(cls, 0) + 1
        if tag == "img" and any("project__media" in c for c in self._class_stack):
            self.media_imgs.append(a)
        if tag == "video" and any("project__media" in c for c in self._class_stack):
            self.media_videos.append(a)
        if tag == "ol" and "flow" in (a.get("class") or "").split():
            self.flows.append(a)
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh":
            self.refresh = True
        if "id" in a:
            self.ids.add(a["id"])
        for cls in (a.get("class") or "").split():
            self.classes.add(cls)
            if a.get("aria-hidden") == "true":
                self.hidden_classes.add(cls)
        if "data-stagger" in a:
            self.has_stagger = True
        if tag == "h1":
            self.h1 += 1
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self._in_jsonld = True
            self.jsonld.append("")
        if tag == "meta":
            self.metas.append(a)
        if tag == "link":
            self.links.append(a)
        # <link rel="canonical|alternate"> only names a URL, it loads nothing
        loads = not (tag == "link" and (a.get("rel") or "").lower() in ("canonical", "alternate"))
        for attr in ("href", "src", "poster"):
            if attr in a and tag in ("a", "link", "script", "img", "source", "video") and loads:
                self.refs.append((tag, attr, a[attr] or ""))
        if tag == "nav" and a.get("id") == "site-menu":
            self.nav_hrefs = []
            self._nav_depth = 1
        elif self._nav_depth and tag == "nav":
            self._nav_depth += 1
        if tag == "main":
            self._main_depth += 1
        if tag == "a" and "href" in a:
            if self._nav_depth:
                self.nav_hrefs.append(a["href"])
                if a.get("aria-current") == "page":
                    self.nav_current.append(a["href"])
            if self._main_depth:
                self.main_hrefs.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_jsonld = False
        if self._stack and self._stack[-1] == tag:
            self._stack.pop()
            self._class_stack.pop()
        if tag == "nav" and self._nav_depth:
            self._nav_depth -= 1
        if tag == "main" and self._main_depth:
            self._main_depth -= 1

    def handle_data(self, data):
        if self._in_jsonld:
            self.jsonld[-1] += data
            return
        self.text.append(data)


def contrast(fg, bg):
    """WCAG contrast ratio between two #rrggbb colors."""
    def luminance(hex_color):
        channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


SITE = "https://francescovolpe.com/"
NOT_INDEXED = {"404.html"}


def canonical_of(page):
    return next((l.get("href") for l in page.links if l.get("rel") == "canonical"), None)


def check_indexing(pages, fail):
    """Files that let search engines and AI crawlers find and understand the site."""
    import xml.etree.ElementTree as ET

    robots = DOCS / "robots.txt"
    if not robots.is_file():
        fail("indexing", "robots.txt", "missing")
    else:
        text = robots.read_text(encoding="utf-8")
        if "User-agent: *" not in text:
            fail("indexing", "robots.txt", "has no 'User-agent: *' group")
        if re.search(r"^\s*Disallow:\s*/\s*$", text, re.M):
            fail("indexing", "robots.txt", "blocks the whole site")
        if f"Sitemap: {SITE}sitemap.xml" not in text:
            fail("indexing", "robots.txt", f"does not point to {SITE}sitemap.xml")

    sitemap = DOCS / "sitemap.xml"
    expected = {canonical_of(p) for n, p in pages.items() if n not in NOT_INDEXED}
    if not sitemap.is_file():
        fail("indexing", "sitemap.xml", "missing")
    else:
        try:
            root = ET.parse(sitemap).getroot()
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            listed = {loc.text.strip() for loc in root.findall("s:url/s:loc", ns)}
            if listed != expected:
                fail("indexing", "sitemap.xml", f"missing {sorted(expected - listed)}, extra {sorted(listed - expected)}")
        except ET.ParseError as err:
            fail("indexing", "sitemap.xml", f"is not valid XML: {err}")

    people = []
    for block in pages["index.html"].jsonld:
        try:
            data = json.loads(block)
        except json.JSONDecodeError as err:
            fail("indexing", "index.html", f"JSON-LD is not valid JSON: {err}")
            continue
        items = data.get("@graph", [data]) if isinstance(data, dict) else data
        people += [i for i in items if isinstance(i, dict) and i.get("@type") == "Person"]
    if not any(p.get("name") == "Francesco Volpe" for p in people):
        fail("indexing", "index.html", "has no JSON-LD Person named Francesco Volpe")

    llms = DOCS / "llms.txt"
    if not llms.is_file():
        fail("indexing", "llms.txt", "missing")
    else:
        text = llms.read_text(encoding="utf-8")
        if not text.startswith("# "):
            fail("indexing", "llms.txt", "must start with a '# ' title")
        for url in re.findall(r"\]\((" + re.escape(SITE) + r"[^)]*)\)", text):
            page = url[len(SITE):].split("#")[0] or "index.html"
            if page not in pages:
                fail("indexing", "llms.txt", f"links to missing page {url}")

    if "404.html" not in pages:
        fail("indexing", "404.html", "missing")


def no_preference_spans(text):
    """(start, end) offsets of every @media (prefers-reduced-motion: no-preference) block."""
    spans = []
    for m in re.finditer(r"@media[^{]*prefers-reduced-motion:\s*no-preference[^{]*\{", text):
        depth, i = 1, m.end()
        while depth and i < len(text):
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        spans.append((m.end(), i))
    return spans


def parse(path):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    return page


def strip_query(url):
    return url.split("?", 1)[0]


def check(redesign, only):
    fails = []

    def fail(name, path, msg):
        fails.append(f"FAIL [{name}] {path}: {msg}")

    pages = {p.name: parse(p) for p in sorted(DOCS.glob("*.html"))}
    targets = [only] if only else list(pages)
    if only and only not in pages:
        fail("links", only, "page does not exist")
        return fails, 0

    # ---------- links ----------
    for name in targets:
        for tag, attr, value in pages[name].refs:
            if not value or ABSOLUTE.match(value):
                continue
            path_part, _, frag = value.partition("#")
            path_part = strip_query(path_part)
            if path_part.startswith("/"):
                # root-relative (used by 404.html): "/" is the home page
                path_part = path_part.lstrip("/") or "index.html"
            target = name if not path_part else path_part
            if path_part and not (DOCS / path_part).is_file():
                fail("links", name, f"<{tag} {attr}=\"{value}\"> points to a missing file")
                continue
            if frag and target.endswith(".html"):
                tpage = pages.get(Path(target).name)
                if tpage is None or frag not in tpage.ids:
                    fail("links", name, f"<{tag} {attr}=\"{value}\"> has no #{frag} in {target}")

    # ---------- external ----------
    for name in targets:
        for tag, attr, value in pages[name].refs:
            if tag != "a" and re.match(r"^(https?:)?//", value, re.I):
                fail("external", name, f"<{tag} {attr}=\"{value}\"> loads a third-party resource")
    if not only:
        for css in sorted(CSS_DIR.rglob("*.css")):
            text = css.read_text(encoding="utf-8")
            for m in re.finditer(r"(?:url\(\s*[\"']?|@import\s+[\"'])((?:https?:)?//[^\"')\s]+)", text, re.I):
                fail("external", css.relative_to(DOCS), f"loads {m.group(1)}")

    # ---------- h1 ----------
    for name in targets:
        if pages[name].h1 != 1:
            fail("h1", name, f"has {pages[name].h1} <h1> elements, expected 1")

    # ---------- version ----------
    if not only:
        versions = {}
        files = list(DOCS.glob("*.html")) + list(CSS_DIR.rglob("*.css"))
        for f in files:
            for v in re.findall(r"\?v=(\d+)", f.read_text(encoding="utf-8")):
                versions.setdefault(v, []).append(str(f.relative_to(DOCS)))
        if len(versions) > 1:
            summary = ", ".join(f"v={v} in {len(set(fs))} files" for v, fs in sorted(versions.items()))
            fail("version", "docs", f"mixed cache-busting versions: {summary}")
        if redesign and set(versions) != {EXPECTED_VERSION}:
            fail("version", "docs", f"expected only ?v={EXPECTED_VERSION}, found {sorted(versions)}")

    if not redesign:
        return fails, len(targets)

    # ---------- tokens ----------
    if not only:
        variables = (CSS_DIR / "base" / "variables.css").read_text(encoding="utf-8")
        for token, value in TOKENS.items():
            m = re.search(re.escape(token) + r"\s*:\s*([^;]+);", variables)
            if not m or m.group(1).strip().lower() != value:
                found = m.group(1).strip() if m else "missing"
                fail("tokens", "css/base/variables.css", f"{token} is {found}, expected {value}")

    # ---------- field-contrast ----------
    # Form field borders identify the field: WCAG 1.4.11 asks 3:1 against the page.
    if not only:
        variables = (CSS_DIR / "base" / "variables.css").read_text(encoding="utf-8")
        values = dict(re.findall(r"(--color-[a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{6})", variables))
        forms = re.sub(r"/\*.*?\*/", "", (CSS_DIR / "components" / "forms.css").read_text(encoding="utf-8"), flags=re.S)
        for selector, body in re.findall(r"([^{}]+)\{([^}]*)\}", forms):
            selector = " ".join(selector.split())
            if not selector.startswith(".field") or "error" in selector:
                continue
            for prop, token in re.findall(r"(border(?:-color)?)\s*:[^;]*var\((--color-[a-z0-9-]+)\)", body):
                ratio = contrast(values.get(token, "#000000"), values.get("--color-bg", "#000000"))
                if ratio < 3:
                    fail("field-contrast", "css/components/forms.css", f"{selector} {prop} uses {token} ({ratio:.2f}:1 on --color-bg, needs 3:1)")

    # ---------- banned-css ----------
    if not only:
        for css in sorted(CSS_DIR.rglob("*.css")):
            rel = css.relative_to(DOCS)
            text = re.sub(r"/\*.*?\*/", "", css.read_text(encoding="utf-8"), flags=re.S)
            for word in ("box-shadow", "gradient("):
                if word in text:
                    fail("banned-css", rel, f"uses {word}")
            for word, home in (("border-radius", "terminal.css"), ("@keyframes", "motion.css")):
                if word in text and rel.as_posix() != f"css/components/{home}":
                    fail("banned-css", rel, f"uses {word} (allowed only in components/{home})")

    # ---------- motion ----------
    # Entrance animations wait for a delay that "reduce motion" does not cancel,
    # so every animation except the blinking cursor runs only on no-preference.
    if not only:
        motion = CSS_DIR / "components" / "motion.css"
        if not motion.is_file():
            fail("motion", "css/components/motion.css", "missing")
        elif "components/motion.css" not in (CSS_DIR / "style.css").read_text(encoding="utf-8"):
            fail("motion", "css/style.css", "does not import components/motion.css")
        for css in sorted(CSS_DIR.rglob("*.css")):
            rel = css.relative_to(DOCS)
            text = re.sub(r"/\*.*?\*/", "", css.read_text(encoding="utf-8"), flags=re.S)
            spans = no_preference_spans(text)
            for m in re.finditer(r"(?<![-\w])animation(?:-name)?\s*:\s*([^;}]+)", text):
                value = m.group(1).strip()
                if value.split()[0] == "none" or re.search(r"\bblink\b", value):
                    continue
                if not any(a <= m.start() < b for a, b in spans):
                    fail("motion", rel, f"animation '{value}' runs even with reduce motion")
    if not only and motion.is_file():
        text = re.sub(r"/\*.*?\*/", "", motion.read_text(encoding="utf-8"), flags=re.S)
        spans = no_preference_spans(text)
        rules = [(m.start(), " ".join(m.group(1).split()), m.group(2))
                 for m in re.finditer(r"([^{}@]+)\{([^{}]*)\}", text)]
        selectors = " ".join(sel for _, sel, _ in rules)
        # The micro-interactions the spec asks for
        for needed in (".page-head + .sec", ".project:first-child", ".terminal__line",
                       ".flow.is-in", ".project--compact:hover .arrow",
                       ".arrow", ".ext", ".menu__ext", ".row__main::before",
                       ".menu a::after", ".footer-links a::after", ".hero__links a::after",
                       ".link-more a::after"):
            if needed not in selectors:
                fail("motion", "css/components/motion.css", f"no rule for {needed}")
        for pos, sel, body in rules:
            # Keyboard users get the same feedback as mouse users
            if ":hover" in sel and ":focus-visible" not in sel:
                fail("motion", "css/components/motion.css", f"'{sel}' reacts to :hover but not to :focus-visible")
            # Diagrams are hidden only while waiting to print, never with reduce motion
            if "flow-ready" in sel and not any(a <= pos < b for a, b in spans):
                fail("motion", "css/components/motion.css", f"'{sel}' hides diagrams even with reduce motion")
            # Hover movements stop with reduce motion
            if ":hover" in sel and re.search(r"(?<![-\w])(left|top)\s*:|translate", body):
                if not any(a <= pos < b for a, b in spans):
                    fail("motion", "css/components/motion.css", f"'{sel}' moves even with reduce motion")
    # ---------- projects ----------
    # projects.html is the case-study page; every screenshot is described and
    # sized, every diagram is named for screen readers.
    if "projects.html" in pages and (not only or only == "projects.html"):
        page = pages["projects.html"]
        if page.refresh:
            fail("projects", "projects.html", "is still a redirect")
        for anchor in ("plastic-jumper", "treenkin", "core"):
            if anchor not in page.ids:
                fail("projects", "projects.html", f"has no #{anchor}")
    for name in targets:
        for img in pages[name].media_imgs:
            for attr in ("width", "height"):
                if not (img.get(attr) or "").strip():
                    fail("projects", name, f"<img src=\"{img.get('src')}\"> in .project__media has no {attr}")
            # Case studies describe the screenshot; the home cards repeat it
            # next to a title link that already names the project (alt="").
            alt = img.get("alt")
            if alt is None or (name == "projects.html" and not alt.strip()):
                fail("projects", name, f"<img src=\"{img.get('src')}\"> in .project__media needs an alt text")
        # Recordings: sized, described, silent, and started only by main.js
        # (which respects "reduce motion" and adds the pause button); without
        # JS the native controls stay.
        for video in pages[name].media_videos:
            src = video.get("src")
            for attr in ("width", "height", "poster", "aria-label"):
                if not (video.get(attr) or "").strip():
                    fail("projects", name, f"<video src=\"{src}\"> in .project__media has no {attr}")
            for attr in ("muted", "playsinline", "controls"):
                if attr not in video:
                    fail("projects", name, f"<video src=\"{src}\"> in .project__media needs {attr}")
            for attr in ("autoplay", "loop"):
                if attr in video:
                    fail("projects", name, f"<video src=\"{src}\"> in .project__media must not {attr}: main.js plays it once")
        for ol in pages[name].flows:
            if not (ol.get("aria-label") or "").strip():
                fail("projects", name, "<ol class=\"flow\"> has no aria-label")
    if "index.html" in pages and (not only or only == "index.html"):
        compact = pages["index.html"].class_counts.get("project--compact", 0)
        if compact != 3:
            fail("projects", "index.html", f"has {compact} .project--compact cards, expected 3")

    # Diagrams wait for main.js: without it (or without IntersectionObserver)
    # nothing is hidden, and printing always shows them.
    if not only and motion.is_file():
        main_js = (DOCS / "js" / "main.js").read_text(encoding="utf-8")
        if "flow-ready" not in main_js or "IntersectionObserver" not in main_js:
            fail("motion", "js/main.js", "does not set flow-ready with an IntersectionObserver")
        motion_text = motion.read_text(encoding="utf-8")
        if not re.search(r"@media\s+print[^{]*\{[^@]*\.flow__step", motion_text):
            fail("motion", "css/components/motion.css", "diagrams are not forced visible in print")

    if not only or only == "index.html":
        if "index.html" in pages and "hero__cursor" not in pages["index.html"].hidden_classes:
            fail("motion", "index.html", 'needs a .hero__cursor with aria-hidden="true"')

    # ---------- banned-html ----------
    for name in targets:
        bad = sorted(pages[name].classes & BANNED_CLASSES)
        if bad:
            fail("banned-html", name, "uses legacy classes " + ", ".join(bad))
        if pages[name].has_stagger:
            fail("banned-html", name, "uses data-stagger")

    # ---------- montserrat ----------
    if not only:
        for f in DOCS.rglob("*"):
            if not f.is_file():
                continue
            rel = f.relative_to(DOCS)
            if "montserrat" in f.name.lower():
                fail("montserrat", rel, "file name mentions Montserrat")
            if f.suffix in (".html", ".css", ".js", ".txt", ".webmanifest"):
                if "montserrat" in f.read_text(encoding="utf-8", errors="ignore").lower():
                    fail("montserrat", rel, "mentions Montserrat")

    # ---------- nav ----------
    for name in targets:
        if pages[name].refresh:
            continue
        page = pages[name]
        nav = [h.lstrip("/") if h.startswith("/") else h for h in (page.nav_hrefs or [])]
        if nav != NAV_HREFS:
            fail("nav", name, f"nav#site-menu links are {page.nav_hrefs}, expected {NAV_HREFS}")
        expected_current = [name] if name in NAV_PAGES else []
        if page.nav_current != expected_current:
            fail("nav", name, f"aria-current links are {page.nav_current}, expected {expected_current}")

    # ---------- theme-color ----------
    for name in targets:
        colors = [m.get("content", "").lower() for m in pages[name].metas if m.get("name") == "theme-color"]
        if colors != [THEME_COLOR]:
            fail("theme-color", name, f"theme-color is {colors}, expected ['{THEME_COLOR}']")
    if not only:
        manifest = json.loads((DOCS / "images/favicon_logo/site.webmanifest").read_text(encoding="utf-8"))
        for key in ("theme_color", "background_color"):
            if manifest.get(key, "").lower() != THEME_COLOR:
                fail("theme-color", "images/favicon_logo/site.webmanifest", f"{key} is {manifest.get(key)}, expected {THEME_COLOR}")

    # ---------- projects page ----------
    # projects.html used to redirect to work.html; since the Projects spec
    # (specs/2026-12-02-projects-design.md) it is a real, indexable page.
    if "projects.html" in targets:
        page = pages["projects.html"]
        robots = [m.get("content", "") for m in page.metas if m.get("name") == "robots"]
        canonical = [l.get("href") for l in page.links if l.get("rel") == "canonical"]
        if canonical != ["https://francescovolpe.com/projects.html"]:
            fail("projects", "projects.html", f"canonical is {canonical}, expected projects.html")
        if robots:
            fail("projects", "projects.html", f"robots is {robots}, the page must be indexable")

    # ---------- indexing ----------
    # robots.txt, sitemap.xml, JSON-LD on the home, llms.txt and a 404 page
    if not only:
        check_indexing(pages, fail)

    # ---------- redirects ----------
    # Work and Education became experience.html, About moved to the home page:
    # the old URLs stay as redirects, out of the index.
    for name, (target, canonical) in REDIRECTS.items():
        if name not in targets:
            continue
        page = pages.get(name)
        if page is None:
            fail("redirects", name, "missing: old links would end on the 404 page")
            continue
        refresh = [m.get("content", "") for m in page.metas if (m.get("http-equiv") or "").lower() == "refresh"]
        if refresh != [f"0; url={target}"]:
            fail("redirects", name, f"meta refresh is {refresh}, expected ['0; url={target}']")
        if canonical_of(page) != canonical:
            fail("redirects", name, f"canonical is {canonical_of(page)}, expected {canonical}")
        if [m.get("content") for m in page.metas if m.get("name") == "robots"] != ["noindex"]:
            fail("redirects", name, "needs <meta name=\"robots\" content=\"noindex\">")

    # ---------- availability ----------
    for name in targets:
        text = " ".join(pages[name].text)
        metas = " ".join(m.get("content", "") for m in pages[name].metas)
        m = AVAILABILITY.search(text + " " + metas)
        if m:
            fail("availability", name, f"mentions availability: \"{m.group(0)}\"")

    return fails, len(targets)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--redesign", action="store_true", help="also check the redesign invariants")
    parser.add_argument("--page", metavar="FILE.html", help="limit page-level checks to one page")
    args = parser.parse_args()

    fails, count = check(args.redesign, args.page)
    if fails:
        print("\n".join(fails))
        return 1
    print(f"OK ({count} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
