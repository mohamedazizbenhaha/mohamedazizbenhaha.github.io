# Training programme documents

One template for every programme's Word file (white pages, gold accents, black cover with the site's Nabeul tiles).

- Data: one `<slug>.json` per programme here. Start a new one from `_example.json` (files starting with `_` or `.` are not built).
- Look: `STYLES`, `CHAR_STYLES`, cover constants (`COVER_ROWS`, `TILE_COLS`, `AUTHOR_Y`) in `scripts/programmes/build_programmes.py`.
- Output: `res/programmes/<file>`; the site lists it through `programme_site.py`, with the PDF preview only.

```
python scripts/programmes/build_programmes.py [slug] [--force]   # build (refuses to overwrite a file edited in Word)
python scripts/programmes/sync_programmes.py [slug]              # after editing a .docx in Word: text -> JSON, look -> report
python scripts/programmes/export_pdfs.py [slug]                  # Word -> res/programmes/pdf/ (screen-optimised previews)
python scripts/programmes/programme_index.py                      # programmes/INDEX.md: table of all courses with preview links
python scripts/programmes/programme_site.py                       # programmes.js: PROGS for the website Training tabs (run after any JSON change)
```

Editing in Word: change text freely; change a look everywhere by modifying its style ("Prog …", Heading 1/2, "Prog Table");
the cover tiles (picture) and author block (floating table) can be dragged. Sync reports style, hand-formatting and position
changes; fold them into the constants above, then rebuild with `--force`.

Optional fields: `subtitle`, `audience_line`, `certifications`, `facts`, `facts_new_page` (true: Key facts start on a new page), phase `intro`/`note`/`math`/`project`/`labs` (`{"goal", "items": [{"id", "type", "title", "goal", "material", "steps", "result"}], "validation"}`),
`portfolio` (`{"intro", "rows": [{"name", "shows", "phase", "build"}]}`), `notes`, `buffer_fixed` (true: the client set the total, the buffer rule is not applied), `buffer` (hours shown as a row before the total, added to it and to the cover), `lang` (`"fr"` = French labels and decimal comma), `hours` (cover figure, default = sum of
phases), phase `optional: true` (outside the total and buffer rule, shown as "+ N h optional"), `labels` (override any fixed wording, see `LABELS`).

Needs Python with python-docx, Pillow, PyMuPDF; sync also needs Microsoft Word (Windows).
