"""Regenerate the browser index, installable skill, and GitHub reading view.
Run with --offline PATH to also create a self-contained local copy.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import zipfile
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'grant-proposal-writer'
REF = SKILL / 'references'
ASSETS = SKILL / 'assets' / 'engineering'
SITE = ROOT / 'site'
ARCHIVE = ROOT / 'downloads' / 'grant-proposal-writer.zip'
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
    plain = re.sub(r'\[([^]\n]+)\]\([^)]+\)', r'\1', body)
    html = md.render(plain)
    html = html.replace('<table>', '<div class="table"><table>').replace('</table>', '</table></div>')
    return dict(title=title, html=html, raw=plain.replace('**', '').replace(chr(96), ''))


def figures():
    out = []
    rows = [r for r in source('diagram-library').splitlines() if r.startswith('| [0')]
    for n, row in enumerate(rows, 1):
        _, first, usage, note, spec, _ = [s.strip() for s in row.split('|')]
        code = re.search(r'\((?:.*)/([a-z0-9-]+)\.json\)', spec)[1]
        title = re.search(r'\[\d+ (.*?)\]', first)[1]
        assert int(code[:2]) == n and code + '.png' in first
        for suffix in ['.png', '.pptx', '.json']:
            assert (ASSETS / (code + suffix)).is_file(), code
        out.append(dict(id=code, title=title, usage=usage, note=note))
    return out


def catalog():
    items = {}
    items['prompts'] = [article(*t) for t in headings('prompts')]
    items['texts'] = [article(a[3:], b) for a, b in headings('sections')]
    items['figs'] = figures()
    assert [len(x) for x in items.values()] == [17, 17, 8], 'Update chapter mappings before releasing'
    items['examples'] = []
    for title, text in headings('paired-example'):
        # Preserve exact figure order and insert template references at captions.
        a = article(title, text)
        a['html'] = re.sub(r'<p><strong>图([1-6])　', r'<!--FIG:\1--><p><strong>图\1　', a['html'])
        if '只示范图7' in text:
            a['html'] += '<!--FIG:7-->'
        items['examples'].append(a)
    assert sum(a['html'].count('<!--FIG:') for a in items['examples']) == 7
    items['style'] = [article(*t) for t in headings('house-style') + [headings('diagram-library')[1]] +
                      [headings('module-map')[-1]] + headings('writing')]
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
    body = ['# 基金本子撰写与绘图', '按研究内容、研究方案（技术路线）和创新点查阅图文提示词。文中的研究场景均为示范。',
            '[提示词](#提示词) · [写作模板](#写作模板) · [可编辑配图](#可编辑配图) · [同题示范](skills/grant-proposal-writer/references/paired-example.md) · [风格指南](skills/grant-proposal-writer/references/house-style.md)', '## 提示词']
    for title, content in headings('prompts'):
        body.append(f'### {title}\n\n{content}')
    body.append('## 写作模板')
    for title, content in headings('sections'):
        body.append(f'<details>\n<summary>{title}</summary>\n\n{content}\n\n</details>')
    body.append('## 可编辑配图')
    for d in data['figs']:
        path = base + '/' + d['id']
        body.append(f"### {d['id'][:2]} {d['title']}\n\n{d['note']}\n\n"
                    f"[PPT 源文件]({path}.pptx) · [高清 PNG]({path}.png) · [布局参数]({path}.json)\n\n"
                    f"<img src=\"{path}.png\" alt=\"{d['title']}\" width=\"600\">")
    put(ROOT / 'LIBRARY.md', '\n\n'.join(body) + '\n')


def embedded(path):
    typ = {'.png':'image/png', '.svg':'image/svg+xml', '.zip':'application/zip',
           '.json':'application/json', '.pptx':'application/vnd.openxmlformats-officedocument.presentationml.presentation'}
    return 'data:' + typ[path.suffix] + ';base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def offline(dest):
    # The same app and original PowerPoint previews also work without a web server.
    text = (ROOT / 'index.html').read_text(encoding='utf-8')
    files = {f.relative_to(ROOT).as_posix(): embedded(f) for f in [ARCHIVE, *ASSETS.glob('*')] if f.is_file()}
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
