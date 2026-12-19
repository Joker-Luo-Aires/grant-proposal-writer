"""Offline regression tests for the PPTX → PNG → Word delivery checks."""
import json
import sys
from pathlib import Path
import tempfile
import unittest

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Mm
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Pt

SKILL = Path(__file__).resolve().parents[1] / 'skills' / 'grant-proposal-writer'
sys.path.insert(0, str(SKILL / 'scripts'))
from figure_audit import inspect_slides, sha, validate_sources, verify, word_pictures
from grant_figure import embed

ASSETS = SKILL / 'assets' / 'engineering'


class FigureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.png = ASSETS / '15-route.png'
        self.deck = ASSETS / '15-route.pptx'

    def test_editable_template(self):
        for deck in sorted(ASSETS.glob('*.pptx')):
            self.assertGreaterEqual(len(inspect_slides(deck)[0]['groups']), 2, deck.name)
        page, = inspect_slides(self.deck)
        self.assertFalse(page['warnings'])
        self.assertEqual(len(page['arrows']), 5)
        self.assertEqual(len({(a['length_pt'], a['breadth_pt']) for a in page['arrows']}), 1)
        for arrow in page['arrows']:
            self.assertAlmostEqual(arrow['head_fraction'], .4, places=3)

    def test_paper_panels(self):
        deck = ASSETS / '16-literature.pptx'
        spec = json.loads(deck.with_suffix('.json').read_text(encoding='utf8'))
        pages = inspect_slides(deck)
        self.assertEqual(len(pages[0]['pictures']), 4)
        self.assertTrue(all(len(p['groups']) >= 2 for p in pages[0]['pictures']))
        self.assertFalse(pages[0]['warnings'])
        validate_sources(pages, [dict(row, slide=1) for row in spec['credits']])
        with self.assertRaises(ValueError):
            validate_sources(pages, [])

    def test_degenerate_arrow(self):
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        shape = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, 0, 0, Pt(36), Pt(25))
        shape.adjustments[1] = 1.0
        path = self.root / 'triangle.pptx'
        prs.save(path)
        with self.assertRaises(ValueError):
            inspect_slides(path)

    def test_picture_identity(self):
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        group = slide.shapes.add_group_shape()
        picture = group.shapes.add_picture(str(self.png), 0, 0, width=Pt(100))
        picture.name = 'figure'
        path = self.root / 'source.pptx'
        prs.save(path)
        pages = inspect_slides(path)
        row = dict(slide=1, module='test', object='figure', origin='15-route.png',
                   rights='test fixture', edits='none')
        for invalid in [[], [dict(row, object='old')], [dict(row, rights='')],
                        [dict(row, sha256='stale')], [row.copy(), row.copy()]]:
            with self.assertRaises(ValueError):
                validate_sources(pages, invalid)
        self.assertEqual(validate_sources(pages, [row])[0]['sha256'], sha(self.png))

    def test_column_width_and_refresh(self):
        doc = Document()
        sec = doc.sections[0]
        sec.page_width = Mm(210)
        sec.left_margin = sec.right_margin = Mm(25)
        cols = sec._sectPr.find(qn('w:cols'))
        cols.set(qn('w:num'), '2')
        cols.set(qn('w:space'), '720')
        doc.add_paragraph('[[图1]]')
        original, first, second = (self.root / f'{n}.docx' for n in range(3))
        doc.save(original)
        digest = sha(original)
        self.assertEqual(embed(original, first, [self.png], ['图1 测点'], 150), ['inserted'])
        self.assertEqual(sha(original), digest)
        self.assertAlmostEqual(word_pictures(first, [self.png])[0], (160 - 12.7) / 2, delta=.05)
        other = ASSETS / '09-schedule.png'
        self.assertEqual(embed(first, second, [other], [''], 150), ['refreshed'])
        self.assertEqual([p.text for p in Document(second).paragraphs], ['', '图1 测点'])
        word_pictures(second, [other])
        with self.assertRaises(ValueError):
            word_pictures(second, [self.png])

    def test_stale_delivery(self):
        doc = self.root / 'out.docx'
        embed(None, doc, [self.png], ['图1 检查'], 150)
        png = self.root / 'out-01.png'
        png.write_bytes(self.png.read_bytes())
        source = dict(slide=1, module='route', object='@native', origin='layout',
                      rights='test', edits='none')
        record = dict(source_sha256=sha(self.deck), docx=doc.name, docx_sha256=sha(doc),
                      sources=[source], slides=[dict(slide=1, pictures=[], png=png.name, sha256=sha(png))])
        log = self.root / 'out.json'
        log.write_text(json.dumps(record), encoding='utf8')
        self.assertEqual(verify(log, self.deck), [150])
        png.write_bytes((ASSETS / '08-innovation.png').read_bytes())
        with self.assertRaises(ValueError):
            verify(log, self.deck)


if __name__ == '__main__':
    unittest.main()
