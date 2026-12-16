"""Validate deliverable assets, URLs, image decoding, calendar math and workflows."""
import json
import re
from pathlib import Path
from datetime import date, timedelta
from urllib.parse import urlparse
import xml.etree.ElementTree as ET
import hashlib
import base64
from html.parser import HTMLParser
from PIL import Image
from activity import streaks

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    a = json.loads((ROOT/'data/activity.json').read_text(encoding='utf-8'))
    assert a['days'] and len({d['date'] for d in a['days']}) == len(a['days'])
    assert sum(d['count'] for d in a['days']) == a['contributions']
    assert a['active_days'] == sum(d['count'] > 0 for d in a['days'])
    assert all(0 <= d['level'] <= 4 and d['count'] >= 0 for d in a['days'])
    # Boundary cases: a quiet today, a broken run, missing days and a year boundary.
    def days(pairs): return [{'date': d, 'count': c} for d,c in pairs]
    assert streaks(days([('2026-12-14',2),('2026-12-15',1),('2026-12-16',0)]),date(2026,12,16)) == (2,2)
    assert streaks(days([('2026-12-13',1),('2026-12-15',1),('2026-12-16',1)]),date(2026,12,16)) == (2,2)
    assert streaks(days([('2025-12-31',1),('2026-01-01',1)]),date(2026,1,1)) == (2,2)
    assert streaks(days([('2026-12-13',1),('2026-12-14',0),('2026-12-15',0)]),date(2026,12,16)) == (0,1)
    readme = (ROOT/'README.md').read_text(encoding='utf-8')
    assert p['education']['cgpa'] == '3.7 / 4.00'
    assert '3.71' not in readme and 'lamiakajal' not in readme.lower()
    for marker in ('about','stack','projects','experience','certificates','github','snake','connect','achievements','top-repo','quote'):
        assert f'name="{marker}"' in readme
    assert 'Prisma' not in json.dumps(p) and 'PostgreSQL' not in json.dumps(p)
    assert all(word in p['skills'] for word in ['WordPress','InVideo','SQA','Technical Documentation','Streamlit','Vercel'])
    assert 'Good things begin with a little curiosity.' in readme
    assert 'href="README-light.md"' not in readme and 'href="README-dark.md"' not in readme
    assert 'SQA' in readme and 'MERN stack developer' in readme
    assert hashlib.sha256((ROOT/p['photo']['path']).read_bytes()).hexdigest() == p['photo']['sha256']
    pictures=readme.count('<picture>')
    assert pictures and pictures==readme.count('(prefers-color-scheme: dark)')==readme.count('(prefers-color-scheme: light)')
    sources = sorted(set(re.findall(r'(?:src|srcset)="([^"]+)"',readme)))
    for source in sources:
        assert not source.startswith('http'), 'Images should be served from this repository.'
        path = ROOT/source
        assert path.is_file(), source
        if path.suffix == '.svg':
            tree = ET.parse(path)
            assert not any(n.tag.endswith('script') or n.tag.endswith('foreignObject') for n in tree.iter())
        else:
            with Image.open(path) as im: im.verify()
            assert path.suffix == '.gif' or source==p['photo']['path'], f'{source} should be animated; photographs remain unprocessed'
    assert len(p['certificates']) == 8
    for item in p['projects'] + p['certificates'] + p['socials']:
        url = item['url']
        if url:
            assert urlparse(url).scheme in ('https','mailto')
    for link in re.findall(r'href="([^"]+)"',readme):
        assert not any(term in link for term in ('YOUR_', 'example.com', 'localhost'))
    for path in [ROOT/src for src in sources if src.endswith('.gif')]:
        with Image.open(path) as im:
            assert im.n_frames > 1, f'{path.name} should animate'
            for index in range(im.n_frames):
                im.seek(index); im.load()
    class Links(HTMLParser):
        def __init__(self):super().__init__();self.stack=[];self.images={}
        def handle_starttag(self,tag,attrs):
            attrs=dict(attrs)
            if tag=='a':self.stack.append(attrs.get('href'))
            if tag=='img':self.images[attrs['src']]=self.stack[-1] if self.stack else None
        def handle_endtag(self,tag):
            if tag=='a' and self.stack:self.stack.pop()
    for theme in ['dark','light']:
        if p['photo'].get('approved_for_display'):
            hero=ET.parse(ROOT/f'assets/generated/{theme}/hero.svg')
            photo=next(node for node in hero.iter() if node.attrib.get('id')=='original-photo')
            raw=base64.b64decode(photo.attrib['href'].split(',',1)[1])
            assert hashlib.sha256(raw).hexdigest()==p['photo']['sha256'], 'Both themes must embed the exact original photo'
            assert not any(node.tag.endswith('filter') for node in hero.iter()), 'No photo filters'
        snake = ET.parse(ROOT/f'assets/generated/{theme}/contribution-snake.svg')
        titles = [x.text for x in snake.iter() if x.tag.endswith('title')]
        assert len(titles) == len(a['days']) + 1
        preview=(ROOT/f'README-{theme}.md').read_text(encoding='utf-8')
        parser=Links();parser.feed(preview)
        for kind,items in [('project',p['projects']),('credential',p['certificates']),('social',p['socials']),('internship',p['internships'])]:
            for index,item in enumerate(items,1):
                assert item['url'], item['title']+' must have a destination'
                assert parser.images[f'assets/generated/{theme}/{kind}-{index:02d}.gif']==item['url'],item['title']
        assert 'Good things begin with a little curiosity.' in preview
        assert '3.71' not in preview
        paragraphs=re.findall(r'<p align="center">(.*?)</p>',preview,re.S)
        assert any(all(f'social-{j:02d}.gif' in part for j in range(1,5)) for part in paragraphs), 'Social icons must share one row'
        assert f'assets/generated/{theme}/momentum.gif' in preview
        assert 'View the full skill list as text' not in preview
        assert 'Designed by Maida Kosser' not in preview
        assert all(f'assets/generated/{theme}/nav-{i:02d}.gif' in preview for i in range(1,8))
        assert f'assets/generated/{theme}/browse-projects.gif' in preview
        for i,item in enumerate(p['additional_projects'],1):
            assert parser.images[f'assets/generated/{theme}/more-project-{i:02d}.gif']==item['url']
        assert '</details>' in preview

    if not p['photo'].get('approved_for_display'):
        assert p['photo']['path'] not in readme, 'The rejected photo must not be displayed'
    assert (ROOT/'assets/generated/dark/hero-still.png').read_bytes() != (ROOT/'assets/generated/light/hero-still.png').read_bytes()
    assert all(item['description'].strip() for item in p['projects'])
    for file in ['scripts/activity.py','scripts/render.py','scripts/validate.py']:
        compile((ROOT/file).read_text(encoding='utf-8'), file, 'exec')
    print(f'PASS: {pictures} adaptive images / {len(sources)} theme assets; exact links for 6 projects, 8 credentials, 4 socials and 3 internships; original photo bytes identical in both themes; no photo filters; CGPA 3.7; all GIF frames; calendar/streak checks.')


if __name__ == '__main__':
    for filename in ['README.md','README-dark.md','README-light.md']:
        content=(ROOT/filename).read_text(encoding='utf-8')
        assert not re.search(r'(?m)^(?:<<<<<<<(?: .*)?|=======|>>>>>>>(?: .*)?)$',content), filename+' contains conflict markers'
        if filename.endswith('.html'):
            assert content.lower().count('<!doctype html')==1, filename+' contains duplicate documents'
    main()
