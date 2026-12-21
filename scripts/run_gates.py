"""
Checks to pass before a commit or deploy.

    python scripts/run_gates.py

1. secrets  -- no plaintext credential in a tracked file (scripts/check_secrets.py)
2. refs     -- every local src/href in the HTML/CSS/JS points at a file that exists
3. facts    -- every number in the page text exists in content.md (scripts/check_facts.py)
4. seo      -- fr/index.html, JSON-LD and sitemap.xml match scripts/seo_build.py
5. roundtrip -- programmes/*.json -> Word file -> data loses nothing (scripts/test_roundtrip.py)

Exit 0 if every gate passes.
"""

import pathlib
import re
import subprocess
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
REF = re.compile(r"""(?:src|href)\s*=\s*["']\s*([^"'#?]+)|url\(\s*["']?([^"')#?]+)""")


def refs():
    missing = []
    for f in [*ROOT.glob("*.html"), *ROOT.glob("fr/**/*.html"), *ROOT.glob("*.css"), *ROOT.glob("*.js")]:
        for m in REF.finditer(f.read_text(encoding="utf-8", errors="replace")):
            ref = (m.group(1) or m.group(2)).strip()
            if re.match(r"^(https?:|mailto:|tel:|data:|//|javascript:)", ref) or not ref or "${" in ref:
                continue
            if not (ROOT / urllib.parse.unquote(ref).lstrip("/")).exists():
                missing.append(f"{f.name}: {ref}")
    for line in missing:
        print("  missing", line)
    return not missing


def main():
    ok = subprocess.run([sys.executable, str(ROOT / "scripts/check_secrets.py")]).returncode == 0
    print("secrets:", "ok" if ok else "FAIL")
    r = refs()
    print("refs:", "ok" if r else "FAIL")
    f = subprocess.run([sys.executable, str(ROOT / "scripts/check_facts.py")]).returncode == 0
    print("facts:", "ok" if f else "FAIL")
    t = subprocess.run([sys.executable, str(ROOT / "scripts/test_check_facts.py")], capture_output=True).returncode == 0
    print("facts tests:", "ok" if t else "FAIL")
    q = subprocess.run([sys.executable, str(ROOT / "scripts/seo_build.py"), "--check"]).returncode == 0
    print("seo files up to date:", "ok" if q else "FAIL")
    w = subprocess.run([sys.executable, str(ROOT / "scripts/test_roundtrip.py")]).returncode == 0
    print("programme round trip:", "ok" if w else "FAIL")
    sys.exit(0 if ok and r and f and t and q and w else 1)


if __name__ == "__main__":
    main()
