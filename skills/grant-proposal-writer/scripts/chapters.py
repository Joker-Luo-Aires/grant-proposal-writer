"""Read the same chapter Markdown for the command line, website and GitHub view."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def chapters():
    index = (ROOT / 'SKILL.md').read_text(encoding='utf8')
    pattern = r'^\| (.+?) \| \[(.+?)\]\((references/chapters/(\d+)-([\w-]+)\.md)\) \| (.+?) \|$'
    result = []
    for group, title, file, number, slug, purpose in re.findall(pattern, index, re.M):
        doc = (ROOT / file).read_text(encoding='utf8')
        intro, *blocks = doc.strip().split('\n## ')
        meta = dict(re.findall(r'^\*\*(.+?)\*\*　(.+)$', intro, re.M))
        if not intro.startswith('# ' + title + '\n') or purpose not in intro:
            raise ValueError(f'Check title and purpose in {file} and SKILL.md')
        c = dict(group=group, title=title, file=file, number=number, id=slug, purpose=purpose,
                 inputs=meta['参考材料'], aliases=meta['常用名称'].split('、'), templates=[],
                 drawings=[], examples=[], sample='')
        for block in blocks:
            heading, body = block.strip().split('\n\n', 1)
            kind, _, label = heading.partition(' · ')
            if kind == '写作提示词':
                c['writing'] = body
            elif kind == '组织方式':
                c['templates'].append(dict(title=label, text=body, direction=body.split('\n\n**示例**')[0]))
            elif kind == '绘图提示词':
                prompt, links = body.rsplit('\n\n', 1)
                fig = re.search(r'assets/engineering/([a-z0-9-]+)\.pptx', links)[1]
                c['drawings'].append(dict(title=label, text=prompt, fig=fig))
            elif kind == '示例':
                c['sample'] = body
            elif kind == '同题示范':
                c['examples'] = re.findall(r'\[([^\]]+)\]', body)
            else:
                raise ValueError(f'Unknown heading {heading} in {file}')
        if not c.get('writing') or not c['templates']:
            raise ValueError(f'Incomplete chapter {file}')
        result.append(c)
    if not result or len(result) != len(list((ROOT / 'references/chapters').glob('*.md'))):
        raise ValueError('Check chapter links in SKILL.md')
    return result


def select(items, key):
    for c in items:
        if key in [c['title'], c['id'], c['number'], *c['aliases']]:
            return c
    return None


# Some application forms put several tasks under one heading.
COMBINED = {
    '题名与摘要': ('title', 'abstract'),
    '科学问题与研究目标': ('questions', 'goals'),
    '关键科学问题与研究目标': ('questions', 'goals'),
    '研究内容与方案': ('content', 'plan'),
    '研究内容与研究方案': ('content', 'plan'),
    '研究内容和研究方案': ('content', 'plan'),
    '研究基础与可行性': ('basis', 'feasibility'),
    '研究基础与可行性分析': ('basis', 'feasibility'),
    '研究基础与条件': ('basis', 'conditions'),
    '年度计划与预期成果': ('schedule', 'outcomes'),
    '进度安排与预期成果': ('schedule', 'outcomes'),
    '年度研究计划及预期研究结果': ('schedule', 'outcomes'),
}


def display(chapter, mode=None, template=False, approach=None):
    title = chapter['title']
    if approach:
        picked = next((t for t in chapter['templates'] if approach == t['title']), None)
        if not picked:
            raise ValueError('可选写法为 ' + ' / '.join(t['title'] for t in chapter['templates']))
        print(chapter['writing']+'\n\n本次写法建议　'+picked['direction'])
        return
    if mode in ('文字', '图文'):
        print(f'【写作提示词 · {title}】\n{chapter["writing"]}\n')
    if template:
        for t in chapter['templates']:
            print(f'【{title} · {t["title"]}】\n{t["text"]}\n')
    if mode in ('绘图', '图文'):
        for d in chapter['drawings']:
            print(f'【绘图提示词 · {d["title"]}】\n{d["text"]}\n')
            print('PPT 模板', ROOT / 'assets/engineering' / (d['fig'] + '.pptx'))
        if not chapter['drawings'] and mode == '绘图':
            print(f'「{title}」没有专用图样。需要定制插图时，按 references/figures.md 的 PPTX → PNG → Word 流程处理。')
