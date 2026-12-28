"""
One page per course, in English and French. Called by seo_build.py.

    /training/<field>/<course>/
    /fr/formations/<domaine>/<cours>/

/training, /training/<field>, /projects... are the main page at that section: see _redirects.

The course text comes from courseHTML() in course.js, run here with node: the page and the window on the
main page are the same words from the same source (programmes.js, data.js).
"""

import json
import pathlib
import re
import subprocess
import tempfile
from html import escape, unescape
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parents[2]
DIRS = ("training", "fr/formations")  # generated folders: anything else in them is out of date
SECTION = {"en": "/training", "fr": "/fr/formations"}  # the main page, at its Training section
HOME = {"en": "/", "fr": "/fr/"}
GROUPS = ["infra", "cloud", "data", "sec", "claude"]

T = {
    "en": {
        "title": "{t} training ({h} h) · Tunisia, France",
        "mail": "Question about: {t}", "chat": "Hello Aziz, I'm interested in the {t} course.",
        "aud": "Audience:", "list": "Training programmes", "back": "Back to training programmes", "all": "Browse full catalogue", "more": "Other courses in {g} that may interest you", "claude": "Other Claude courses that may interest you", "crumbs": "Breadcrumb",
    },
    "fr": {
        "title": "Formation {t} ({h} h) · Tunisie, France",
        "mail": "Question sur la formation : {t}", "chat": "Bonjour Aziz, la formation « {t} » m’intéresse.",
        "aud": "Public :", "list": "Programmes de formation", "back": "Retour aux programmes de formation", "all": "Parcourir tout le catalogue", "more": "Autres formations en {g} qui pourraient vous intéresser", "claude": "Autres formations Claude qui pourraient vous intéresser", "crumbs": "Fil d’Ariane",
    },
}

NODE = """
var lang = 'en';
const pick = v => (v && typeof v === 'object' && !Array.isArray(v)) ? v[lang] : v;
%s
const MORE = %more;
const out = {};
for (lang of ['en', 'fr']) for (const c of Object.values(PROGS).flat())
  (out[c.n] ??= {})[lang] = { path: coursePath(c), body: courseHTML(c, MORE[c.file[lang]]), how: PUI[lang].how.map(x => x.label || x) };
process.stdout.write(JSON.stringify(out));
"""


def details():
    """{pdf name: overview, outcome and labs}, from the programme files the PDFs are made from."""
    found = {}
    for f in sorted((ROOT / "programmes").glob("*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(j, dict) or "overview" not in j:
            continue
        outcome = next((x["value"] for x in j["facts"] if x["label"] in ("Outcome", "Résultat")), None)
        rows = [[escape(r["name"], quote=False), escape(r["shows"], quote=False)] for r in (j.get("portfolio") or {}).get("rows", [])]
        if outcome and rows:
            found[j["file"].removesuffix(".docx")] = {"overview": escape(j["overview"], quote=False), "outcome": escape(outcome.rstrip("."), quote=False) + ".", "rows": rows}
    return found


def render():
    """{course number: {lang: {path, body, how}}}"""
    src = "\n".join((ROOT / f).read_text(encoding="utf-8") for f in ("programmes.js", "data.js", "course.js"))
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "pages.js"
        f.write_text(NODE.replace("%more", json.dumps(details(), ensure_ascii=False), 1).replace("%s", src, 1), encoding="utf-8")
        out = subprocess.run(["node", str(f)], capture_output=True, check=True, encoding="utf-8").stdout
    return {int(k): v for k, v in json.loads(out).items()}


def contact(html, name, t):
    """The contact window of a course page: email and WhatsApp messages that already name the course."""
    for link, key, text in (("mailto:mohamedaziz.benhaha@gmail.com", "subject", t["mail"]), ("https://wa.me/21625713413", "text", t["chat"])):
        if f'href="{link}"' not in html:
            raise SystemExit(f"course_pages: contact link not found: {link}")
        html = html.replace(f'href="{link}"', f'href="{link}?{key}={quote(text.format(t=unescape(name)))}"')
    return html


def shell(ctx, lang, title, desc, paths, ld, main, name):
    """The page around the content: head, top bar, footer. The bar, footer and contact window are the main page's own (parts())."""
    site, t, part, other = ctx["site"], T[lang], ctx["parts"][lang], "fr" if lang == "en" else "en"
    bar = re.sub(r'(id="lang" href=")[^"]*', lambda m: m.group(1) + paths[other], part["bar"], count=1)
    data = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<script>if(location.hostname.endsWith('.github.io'))location.replace('https://mohamedazizbenhaha.netlify.app'+location.pathname+location.search+location.hash)</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="author" content="Mohamed Aziz BEN HAHA">
<link rel="canonical" href="{site}{paths[lang]}">
<link rel="alternate" hreflang="en" href="{site}{paths['en']}">
<link rel="alternate" hreflang="fr" href="{site}{paths['fr']}">
<link rel="alternate" hreflang="x-default" href="{site}{paths['en']}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{site}{paths[lang]}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Mohamed Aziz BEN HAHA">
<meta property="og:locale" content="{'en_US' if lang == 'en' else 'fr_FR'}">
<meta property="og:image" content="{site}/res/og-card.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#07070a">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" href="/res/icon-192.png" sizes="192x192">
<link rel="apple-touch-icon" href="/res/apple-touch-icon.png">
<link rel="preload" href="/res/fonts/bricolage-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/{ctx['css']}">
<script type="application/ld+json">{data}</script>
</head>
<body class="co">
{part['icons']}
{bar}
<main class="co-main" id="top">
{main}
</main>
{part['motto']}
{part['foot']}
{contact(part['contact'], name, t)}
<div class="toast" id="toast" role="status"></div>
<script src="/{ctx['common']}"></script>
<script src="/{ctx['art']}"></script>
<script>
const lang = '{lang}';
store.set('lang', lang);  // the main page opens in the language read here
if (CLEAN) $$('[data-sec]').forEach(a => a.href = home() + SECTIONS[a.dataset.sec][lang === 'fr' ? 1 : 0]);
drawTray();
fitMotto(); document.fonts?.ready.then(fitMotto); addEventListener('resize', fitMotto);
</script>
</body>
</html>
"""


def parts(html, lang):
    """The main page's icons, top bar, footer and contact window, for a page elsewhere: section links lead back to it."""
    def grab(pattern):
        m = re.search(pattern, html, re.S)
        if not m:
            raise SystemExit(f"course_pages: not found in the main page: {pattern}")
        return re.sub(r' data-i18n="[^"]*"', "", m.group(0))
    bar = grab(r'<header class="nav" id="nav">.*?</header>').replace('href="#top"', f'href="{HOME[lang]}"')
    bar = re.sub(r'<a href="#(\w+)"', lambda m: f'<a href="{HOME[lang]}#{m.group(1)}" data-sec="{m.group(1)}"', bar)
    return {"bar": bar, "icons": grab(r'<svg width="0" height="0".*?\n</svg>'), "motto": grab(r'<section class="motto".*?</section>').replace(' class="reveal"', ""),
            "foot": grab(r'<footer class="foot">.*?</footer>'),
            "contact": grab(r'<dialog class="modal" id="contactDlg".*?</dialog>')}


def per_line(n):
    """Tickets on each line, full lines only: 12 = 4,4,4; 6 = 3,3; 10 = five lines of 2; 11 = 3,2,2,2,2."""
    for k in (4, 3, 2):
        if n % k == 0:
            return [k] * (n // k)
    return [3] + [2] * ((n - 3) // 2) if n > 1 else [1]


def tickets(courses, lang):
    """The tickets of the main page's Training section."""
    spans = [12 // k for k in per_line(len(courses)) for _ in range(k)]
    return '<ol class="progs open co-tkts">' + "".join(
        f'<li style="--span:{w}"><a class="prog" href="{c["path"][lang]}"><b class="hrs">{c["h"]}<small>h</small></b><span class="prog-txt"><b class="prog-h">{c["title"][lang]}</b>'
        f'<span class="prog-p">{c["sub"][lang]}</span></span></a></li>' for c, w in zip(courses, spans, strict=True)) + "</ol>"


def crumbs_ld(site, items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": site + u} for i, (n, u) in enumerate(items)]}


def build(site, progs, names, course_ld, homes, local):
    """names: {lang: {group: tab name as HTML}}; course_ld(course, lang): its schema.org node;
    homes: {lang: main page}; local(file): its name with ?v=<hash>. Returns {path: text}."""
    body = render()
    ctx = {"site": site, "parts": {lang: parts(homes[lang], lang) for lang in homes},
           "css": local("style.css"), "common": local("common.js"), "art": local("art.js")}
    files = {}
    put = lambda path, text: files.__setitem__(ROOT / path.strip("/") / "index.html", text)
    for lang in ("en", "fr"):
        t, hub = T[lang], HOME[lang] + "#training"
        for g in GROUPS:
            for c in progs[g]:
                page = body[c["n"]][lang]
                name, field = c["title"][lang], names[lang][g]
                tab = f'{hub}/{c["path"][lang].split("/")[-3]}'
                main = (f'<a class="pm-back" href="{tab}"><svg aria-hidden="true"><use href="#i-arrow"/></svg>{t["back"]}</a>\n'
                        f'<nav class="co-crumbs" aria-label="{t["crumbs"]}"><a href="{hub}">{t["list"]}</a><span>/</span><a href="{tab}">{field}</a></nav>\n'
                        f'<article class="pm-in">{page["body"]}</article>\n'
                        f'<section class="co-more"><div class="co-top"><h2 class="pm-sub">{t["claude" if g == "claude" else "more"].format(g=field)}</h2>'
                        f'<a class="co-all" href="{hub}">{t["all"]}<svg aria-hidden="true"><use href="#i-arrow"/></svg></a></div>{tickets([x for x in progs[g] if x is not c], lang)}</section>')
                ld = {"@context": "https://schema.org", "@graph": [
                    {**course_ld(c, lang), "@id": site + c["path"][lang] + "#course"},
                    {"@type": "Person", "@id": site + "/#person", "name": "Mohamed Aziz BEN HAHA", "url": site + "/"},
                    crumbs_ld(site, [(t["list"], SECTION[lang]), (unescape(name), c["path"][lang])])]}
                desc = f"{c['sub'][lang]}. {t['aud']} {c['aud'][lang]}. {' · '.join(page['how'])}"
                put(c["path"][lang], shell(ctx, lang, t["title"].format(t=name, h=c["h"]), desc, c["path"], ld, main, name))
    return files


def extra(files):
    """Pages on disk that no course produces any more (renamed or removed courses)."""
    return [f for d in DIRS for f in (ROOT / d).rglob("index.html") if f not in files] if any((ROOT / d).exists() for d in DIRS) else []
