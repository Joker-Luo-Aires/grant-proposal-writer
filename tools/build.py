"""Regenerate the browser index, installable skill, and GitHub reading view.
Run with --offline PATH to also create a self-contained local copy.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'grant-proposal-writer'
REF = SKILL / 'references'
ASSETS = SKILL / 'assets' / 'engineering'
SITE = ROOT / 'site'
ARCHIVE = ROOT / 'downloads' / 'grant-proposal-writer.zip'
DECK = ROOT / 'downloads' / 'proposal-figures.pptx'
sys.path.insert(0, str(SKILL / 'scripts'))
from chapters import chapters

md = MarkdownIt('commonmark', {'html': False}).enable('table')


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode('utf-8'))


def source(name):
    return (REF / (name + '.md')).read_text(encoding='utf-8')


def headings(name):
    blocks = source(name).split('\n## ')[1:]
    return [(a.strip(), b.strip()) for a, b in (part.split('\n', 1) for part in blocks)]


def article(title, body):
    # Resolve local cross-references in the UI, never send visitors to a raw file.
    plain = re.sub(r'\[([^]\n]+)\]\((?!https://)[^)]+\)', r'\1', body)
    html = md.render(plain)
    html = html.replace('<table>', '<div class="table"><table>').replace('</table>', '</table></div>')
    return dict(title=title, html=html, raw=plain.replace('**', '').replace(chr(96), ''))


def figures():
    # Template numbers are stable for links. The order in the deck follows the narrative.
    order = [10, 3, 11, 1, 2, 4, 12, 14, 5, 7, 6, 13]
    groups = {'问题与原理': [10, 3, 11], '研究内容': [1], '总体方案': [2, 15, 16],
              '分项方法': [4, 12, 14, 5, 7], '前期成果与条件': [6, 13], '按需补充': [8, 9]}
    out = []
    rows = [r for r in source('diagram-library').splitlines() if re.match(r'^\| \[\d+ ', r)]
    for n, row in enumerate(rows, 1):
        _, first, usage, note, spec, _ = [s.strip() for s in row.split('|')]
        code = re.search(r'\((?:.*)/([a-z0-9-]+)\.json\)', spec)[1]
        title = re.search(r'\[\d+ (.*?)\]', first)[1]
        assert int(code[:2]) == n and code + '.png' in first
        for suffix in ['.png', '.pptx', '.json']:
            assert (ASSETS / (code + suffix)).is_file(), code
        category = next(key for key, ids in groups.items() if n in ids)
        out.append(dict(id=code, title=title, usage=usage, note=note, category=category,
                        page=order.index(n) + 1 if n in order else None))
    return out


def catalog():
    items = dict(chapters=chapters(), figs=figures(), common=[article(*t) for t in headings('prompts')])
    items['examples'] = []
    for title, text in headings('paired-example'):
        # Preserve exact figure order and insert template references at captions.
        a = article(title, text)
        a['html'] = re.sub(r'<p><strong>图([1-6])　', r'<!--FIG:\1--><p><strong>图\1　', a['html'])
        if '只示范图7' in text:
            a['html'] += '<!--FIG:7-->'
        items['examples'].append(a)
    assert sum(a['html'].count('<!--FIG:') for a in items['examples']) == 7
    example_names = [e['title'] for e in items['examples']]
    for c in items['chapters']:
        c['examples'] = [example_names.index(name) + 1 for name in c['examples']]
        c['templates'] = [dict(article(t['title'], t['text']), direction=t['direction']) for t in c['templates']]
    items['style'] = [article(*t) for t in headings('house-style') + [headings('diagram-library')[1]] +
                      [headings('module-map')[-1]] + headings('writing') + headings('composition') +
                      headings('literature') + headings('figure-roles') + headings('engineering-route') +
                      headings('illustration-sourcing') + headings('figure-review')]
    items['how'] = [article(*t) for t in headings('figures')[1:]]
    return items


def pack():
    ARCHIVE.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(ARCHIVE, 'w') as z:
        for file in sorted(SKILL.rglob('*')):
            if not file.is_file() or '__pycache__' in file.parts:
                continue
            if file.is_symlink() or file.suffix not in {'.md', '.yaml', '.py', '.ps1', '.png', '.pptx', '.json'}:
                raise ValueError(f'Unexpected file in Skill: {file}')
            data = file.read_bytes()
            if file.suffix not in ('.png', '.pptx'):
                data = data.replace(b'\r\n', b'\n')
            dest = zipfile.ZipInfo(file.relative_to(SKILL.parent).as_posix())
            dest.external_attr = 0o100644 << 16
            z.writestr(dest, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    print('Skill SHA256', hashlib.sha256(ARCHIVE.read_bytes()).hexdigest())


def github_view(data):
    base = ASSETS.relative_to(ROOT).as_posix()
    skill_path = SKILL.relative_to(ROOT).as_posix()
    body = ['# 基金本子撰写与绘图',
            '选择申请书中的一节，展开阅读写作提示词、可选写法和配图。选择一种写法时，可将建议附在提示词后面。章节顺序按当次提纲处理。',
            f'[查阅文献]({skill_path}/references/literature.md) · [同题改写]({skill_path}/references/composition.md) · [配图选用]({skill_path}/references/figure-roles.md) · [可编辑图集](downloads/proposal-figures.pptx)',
            f'[构图与连线]({skill_path}/references/engineering-route.md) · [科研插图检索]({skill_path}/references/illustration-sourcing.md) · [导出与来源]({skill_path}/references/figures.md) · [成图复查]({skill_path}/references/figure-review.md)',
            f'[同题图文示范]({skill_path}/references/paired-example.md) · [行文风格]({skill_path}/references/house-style.md) · [跨章节提示词]({skill_path}/references/prompts.md)']
    current = None
    for c in data['chapters']:
        if current != c['group']:
            current = c['group']
            body.append('## ' + current)
        path = skill_path + '/' + c['file']
        body.append(f"### [{c['title']}]({path})\n\n{c['purpose']}")
        parts = [f"**参考材料**　{c['inputs']}", '**写作提示词**\n\n'+c['writing']]
        parts.extend(f"**{t['title']}**　{t['direction']}" for t in c['templates'])
        parts.append(f"[查看本节写法与示例]({path})")
        for d in c['drawings']:
            basefile = base + '/' + d['fig']
            parts.append(f"**绘图提示词 · {d['title']}**\n\n{d['text']}\n\n"
                         f"[可编辑 PPT]({basefile}.pptx) · [预览 PNG]({basefile}.png) · [布局 JSON]({basefile}.json)")
        label = '写作提示词' + ('与配图' if c['drawings'] else '')
        body.append(f'<details>\n<summary>{label}</summary>\n\n' + '\n\n'.join(parts)+'\n\n</details>')
    put(ROOT / 'LIBRARY.md', '\n\n'.join(body) + '\n')


def embedded(path):
    typ = {'.png':'image/png', '.svg':'image/svg+xml', '.zip':'application/zip',
           '.json':'application/json', '.pptx':'application/vnd.openxmlformats-officedocument.presentationml.presentation'}
    return 'data:' + typ[path.suffix] + ';base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def offline(dest):
    # The same app and original PowerPoint previews also work without a web server.
    text = (ROOT / 'index.html').read_text(encoding='utf-8')
    text = re.sub(r'(site/[a-z]+\.(?:css|js))\?writing"', r'\1"', text)
    files = {f.relative_to(ROOT).as_posix(): embedded(f) for f in [ARCHIVE, DECK, *ASSETS.rglob('*')] if f.is_file()}
    css = (SITE / 'main.css').read_text(encoding='utf-8')
    text = text.replace('<link rel="stylesheet" href="site/main.css">', '<style>' + css + '</style>')
    for name in ('mark.svg', 'desk.svg'):
        text = text.replace('site/' + name, embedded(SITE / name))
    for name in ('icons.js', 'catalog.js', 'app.js'):
        content = (SITE / name).read_text(encoding='utf-8')
        if name == 'icons.js':
            notices = (SITE / 'lucide-LICENSE.txt').read_text(encoding='utf-8')
            content = '/*\n' + notices + '\n*/\nwindow.OFFLINE=' + json.dumps(files) + ';\n' + content
        text = text.replace('<script src="site/' + name + '"></script>', '<script>' + content.replace('</script', r'<\/script') + '</script>')
    if 'src="site/' in text or 'href="site/' in text:
        raise ValueError('Missing offline asset')
    put(dest, text)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--offline', type=Path)
    args = ap.parse_args()
    data = catalog()
    put(SITE / 'catalog.js', '// Generated by tools/build.py from the Skill Markdown files.\nwindow.LIBRARY=' +
        json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    github_view(data)
    pack()
    if args.offline:
        offline(args.offline)


if __name__ == '__main__':
    main()
