"""Export every built programme .docx to res/programmes/pdf/ through Microsoft Word (Windows).

    python scripts/programmes/export_pdfs.py            # all programmes
    python scripts/programmes/export_pdfs.py <slug>...  # some

PDFs are optimised for print (0): screen mode downsampled the logo and the cover tiles until they looked pixelated.
They are what the website offers for preview.
"""
import argparse, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / 'programmes', ROOT / 'res' / 'programmes'
PDF = OUT / 'pdf'


def main(slugs):
    files = [SRC / f'{s}.json' for s in slugs] if slugs else sorted(
        f for f in SRC.glob('*.json') if not f.name.startswith(('.', '_')))
    PDF.mkdir(exist_ok=True)
    ps, before = [], {}
    for f in files:
        name = json.loads(f.read_text(encoding='utf-8'))['file']
        src, dst = OUT / name, PDF / (Path(name).stem + '.pdf')
        before[dst] = dst.stat().st_mtime_ns if dst.exists() else None
        ps.append(f"$d = $w.Documents.Open('{src}', $false, $true); "
                  f"$d.ExportAsFixedFormat('{dst}', 17, $false, 0); $d.Close($false)")
    # 'Stop' + try/finally: without them the last $w.Quit() reports success whatever failed before it
    script = ("$ErrorActionPreference = 'Stop'; $w = New-Object -ComObject Word.Application; "
              f"try {{ $w.Visible = $false; {'; '.join(ps)} }} finally {{ $w.Quit() }}")
    code = subprocess.run(['powershell', '-NoProfile', '-Command', script]).returncode
    stale = [d.name for d, m in before.items() if not d.exists() or d.stat().st_mtime_ns == m]
    if code or stale:
        sys.exit(f'PDF export FAILED (PowerShell exit {code}); not written: {", ".join(stale) or "none"}')
    print(f'exported {len(files)} PDF(s) to {PDF.relative_to(ROOT)}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument('slugs', nargs='*', help='programme slugs; default: all')
    args = ap.parse_args()
    main(args.slugs)
