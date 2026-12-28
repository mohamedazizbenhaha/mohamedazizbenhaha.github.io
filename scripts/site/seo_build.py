"""
SEO build: structured data, crawlable course list, French page and sitemap.

    python scripts/site/seo_build.py          # regenerate
    python scripts/site/seo_build.py --check  # exit 1 if generated files are out of date (used by run_gates.py)
    python scripts/site/seo_build.py --domain https://example.com   # move the site: rewrites index.html, robots.txt, then regenerates

Reads index.html (English master), the FR dictionary and EXP in data.js and PROGS in programmes.js.
Writes: the <!--seo:ld--> and <!--seo:courses--> blocks in index.html, fr/index.html, sitemap.xml,
and one page per course in training/ and fr/formations/ (course_pages.py).
Facts: only what is already on the page / in content.md. No prices, no private data.
"""

import argparse
import datetime
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

import course_pages

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE_FILE = ROOT / "scripts" / "site" / "site_url.txt"  # the live address; change it with --domain
SITE = SITE_FILE.read_text(encoding="utf-8").strip().rstrip("/")
PERSON = SITE + "/#person"
SAME_AS = [
    "https://www.linkedin.com/in/mohamed-aziz-ben-haha/",
    "https://orcid.org/0009-0003-8046-5085",
    "https://sciprofiles.com/profile/mohamed-aziz-ben-haha",
    "https://github.com/mohamedazizbenhaha",
    "https://www.youtube.com/@mohamed_aziz_ben_haha",
]
FR_TITLE = "Mohamed Aziz BEN HAHA · Formateur Cloud, DevOps & IA (Tunisie, France)"
FR_DESC = ("Mohamed Aziz BEN HAHA : ingénieur Cloud & DevOps (CKA, AWS) et formateur IT en Tunisie et en France : DevOps, Kubernetes, AWS, Azure, "
           "Linux, réseaux, cybersécurité, IA et Claude, pour entreprises, centres de formation et universités. Doctorant en machine learning "
           "pour l’IoT embarqué (Sup’Com × École Centrale de Lyon).")
FR_OG_DESC = ("Formateur Cloud, DevOps et IA en Tunisie et en France. Ingénieur (CKA, AWS), plus de 1 000 heures de formation, "
              "doctorat en ML pour l’IoT embarqué.")
# mirrors the eight certificate cards in index.html (build() checks the count)
CERTS = [
    ("Certified Kubernetes Administrator (CKA)", "Linux Foundation"),
    ("LPI DevOps Tools Engineer", "Linux Professional Institute"),
    ("Red Hat Certified System Administrator (RHCSA)", "Red Hat"),
    ("CCNAv7", "Cisco"),
    ("Microsoft Azure Administrator Associate (AZ-104)", "Microsoft"),
    ("AWS Certified Cloud Practitioner", "Amazon Web Services"),
    ("AWS Certified Solutions Architect – Associate", "Amazon Web Services"),
    ("AWS Certified SysOps Administrator – Associate", "Amazon Web Services"),
]
GROUPS = ["infra", "cloud", "data", "sec", "claude"]


def cpath(c, lang):
    """URL path of a course's own page (set in build() from course.js)."""
    return c["path"][lang]


def course_node(c, lang):
    """schema.org Course, used on the main page's list and on the course's own page."""
    return {
        "@type": "Course", "name": c["title"][lang], "description": c["sub"][lang],
        "provider": {"@id": PERSON}, "inLanguage": ["en", "fr"], "timeRequired": f"PT{c['h']}H",
        "url": SITE + cpath(c, lang),
        "audience": {"@type": "Audience", "audienceType": c["aud"][lang]},
        "coursePrerequisites": c["pre"][lang],
        "hasCourseInstance": {"@type": "CourseInstance", "courseMode": ["onsite", "online"], "maximumAttendeeCapacity": 8, "instructor": {"@id": PERSON}},
        **({"educationalCredentialAwarded": "; ".join(c["cert"][lang])} if c.get("cert") else {}),
    }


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
    fr = node_json("data.js", "FR", "const FR = {", "\n};")  # literal ends at the first line that is just };
    progs = node_json("programmes.js", "PROGS", "const PROGS = {")
    exp = node_json("data.js", "EXP", "const EXP = {", "\n};")
    return fr, progs, exp


def pick(v, lang):
    return v[lang] if isinstance(v, dict) else v


def knows(progs, exp, lang):
    """Topics: the course titles and every tool named in the work history."""
    base = ["Cloud computing", "DevOps", "AWS", "Azure", "Kubernetes", "Linux", "Machine learning", "Large language models", "Embedded IoT"]
    titles = [c["title"][lang] for g in GROUPS for c in progs[g]]
    tools = [t for g in ("ind", "uni", "pro", "pfe") for e in exp[g] for t in e[4]]
    return list(dict.fromkeys(base + titles + tools))


def graph(progs, lang, exp):
    en = lang == "en"
    url = SITE + ("/" if en else "/fr/")
    person = {
        "@type": "Person", "@id": PERSON, "name": "Mohamed Aziz BEN HAHA", "url": SITE + "/", "email": "mohamedaziz.benhaha@gmail.com",
        "image": SITE + "/res/portrait.jpg",
        "jobTitle": "Cloud & DevOps Engineer, trainer, PhD candidate" if en else "Ingénieur Cloud & DevOps, formateur, doctorant",
        "description": ("Cloud & DevOps engineer (CKA, AWS), IT trainer in Tunisia and France (DevOps, Kubernetes, AWS, Azure, Linux, networking, "
                        "cybersecurity, AI) and PhD candidate in machine learning for embedded IoT at Sup’Com and École Centrale de Lyon."
                        if en else "Ingénieur Cloud & DevOps (CKA, AWS), formateur IT en Tunisie et en France (DevOps, Kubernetes, AWS, Azure, Linux, réseaux, "
                        "cybersécurité, IA) et doctorant en machine learning pour l’IoT embarqué à Sup’Com et à l’École Centrale de Lyon."),
        "affiliation": [{"@type": "CollegeOrUniversity", "name": "Sup’Com, University of Carthage"},
                        {"@type": "CollegeOrUniversity", "name": "École Centrale de Lyon"}],  # current ones only: past employers are in the Experience text
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": "ESPRIT (École Supérieure Privée d’Ingénierie et de Technologies)"},
                     {"@type": "CollegeOrUniversity", "name": "Faculté de Médecine de Tunis"}],
        "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": n, "credentialCategory": "certificate",
                           "recognizedBy": {"@type": "Organization", "name": o}} for n, o in CERTS],
        "knowsAbout": knows(progs, exp, lang),
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {
                "@type": "Service", "serviceType": "IT training" if en else "Formation informatique",
                "name": "Cloud, DevOps and AI training" if en else "Formation Cloud, DevOps et IA",
                "description": ("Training programmes for companies, training centres and universities, on-site in France or Tunisia, or remote."
                                if en else "Programmes de formation pour entreprises, centres de formation et universités, sur site en France ou en Tunisie, ou à distance."),
                "areaServed": [{"@type": "Country", "name": "Tunisia"}, {"@type": "Country", "name": "France"}],
                "provider": {"@id": PERSON}}},
            {"@type": "Offer", "itemOffered": {
                "@type": "Service", "serviceType": "Cloud and DevOps consulting" if en else "Conseil Cloud et DevOps",
                "name": "Cloud, DevOps and AI missions" if en else "Missions Cloud, DevOps et IA",
                "areaServed": [{"@type": "Country", "name": "Tunisia"}, {"@type": "Country", "name": "France"}],
                "provider": {"@id": PERSON}}}],
        "identifier": {"@type": "PropertyValue", "propertyID": "ORCID", "value": "0009-0003-8046-5085"},
        "sameAs": SAME_AS,
    }
    courses = [course_node(c, lang) for g in GROUPS for c in progs[g]]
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
    """Crawlable catalogue with each outline (the programme dialog shows the same facts). <noscript>: JS users never see it."""
    from html import escape as e
    names = {"en": {"infra": "Infrastructure", "cloud": "Cloud & DevOps", "data": "Data & AI", "sec": "Security", "claude": "Claude"},
             "fr": {g: fr["tr." + g] for g in GROUPS}}[lang]
    words = {"en": ("Audience", "Prerequisites", "Certification", "Buffer", "optional"),
         "fr": ("Public", "Prérequis", "Certification", "Réserve", "optionnel")}[lang]
    out = ["<noscript>"]
    for g in GROUPS:
        out.append(f"<h3>{names[g]}</h3><ul>")
        for c in progs[g]:
            cert = f" {words[2]}: {e(' / '.join(c['cert'][lang]))}." if c.get("cert") else ""
            ph = "".join(f"<li>{e(n[lang])}{' (' + words[4] + ')' if o else ''} ({h} h): {e(fo[lang])}</li>" for n, fo, h, o in c["ph"])
            out.append(f"<li><a href=\"{cpath(c, lang)}\"><b>{e(c['title'][lang])}</b></a> ({c['h']} h): {e(c['sub'][lang])}. "
                       f"{words[0]}: {e(c['aud'][lang])}. {words[1]}: {e(c['pre'][lang])}.{cert}<ol>{ph}</ol></li>")
        out.append("</ul>")
    out.append("</noscript>")
    return "\n  ".join(out)


def exp_list(fr, exp, lang):
    """Crawlable copy of the Experience section (the page builds it with JS). <noscript>: same words, nothing new."""
    from html import escape as e
    names = {"en": {"ind": "Industry", "uni": "Universities", "pro": "Professional training", "pfe": "Supervision"},
             "fr": {g: fr["exp." + g] for g in ("ind", "uni", "pro", "pfe")}}[lang]
    out = ["<noscript>"]
    for g in ("ind", "uni", "pro", "pfe"):
        out.append(f"<h3>{names[g]}</h3><ul>")
        for org, role, dates, pts, stack in exp[g]:
            items = "".join(f"<li>{e(x)}</li>" for x in pick(pts, lang))
            out.append(f"<li><b>{e(pick(org, lang))}</b> · {e(pick(role, lang))} · {e(pick(dates, lang))}<ul>{items}</ul>"
                       f"<p>{e(', '.join(stack))}</p></li>")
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
        line, column = self.getpos()
        return self.starts[line - 1] + column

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
    from html import escape
    first = node_json("data.js", "ROLES", "const ROLES = {", "\n};")["fr"][0]  # the headline before the script runs; words from data.js only
    html, n = re.subn(r'(<span class="rot" id="rot">)[^<]*', lambda m: m.group(1) + escape(first, quote=False), html)
    if n != 1:
        raise SystemExit("seo_build: headline not found, /fr/ would start in English")
    p = Spans(html)
    p.feed(html)
    en_copy = {key: html[a:b] for a, b, key in p.spans}  # the toggle needs English back on a page whose HTML is French
    for a, b, key in sorted(p.spans, reverse=True):
        if key in fr:
            html = html[:a] + fr[key] + html[b:]
    for a, b in node_json("data.js", "LABELS", "const LABELS = {", "\n};").items():
        html, n = re.subn(rf'((?:aria-label|alt)="){re.escape(a)}"', lambda m, b=b: m.group(1) + b + '"', html)
        if not n:
            raise SystemExit(f"seo_build: label not found on the page: {a}")
    html = html.replace('<html lang="en">', '<html lang="fr">', 1)
    html = re.sub(r"<title>.*?</title>", f"<title>{FR_TITLE}</title>", html, count=1)
    html = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + FR_DESC, html, count=1)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + FR_TITLE, html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + FR_OG_DESC, html, count=1)
    html = html.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{SITE}/fr/">', 1)
    html = html.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{SITE}/fr/">', 1)
    html = html.replace('content="en_US"', 'content="fr_FR"', 1).replace('<meta property="og:locale:alternate" content="fr_FR">', '<meta property="og:locale:alternate" content="en_US">', 1)
    html = html.replace("CV-Mohamed-Aziz-Ben-Haha-EN.pdf", "CV-Mohamed-Aziz-Ben-Haha.pdf")
    html = html.replace('id="lang" href="/fr/" hreflang="fr" lang="fr"', 'id="lang" href="/" hreflang="en" lang="en"', 1)  # on /fr/ the switch leads back to English
    html = html.replace('lang="en" aria-label="Passer en français"', 'lang="en" aria-label="Switch to English"', 1)
    html = html.replace('<span class="on">EN</span><span>FR</span>', '<span>EN</span><span class="on">FR</span>', 1)
    html = re.sub(r'(data-to="1000" data-suffix="\+">)1,000', "\\g<1>1\u202f000", html)
    # this page lives one folder down: make local links absolute
    html = re.sub(r'(\b(?:src|href)=")(res/|[\w-]+\.(?:css|js)\b|favicon\.ico|googleb)', r"\1/\2", html)
    blob = json.dumps(en_copy, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html, n = re.subn(r'<script src="/programmes\.js', lambda m: f'<script>window.EN_COPY={blob}</script>\n{m.group(0)}', html, count=1)  # the src carries ?v=hash
    if n != 1:
        raise SystemExit("seo_build: programmes.js script tag not found, /fr/ would ship without the English copy")
    return html


def sitemap(progs):
    today = datetime.date.today().isoformat()
    courses = [c for g in GROUPS for c in progs[g]]
    pairs = [("/", "/fr/", "1.0", "0.9")]
    pairs += [(cpath(c, "en"), cpath(c, "fr"), "0.7", "0.7") for c in courses]  # the pages, not their PDFs: one address per course
    def entry(u, en, frp, pr):
        alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{x}"/>' for h, x in [("en", en), ("fr", frp), ("x-default", en)])
        return f"\n  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{today}</lastmod>{alt}\n    <priority>{pr}</priority>\n  </url>"
    urls = "".join(entry(en, en, frp, p1) + entry(frp, en, frp, p2) for en, frp, p1, p2 in pairs)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}\n</urlset>\n')


def bust(html):
    """?v=<hash of the file> on every local stylesheet and script: a browser (Opera) never keeps a stale copy after an edit."""
    import hashlib
    def v(m):
        f = ROOT / m.group(2).lstrip("/")
        digest = hashlib.sha1(f.read_bytes(), usedforsecurity=False).hexdigest()[:8]  # cache key, not security
        return f'{m.group(1)}{m.group(2)}?v={digest}"'
    return re.sub(r'((?:href|src)=")(/?[\w-]+\.(?:css|js))(?:\?v=\w+)?"', v, html)


def build():
    fr, progs, exp = load()
    pages = course_pages.render()
    for g in GROUPS:
        for c in progs[g]:
            c["path"] = {lang: pages[c["n"]][lang]["path"] for lang in ("en", "fr")}
    html = bust((ROOT / "index.html").read_text(encoding="utf-8"))
    if html.count('<div class="cert ') != len(CERTS):
        sys.exit("certificate cards on the page changed: update CERTS in seo_build.py")
    def page(h, lang):
        h = inject(h, "ld", ld_block(graph(progs, lang, exp)))
        return inject(inject(h, "courses", course_list(fr, progs, lang)), "exp", exp_list(fr, exp, lang))
    en = page(html, "en")
    fr_html = french_page(page(en, "fr"), fr)
    old_sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8") if (ROOT / "sitemap.xml").exists() else ""
    sm = sitemap(progs)
    # keep lastmod stable when nothing else changed, so --check does not fail every midnight
    if re.sub(r"<lastmod>.*?</lastmod>", "", old_sm) == re.sub(r"<lastmod>.*?</lastmod>", "", sm):
        sm = old_sm
    files = {ROOT / "index.html": en, ROOT / "fr" / "index.html": fr_html, ROOT / "sitemap.xml": sm}
    spans = Spans(html)
    spans.feed(html)
    en_names = {key: html[a:b] for a, b, key in spans.spans}
    names = {"en": {g: en_names["tr." + g].replace(" & ", " &amp; ") for g in GROUPS}, "fr": {g: fr["tr." + g] for g in GROUPS}}
    local = lambda name: re.search(r'"(.*?)"', bust(f'href="{name}"')).group(1)  # with ?v=<hash>
    files.update(course_pages.build(SITE, progs, names, course_node, {"en": en, "fr": fr_html}, local))
    return files


def move_domain(new):
    new = new.rstrip("/")
    if not re.fullmatch(r"https://[a-z0-9.-]+\.[a-z]{2,}", new):
        sys.exit("usage: --domain https://your-domain.tld  (https, no path)")
    for name in ("index.html", "robots.txt"):
        f = ROOT / name
        f.write_text(f.read_text(encoding="utf-8").replace(SITE, new), encoding="utf-8", newline="")
    SITE_FILE.write_text(new + "\n", encoding="utf-8")
    print(f"moved {SITE} -> {new}; regenerating")
    sys.exit(subprocess.run([sys.executable, __file__]).returncode)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    mode = ap.add_mutually_exclusive_group()  # --domain writes files, --check promises not to
    mode.add_argument("--check", action="store_true", help="only report out-of-date files; write nothing")
    mode.add_argument("--domain", metavar="URL", help="move the site to a new address, then regenerate")
    args = ap.parse_args()
    if args.domain:
        move_domain(args.domain)
    files = build()
    stale = [f for f, t in files.items() if not f.exists() or f.read_text(encoding="utf-8") != t]
    gone = course_pages.extra(files)
    if args.check:
        for f in gone:
            print("  no course for this page any more:", f.relative_to(ROOT))
        for f in stale:
            print("  out of date:", f.relative_to(ROOT), "(run python scripts/site/seo_build.py)")
        sys.exit(1 if stale or gone else 0)
    for f in stale:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(files[f], encoding="utf-8", newline="\n")
        if len(stale) < 12:
            print("wrote", f.relative_to(ROOT))
    if len(stale) >= 12:
        print("wrote", len(stale), "files")
    for f in gone:
        print("no course for this page any more, remove it:", f.relative_to(ROOT))
    if not stale:
        print("up to date")


if __name__ == "__main__":
    main()
