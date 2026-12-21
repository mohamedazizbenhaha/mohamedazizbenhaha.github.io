"""Write programmes/INDEX.md: one row per catalogue course with preview links (PDF) and Word files, EN and FR.

    python scripts/programmes/programme_index.py

Course numbers and titles come from the title table in W:/trainings-catalog/HANDOFF.md.
"""
import argparse, json
from pathlib import Path

from progdata import ROOT, SRC, course_table

PDF_URL = (ROOT / 'scripts' / 'site' / 'site_url.txt').read_text(encoding='utf-8').strip() + '/res/programmes/pdf/'


def hours_cell(prog):
    core = sum(ph['hours'] for ph in prog['phases'] if not ph.get('optional')) + (prog.get('buffer') or 0)
    extra = sum(ph['hours'] for ph in prog['phases'] if ph.get('optional'))
    return f'{core:g} h' + (f' + {extra:g} h optional' if extra else '')


def main():
    out = ['# Training programmes: index', '',
           'Preview = PDF on the live site (branch `main`); Word = the source .docx in this repo.',
           'Regenerate with `python scripts/programmes/programme_index.py` after `build_programmes.py` and `export_pdfs.py`.', '',
           '| # | Course | Hours | English | French |', '|---|---|---|---|---|']
    for n, en, fr, slug in course_table():
        cells = []
        for s in (slug, slug + '-fr'):
            p = SRC / f'{s}.json'
            if not p.exists():
                cells.append('not produced'); continue
            prog = json.loads(p.read_text(encoding='utf-8'))
            stem = Path(prog['file']).stem
            cells.append(f'[Preview]({PDF_URL}{stem}.pdf) · [Word](../res/programmes/{prog["file"]})')
        hours = ''
        p = SRC / f'{slug}.json'
        if p.exists():
            hours = hours_cell(json.loads(p.read_text(encoding='utf-8')))
        out.append(f'| {n} | {en} / {fr} | {hours} | {cells[0]} | {cells[1]} |')
    (SRC / 'INDEX.md').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('wrote programmes/INDEX.md')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.parse_args()
    main()
