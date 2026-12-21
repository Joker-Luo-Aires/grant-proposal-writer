"""Check final PPTX, exported PNGs, inserted Word pictures and figure credits."""
import argparse
import hashlib
import json
import re
from pathlib import Path

RELATION = '关系文字对象：'
IMAGE_SLOT = '预留科研图位：'
BIBLIOGRAPHY = re.compile(r'doi\.org/|\bdoi\s*[:：]?\s*10\.|creativecommons\.org/|\bCC BY\b|©\s*\d{4}',re.I)


CITATION_NUMBER = re.compile(r'[\[【［]\s*\d+(?:\s*[-–—~～,，、;；]\s*\d+)*\s*[\]】］]')
MATH_TEXT = re.compile(r'[=≠≤≥∥∈∑√×−Α-Ωα-ω₀-₉⁰¹²³⁴-⁹\U0001D400-\U0001D7FF]|(?<![A-Za-z])[a-zA-Z](?![A-Za-z])')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def has_note_pages(deck):
    # Check the package, including orphan notes. Reading slide.notes_slide
    # would itself create an empty notes page on slides without one.
    from zipfile import ZipFile
    with ZipFile(deck) as package:
        return any(n.lower().startswith('ppt/notesslides/') and n.lower().endswith('.xml')
                   for n in package.namelist())


def require_no_notes(deck):
    if has_note_pages(deck):
        raise ValueError('技术路线图不得有演讲者备注，请另存无备注版本并重新导出。')


def notes_free_copy(source, destination):
    """Detach the notes pages and notes master from a working copy only."""
    from io import BytesIO
    from pptx import Presentation
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.oxml.ns import qn
    presentation = Presentation(source)
    for part, kind in [(s.part, RT.NOTES_SLIDE) for s in presentation.slides] + [
            (presentation.part, RT.NOTES_MASTER)]:
        for rel in list(part.rels.values()):
            if rel.reltype == kind:
                part.drop_rel(rel.rId)
    for node in presentation._element.findall(qn('p:notesMasterIdLst')):
        presentation._element.remove(node)
    buf = BytesIO()
    presentation.save(buf)
    require_no_notes(buf)
    with destination.open('xb') as out:
        out.write(buf.getvalue())


def inspect_slides(deck):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE as S, MSO_SHAPE_TYPE as T
    horizontal = (S.RIGHT_ARROW, S.LEFT_ARROW)
    vertical = (S.UP_ARROW, S.DOWN_ARROW)
    pages = []
    seen = {}

    def visit(shapes, groups=()):
        for shape in shapes:
            meta = shape._element.xpath('./*/p:cNvPr')
            description = meta[0].get('descr','') if meta else ''
            if description.startswith(RELATION):
                tagged.append((shape.name,description[len(RELATION):]))
            if description.startswith(IMAGE_SLOT) and shape.shape_type != T.PICTURE:
                page['warnings'].append('未替换的科研图位 '+shape.name)
            if shape.has_text_frame:
                math = shape._element.xpath('./p:txBody//*[local-name()="oMath"]')
                if math:
                    page['equations'].append(dict(object=shape.name, count=len(math)))
                visible = ''.join(shape._element.xpath('./p:txBody//*[local-name()="t"]/text()'))
                if visible.strip():
                    labels.setdefault(shape.name,[]).append(visible.strip())
                if BIBLIOGRAPHY.search(visible) or CITATION_NUMBER.search(visible):
                    page['warnings'].append('疑似图内引用，检查全图并将出处移入清单 '+shape.name)
                if MATH_TEXT.search(shape.text) or shape._element.xpath('./p:txBody/a:p/a:r/a:rPr[@baseline and @baseline!="0"]'):
                    page['warnings'].append('检查普通文本中的数学符号，技术路线图须用原生公式 '+shape.name)
            if shape.shape_type == T.GROUP:
                page['groups'].append(shape.name)
                visit(shape.shapes, groups + (shape.name,))
            elif shape.shape_type == T.PICTURE:
                digest = hashlib.sha256(shape.image.blob).hexdigest()
                names = [p['object'] for p in page['pictures']]
                if shape.name in names:
                    raise ValueError(f'第 {i} 页图片重名，请在选择窗格中区分 {shape.name}')
                page['pictures'].append(dict(object=shape.name, groups=list(groups), sha256=digest))
                if digest in seen:
                    page['warnings'].append(f'{shape.name} 与 {seen[digest]} 共用图片，核对阶段与用途')
                seen[digest] = f'第 {i} 页 {shape.name}'
            elif shape.shape_type == T.AUTO_SHAPE and shape.auto_shape_type in horizontal + vertical:
                if not description.startswith(RELATION):
                    page['warnings'].append('主箭头未关联关系文字，请在图面复核 '+shape.name)
                w, h = shape.width, shape.height
                length, breadth = (w, h) if shape.auto_shape_type in horizontal else (h, w)
                if min(w, h) <= 0:
                    raise ValueError(f'第 {i} 页箭头尺寸为零，检查 {shape.name}')
                # DrawingML head length = adj2 times the shorter side.
                head = shape.adjustments[1] * min(w, h) / length
                shaft = shape.adjustments[0]
                if not 0 < head < 1 or not 0 < shaft < 1:
                    raise ValueError(f'第 {i} 页箭身或箭头消失，检查 {shape.name}')
                if not .2999 <= head <= .5001 or breadth > length:
                    page['warnings'].append(f'{shape.name} 请复核头长与箭身宽度')
                page['arrows'].append(dict(object=shape.name, head_fraction=round(head, 4),
                                           shaft_width_fraction=round(shaft, 4),
                                           length_pt=round(length / 12700, 2),
                                           breadth_pt=round(breadth / 12700, 2)))

    for i, slide in enumerate(Presentation(deck).slides, 1):
        page = dict(pictures=[], groups=[], arrows=[], equations=[], warnings=[])
        tagged, labels = [], {}
        visit(slide.shapes)
        page['relations'] = []
        for arrow,key in tagged:
            phrases = labels.get(key,[])
            if len(phrases) != 1:
                page['warnings'].append('箭头的关系文字缺失或重名 '+arrow+' → '+key)
            else:
                page['relations'].append(dict(arrow=arrow,label=key,text=phrases[0]))
        pages.append(page)
    return pages


def validate_sources(pages, sources):
    """Match each credited raster to exactly one picture. @native denotes a page's drawn objects."""
    if not isinstance(sources, list):
        raise ValueError('来源文件应为 JSON 数组')
    expected = {(i, p['object']): p['sha256']
                for i, page in enumerate(pages, 1) for p in page['pictures']}
    used = set()
    for row in sources:
        if not isinstance(row, dict) or type(row.get('slide')) is not int or not 1 <= row['slide'] <= len(pages):
            raise ValueError('请核对来源页码 slide')
        for field in ('module', 'object', 'origin', 'rights', 'edits'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f'第 {row["slide"]} 页缺少来源字段 {field}')
        key = (row['slide'], row['object'])
        if key[1] == '@native':
            continue
        if key not in expected or key in used:
            raise ValueError(f'来源与 PPT 图片不符或重复 {key}')
        if row.get('sha256', expected[key]) != expected[key]:
            raise ValueError(f'图片已变更，请更新来源 {key}')
        row['sha256'] = expected[key]
        used.add(key)
    if expected.keys() - used:
        raise ValueError(f'请用 --sources 补充图片来源 {sorted(expected.keys() - used)}')
    return sources


def word_pictures(docx, pngs):
    from docx import Document
    from docx.oxml.ns import qn
    doc = Document(docx)
    sizes = []
    for i, png in enumerate(pngs, 1):
        ident = f'GrantFigure-{i:02d}'
        items = [x for x in doc.inline_shapes if x._inline.docPr.get('name') == ident]
        if len(items) != 1:
            raise ValueError(f'Word 插图缺失或重复 {ident}')
        item = items[0]
        rid = item._inline.graphic.graphicData.pic.blipFill.blip.get(qn('r:embed'))
        if doc.part.related_parts[rid].blob != png.read_bytes():
            raise ValueError(f'Word 嵌入图不一致 {ident}')
        sizes.append(round(item.width.mm, 2))
    return sizes


def proofs(png, mm, dest):
    """Local diagnostics only. Never use these copies for embedding."""
    from PIL import Image, ImageEnhance
    dest.mkdir(exist_ok=True, parents=True)
    with Image.open(png) as src:
        rgba = src.convert('RGBA')
        rgb = Image.new('RGB', rgba.size, 'white')
        rgb.paste(rgba, mask=rgba.getchannel('A'))
        for tag, width in [('thumb', 360), ('column', round(mm * 96 / 25.4)),
                           ('gray', 1200), ('muted', 1200)]:
            im = rgb.copy()
            im.thumbnail((width, max(1, round(width * rgb.height / rgb.width))), Image.Resampling.LANCZOS)
            if tag == 'gray':
                im = im.convert('L')
            elif tag == 'muted':
                im = ImageEnhance.Color(im).enhance(.25)
            out = dest / f'{png.stem}-{tag}.png'
            with out.open('xb') as f:
                im.save(f, 'PNG')


def verify(log, deck=None, preview=None):
    record = json.loads(log.read_text(encoding='utf-8-sig'))
    deck = deck or log.parent / record['pptx']
    docx = log.parent / record['docx']
    if sha(deck) != record['source_sha256'] or sha(docx) != record['docx_sha256']:
        raise ValueError('PPTX 或 Word 已变更，请重新导出并核对')
    if record.get('route'):
        require_no_notes(deck)
    pages = inspect_slides(deck)
    slides = record['slides']
    if len(slides) != len(pages):
        raise ValueError('页数不一致')
    sources = record['sources']
    validate_sources(pages, sources)
    if {row['slide'] for row in sources if row['object']=='@native'} != set(range(1,len(pages)+1)):
        raise ValueError('请核对每页原生图形的依据')
    pngs = []
    for i, row in enumerate(slides, 1):
        for warning in pages[i-1]['warnings']:
            if __name__ == '__main__':
                print(f'第 {i} 页提示', warning)
        png = log.parent / row['png']
        if row['slide'] != i or sha(png) != row['sha256'] or row['pictures'] != pages[i-1]['pictures']:
            raise ValueError(f'请核对第 {i} 页顺序、PNG 和来源')
        pngs.append(png)
    sizes = word_pictures(docx, pngs)
    if preview:
        for png, mm in zip(pngs, sizes):
            proofs(png, mm, preview)
    return sizes


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path, help='grant_figure.py 输出的核对清单')
    parser.add_argument('--pptx', type=Path, help='原 PPTX 不在清单目录时指定')
    parser.add_argument('--proofs', type=Path, help='缩略、灰度、低饱和及 96 dpi 栏宽预览目录')
    args = parser.parse_args()
    try:
        widths = verify(args.log, args.pptx, args.proofs)
        print('文件与嵌入图一致，Word 图宽（mm）', widths, '。仍需看图并核实科研内容和许可。')
    except Exception as exc:
        parser.exit(1, '核对失败。' + str(exc) + '\n')
