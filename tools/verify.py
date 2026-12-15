"""Check the template index, relative links, ZIP contents and editable sample slides."""
import json
import re
import xml.etree.ElementTree as ET
import zipfile

from build import ARCHIVE, ASSETS, ROOT, SITE, SKILL, catalog


def require(flag, reason):
    if not flag:
        raise ValueError(reason)


def check_ppt(path):
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None, path)
        require(not any(s.startswith(('ppt/embeddings/', 'ppt/media/', 'ppt/notesSlides/', 'ppt/comments/'))
                        for s in z.namelist()), f'Review embedded materials: {path.name}')
        props = ET.fromstring(z.read('docProps/core.xml'))
        require(not any(el.text for el in props if el.tag.endswith(('}lastModifiedBy', '}creator'))), path)
        doc = ET.fromstring(z.read('ppt/slides/slide1.xml'))
        ns = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
        require(len(doc.findall('.//p:sp', ns)) > 1, f'No editable shapes: {path}')
        for f in z.namelist():
            if f.endswith('.rels'):
                require('TargetMode="External"' not in z.read(f).decode(), f'External link in {path}')


def verify():
    data = catalog()
    cached = (SITE / 'catalog.js').read_text(encoding='utf8').split('window.LIBRARY=', 1)[1].strip()
    require(json.loads(cached.removesuffix(';')) == data, 'Run tools/build.py')
    for file in [ROOT/'README.md', ROOT/'LIBRARY.md', *SKILL.rglob('*.md')]:
        text = file.read_text(encoding='utf8')
        for url in re.findall(r'\]\(([^)]+)\)', text):
            if not url.startswith(('https://', '#')):
                require((file.parent / url).exists(), f'Broken link {url} in {file}')
    files = [f for f in SKILL.rglob('*') if f.is_file() and '__pycache__' not in f.parts]
    with zipfile.ZipFile(ARCHIVE) as z:
        expected = {p.relative_to(SKILL.parent).as_posix() for p in files}
        require(set(z.namelist()) == expected and len(z.namelist()) == len(expected), 'Check archive file list')
        for f in files:
            name = f.relative_to(SKILL.parent).as_posix()
            b = f.read_bytes()
            if f.suffix not in ['.pptx', '.png']:
                b = b.replace(b'\r\n', b'\n')
            require(z.read(name) == b, f'Stale download: {name}')
    for entry in data['figs']:
        check_ppt(ASSETS / (entry['id'] + '.pptx'))
        require((ASSETS / (entry['id'] + '.png')).read_bytes().startswith(b'\x89PNG\r\n\x1a\n'), entry['id'])
    print(f"Verified {len(files)} skill files, {len(data['prompts'])} prompts, "
          f"{len(data['texts'])} section templates, {len(data['figs'])} PowerPoint examples.")


if __name__ == '__main__':
    verify()
