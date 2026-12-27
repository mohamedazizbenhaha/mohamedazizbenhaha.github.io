"""
Checks to pass before a commit or deploy.

    python scripts/run_gates.py

1. secrets  -- no plaintext credential in a tracked file (scripts/check_secrets.py)
2. refs     -- every local src/href in the HTML/CSS/JS points at a file that exists
3. facts    -- every number in the page text exists in content.md (scripts/checks/check_facts.py)
4. seo      -- fr/index.html, JSON-LD and sitemap.xml match scripts/site/seo_build.py
5. roundtrip -- programmes/*.json -> Word file -> data loses nothing (scripts/checks/test_roundtrip.py)
6. tracks  -- every TRACKS course in data.js exists in programmes.js and their hours fit the track

Exit 0 if every gate passes.
"""

import argparse
import pathlib
import re
import subprocess
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
REF = re.compile(r"""(?:src|href)\s*=\s*["']\s*([^"'#?]+)|url\(\s*["']?([^"')#?]+)""")


def refs():
    missing = []
    for f in [*ROOT.glob("*.html"), *ROOT.glob("fr/**/*.html"), *ROOT.glob("training/**/*.html"), *ROOT.glob("*.css"), *ROOT.glob("*.js")]:
        for m in REF.finditer(f.read_text(encoding="utf-8", errors="replace")):
            ref = (m.group(1) or m.group(2)).strip()
            if re.match(r"^(https?:|mailto:|tel:|data:|//|javascript:)", ref) or not ref or "${" in ref:
                continue
            if not (ROOT / urllib.parse.unquote(ref).lstrip("/")).exists():
                missing.append(f"{f.name}: {ref}")
    for line in missing:
        print("  missing", line)
    return not missing


def tracks(js=None, progs=None):
    """TRACKS in data.js names course numbers of programmes.js: each must exist and their hours fit the track's h."""
    js = (ROOT / "data.js").read_text(encoding="utf-8") if js is None else js
    progs = (ROOT / "programmes.js").read_text(encoding="utf-8") if progs is None else progs
    hours = {int(n): float(h) for n, h in re.findall(r'^\{"n":(\d+),"h":([\d.]+)', progs, re.M)}
    block = re.search(r"const TRACKS = \[(.*?)\n\];", js, re.S)
    body = block.group(1) if block else ""
    found = re.findall(r"tag: (.+?), h: (\d+), c: \[([\d, ]*)\]", body)
    bad = [] if found and len(found) == body.count("tag:") else ["cannot read TRACKS in data.js"]
    for tag, h, ids in found:
        ids = [int(n) for n in ids.split(",") if n.strip()]
        unknown = [n for n in ids if n not in hours]
        total = sum(hours.get(n, 0) for n in ids)
        if unknown:
            bad.append(f"{tag}: no course {unknown} in programmes.js")
        if total > int(h):
            bad.append(f"{tag}: courses total {total:g} h, track says {h} h")
    for line in bad:
        print("  track", line)
    return not bad


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                            allow_abbrev=False).parse_args()
    ok = subprocess.run([sys.executable, str(ROOT / "scripts/check_secrets.py")]).returncode == 0
    print("secrets:", "ok" if ok else "FAIL")
    r = refs()
    print("refs:", "ok" if r else "FAIL")
    f = subprocess.run([sys.executable, str(ROOT / "scripts/checks/check_facts.py")]).returncode == 0
    print("facts:", "ok" if f else "FAIL")
    t = subprocess.run([sys.executable, str(ROOT / "scripts/checks/test_check_facts.py")], capture_output=True).returncode == 0
    print("facts tests:", "ok" if t else "FAIL")
    q = subprocess.run([sys.executable, str(ROOT / "scripts/site/seo_build.py"), "--check"]).returncode == 0
    print("seo files up to date:", "ok" if q else "FAIL")
    w = subprocess.run([sys.executable, str(ROOT / "scripts/checks/test_roundtrip.py")]).returncode == 0
    print("programme round trip:", "ok" if w else "FAIL")
    k = tracks()
    print("tracks:", "ok" if k else "FAIL")
    sys.exit(0 if ok and r and f and t and q and w and k else 1)


if __name__ == "__main__":
    main()
