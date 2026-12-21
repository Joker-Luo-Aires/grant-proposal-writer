"""Build editable PowerPoint equations from structured runs, without evaluating markup."""
from copy import deepcopy
from lxml import etree as ET

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
A14 = 'http://schemas.microsoft.com/office/drawing/2010/main'
NS = {'a': A, 'm': M, 'a14': A14}
OPS = {'sub': ('sSub', 'e sub'), 'sup': ('sSup', 'e sup'),
       'subsup': ('sSubSup', 'e sub sup'), 'frac': ('f', 'num den'),
       'under': ('limLow', 'e lim'), 'norm': ('d', 'e')}


def _draw(parent, content, style):
    if isinstance(content, list):
        for item in content:
            _draw(parent, item, style)
        return
    if isinstance(content, str):
        content = {'var': content}
    if not isinstance(content, dict) or len(content) != 1:
        raise ValueError('Each equation element needs one operator')
    op, value = next(iter(content.items()))
    def element(root, name):
        return ET.SubElement(root, '{%s}%s' % (M, name))
    if op in ('var', 'plain'):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Empty math token')
        run = element(parent, 'r')
        if op == 'plain':
            element(element(run, 'rPr'), 'sty').set('{%s}val' % M, 'p')
        run.append(deepcopy(style))
        element(run, 't').text = value
        return
    if op not in OPS:
        raise ValueError('Unknown equation operator: ' + op)
    obj, parts = OPS[op]
    if not isinstance(value, list) or len(value) != len(parts.split()):
        raise ValueError('Wrong equation operand count for ' + op)
    node = element(parent, obj)
    prop = element(node, obj + 'Pr')
    if op == 'norm':
        for side in ('begChr', 'endChr'):
            element(prop, side).set('{%s}val' % M, '‖')
    element(prop, 'ctrlPr').append(deepcopy(style))
    for role, child in zip(parts.split(), value):
        _draw(element(node, role), child, style)


def equation(spec, points, color='142332'):
    style = ET.Element('{%s}rPr' % A, sz=str(round(100*points)), lang='en-US', b='0')
    ET.SubElement(ET.SubElement(style, '{%s}solidFill' % A), '{%s}srgbClr' % A,
                  val=color.lstrip('#'))
    ET.SubElement(style, '{%s}latin' % A, typeface='Cambria Math')
    ET.SubElement(style, '{%s}ea' % A, typeface='宋体')
    holder = ET.Element('{%s}m' % A14, nsmap=NS)
    math = ET.SubElement(holder, '{%s}oMath' % M)
    _draw(math, spec, style)
    if not math.findall('.//m:t', NS):
        raise ValueError('Missing equation content')
    return holder


def apply_math(shape, entries):
    """Replace complete, unique matched spans with inline Office Math."""
    for item in entries:
        match = item['match']
        if not match or not match.strip():
            raise ValueError('Empty math match')
        runs = shape._element.xpath('./p:txBody/a:p/a:r/a:t')
        found = [r for r in runs if match in (r.text or '')]
        if len(found) != 1 or found[0].text.count(match) != 1:
            raise ValueError(f'{shape.name}: match must occur once within a run: {match}')
        t = found[0]
        run = t.getparent()
        prop = run.find('a:rPr', NS)
        rgb = prop.find('a:solidFill/a:srgbClr', NS)
        size = int(prop.get('sz')) / 100
        expr = equation(item['math'], size*item.get('scale', 1),
                        rgb.get('val') if rgb is not None else '142332')
        before, after = t.text.split(match)
        run.addnext(expr)
        if after:
            tail = deepcopy(run)
            tail.find('a:t', NS).text = after
            expr.addnext(tail)
        if before:
            t.text = before
        else:
            run.getparent().remove(run)
