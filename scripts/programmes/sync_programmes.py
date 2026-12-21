"""Read edits made in Word back into the template and the data.

    python scripts/programmes/sync_programmes.py                  # every edited programme
    python scripts/programmes/sync_programmes.py ai-ml-aws-130h

For each res/programmes/*.docx changed since its last build:
  1. text  -> written back to programmes/<slug>.json (diff printed)
  2. look  -> printed: styles changed in Word, one-off formatting, header/footer,
              page setup. These go into STYLES in build_programmes.py by hand,
              so every programme gets them.
Then rebuild with build_programmes.py --force (the build refuses to overwrite
an edited file until then, so nothing typed in Word is lost).
"""
import argparse, difflib, json, re, subprocess, sys, tempfile
from pathlib import Path
from collections import Counter

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from lxml import etree

sys.path.insert(0, str(Path(__file__).parent))
from build_programmes import CHAR_STYLES, LABELS, LABELS_FR, STYLES, build_doc, load_built, sha
from progdata import OUT, Programme, programme_files

NOISE = re.compile(r'\s(xmlns(:\w+)?|(w|w14|w15):(rsid\w*|paraId|textId)|wp14:(anchorId|editId))="[^"]*"'
                   r'|\s(id|name)="(\d+|Picture \d+)"')  # ids Word renumbers on every save


def clean(el):
    return NOISE.sub('', etree.tostring(el, encoding='unicode'))


# ---------- 1. text ----------

def parts(p):
    """(label, rest) where label = text in 'Prog Label' runs."""
    lab, rest = [], []
    for r in p.runs:
        (lab if r.style is not None and r.style.name in ('Prog Label', 'Prog Cover Label') else rest).append(r.text)
    return ''.join(lab).strip(), ''.join(rest).strip()


def cell_text(cell, maths_label=None):
    p = cell.paragraphs[0]
    lab, rest = parts(p)
    text = ' '.join(x.text for x in cell.paragraphs if x.text.strip()) if not lab else rest
    return (f'MATH: {rest}', lab) if lab else (text.strip(), None)


def hours(s):
    m = re.search(r'\d+(?:[.,]\d+)?', s or '')
    if not m: return None
    h = float(m.group().replace(',', '.'))
    return int(h) if h == int(h) else h


def norm(v):
    """A value without the typography the build adds (no-break spaces and hyphens)."""
    if isinstance(v, str): return ' '.join(v.replace('\u2011', '-').split())
    if isinstance(v, list): return [norm(x) for x in v]
    if isinstance(v, dict): return {k: norm(x) for k, x in v.items()}
    return v


def merge(old, new, fr):
    """old, updated with what was parsed. A value that only differs by typography keeps its old spelling; a key the
    parser never produces is kept; a parsed value that is now empty was deleted in Word."""
    if isinstance(old, dict) and isinstance(new, dict):
        out = {k: merge(v, new[k], fr) if k in new else v for k, v in old.items()}
        out.update({k: merge(None, v, fr) for k, v in new.items() if k not in old and v not in (None, '', [], {}, 0)})
        return out
    if isinstance(new, list):
        was = old if isinstance(old, list) else []
        return [merge(was[i] if i < len(was) else None, v, fr) for i, v in enumerate(new)]
    if isinstance(new, dict):
        return merge({}, new, fr)
    if old is not None and norm(old) == norm(new) or old in (None, '', [], 0) and new in (None, '', [], 0):
        return old
    if isinstance(new, str):  # edited text: undo the typography added by build_programmes.typo
        new = new.replace('\u2011', '-')
        if fr:
            new = re.sub('\u202f([:;?!])', ' \\1', new)
            new = re.sub('(\\d)\u00a0h\\b', '\\1 h', new)
    return new


BOX_STYLES = ('Prog Box Tag', 'Prog Box Title', 'Prog Box Text')
LAB_FIELDS = ('goal', 'material', 'steps', 'result')


def same(a, b):
    return norm(a).casefold() == norm(b).casefold()


class Reader:
    """Walks the body of a built (and maybe edited) document and rebuilds the programme data from the Prog styles.
    Position: `where` (cover, overview, glance, facts, phase, portfolio, notes), the current phase, box and labs."""

    def __init__(self, doc, old: Programme):
        self.doc, self.old = doc, old
        self.fr = old.get('lang') == 'fr'
        self.base = LABELS_FR if self.fr else LABELS
        self.known = {**self.base, **old.get('labels', {})}  # the wording the file was built with
        self.labels, self.warn = {}, []
        self.prog = dict(title='', subtitle='', audience_line='', certifications=[], overview='', buffer=0, facts=[],
                         phases=[], portfolio=None, notes=[])
        self.where, self.phase, self.box = 'cover', None, None
        self.labs = None  # set while inside a phase's "Workshops and labs"
        self.headings = 0  # Heading 2 seen among overview, at a glance, facts
        self.glance_focus = []

    def read(self):
        for el in self.doc.element.body.iterchildren():
            if el.tag == qn('w:tbl'):
                self.table(Table(el, self.doc))
            elif el.tag == qn('w:p'):
                self.paragraph(Paragraph(el, self.doc))

    # --- tables ---

    def table(self, t):
        rows = [[c for c in r.cells] for r in t.rows]
        head = [c.text.strip() for c in rows[0]]
        if self.where == 'cover':
            pass  # author block (logo, name, site): fixed wording, position checked in the look report
        elif self.where == 'glance':
            self.glance_table(rows, head)
        elif self.where == 'facts':
            self.prog['facts'] = [{'label': r[0].text.strip(), 'value': r[1].text.strip()} for r in rows]
        elif self.where == 'phase' and self.labs is not None:
            self.lab_table(rows)
        elif self.where == 'phase' and not self.phase['chapters']:
            self.chapter_table(rows, head)
        elif self.where == 'portfolio':
            self.labels['portfolio_cols'] = head
            self.prog['portfolio']['rows'] = [{'name': r[1].text.strip(), 'shows': r[2].text.strip(),
                                               'phase': r[3].text.strip(), 'build': r[4].text.strip()} for r in rows[1:]]
        else:
            self.warn.append(f'table in an unexpected place ({self.where}): {head}')

    def glance_table(self, rows, head):
        self.labels['glance_cols'] = head
        self.glance_focus = [parts(r[2].paragraphs[0])[1] if parts(r[2].paragraphs[0])[0] else r[2].text.strip()
                             for r in rows[1:] if r[0].text.strip()]
        total = [r for r in rows[1:] if not r[0].text.strip()]
        if len(total) > 1:  # buffer row, then total row
            self.labels['buffer'] = total[0][1].text.strip()
            self.labels['buffer_focus'] = total[0][2].text.strip()
            self.prog['buffer'] = hours(total[0][3].text)
        if total: self.labels['total'] = total[-1][1].text.strip()

    def lab_table(self, rows):
        def cells(row):
            return ['\n'.join(p.text for p in c.paragraphs).strip() for c in row]
        first = cells(rows[0])
        lab_id, _, lab_type = first[0].partition('·')
        item = dict(id=lab_id.strip(), type=lab_type.strip(), title=first[1],
                    goal='', material='', steps='', result='')
        for r in rows[1:]:
            key, value = cells(r)[:2]
            field = next((f for k, f in zip(self.known['lab_keys'], LAB_FIELDS) if same(k, key)), None)
            if field: item[field] = value
            else: self.warn.append(f'unknown lab line "{key}" in lab {item["id"]}')
        self.labs['items'].append(item)

    def chapter_table(self, rows, head):
        self.labels['chapter_cols'] = head
        for r in rows[1:]:
            content, lab = cell_text(r[2])
            if lab: self.labels['maths'] = lab
            self.phase['chapters'].append({'id': r[0].text.strip(), 'title': r[1].text.strip(), 'content': content,
                                           'format': r[3].text.strip(), 'hours': hours(r[4].text)})

    # --- paragraphs ---

    def paragraph(self, p):
        style, text = p.style.name, p.text.strip()
        if not text:
            return
        label, rest = parts(p)
        if style == 'Prog Kicker': self.kicker(text)
        elif style == 'Prog Cover Kicker': self.labels['kicker'] = text
        elif style == 'Prog Cover Title': self.prog['title'] = text
        elif style == 'Prog Cover Sub': self.prog['subtitle'] = text
        elif style == 'Prog Cover Stat': self.cover_stat(p, text)
        elif style == 'Prog Cover Line': self.cover_line(label, rest)
        elif style == 'Heading 2': self.heading2(text)
        elif style == 'Heading 1': self.heading1(text)
        else: self.text(style, text, label, rest)
        if self.box and style not in BOX_STYLES:
            self.box = None

    def kicker(self, text):
        """"Phase 02 [· Optional] <tab> 12 h" starts a phase; any other kicker is the cover's or the portfolio's."""
        self.labs = None
        m = re.match(r'(.*?)\s+(\d+)(?:\s*·\s*([^\t]*?))?\s*\t\s*(.*)$', text)
        if m:
            self.labels['phase'] = m.group(1)
            self.phase = {'name': '', 'hours': hours(m.group(4)), 'focus': '', 'intro': '', 'note': '',
                          'chapters': [], 'labs': None, 'math': None, 'project': None, 'optional': False}
            if m.group(3):
                self.labels['optional'] = m.group(3)
                self.phase['optional'] = True
            self.prog['phases'].append(self.phase)
            self.where = 'phase'
        elif self.where == 'cover':
            self.labels['kicker'] = text
        else:
            self.labels['portfolio_kicker'] = text
            self.prog['portfolio'] = {'intro': '', 'rows': []}
            self.where = 'portfolio'

    def cover_stat(self, p, text):
        """The big hours figure; kept in the data only if it differs from the phases' sum."""
        unit = ''.join(r.text for r in p.runs if r.style is not None and r.style.name == 'Prog Cover Unit').strip()
        if unit: self.labels['hours'] = unit.split('   ')[0]  # "Hours   + 6 h optional"
        self.prog['_hours'] = hours(text.replace(unit, ''))

    def cover_line(self, label, rest):
        if same(label, self.known['certs']):
            self.prog['certifications'] = [c.strip() for c in rest.split('·') if c.strip()]
        elif same(label, self.known['for']):
            self.prog['audience_line'] = rest
        else:
            self.warn.append(f'cover line with an unknown label "{label}" (expected "{self.known["for"]}" or "{self.known["certs"]}")')

    def starts_labs(self, text):
        """A Heading 2 inside a phase: the labs section (by its wording, or because the old data had labs here)."""
        if same(text, self.known['notes']):
            return False
        if same(text, self.known['labs']):
            return True
        count, old = len(self.prog['phases']), self.old['phases']
        return bool(self.phase['chapters'] and self.labs is None and count <= len(old) and old[count - 1].get('labs'))

    def heading2(self, text):
        if self.where == 'phase' and self.starts_labs(text):
            self.labels['labs'] = text
            self.labs = self.phase['labs'] = {'goal': '', 'items': [], 'validation': ''}
        elif self.where in ('cover', 'overview', 'glance', 'facts'):
            key = ['overview', 'glance', 'facts'][min(self.headings, 2)]
            self.headings += 1
            self.labels[key] = text
            self.where = key
        else:
            self.labels['notes'] = text
            self.where = 'notes'

    def heading1(self, text):
        if self.where == 'phase': self.phase['name'] = text
        elif self.where == 'portfolio': self.labels['portfolio'] = text

    def box_tag(self, text):
        """"Project 2" or "Final project" opens a project box; any other tag is the maths box."""
        m = re.match(r'(.*?)\s+\d+$', text)
        finals = (LABELS['final_project'].lower(), LABELS_FR['final_project'].lower())
        if m or (self.phase is not None and self.where == 'phase' and not self.phase['project'] and text.lower() in finals):
            if m: self.labels['project'] = m.group(1)
            self.box = self.phase['project'] = {'title': '', 'brief': '', 'stack': '', 'deliverable': ''}
        else:
            self.labels['maths_box'] = text
            self.box = 'math'

    def box_text(self, text, label, rest):
        if self.box == 'math':
            self.phase['math'] = (self.phase['math'] + ' ' + text) if self.phase['math'] else text
        elif isinstance(self.box, dict):
            if not label:
                self.box['brief'] = (self.box['brief'] + ' ' + text).strip()
                return
            key = next((k for k in ('stack', 'deliverable') if same(label, self.known[k])), None)
            if key: self.box[key] = rest
            else: self.warn.append(f'project line with an unknown label "{label}"')

    def text(self, style, text, label, rest):
        """Body styles: what they fill depends on where we are. The order of the tests matters."""
        where = self.where
        if style == 'Prog Body' and where == 'overview': self.prog['overview'] = (self.prog.get('overview', '') + ' ' + text).strip()
        elif style == 'Prog Intro' and self.labs is not None: self.labs['goal'] = (self.labs['goal'] + ' ' + text).strip()
        elif style == 'Prog Note' and self.labs is not None:
            self.labels['validation'] = label
            self.labs['validation'] = rest
        elif style == 'Prog Intro' and where == 'phase': self.phase['intro'] = (self.phase['intro'] + ' ' + text).strip()
        elif style == 'Prog Intro' and where == 'portfolio': self.prog['portfolio']['intro'] = text
        elif style == 'Prog Note' and where == 'phase':
            self.labels['prereq'] = label
            self.phase['note'] = rest
        elif style == 'Prog Box Tag': self.box_tag(text)
        elif style == 'Prog Box Title' and isinstance(self.box, dict): self.box['title'] = text
        elif style == 'Prog Box Text': self.box_text(text, label, rest)
        elif style == 'Prog Bullet' and where == 'notes': self.prog['notes'].append(text)
        elif style == 'Prog Body' and not where == 'overview':
            self.warn.append(f'loose text (style {style}, after {where}): {text[:60]}')
        else:
            self.warn.append(f'unknown style "{style}" (after {where}): {text[:60]}')

    # --- result ---

    def result(self) -> Programme:
        prog, old = self.prog, self.old
        shown_hours = prog.pop('_hours', None)
        if shown_hours is not None:
            computed = sum(q['hours'] or 0 for q in prog['phases'] if not q['optional']) + (prog['buffer'] or 0)
            if shown_hours != computed or 'hours' in old: prog['hours'] = shown_hours
        for ph, focus in zip(prog['phases'], self.glance_focus):
            ph['focus'] = focus
        if len(self.glance_focus) != len(prog['phases']):
            self.warn.append(f'At a glance has {len(self.glance_focus)} rows but there are {len(prog["phases"])} phases')
        overrides = self.overrides()
        if overrides or 'labels' in old: prog['labels'] = overrides
        new = merge(old, prog, self.fr)
        if 'labels' in prog: new['labels'] = overrides  # an override set back to the template's wording is dropped
        return new

    def overrides(self):
        """Only the labels that differ from the template's."""
        out = dict(self.old.get('labels', {}))
        for k, v in self.labels.items():
            if not v or same(str(v), str(self.known.get(k, ''))): continue
            if same(str(v), str(self.base.get(k, ''))): out.pop(k, None)
            else: out[k] = v
        return out


def read_doc(path, old: Programme):
    """(programme data read from the .docx at path, warnings); `old` is the data it was built from."""
    reader = Reader(Document(path), old)
    reader.read()
    new = reader.result()
    return new, reader.warn


# ---------- 2. look ----------

# styles the template uses (ids): only these, plus brand-new ones, are worth reporting
OURS = {re.sub(r'\W', '', n) for n in list(STYLES) + list(CHAR_STYLES)} | {
    'ProgTable', 'Header', 'Footer', 'ListBullet', 'TableNormal', 'DefaultParagraphFont'}


def style_map(doc):
    return {s.get(qn('w:styleId')): clean(s) for s in doc.styles.element.findall(qn('w:style'))}


def direct(doc):
    """Formatting applied by hand: paragraph/run properties beyond the style."""
    out = Counter(); sample = {}
    for p in doc.element.body.iter(qn('w:p')):
        pPr = p.find(qn('w:pPr'))
        style = ''
        if pPr is not None:
            s = pPr.find(qn('w:pStyle')); style = s.get(qn('w:val')) if s is not None else ''
            extra = [clean(c) for c in pPr if c.tag not in (qn('w:pStyle'), qn('w:rPr'))]
            if extra:
                k = (style, 'paragraph', ' '.join(extra)); out[k] += 1
                sample.setdefault(k, ''.join(t.text or '' for t in p.iter(qn('w:t')))[:50])
        for r in p.findall(qn('w:r')):
            rPr = r.find(qn('w:rPr'))
            if rPr is None: continue
            extra = [clean(c) for c in rPr if c.tag not in (qn('w:rStyle'), qn('w:lang'), qn('w:noProof'))]
            if extra:
                k = (style, 'text', ' '.join(extra)); out[k] += 1
                sample.setdefault(k, ''.join(t.text or '' for t in r.iter(qn('w:t')))[:50])
    return out, sample


EMU_CM = 360000


def placed(doc):
    """Position and size of every floating picture (by name) and floating table, in cm."""
    out = {}
    W = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
    parts = [doc.element.body] + [x._element for s in doc.sections for x in (s.first_page_header, s.header)]
    for part in parts:
        for a in part.iter(W + 'anchor'):
            name = a.find(W + 'docPr').get('name')
            pos = [a.find(f'{W}position{d}/{W}posOffset') for d in 'HV']
            ext = a.find(W + 'extent')
            crop = a.find('.//{http://schemas.openxmlformats.org/drawingml/2006/main}srcRect')
            out[f'picture "{name}"'] = ('x %.2f y %.2f w %.2f h %.2f' % tuple(
                int(v) / EMU_CM for v in (pos[0].text if pos[0] is not None else 0, pos[1].text if pos[1] is not None else 0,
                                          ext.get('cx'), ext.get('cy')))
                + (f' crop {dict(crop.attrib)}' if crop is not None and crop.attrib else ''))
    for i, t in enumerate(doc.element.body.iter(qn('w:tblpPr'))):
        out[f'floating table {i + 1}'] = ' '.join(f'{k.split("}")[1]}={v}' for k, v in sorted(t.attrib.items()))
    return out


def shown(part):
    """A header/footer as it shows: per paragraph, its properties and runs merged by formatting."""
    if part is None: return ''
    out = []
    for p in part.iter(qn('w:p')):
        pPr = p.find(qn('w:pPr'))
        runs = []
        for r in p.iter(qn('w:r')):
            rPr = r.find(qn('w:rPr'))
            fmt = clean(rPr) if rPr is not None else ''
            fmt = re.sub(r'<w:(noProof|lang)[^>]*/>', '', fmt)
            text = ''.join(t.text or '' for t in r.iter(qn('w:t')))
            other = ''.join(clean(c) for c in r if c.tag not in (qn('w:rPr'), qn('w:t')))
            if runs and runs[-1][0] == fmt and not other and not runs[-1][2]:
                runs[-1][1] += text
            else:
                runs.append([fmt, text, other])
        out.append((clean(pPr) if pPr is not None else '') + ''.join(f'<run {f}>{t}{o}</run>' for f, t, o in runs))
    return '\n'.join(out)


def furniture(doc):
    s = doc.sections[0]
    sect = re.sub(r'<w:(header|footer)Reference[^>]*/>', '', clean(s._sectPr))  # ids change on every save
    return {'page setup': sect, 'header': shown(s.header._element), 'footer': shown(s.footer._element),
            'first-page header': shown(s.first_page_header._element)}


def pretty(x):
    return x.replace('><', '>\n<').splitlines()  # one tag per line, enough to diff


def look_report(edited, fresh):
    lines = []
    a, b = style_map(fresh), style_map(edited)
    for sid in sorted(set(a) | set(b)):
        if a.get(sid) == b.get(sid): continue
        if sid not in b: continue  # Word drops unused latent styles; ignore removals
        if sid in a and sid not in OURS: continue  # Word rewrites built-ins the template never uses
        if sid not in a:
            lines.append(f'+ new style {sid}'); lines += ['    ' + l for l in pretty(b[sid])]; continue
        lines.append(f'~ style {sid} changed:')
        lines += ['    ' + l for l in difflib.unified_diff(pretty(a[sid]), pretty(b[sid]), lineterm='', n=0)
                  if not l.startswith(('---', '+++', '@@'))]
    da, _ = direct(fresh); db, sample = direct(edited)
    for k, n in (db - da).items():
        lines.append(f'! hand formatting on {k[1]} ({k[0] or "no style"}) x{n}: {k[2][:160]}  e.g. "{sample[k]}"')
    # objects moved or resized by hand: floating pictures and floating tables
    pa, pb = placed(fresh), placed(edited)
    for k in sorted(set(pa) | set(pb)):
        if pa.get(k) != pb.get(k):
            lines.append(f'~ {k} moved/resized: {pa.get(k, "absent")}  ->  {pb.get(k, "absent")}')
    fa, fb = furniture(fresh), furniture(edited)
    for k in fa:
        if fa[k] != fb[k]:
            lines.append(f'~ {k} changed:')
            lines += ['    ' + l for l in difflib.unified_diff(fa[k].splitlines(), fb[k].splitlines(), lineterm='', n=0)
                      if not l.startswith(('---', '+++', '@@'))][:40]
    return lines


def word_resave(path):
    """Open and save a file in Microsoft Word (Windows), as Word does on any save."""
    quoted = str(path).replace("'", "''")  # a PowerShell single-quoted string
    ps = ("$ErrorActionPreference = 'Stop'; $w = New-Object -ComObject Word.Application; try { $w.Visible = $false; "
          f"$d = $w.Documents.Open('{quoted}'); $d.Saved = $false; $d.Save(); $d.Close() }} finally {{ $w.Quit() }}")
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)


def sync(json_path):
    old = json.loads(json_path.read_text(encoding='utf-8'))
    docx_path = OUT / old['file']
    built = load_built()
    if built.get(old['file']) == sha(docx_path):
        print(f'{old["file"]}: no edits since last build'); return True
    print(f'=== {old["file"]}')
    new, warn = read_doc(docx_path, old)
    a = json.dumps(old, ensure_ascii=False, indent=1).splitlines()
    b = json.dumps(new, ensure_ascii=False, indent=1).splitlines()
    diff = list(difflib.unified_diff(a, b, 'before', 'after', lineterm='', n=1))
    print('\n-- text --'); print('\n'.join(diff) if diff else '(no text changes)')
    for w in warn: print('WARNING', w)
    if warn:
        print(f'{json_path.name} NOT written: fix the warnings in the Word file, then run again')
    elif diff:
        json_path.write_text(json.dumps(new, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / 'baseline.docx'
        build_doc(old).save(base)
        word_resave(base)  # so both sides carry Word's own tidying, and only real edits differ
        look = look_report(Document(docx_path), Document(base))
    print('\n-- look --'); print('\n'.join(look) if look else '(no formatting changes)')
    print('\nWhen the look changes are in STYLES: build_programmes.py --force')
    return not warn


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument('names', nargs='*', help='programme slugs; default: all')
    args = ap.parse_args()
    sys.exit(0 if all([sync(f) for f in programme_files(args.names)]) else 1)
