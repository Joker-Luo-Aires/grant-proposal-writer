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
from engineering_figure import make_ppt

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

    def test_route_prompts(self):
        from chapters import chapters, select
        plan = select(chapters(), 'plan')
        self.assertTrue(plan['drawings'])
        for item in plan['drawings']:
            self.assertIn('不得有演讲者备注', item['text'])

    def test_route_speaker_notes(self):
        from figure_audit import has_note_pages, notes_free_copy, require_no_notes
        from zipfile import ZipFile
        source = self.root / 'input.pptx'
        dest = self.root / 'output.pptx'
        require_no_notes(self.deck)
        deck = Presentation(self.deck)
        extra = deck.slides.add_slide(deck.slide_layouts[6])
        extra._element.set('show', '0')
        extra.notes_slide.notes_text_frame.text = 'speaker-private'
        deck.save(source)
        original = sha(source)
        self.assertTrue(has_note_pages(source))
        with self.assertRaisesRegex(ValueError, '演讲者备注'):
            require_no_notes(source)
        notes_free_copy(source, dest)
        require_no_notes(dest)
        self.assertEqual(original, sha(source))
        self.assertEqual(len(Presentation(dest).slides), 2)
        self.assertEqual(inspect_slides(source), inspect_slides(dest))
        with ZipFile(dest) as cleaned:
            self.assertFalse(any(n.startswith(('ppt/notesSlides/', 'ppt/notesMasters/'))
                                 for n in cleaned.namelist()))
        with self.assertRaises(FileExistsError):
            notes_free_copy(source, dest)

    def test_route_equations(self):
        from office_math import NS
        from zipfile import ZipFile
        from xml.etree import ElementTree
        for key in ('02-plan', '04-principle', '05-contrast', '12-window',
                    '14-fusion', '15-route', '16-literature'):
            spec = ASSETS / (key+'.json')
            output = self.root / (key+'.pptx')
            make_ppt([spec], output)
            wanted = sum(map(len, json.loads(spec.read_text('utf8'))['equations'].values()))
            self.assertGreater(wanted, 0)
            for path in [output, spec.with_suffix('.pptx')]:
                with ZipFile(path) as archive:
                    slide = ElementTree.fromstring(archive.read('ppt/slides/slide1.xml'))
                self.assertEqual(len(slide.findall('.//a14:m/m:oMath', NS)), wanted)
                self.assertFalse(inspect_slides(path)[0]['warnings'], key)
        # Check citations away from the footer and an inline variable in regular text.
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        for n, label in enumerate(['结构图 [1]', '模块［2，3］', '测点【4–6】', '变量 z']):
            slide.shapes.add_textbox(0,Pt(n*40),Pt(220),Pt(30)).text = label
        path = self.root / 'marked.pptx'
        prs.save(path)
        page, = inspect_slides(path)
        self.assertEqual(sum('引用' in x for x in page['warnings']), 3)
        self.assertTrue(any('数学符号' in x for x in page['warnings']))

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

    def test_route_relations_and_images(self):
        for name in ['15-route', '16-literature']:
            spec = ASSETS / (name + '.json')
            rendered = self.root / (name + '.pptx')
            make_ppt([spec], rendered)
            current, = inspect_slides(rendered)
            packaged, = inspect_slides(spec.with_suffix('.pptx'))
            self.assertEqual(current['relations'], packaged['relations'])
            self.assertEqual(len(current['relations']), 9)
            self.assertFalse(current['warnings'])
        # Check attribution survives without using slide text as a bibliography.
        def leaves(shapes):
            for sh in shapes:
                if hasattr(sh,'shapes'):
                    yield from leaves(sh.shapes)
                else:
                    yield sh
        prs = Presentation(rendered)
        parts = list(leaves(prs.slides[0].shapes))
        descriptions = [sh._element.nvPicPr.cNvPr.get('descr') for sh in parts if hasattr(sh,'image')]
        self.assertEqual(len(descriptions),4)
        self.assertTrue(all('10.3390/s25164984' in d and 'CC BY 4.0' in d for d in descriptions))
        self.assertEqual(sum('阶段一' in pic['groups'][0] for pic in current['pictures']),2)
        first = current['relations'][0]
        next(sh for sh in parts if sh.name == first['label']).text = ''
        prs.slides[0].shapes.add_textbox(0,Pt(890),Pt(400),Pt(25)).text = 'doi.org/10.1234/example'
        prs.save(rendered)
        broken, = inspect_slides(rendered)
        self.assertEqual(len(broken['relations']), 8)
        self.assertTrue(any(first['arrow'] in w for w in broken['warnings']))
        self.assertTrue(any('引用' in w for w in broken['warnings']))

    def test_draft_and_missing_relationship(self):
        source = ASSETS / '16-literature.json'
        path = self.root / 'draft.pptx'
        make_ppt([source], path, draft=True)
        draft, = inspect_slides(path)
        self.assertEqual(len(draft['pictures']), 0)
        self.assertEqual(sum('图位' in w for w in draft['warnings']),4)
        spec = json.loads(source.read_text(encoding='utf8'))
        spec['relations']['l138'] = 'missing'
        file = self.root / 'missing.json'
        file.write_text(json.dumps(spec),encoding='utf8')
        with self.assertRaisesRegex(ValueError,'l138'):
            make_ppt([file],path,draft=True)

    def test_simple_branch_labels(self):
        src = SKILL / 'assets/route.json'
        deck = self.root / 'branches.pptx'
        make_ppt([src],deck)
        page, = inspect_slides(deck)
        self.assertEqual(len(page['arrows']),len(page['relations']))
        self.assertFalse(page['warnings'])
        spec = json.loads(src.read_text(encoding='utf8'))
        self.assertEqual([v['text'] for v in page['relations'][:2]],spec['rows'][1]['relation'])
        spec['rows'][1]['relation'] = ['only one label']
        file = self.root / 'branches.json'
        file.write_text(json.dumps(spec),encoding='utf8')
        with self.assertRaises(ValueError):
            make_ppt([file],deck)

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
