"""Round trip: programmes/*.json -> build_doc -> read_doc gives the same data, with no warnings.

    python scripts/checks/test_roundtrip.py

Works on temporary files only; needs python-docx, Pillow and PyMuPDF, not Microsoft Word.
"""
import json, sys, tempfile, unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'programmes'))
import build_programmes as bp
from sync_programmes import read_doc



def tiny_tiles():  # the pictures are not read back, and rendering the real tiles is most of the run time
    return bp.night_png(), bp.Cm(21), bp.Cm(8), None


class RoundTrip(unittest.TestCase):
    def test_every_programme(self):
        files = sorted(f for f in bp.SRC.glob('*.json') if not f.name.startswith(('.', '_')))
        self.assertTrue(files)
        real, bp.tiles_png = bp.tiles_png, tiny_tiles
        self.addCleanup(setattr, bp, 'tiles_png', real)
        with tempfile.TemporaryDirectory() as tmp:
            for f in files:
                with self.subTest(f.name):
                    old = json.loads(f.read_text(encoding='utf-8'))
                    docx = Path(tmp) / 'p.docx'
                    bp.build_doc(old).save(docx)
                    new, warn = read_doc(docx, old)
                    self.assertEqual(warn, [])
                    self.assertEqual(new, old)


if __name__ == '__main__':
    unittest.main()
