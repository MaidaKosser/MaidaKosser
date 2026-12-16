"""Validate visible content, real local images and profile destinations."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


class ProfileParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'img':
            self.images.append(attrs['src'])
        if tag == 'a':
            self.links.append(attrs.get('href', ''))


def main():
    profile = json.loads((ROOT / 'profile.json').read_text(encoding='utf-8'))
    content = (ROOT / 'README.md').read_text(encoding='utf-8')
    parser = ProfileParser()
    parser.feed(content)
    assert '3.7 / 4.00' in content
    assert 'Designed by Maida Kosser' in content
    assert all(term in content for term in ['MERN', 'React Native', 'SQA', 'Streamlit', 'Vercel'])
    assert not any(term in content.lower() for term in ['assets/generated', '<picture', 'prisma', 'postgresql', 'quote pending', 'href="#'])
    for collection in ['projects', 'certificates', 'internships', 'socials']:
        for item in profile[collection]:
            assert item['url'] in parser.links, item['title']
    for path in parser.images:
        assert (ROOT / path).is_file(), path
        assert path.startswith(('assets/photo-original/', 'assets/icons/', 'assets/sources/'))
    raw = (ROOT / profile['photo']['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == profile['photo']['sha256']
    for name in ['README.md', 'README-dark.md', 'README-light.md', 'preview.html', 'preview-dark.html', 'preview-light.html', 'MaidaKosser-theme-preview.html']:
        text = (ROOT / name).read_text(encoding='utf-8')
        assert not re.search(r'(?m)^(?:<<<<<<<(?: .*)?|=======|>>>>>>>(?: .*)?)$', text), name
        if name.endswith('.html'):
            assert text.lower().count('<!doctype html') == 1, name
    for name in ['render.py', 'export_preview.py', 'validate.py']:
        compile((ROOT / 'scripts' / name).read_text(encoding='utf-8'), name, 'exec')
    print('PASS: exact project, certificate, internship and social links; original photo; local images; CGPA 3.7; clean HTML; no decorative cards, graphs or text navigation.')


if __name__ == '__main__':
    main()
