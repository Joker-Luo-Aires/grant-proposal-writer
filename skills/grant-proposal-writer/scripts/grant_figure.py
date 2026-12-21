"""按申请书章节查提示词和可选写法。制图时由可编辑 PPTX 导出 PNG，再将 PNG 嵌入 Word。"""
import argparse
from figure_audit import inspect_slides, sha, validate_sources, verify
from figure_audit import has_note_pages, notes_free_copy, require_no_notes
import io
import json
from pathlib import Path
import subprocess
import shutil
import sys
import zipfile
from xml.etree import ElementTree as ET

from chapters import COMBINED, ROOT, chapters, display, select

DEMO_TITLES = {'content':'研究目标与研究内容的对应关系', 'plan':'总体研究方案与技术路线',
               'innovation':'已有方法与拟议方法的区别及检验依据'}

def check_deck(deck):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    if deck.suffix.lower()!='.pptx' or str(deck).startswith(('\\\\','//')):
        raise ValueError('Use a local .pptx')
    with zipfile.ZipFile(deck) as z:
        for n in z.namelist():
            if n.lower().endswith('vbaproject.bin'):
                raise ValueError('Macros are not supported')
            if n.endswith('.rels'):
                for obj in ET.fromstring(z.read(n)):
                    if obj.get('TargetMode')=='External' and not obj.get('Type','').endswith('/hyperlink'):
                        raise ValueError('Embed all source materials locally')
    p=Presentation(deck)
    def leaves(shapes):
        for s in shapes:
            if s.shape_type==MSO_SHAPE_TYPE.GROUP:yield from leaves(s.shapes)
            else:yield s
    counts=[]
    for slide in p.slides:
        ss=list(leaves(slide.shapes))
        native=[s for s in ss if s.has_table or s.has_chart or s.shape_type in
                (MSO_SHAPE_TYPE.AUTO_SHAPE,MSO_SHAPE_TYPE.LINE,MSO_SHAPE_TYPE.TEXT_BOX,MSO_SHAPE_TYPE.FREEFORM)]
        if len(native)<2 and not any(s.has_chart or s.has_table for s in native):
            raise ValueError('Need editable PowerPoint shapes, text, connectors, tables or charts')
        if any(s.shape_type==MSO_SHAPE_TYPE.PICTURE and s.width*s.height>.8*p.slide_width*p.slide_height for s in ss):
            raise ValueError('Do not use an image as the diagram')
        counts.append(len(native))
    if not counts:raise ValueError('Empty presentation')
    return counts

def export(deck,stem,pixels):
    # The PowerPoint file on disk is always the only rendering input.
    if sys.platform!='win32':
        raise RuntimeError('PowerPoint export requires desktop PowerPoint on Windows. The editable PPTX is retained.')
    ps=Path(__file__).with_name('export.ps1')
    subprocess.run([shutil.which('pwsh.exe') or 'powershell.exe','-NoProfile','-NonInteractive','-File',str(ps),
                    '-Deck',str(deck),'-Stem',str(stem),'-Pixels',str(pixels)],check=True,timeout=240)

def embed(word,out,files,captions,mm):
    from docx import Document
    from docx.shared import Mm,Pt,RGBColor
    from docx.oxml.ns import qn
    from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
    from PIL import Image
    doc=Document(word) if word else Document()
    if not word:
        s=doc.sections[0]
        s.page_width,s.page_height=Mm(210),Mm(297)
        s.left_margin=s.right_margin=Mm(26)
        s.top_margin=s.bottom_margin=Mm(23)
    def available(section):
        # Width of the narrowest column in this section, including unequal columns.
        def val(x, fallback):
            return x if x is not None else Mm(fallback)
        width = (val(section.page_width,210) - val(section.left_margin,26)
                 - val(section.right_margin,26) - val(section.gutter,0))
        height = (val(section.page_height,297) - val(section.top_margin,23)
                  - val(section.bottom_margin,23) - Mm(28))
        cols = section._sectPr.find(qn('w:cols'))
        if cols is not None:
            n = int(cols.get(qn('w:num'), '1'))
            gap = int(cols.get(qn('w:space'), '720')) * 635
            explicit = [int(c.get(qn('w:w'))) * 635 for c in cols.findall(qn('w:col'))
                        if c.get(qn('w:w'))]
            if explicit and cols.get(qn('w:equalWidth'), '1') in ('0', 'false', 'off'):
                width = min(width, min(explicit))
            elif n > 1:
                width = (width - (n-1)*gap) // n
        if min(width, height) <= 0:
            raise ValueError('Check margins or columns')
        return min(width, Mm(mm)), height

    sections = [available(x) for x in doc.sections]
    def bounds(paragraph):
        index = len(paragraph.xpath('preceding::w:pPr/w:sectPr'))
        return sections[min(index, len(sections)-1)]
    known={x._inline.docPr.get('name') for x in doc.inline_shapes if x._inline.docPr.get('name','').startswith('GrantFigure-')}
    expected={f'GrantFigure-{i:02d}' for i in range(1,len(files)+1)}
    if known and known!=expected:
        raise ValueError('Slide count differs from the previously inserted set. Use an updated copy with dedicated markers.')
    changes=[]
    for i,(png,caption) in enumerate(zip(files,captions),1):
        tag=f'[[图{i}]]'
        ident=f'GrantFigure-{i:02d}'
        anchors=[p for p in doc.paragraphs if p.text.strip()==tag]
        extant=[x for x in doc.inline_shapes if x._inline.docPr.get('name')==ident]
        if word and len(anchors)+len(extant)!=1:
            raise ValueError(f'Expected one dedicated paragraph {tag} or one previously inserted image {ident}')
        paragraph = (extant[0]._inline.xpath('ancestor::w:p')[0] if extant else
                     anchors[0]._p if anchors else None)
        limit, high = bounds(paragraph) if paragraph is not None else sections[-1]
        with Image.open(png) as im:
            width=min(limit,round(high*im.width/im.height))
            im.verify()
        if extant:
            item=extant[0]
            # Change only this relationship. Keep caption, paragraph and placement intact.
            rid=item._inline.graphic.graphicData.pic.blipFill.blip.get(qn('r:embed'))
            new_id,_=doc.part.get_or_add_image(str(png))
            item._inline.graphic.graphicData.pic.blipFill.blip.set(qn('r:embed'),new_id)
            if rid!=new_id and not doc._element.xpath('.//a:blip[@r:embed="'+rid+'"]'):
                doc.part.drop_rel(rid)
            if item._inline.docPr.get('descr') and not caption:caption=item._inline.docPr.get('descr')
            width=min(width,item.width)
            with Image.open(png) as im:
                item.width=int(width)
                item.height=round(width*im.height/im.width)
            changes.append('refreshed')
        else:
            p=anchors[0] if word else doc.add_paragraph()
            if p._p.xpath('.//w:drawing|.//w:bookmarkStart|.//w:fldChar|.//w:hyperlink|.//w:sectPr|.//w:commentRangeStart'):
                raise ValueError('Use a dedicated marker paragraph with no existing content or fields')
            p.clear()
            p.alignment=Align.CENTER
            pf=p.paragraph_format
            pf.left_indent=pf.right_indent=pf.first_line_indent=Pt(0)
            pf.keep_together=True
            pf.keep_with_next=True
            pf.space_before=pf.space_after=Pt(4)
            pf.line_spacing=1.0
            if not word and i>1:pf.page_break_before=True
            item=p.add_run().add_picture(str(png),width=int(width))
            if caption:
                cp=doc.add_paragraph(style='Caption' if 'Caption' in doc.styles else 'Normal')
                p._p.addnext(cp._p)
                cp.alignment=Align.CENTER
                fmt=cp.paragraph_format
                fmt.keep_with_next=False
                fmt.first_line_indent=Pt(0)
                fmt.space_before=Pt(1)
                fmt.space_after=Pt(6)
                fmt.line_spacing=1.15
                r=cp.add_run(caption)
                r.font.name='Times New Roman'
                r._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
                r.font.color.rgb=RGBColor(0,0,0)
                r.italic=False
                r.bold=True
                r.font.size=Pt(10.5)
            changes.append('inserted')
        item._inline.docPr.set('name',ident)
        if caption:item._inline.docPr.set('descr',caption)
    buffer=io.BytesIO()
    doc.save(buffer)
    check=Document(buffer)
    for i,png in enumerate(files,1):
        obj,=[s for s in check.inline_shapes if s._inline.docPr.get('name')==f'GrantFigure-{i:02d}']
        rid=obj._inline.graphic.graphicData.pic.blipFill.blip.get(qn('r:embed'))
        if check.part.related_parts[rid].blob!=png.read_bytes():
            raise ValueError('Word image mismatch')
    with out.open('xb') as f:f.write(buffer.getvalue())
    return changes

def run(a):
    items = chapters()
    if a.list:
        for c in items:
            print(c['number'], c['group'], '·', c['title'], ' '.join(d['fig'] for d in c['drawings']))
        return
    src = a.source
    if not src:
        raise ValueError('请指定章节、JSON 或 PPTX 文件。使用 --list 查看章节。')
    chapter = select(items, src)
    if a.approach and (a.prompt or a.template or a.figure or src in COMBINED):
        raise ValueError('--approach 请单独用于一个章节。')
    if a.figure:
        if not chapter:
            raise ValueError('--figure 需要指定一个章节。')
        options = chapter['drawings']
        diagram = next((d for d in options if a.figure in (d['fig'], d['title'])), None)
        if not diagram:
            raise ValueError('请核对本节图样，可选 ' + ' / '.join(d['fig'] for d in options))
        chapter = dict(chapter, drawings=[diagram])
    if a.prompt or a.template or a.approach:
        if src in COMBINED:
            for key in COMBINED[src]:
                display(select(items, key), a.prompt, a.template, a.approach)
            return
        if not chapter:
            raise ValueError('未找到对应章节，请用 --list 查看章节。')
        display(chapter, a.prompt, a.template, a.approach)
        return
    if not a.prefix:raise ValueError('Provide output prefix without extension')
    stem=a.prefix.resolve()
    if stem.suffix.lower() in ('.pptx','.png','.docx'):raise ValueError('Use a prefix without extension')
    def path(ext):return Path(str(stem)+ext)
    word=a.word.resolve() if a.word else None
    if word and (not word.is_file() or word.suffix.lower()!='.docx'):
        raise ValueError('Provide a local .docx with marker paragraphs')
    if not 25<=a.mm<=220 or not 1200<=a.pixels<=6000:raise ValueError('Check mm or pixels')
    source=Path(src)
    existing=source.suffix.lower()=='.pptx'
    if a.draft_only and (existing or word or a.sources or a.proofs or a.caption or a.keep_captions):
        raise ValueError('--draft-only 仅用于章节或布局 JSON，不插图、不处理 Word')
    if existing:
        deck=source.resolve()
        counts=check_deck(deck)
        total=len(counts)
        caps=['']*total if word else [f'图{i+1} {deck.stem}' for i in range(total)]
    else:
        if chapter or src=='三类示例':
            chosen = [select(items, k) for k in DEMO_TITLES] if src=='三类示例' else [chapter]
            if any(not c['drawings'] for c in chosen):
                raise ValueError('本节未预设配图。请提供本地可编辑 PPTX 或布局 JSON。')
            # The three-part example uses a common heat-exchanger case across slides.
            files=[ROOT/'assets/engineering'/(c['drawings'][0]['fig']+'.json') for c in chosen]
            if src=='三类示例':
                files[1]=ROOT/'assets/engineering/02-plan.json'
            caps=[f'图{i} '+(c['drawings'][0]['title'] if src!='三类示例' else DEMO_TITLES[c['id']]) for i,c in enumerate(chosen,1)]
        else:
            files=[source.resolve()]
            if source.suffix.lower()!='.json':raise ValueError('Expected a topic, JSON template or .pptx')
            caps=['图1 '+source.stem]
        deck=path('.pptx')
        total=len(files)
    if a.caption:caps=[x.replace("\u3000"," ") for x in a.caption]
    if a.keep_captions:
        if not word or a.caption:raise ValueError('--keep-captions requires --word and no --caption')
        caps=['']*total
    if len(caps)!=total:raise ValueError('Supply one full caption per slide')
    pngs=[path(f'-{i+1:02d}.png') for i in range(total)]
    doc=path('.docx')
    log=path('.json')
    for file in ([deck] if a.draft_only else pngs+[doc,log]+([] if existing else [deck])):
        if file.exists():raise FileExistsError('Output exists. Use a new prefix: '+str(file))
    stem.parent.mkdir(parents=True,exist_ok=True)
    if not existing:
        from engineering_figure import make_ppt
        make_ppt(files,deck,a.font,a.bold,draft=a.draft_only)
        counts=check_deck(deck)
    route = a.route or src == '三类示例' or (chapter is not None and chapter['id'] == 'plan')
    route = route or '技术路线' in source.stem or '技术路线' in stem.name
    if route:
        if existing and has_note_pages(deck):
            clean = path('.pptx')
            notes_free_copy(deck, clean)
            deck = clean
            counts = check_deck(deck)
        require_no_notes(deck)
    audit=inspect_slides(deck)
    if a.draft_only:
        print('初稿已保存，图位待核实、选图和复查。',deck)
        return
    credits=[]
    if a.sources:
        supplied=json.loads(a.sources.read_text(encoding='utf-8-sig'))
        credits=supplied.get('sources') if isinstance(supplied,dict) else supplied
    elif not existing:
        for number, spec in enumerate(files, 1):
            layout=json.loads(spec.read_text(encoding='utf-8-sig'))
            credits.extend(dict(item,slide=number) for item in layout.get('credits',[]))
    elif deck.parent == (ROOT / 'assets/engineering').resolve() and deck.with_suffix('.json').is_file():
        layout=json.loads(deck.with_suffix('.json').read_text(encoding='utf-8-sig'))
        credits=[dict(item,slide=1) for item in layout.get('credits',[])]
    validate_sources(audit,credits)
    for i,page in enumerate(audit,1):
        if not any(row['slide']==i and row['object']=='@native' for row in credits):
            credits.append(dict(slide=i,module='可编辑图形',object='@native',
                                origin=deck.name if existing else files[i-1].name,
                                rights='原生对象，未引用外部图片' if not page['pictures'] else '原生部分，图片另列',
                                edits='原生绘制，方法依据与署名需对照原稿核实'))
        for warning in page['warnings']:
            print(f'第 {i} 页提示',warning)
    print('PowerPoint',deck,flush=True)
    digest=sha(deck)
    export(deck,stem,a.pixels)
    if sha(deck)!=digest:raise ValueError('PPTX changed while exporting. Save, then retry.')
    if word and existing and not a.keep_captions and not a.caption:
        caps=[f'图{i+1} {deck.stem}' for i in range(total)]
    changes=embed(word,doc,pngs,caps,a.mm)
    with zipfile.ZipFile(doc) as z:
        if any(b'\xe3\x80\x80' in z.read(name) for name in z.namelist()
               if name.startswith('word/') and name.endswith('.xml')):
            print('Word 含全角空格，请核对正文、表格、页眉页脚和题注，保留未经授权的原稿内容。')
    record=dict(pptx=deck.name,route=route,source_sha256=digest,renderer='Microsoft PowerPoint Slide.Export',
        sources=credits,
        slides=[dict(slide=i+1,objects=n,png=p.name,sha256=sha(p),word=changes[i],**audit[i])
                for i,(n,p) in enumerate(zip(counts,pngs))],docx=doc.name,docx_sha256=sha(doc))
    log.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
    widths=verify(log,deck,a.proofs)
    print('已核对原图，Word 图宽（mm）',widths,'，需另查实际版面与来源。')
    print(*pngs,doc,log,sep='\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--list',action='store_true',help='按章节列出提示词与配图')
    ap.add_argument('--figure',help='按本章图样代号或标题选取单幅绘图提示词或演示')
    ap.add_argument('--approach',help='按本节写法名称输出独立提示词，不制图')
    ap.add_argument('--template',action='store_true',help='显示本章可选写法，不制图')
    ap.add_argument('source',nargs='?',help='章节名或编号 | 三类示例 | JSON | 已编辑.pptx')
    ap.add_argument('prefix',type=Path,nargs='?',help='新输出前缀')
    ap.add_argument('--prompt',choices=('文字','绘图','图文'),help='显示本章实际提示词，不制图')
    ap.add_argument('--word',type=Path,help='含 [[图1]] 等独立占位段落的副本，或此前生成的 Word')
    ap.add_argument('--caption',action='append',help='含图号的完整题注，按每页顺序重复传入')
    ap.add_argument('--keep-captions',action='store_true',help='沿用已有题注')
    ap.add_argument('--route',action='store_true',help='技术路线 PPTX 或 JSON，交付副本不带演讲者备注')
    ap.add_argument('--draft-only',action='store_true',help='只生成原生 PPTX 初稿，图片位留给检索筛选后的科研插图')
    ap.add_argument('--sources',type=Path,help='图片来源 JSON 数组，按页码和 PPT 图片对象名对应')
    ap.add_argument('--proofs',type=Path,help='生成缩略、栏宽、灰度、低饱和预览的工作目录')
    ap.add_argument('--mm',type=float,default=150)
    ap.add_argument('--pixels',type=int,default=2400)
    ap.add_argument('--font')
    ap.add_argument('--bold')
    try:run(ap.parse_args())
    except Exception as e:sys.exit('未完成。'+str(e))
