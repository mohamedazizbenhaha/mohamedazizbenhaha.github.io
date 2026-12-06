"""
SEO build: structured data, crawlable course list, French page and sitemap.

    python scripts/seo_build.py          # regenerate
    python scripts/seo_build.py --check  # exit 1 if generated files are out of date (used by run_gates.py)

Reads index.html (English master), the FR dictionary in main.js and PROGS in programmes.js.
Writes: the <!--seo:ld--> and <!--seo:courses--> blocks in index.html, fr/index.html, sitemap.xml.
Facts: only what is already on the page / in content.md. No prices, no private data.
"""

import datetime
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://mohamedazizbenhaha.netlify.app"
PERSON = SITE + "/#person"
SAME_AS = [
    "https://www.linkedin.com/in/mohamed-aziz-ben-haha/",
    "https://orcid.org/0009-0003-8046-5085",
    "https://sciprofiles.com/profile/mohamed-aziz-ben-haha",
    "https://www.youtube.com/@The_Thesis_Club",
]
FR_TITLE = "Mohamed Aziz BEN HAHA · Cloud, DevOps & IA"
FR_DESC = ("Mohamed Aziz BEN HAHA : ingénieur Cloud & DevOps (CKA, AWS), formateur avec plus de 1 000 heures dispensées, "
           "doctorant en apprentissage automatique pour l’IoT embarqué (Sup’Com × École Centrale de Lyon).")
FR_OG_DESC = "Ingénieur, formateur, chercheur. Cloud & DevOps (CKA, AWS), plus de 1 000 heures de formation, doctorat en ML pour l’IoT embarqué."
GROUPS = ["infra", "cloud", "data", "sec", "acad"]


def cpath(c, lang):
    """URL path of a course page. Keep in step with openProg() in main.js."""
    return (f"/training/{c['file']['en'].lower()}/" if lang == "en" else f"/fr/formation/{c['file']['fr'].lower()}/")


def node_json(js_file, expr, start, end=None):
    """Evaluate a JS object literal from a source file with node and return it as Python data."""
    src = (ROOT / js_file).read_text(encoding="utf-8")
    i = src.index(start)
    j = src.index(end, i) + len(end) if end else len(src)
    code = src[i:j] + f";process.stdout.write(JSON.stringify({expr}))"
    with tempfile.TemporaryDirectory() as d:  # a file, not -e: Windows mangles non-ASCII argv
        f = pathlib.Path(d) / "eval.js"
        f.write_text(code, encoding="utf-8")
        out = subprocess.run(["node", str(f)], capture_output=True, check=True, encoding="utf-8").stdout
    return json.loads(out)


def load():
    fr = node_json("main.js", "FR", "const FR = {", "\n};")  # literal ends at the first line that is just };
    progs = node_json("programmes.js", "PROGS", "const PROGS = {")
    return fr, progs


def graph(progs, lang):
    en = lang == "en"
    url = SITE + ("/" if en else "/fr/")
    person = {
        "@type": "Person", "@id": PERSON, "name": "Mohamed Aziz BEN HAHA", "url": SITE + "/",
        "image": SITE + "/res/portrait.jpg",
        "jobTitle": "Cloud & DevOps Engineer, trainer, PhD candidate" if en else "Ingénieur Cloud & DevOps, formateur, doctorant",
        "description": ("Cloud & DevOps engineer (CKA, AWS), trainer and PhD candidate in machine learning for embedded IoT."
                        if en else "Ingénieur Cloud & DevOps (CKA, AWS), formateur et doctorant en apprentissage automatique pour l’IoT embarqué."),
        "affiliation": [{"@type": "CollegeOrUniversity", "name": "Sup’Com, University of Carthage"},
                        {"@type": "CollegeOrUniversity", "name": "École Centrale de Lyon"}],
        "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": "Certified Kubernetes Administrator (CKA)",
                           "recognizedBy": {"@type": "Organization", "name": "Linux Foundation"}}],
        "knowsAbout": ["Cloud computing", "DevOps", "AWS", "Azure", "Kubernetes", "Linux", "Machine learning", "Large language models", "Embedded IoT"],
        "identifier": {"@type": "PropertyValue", "propertyID": "ORCID", "value": "0009-0003-8046-5085"},
        "sameAs": SAME_AS,
    }
    courses = []
    for g in GROUPS:
        for c in progs[g]:
            courses.append({
                "@type": "Course", "name": c["title"][lang], "description": c["sub"][lang],
                "provider": {"@id": PERSON}, "inLanguage": lang, "timeRequired": f"PT{c['h']}H",
                "url": SITE + cpath(c, lang),
            })
    article = {
        "@type": "ScholarlyArticle",
        "name": "A Systematic Review of Industrial IoT Anomaly Detection and the Forensic Interpretability Gap",
        "author": {"@id": PERSON}, "datePublished": "2026", "isPartOf": {"@type": "Periodical", "name": "Electronics"},
        "sameAs": "https://doi.org/10.3390/electronics15112240",
    }
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Mohamed Aziz BEN HAHA",
         "inLanguage": ["en", "fr"], "publisher": {"@id": PERSON}},
        {"@type": "ProfilePage", "@id": url + "#page", "url": url, "inLanguage": lang, "mainEntity": person},
        {"@type": "ItemList", "name": "Training programmes" if en else "Programmes de formation",
         "numberOfItems": len(courses), "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": c} for i, c in enumerate(courses)]},
        article,
    ]}


def course_list(fr, progs, lang):
    """Crawlable list of the catalogue. <noscript>: the JS catalogue replaces it for visitors who run scripts."""
    esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")
    names = {"en": {"infra": "Infrastructure", "cloud": "Cloud & DevOps", "data": "Data & AI", "sec": "Security", "acad": "Academic"},
             "fr": {g: fr["tr." + g] for g in GROUPS}}[lang]
    out = ["<noscript>"]
    for g in GROUPS:
        out.append(f"<h3>{names[g]}</h3><ul>")
        for c in progs[g]:
            out.append(f"<li><a href=\"{cpath(c, lang)}\"><b>{esc(c['title'][lang])}</b></a> ({c['h']} h): {esc(c['sub'][lang])}</li>")
        out.append("</ul>")
    out.append("</noscript>")
    return "\n  ".join(out)


def inject(html, tag, body):
    return re.sub(rf"<!--seo:{tag}-->.*?<!--/seo:{tag}-->", lambda m: f"<!--seo:{tag}-->{body}<!--/seo:{tag}-->", html, flags=re.S)


def ld_block(data):
    return '\n<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "</script>\n"


class Spans(HTMLParser):
    """Find the inner span of every element carrying data-i18n (handles nested same-name tags)."""
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text, self.stack, self.spans = text, [], []
        self.starts = [0]
        for line in text.split("\n"):
            self.starts.append(self.starts[-1] + len(line) + 1)

    def off(self):
        l, c = self.getpos()
        return self.starts[l - 1] + c

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        raw_end = self.off() + len(self.get_starttag_text())
        if tag in ("br", "img", "meta", "link", "input", "use", "path", "circle", "rect"):
            return
        self.stack.append([tag, d.get("data-i18n"), raw_end])

    def handle_endtag(self, tag):
        while self.stack:
            t, key, inner = self.stack.pop()
            if t == tag:
                if key:
                    self.spans.append((inner, self.off(), key))
                break


def french_page(html, fr):
    p = Spans(html)
    p.feed(html)
    en_copy = {key: html[a:b] for a, b, key in p.spans}  # the toggle needs English back on a page whose HTML is French
    for a, b, key in sorted(p.spans, reverse=True):
        if key in fr:
            html = html[:a] + fr[key] + html[b:]
    html = html.replace('<html lang="en">', '<html lang="fr">', 1)
    html = re.sub(r"<title>.*?</title>", f"<title>{FR_TITLE}</title>", html, count=1)
    html = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + FR_DESC, html, count=1)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + FR_TITLE, html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + FR_OG_DESC, html, count=1)
    html = html.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{SITE}/fr/">', 1)
    html = html.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{SITE}/fr/">', 1)
    html = html.replace('content="en_US"', 'content="fr_FR"', 1).replace('<meta property="og:locale:alternate" content="fr_FR">', '<meta property="og:locale:alternate" content="en_US">', 1)
    html = html.replace("CV-Mohamed-Aziz-Ben-Haha-EN.pdf", "CV-Mohamed-Aziz-Ben-Haha.pdf")
    # this page lives one folder down: make local links absolute
    html = re.sub(r'(\b(?:src|href)=")(res/|style\.css|main\.js|programmes\.js|favicon\.ico|googleb)', r"\1/\2", html)
    html = re.sub(r'(<a\b[^>]*?\bhref=")#', r"\1/fr/#", html)
    blob = json.dumps(en_copy, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace('<script src="/programmes.js">', f'<script>window.EN_COPY={blob}</script>\n<script src="/programmes.js">', 1)
    return html


UI = {
    "en": dict(kicker="Training programme", struct="Programme structure", aud="Audience", pre="Prerequisites", cert="Certification",
               buf="Buffer", buf_f="Catch-up, revision, extra lab time", opt="optional", pdf="Preview (PDF)", book="Book", cust="Customise",
               all="All training programmes", home="Home", other="Français", t_suffix="training programme",
               bsubj="Booking request: ", subj="Custom training request: ", h="h",
               bbody='Hello Aziz,\n\nWe would like to book the "{t}" programme as described on your website.\n\nOrganisation:\nNumber of participants:\nFormat (on-site France / on-site Tunisia / remote):\nPreferred start date:\nContact person and phone:\n\nBest regards,\n',
               body='Hello Aziz,\n\nWe are interested in the "{t}" programme, adapted to our team.\n\nOrganisation:\nNumber of participants:\nCurrent level (beginner / intermediate / advanced):\nFormat (on-site France / on-site Tunisia / remote):\nTarget length and dates:\nTopics to add or remove:\n\nBest regards,\n'),
    "fr": dict(kicker="Programme de formation", struct="Structure du programme", aud="Public", pre="Prérequis", cert="Certification",
               buf="Réserve", buf_f="Rattrapage, révision, TP supplémentaires", opt="optionnel", pdf="Aperçu (PDF)", book="Réserver", cust="Personnaliser",
               all="Tous les programmes de formation", home="Accueil", other="English", t_suffix="programme de formation",
               bsubj="Demande de réservation : ", subj="Demande de formation sur mesure : ", h="h",
               bbody='Bonjour Aziz,\n\nNous souhaitons réserver le programme « {t} » tel que décrit sur votre site.\n\nOrganisation :\nNombre de participants :\nFormat (sur site France / sur site Tunisie / à distance) :\nDate de début souhaitée :\nPersonne à contacter et téléphone :\n\nCordialement,\n',
               body='Bonjour Aziz,\n\nNous sommes intéressés par le programme « {t} », adapté à notre équipe.\n\nOrganisation :\nNombre de participants :\nNiveau actuel (débutant / intermédiaire / avancé) :\nFormat (sur site France / sur site Tunisie / à distance) :\nDurée et dates souhaitées :\nSujets à ajouter ou retirer :\n\nCordialement,\n'),
}
SPRITE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
          '<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>'
          '<symbol id="i-mail" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></symbol>'
          '<symbol id="i-ext" viewBox="0 0 24 24"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></symbol></svg>')


def course_page(c, lang, fr):
    from urllib.parse import quote
    from html import escape as e
    u, other = UI[lang], ("fr" if lang == "en" else "en")
    t, sub = c["title"][lang], c["sub"][lang]
    url, ourl = SITE + cpath(c, lang), SITE + cpath(c, other)
    en_url, fr_url = (url, ourl) if lang == "en" else (ourl, url)
    home, hq = ("/" if lang == "en" else "/fr/"), "#training"
    title = (f"{t} · {c['h']} h training programme" if lang == "en" else f"{t} · programme de formation de {c['h']} h") + " · Mohamed Aziz BEN HAHA"
    desc = f"{sub}. {c['h']} h. {c['aud'][lang]}."
    mail = lambda subj, body: "mailto:mohamedaziz.benhaha@gmail.com?subject=" + quote(subj + t) + "&body=" + quote(body.format(t=t))
    facts = [(u["aud"], e(c["aud"][lang])), (u["pre"], e(c["pre"][lang]))]
    if c.get("cert"):
        facts.append((u["cert"], "<br>".join(e(x) for x in c["cert"][lang])))
    phases = "".join(
        f"<li><b>{e(n[lang])}{' <em>(' + u['opt'] + ')</em>' if o else ''}</b><span>{e(fo[lang])}</span><i>{h} h</i></li>" for n, fo, h, o in c["ph"])
    if c.get("buf"):
        phases += f"<li class=\"buf\"><b>{u['buf']}</b><span>{u['buf_f']}</span><i>{c['buf']} h</i></li>"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Course", "name": t, "description": f"{sub}. {c['aud'][lang]}.", "url": url, "inLanguage": lang,
         "timeRequired": f"PT{c['h']}H", "provider": {"@type": "Person", "@id": PERSON, "name": "Mohamed Aziz BEN HAHA", "url": SITE + "/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u["home"], "item": SITE + home},
            {"@type": "ListItem", "position": 2, "name": u["all"], "item": SITE + home + hq},
            {"@type": "ListItem", "position": 3, "name": t, "item": url}]}]}
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc, quote=True)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="fr" href="{fr_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<meta property="og:title" content="{e(t, quote=True)} · {c['h']} h">
<meta property="og:description" content="{e(sub, quote=True)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}/res/og-card.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/style.css">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body class="cbody">
{SPRITE}
<header class="nav solid" id="nav">
  <a class="brand" href="{home}" aria-label="{u['home']}"><img src="/res/logo.svg" alt="" width="34" height="32"><span>Mohamed Aziz BEN HAHA</span></a>
  <div class="nav-end"><a class="lang cp-lang" href="{cpath(c, other)}" hreflang="{other}" lang="{other}">{u['other']}</a></div>
</header>
<main class="cpage">
  <a class="pm-back cp-back" href="{home}{hq}"><svg><use href="#i-arrow"/></svg>{u['all']}</a>
  <header class="pm-head"><b class="hrs">{c['h']}<small>{u['h']}</small></b><div><p class="pm-kicker">{u['kicker']}{' · +' + str(c['opt']) + ' h ' + u['opt'] if c.get('opt') else ''}</p><h1>{e(t)}</h1></div></header>
  <p class="pm-lede">{e(sub)}</p>
  <dl class="pm-facts">{''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)}</dl>
  <h2 class="pm-sub">{u['struct']}</h2>
  <ol class="pm-phases">{phases}</ol>
  <div class="pm-actions">
    <a class="btn btn-gold" href="/res/programmes/pdf/{c['file'][lang]}.pdf" target="_blank" rel="noopener"><svg><use href="#i-ext"/></svg><span>{u['pdf']}</span></a>
    <a class="btn btn-ghost" href="{e(mail(u['bsubj'], u['bbody']), quote=True)}"><svg><use href="#i-mail"/></svg><span>{u['book']}</span></a>
    <a class="btn btn-ghost" href="{e(mail(u['subj'], u['body']), quote=True)}"><svg><use href="#i-arrow"/></svg><span>{u['cust']}</span></a>
  </div>
</main>
</body>
</html>
"""


def sitemap(progs):
    today = datetime.date.today().isoformat()
    courses = [c for g in GROUPS for c in progs[g]]
    pairs = [("/", "/fr/", "1.0", "0.9")] + [(cpath(c, "en"), cpath(c, "fr"), "0.7", "0.7") for c in courses]
    def entry(u, en, frp, pr):
        alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{x}"/>' for h, x in [("en", en), ("fr", frp), ("x-default", en)])
        return f"\n  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{today}</lastmod>{alt}\n    <priority>{pr}</priority>\n  </url>"
    urls = "".join(entry(en, en, frp, p1) + entry(frp, en, frp, p2) for en, frp, p1, p2 in pairs)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}\n</urlset>\n')


def build():
    fr, progs = load()
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    en = inject(inject(html, "ld", ld_block(graph(progs, "en"))), "courses", course_list(fr, progs, "en"))
    fr_html = french_page(inject(inject(en, "ld", ld_block(graph(progs, "fr"))), "courses", course_list(fr, progs, "fr")), fr)
    old_sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8") if (ROOT / "sitemap.xml").exists() else ""
    sm = sitemap(progs)
    # keep lastmod stable when nothing else changed, so --check does not fail every midnight
    if re.sub(r"<lastmod>.*?</lastmod>", "", old_sm) == re.sub(r"<lastmod>.*?</lastmod>", "", sm):
        sm = old_sm
    files = {ROOT / "index.html": en, ROOT / "fr" / "index.html": fr_html, ROOT / "sitemap.xml": sm}
    for g in GROUPS:
        for c in progs[g]:
            for lang in ("en", "fr"):
                files[ROOT / cpath(c, lang).strip("/") / "index.html"] = course_page(c, lang, fr)
    return files


def main():
    files = build()
    stale = [f for f, t in files.items() if not f.exists() or f.read_text(encoding="utf-8") != t]
    orphans = [f for d in ("training", "fr/formation") for f in (ROOT / d).glob("*/index.html") if f not in files]
    if "--check" in sys.argv:
        for f in stale:
            print("  out of date:", f.relative_to(ROOT), "(run python scripts/seo_build.py)")
        for f in orphans:
            print("  orphan page:", f.relative_to(ROOT), "(run python scripts/seo_build.py)")
        sys.exit(1 if stale or orphans else 0)
    for f in orphans:  # a course that left the catalogue
        f.unlink()
        f.parent.rmdir()
        print("removed", f.relative_to(ROOT))
    for f in stale:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(files[f], encoding="utf-8", newline="\n")
        print("wrote", f.relative_to(ROOT))
    if not stale and not orphans:
        print("up to date")


if __name__ == "__main__":
    main()
