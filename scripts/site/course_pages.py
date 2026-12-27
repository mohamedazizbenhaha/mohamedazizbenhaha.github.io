"""
One page per course, in English and French, plus one list page per language. Called by seo_build.py.

    /training/<field>/<course>/            /training/
    /fr/formations/<domaine>/<cours>/      /fr/formations/

The course text comes from courseHTML() in course.js, run here with node: the page and the window on the
main page are the same words from the same source (programmes.js, data.js).
"""

import json
import pathlib
import re
import subprocess
import tempfile
from html import escape

ROOT = pathlib.Path(__file__).resolve().parents[2]
DIRS = ("training", "fr/formations")  # generated folders: anything else in them is out of date
HUB = {"en": "/training/", "fr": "/fr/formations/"}
HOME = {"en": "/", "fr": "/fr/"}
GROUPS = ["infra", "cloud", "data", "sec", "claude"]
ICONS = ("i-mail", "i-arrow", "i-ext")

T = {
    "en": {
        "title": "{t} training ({h} h) · Tunisia, France",
        "hub_title": "IT training programmes: Cloud, DevOps, AI, cybersecurity · Mohamed Aziz BEN HAHA",
        "hub_desc": "{n} training programmes in Linux, networking, cloud, DevOps, data, AI, cybersecurity and Claude, on-site in Tunisia or France, or remote.",
        "aud": "Audience:", "hub_h1": "Training programmes", "all": "All {n} programmes", "more": "Other courses: {g}", "crumbs": "Breadcrumb",
        "contact": "Contact me", "contact_s": "Contact", "rights": "All rights reserved.", "switch": "Passer en français",
        "who": "Cloud &amp; DevOps engineer (CKA, AWS), 1,000+ training hours.", "site": "See the full site",
    },
    "fr": {
        "title": "Formation {t} ({h} h) · Tunisie, France",
        "hub_title": "Formations informatiques : Cloud, DevOps, IA, cybersécurité · Mohamed Aziz BEN HAHA",
        "hub_desc": "{n} programmes de formation en Linux, réseaux, cloud, DevOps, données, IA, cybersécurité et Claude, sur site en Tunisie ou en France, ou à distance.",
        "aud": "Public :", "hub_h1": "Programmes de formation", "all": "Les {n} programmes", "more": "Autres formations : {g}", "crumbs": "Fil d’Ariane",
        "contact": "Me contacter", "contact_s": "Contact", "rights": "Tous droits réservés.", "switch": "Switch to English",
        "who": "Ingénieur Cloud &amp; DevOps (CKA, AWS), plus de 1 000 heures de formation.", "site": "Voir le site complet",
    },
}

NODE = """
var lang = 'en';
const pick = v => (v && typeof v === 'object' && !Array.isArray(v)) ? v[lang] : v;
%s
const out = {};
for (lang of ['en', 'fr']) for (const c of Object.values(PROGS).flat())
  (out[c.n] ??= {})[lang] = { path: coursePath(c), body: courseHTML(c, true), how: PUI[lang].how };
process.stdout.write(JSON.stringify(out));
"""


def render():
    """{course number: {lang: {path, body, how}}}"""
    src = "\n".join((ROOT / f).read_text(encoding="utf-8") for f in ("programmes.js", "data.js", "course.js"))
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "pages.js"
        f.write_text(NODE.replace("%s", src, 1), encoding="utf-8")
        out = subprocess.run(["node", str(f)], capture_output=True, check=True, encoding="utf-8").stdout
    return {int(k): v for k, v in json.loads(out).items()}


def shell(ctx, lang, title, desc, paths, ld, main):
    """The page around the content: head, top bar, footer. No main.js: these pages only need the box widths."""
    site, t, other = ctx["site"], T[lang], "fr" if lang == "en" else "en"
    on = lambda x: ' class="on"' if x == lang else ""
    data = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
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
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{ctx['icons']}</svg>
<header class="nav solid">
  <a class="brand" href="{HOME[lang]}" aria-label="Mohamed Aziz BEN HAHA"><img src="/res/logo.svg" alt="" width="34" height="32"><span>Mohamed Aziz BEN HAHA</span></a>
  <div class="nav-end">
    <a class="lang" id="lang" href="{paths[other]}" hreflang="{other}" lang="{other}" aria-label="{t['switch']}"><span{on('en')}>EN</span><span{on('fr')}>FR</span></a>
    <a class="btn btn-gold btn-sm" href="{HOME[lang]}#contact"><span class="lg">{t['contact']}</span><span class="sm">{t['contact_s']}</span></a>
  </div>
</header>
<main class="co-main">
{main}
<p class="co-who"><b>Mohamed Aziz BEN HAHA</b> {t['who']} <a href="{HOME[lang]}">{t['site']}<svg aria-hidden="true"><use href="#i-arrow"/></svg></a></p>
</main>
<footer class="foot"><div class="foot-in"><p class="foot-copy"><a href="{HOME[lang]}" aria-label="Mohamed Aziz BEN HAHA"><img src="/res/logo.svg" alt="" width="31" height="29"></a><span>© {ctx['year']} Mohamed Aziz BEN HAHA. {t['rights']}</span></p></div></footer>
<script src="/{ctx['js']}"></script>
<script>
/* the main page opens in the language read here */
try {{ localStorage.setItem('lang', '{lang}') }} catch {{}}
if (document.querySelector('.pm-facts')) {{
  const fit = () => fitFacts(document);
  fit(); document.fonts?.ready.then(fit); addEventListener('resize', fit);
}}
</script>
</body>
</html>
"""


def rows(courses, lang):
    return '<ul class="co-list">' + "".join(
        f'<li><a href="{c["path"][lang]}"><b>{c["title"][lang]}</b><span>{c["sub"][lang]}</span><i>{c["h"]} h</i></a></li>' for c in courses) + "</ul>"


def crumbs_ld(site, items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": site + u} for i, (n, u) in enumerate(items)]}


def build(site, progs, names, course_ld, css, js, icons, year):
    """names: {lang: {group: tab name as HTML}}; course_ld(course, lang): its schema.org node. Returns {path: text}."""
    from html import unescape
    body = render()
    ctx = {"site": site, "css": css, "js": js, "icons": icons, "year": year}
    every = [c for g in GROUPS for c in progs[g]]
    files = {}
    put = lambda path, text: files.__setitem__(ROOT / path.strip("/") / "index.html", text)
    for lang in ("en", "fr"):
        t, hub, allof = T[lang], HUB[lang], T[lang]["all"].format(n=len(every))
        for g in GROUPS:
            for c in progs[g]:
                page = body[c["n"]][lang]
                name, field = c["title"][lang], names[lang][g]
                main = (f'<nav class="co-crumbs" aria-label="{t["crumbs"]}"><a href="{hub}">{t["hub_h1"]}</a><span>/</span><a href="{hub}#{g}">{field}</a></nav>\n'
                        f'<article class="pm-in">{page["body"]}</article>\n'
                        f'<section class="co-more"><h2 class="pm-sub">{t["more"].format(g=field)}</h2>{rows([x for x in progs[g] if x is not c], lang)}'
                        f'<p class="co-all"><a href="{hub}">{allof}<svg aria-hidden="true"><use href="#i-arrow"/></svg></a></p></section>')
                ld = {"@context": "https://schema.org", "@graph": [
                    {**course_ld(c, lang), "@id": site + c["path"][lang] + "#course"},
                    {"@type": "Person", "@id": site + "/#person", "name": "Mohamed Aziz BEN HAHA", "url": site + "/"},
                    crumbs_ld(site, [(t["hub_h1"], hub), (unescape(name), c["path"][lang])])]}
                desc = f"{c['sub'][lang]}. {t['aud']} {c['aud'][lang]}. {' · '.join(page['how'])}"
                put(c["path"][lang], shell(ctx, lang, t["title"].format(t=name, h=c["h"]), desc, c["path"], ld, main))
        main = (f'<h1 class="co-h1">{t["hub_h1"]}</h1>\n' + "\n".join(
            f'<section class="co-more" id="{g}"><h2 class="pm-sub">{names[lang][g]}</h2>{rows(progs[g], lang)}</section>' for g in GROUPS))
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": t["hub_h1"], "numberOfItems": len(every),
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": site + c["path"][lang]} for i, c in enumerate(every)]}
        put(hub, shell(ctx, lang, t["hub_title"], t["hub_desc"].format(n=len(every)), HUB, ld, main))
    return files


def extra(files):
    """Pages on disk that no course produces any more (renamed or removed courses)."""
    return [f for d in DIRS for f in (ROOT / d).rglob("index.html") if f not in files] if any((ROOT / d).exists() for d in DIRS) else []


def icons_from(html):
    found = [re.search(rf'<symbol id="{i}".*?</symbol>', html, re.S) for i in ICONS]
    if not all(found):
        raise SystemExit("course_pages: an icon used on the course pages is missing from index.html")
    return "".join(m.group(0) for m in found)
