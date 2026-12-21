"""Build a native PowerPoint drawing. No raster or parallel figure rendering."""
from pathlib import Path
import json
from PIL import Image
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN, MSO_AUTO_SIZE
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.dml.color import RGBColor
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
import layout as lay
from figure_audit import RELATION, IMAGE_SLOT
from office_math import apply_math

def rgb(c):
    return RGBColor.from_string(c.lstrip('#').upper())

def line_style(shape,c,width,dash=False):
    ln=shape.line
    if not c or c=='none':
        ln.fill.background()
        return
    ln.color.rgb=rgb(c)
    ln.width=Pt(width)
    if dash:
        ln.dash_style=MSO_LINE_DASH_STYLE.DASH

def simple(doc):
    s=lay.schedule(doc) if 'periods' in doc else lay.diagram(doc)
    d={'layout':[], 'text':{}, 'names':{}, 'size':[lay.W,s.height]}
    for n,(kind,a) in enumerate(s.items):
        if n in s.groups:
            d['layout'].append(['group', s.groups[n], []])
        k='part'+str(n)
        if kind=='box':
            key,x,y,w,h,fill,border,_=a
            label='进度或区域'
            obj=['box',key,[x,y,w,h],fill,border or 'none',1.7,24,0,lay.INK,0]
        elif kind=='text':
            x,cy,w,t,sz,c,bold,_,align=a
            d['text'][k]=label=t
            obj=['text',k,[x,cy-sz*.68,w,sz*1.36],'none','none',1,sz,bold,c,0,align]
        else:
            x,y,y2,*_,dash=a
            label='辅助约束' if dash else '主流程'
            obj=['line',k,[[x,y],[x,y2]],'8795A5' if dash else '00ACE0',3 if dash else 19,1,dash,12]
        d['names'][obj[1]]=f'{label} · {n}'
        d['layout'].append(obj)
        if n in s.relations:
            d.setdefault('relations', {})[k] = 'part'+str(s.relations[n])
    return d


def relation_names(d):
    """Map tagged cross-module arrows to the actual editable labels."""
    rows = {row[1]: row for row in d['layout']}
    names = d.get('names', {})
    result = {}
    relations = d.get('relations', {})
    if not isinstance(relations,dict):
        raise ValueError('relations 需要箭头键到文字键的映射')
    for key, label in relations.items():
        if not isinstance(label,str):
            raise ValueError('关系标签必须是文字键 '+key)
        edge, target = rows.get(key), rows.get(label)
        if not edge or edge[0] != 'line' or not edge[5]:
            raise ValueError('关系来源必须是箭头 '+key)
        if not target or target[0] != 'text' or not d['text'].get(label, '').strip():
            raise ValueError('箭头缺少关系文字 '+key)
        name = names.get(label, label)
        if name in result.values():
            raise ValueError('每条模块间箭头须有独立标签 '+key)
        result[key] = name
    return result


def make_ppt(specs,dest,regular=None,bold=None,*,draft=False):
    base_font=lay.FONT=lay.choose_font(regular,bold)
    lay.font.cache_clear()
    data=[]
    for f in specs:
        d=json.loads(f.read_text(encoding='utf-8-sig'))
        if 'layout' not in d:
            d=simple(d)
        w,h=d['size']
        if min(w,h)<100 or max(w,h)>5200 or max(w/h,h/w)>8:
            raise ValueError('Check canvas size or split into several figures')
        data.append((f,d))
    prs=Presentation()
    ratio=sorted(d['size'][1]/d['size'][0] for f,d in data)[len(data)//2]
    width=min(840,3600/ratio)
    height=width*ratio
    prs.slide_width,prs.slide_height=Pt(width),Pt(height)
    prs.core_properties.title=dest.stem
    prs.core_properties.author=''
    prs.core_properties.last_modified_by=''
    for f,d in data:
        lay.FONT=lay.choose_font(d['font'],bold) if not regular and d.get('font') else base_font
        lay.font.cache_clear()
        slide=prs.slides.add_slide(prs.slide_layouts[6])
        slide._element.cSld.set('name',f.stem)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb=rgb('FFFFFF')
        w,h=d['size']
        sx,sy=width/w,height/h
        scale=min(sx,sy)
        # Keep the physical aspect ratio for diagrams with evidence, axes or circles.
        if max(sx,sy)/scale>1.25 or any(k[0] in ('circle','image') for k in d['layout']):
            sx=sy=scale
        mx,my=(width-w*sx)/2,(height-h*sy)/2
        def point(x,y):
            if not (0<=x<=w+.01 and 0<=y<=h+.01):
                raise ValueError(f'Point outside canvas: {key} ({x}, {y})')
            return Pt(mx+x*sx),Pt(my+y*sy)
        labels=d['text']
        equations=d.get('equations', {})
        if set(equations)-set(labels):
            raise ValueError('Equation must target an existing label')
        relations=relation_names(d)
        credits={item['object']:item for item in d.get('credits',[])}

        def tag_arrow(shape,key):
            if key in relations:
                shape._element.xpath('./*/p:cNvPr')[0].set('descr',RELATION+relations[key])

        images={} if draft else d.get('images',{})
        seen=set()
        used=set()
        slots=set()
        group_name=None
        def finish_group():
            if group_name:
                members=list(slide.shapes)[group_pos:]
                if not members:raise ValueError('Empty group '+group_name)
                slide.shapes.add_group_shape(members).name=group_name
        for kind,key,coord,*style in d['layout']:
            if key in seen:
                raise ValueError('Duplicate key '+key)
            seen.add(key)
            if kind=='group':
                finish_group()
                group_name=key
                group_pos=len(slide.shapes)
                continue
            name=d.get('names',{}).get(key,key)
            if kind=='path':
                # Edit points directly in PowerPoint. No raster or SVG backgrounds.
                fill,stroke,sw,closed=style
                pts=[point(*p) for p in coord]
                pen=slide.shapes.build_freeform(*pts[0])
                pen.add_line_segments(pts[1:],close=bool(closed))
                sh=pen.convert_to_shape()
                sh.name=name
                sh.shadow.inherit=False
                if fill=='none':
                    sh.fill.background()
                else:
                    sh.fill.solid()
                    sh.fill.fore_color.rgb=rgb(fill)
                line_style(sh,stroke,sw*scale)
                continue
            if kind=='line':
                c,sw,arr,dash,tip=style
                if len(coord)<2:
                    raise ValueError('Missing endpoints '+key)
                if sw>=10 and arr and not dash and len(coord)==2 and (coord[0][0]==coord[1][0] or coord[0][1]==coord[1][1]):
                    (a,b),(x,y)=coord
                    point(a,b);point(x,y)
                    length=abs(b-y)*sy if x==a else abs(x-a)*sx
                    if length < 1.2*sw*scale:
                        raise ValueError('请加大主箭头的模块间距 '+name)
                    breadth=min(1.56*sw*scale,.78*length)
                    if x==a:
                        geo=(a-breadth/(2*sx),min(b,y),breadth/sx,abs(b-y))
                        form=MSO_SHAPE.DOWN_ARROW if y>b else MSO_SHAPE.UP_ARROW
                    else:
                        geo=(min(a,x),b-breadth/(2*sy),abs(a-x),breadth/sy)
                        form=MSO_SHAPE.RIGHT_ARROW if x>a else MSO_SHAPE.LEFT_ARROW
                    u,v,r,t=geo
                    point(u+r,v+t)
                    sh=slide.shapes.add_shape(form,*point(u,v),Pt(r*sx),Pt(t*sy))
                    # adj2 is in units of the short side, not the arrow's length.
                    sh.adjustments[0]=.48
                    sh.adjustments[1]=.40*length/breadth
                    sh.fill.solid();sh.fill.fore_color.rgb=rgb(c)
                    sh.line.fill.background()
                    sh.shadow.inherit=False
                    sh.name=name
                    tag_arrow(sh,key)
                    continue
                for j,(start,end) in enumerate(zip(coord,coord[1:])):
                    if start==end:raise ValueError('Zero length line '+key)
                    ln=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,*point(*start),*point(*end))
                    ln.name=f'{name}.{j+1}'
                    line_style(ln,c,sw*scale,dash)
                    ln.shadow.inherit=False
                    if arr and j==len(coord)-2:
                        tag_arrow(ln,key)
                        t='lg' if tip>4*sw else 'med'
                        ln.line._get_or_add_ln().append(parse_xml(f'<a:tailEnd {nsdecls("a")} type="triangle" w="med" len="{t}"/>'))
                continue
            x,y,r,t=coord
            if min(r,t)<=0:raise ValueError('Invalid size '+key)
            point(x+r,y+t)
            rect=(*point(x,y),Pt(r*sx),Pt(t*sy))
            if kind=='image':
                slots.add(key)
                if images.get(key):
                    src=images[key]
                    if src.startswith(('//','\\\\','http:','https:')):
                        raise ValueError('Local source only')
                    src=f.parent/src
                    with Image.open(src,formats=['PNG','JPEG']) as im:
                        iw,ih=im.size
                    factor=min(r*sx/iw,t*sy/ih)
                    ww,hh=iw*factor,ih*factor
                    sh=slide.shapes.add_picture(str(src),Pt(mx+(x+r/2)*sx-ww/2),Pt(my+(y+t/2)*sy-hh/2),Pt(ww),Pt(hh))
                    sh.name=name
                    if name in credits:
                        source=credits[name]
                        description=' '.join(source.get(k,'') for k in ('origin','rights','edits'))
                        sh._element.nvPicPr.cNvPr.set('descr',description)
                    used.add(key)
                    continue
                kind='box'
                style=style or ['#F9FBFD','#81909D',2,24,0,'#566777',1]
            fill,stroke,sw,fs,b,c,dash,*alignment=style
            if kind=='text':
                if key not in labels:raise ValueError('Missing text '+key)
                sh=slide.shapes.add_textbox(*rect)
            else:
                shape={'box':MSO_SHAPE.RECTANGLE,'round':MSO_SHAPE.ROUNDED_RECTANGLE,
                       'diamond':MSO_SHAPE.DIAMOND,'circle':MSO_SHAPE.OVAL}[kind]
                sh=slide.shapes.add_shape(shape,*rect)
                if kind=='round':sh.adjustments[0]=.06
            sh.name=name
            if key in slots:
                sh._element.nvSpPr.cNvPr.set('descr',IMAGE_SLOT+name)
            sh.shadow.inherit=False
            if fill=='none':
                sh.fill.background()
            else:
                sh.fill.solid()
                sh.fill.fore_color.rgb=rgb(fill)
            line_style(sh,stroke,sw*scale,dash)
            if key not in labels:
                continue
            used.add(key)
            lines,fs=lay.fit_text(labels[key],r,t,fs,b,kind)
            size=fs*scale
            tf=sh.text_frame
            tf.clear()
            tf.auto_size=MSO_AUTO_SIZE.NONE
            tf.word_wrap=False
            tf.vertical_anchor=MSO_ANCHOR.MIDDLE
            tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
            for j,txt in enumerate(lines):
                p=tf.add_paragraph() if j else tf.paragraphs[0]
                p.space_after=p.space_before=Pt(0)
                p.line_spacing=Pt(size*1.24)
                p.alignment=PP_ALIGN.LEFT if alignment==['left'] else PP_ALIGN.CENTER
                run=p.add_run()
                run.text=txt
                fo=run.font
                fo.name=d.get('latin',lay.FONT[2])
                fo.size=Pt(size)
                fo.bold=bool(b)
                fo.color.rgb=rgb(c)
                rpr=run._r.get_or_add_rPr()
                rpr.set('lang','zh-CN')
                ea=parse_xml(f'<a:ea {nsdecls("a")}/>')
                ea.set('typeface',lay.FONT[2])
                rpr.append(ea)
            if key in equations:
                apply_math(sh,equations[key])
        finish_group()
        # Optional second level for moving an entire stage in the selection pane.
        for title, names in d.get('stages',{}).items():
            members=[sh for sh in slide.shapes if sh.name in names]
            if not members or len(members)!=len(names) or set(sh.name for sh in members)!=set(names):
                raise ValueError('Check stage members '+title)
            slide.shapes.add_group_shape(members).name=title
        if set(labels)-used or set(images)-slots:
            raise ValueError('Unused text or images '+str((set(labels)-used)|(set(images)-slots)))
    prs.save(dest)
