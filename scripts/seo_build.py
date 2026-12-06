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
    """URL path of a course: its programme PDF (no HTML page per course)."""
    return f"/res/programmes/pdf/{c['file'][lang]}.pdf"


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


def sitemap(progs):
    today = datetime.date.today().isoformat()
    courses = [c for g in GROUPS for c in progs[g]]
    pairs = [("/", "/fr/", "1.0", "0.9")]
    def entry(u, en, frp, pr):
        alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{x}"/>' for h, x in [("en", en), ("fr", frp), ("x-default", en)])
        return f"\n  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{today}</lastmod>{alt}\n    <priority>{pr}</priority>\n  </url>"
    urls = "".join(entry(en, en, frp, p1) + entry(frp, en, frp, p2) for en, frp, p1, p2 in pairs)
    pdf = lambda u: f"\n  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{today}</lastmod>\n    <priority>0.6</priority>\n  </url>"
    urls += "".join(pdf(cpath(c, lang)) for c in courses for lang in ("en", "fr"))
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
    return files


def main():
    files = build()
    stale = [f for f, t in files.items() if not f.exists() or f.read_text(encoding="utf-8") != t]
    if "--check" in sys.argv:
        for f in stale:
            print("  out of date:", f.relative_to(ROOT), "(run python scripts/seo_build.py)")
        sys.exit(1 if stale else 0)
    for f in stale:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(files[f], encoding="utf-8", newline="\n")
        print("wrote", f.relative_to(ROOT))
    if not stale:
        print("up to date")


if __name__ == "__main__":
    main()
