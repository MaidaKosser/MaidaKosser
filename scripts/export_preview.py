"""Package the clickable, animated light/dark preview as one portable HTML file."""
from pathlib import Path
import base64
import json
import mimetypes
import re

ROOT=Path(__file__).resolve().parents[1]


def main():
    pages={}
    for theme in ['dark','light']:
        html=(ROOT/f'preview-{theme}.html').read_text(encoding='utf-8')
        def embed(match):
            path=ROOT/match[1]
            mime=mimetypes.guess_type(path)[0] or 'application/octet-stream'
            return 'src="data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')+'"'
        html=re.sub(r'src="(assets/[^"]+)"',embed,html)
        html=re.sub(r'<a href="(?=(?:https?://|mailto:))','<a target="_blank" rel="noopener noreferrer" href="',html)
        pages[theme]=html
    data=json.dumps(pages,ensure_ascii=True).replace('<',r'\u003c')
    html='''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MaidaKosser — animated light & dark preview</title>
<style>body{margin:0;background:#100e20;color:#f5efff;font:15px system-ui}nav{display:flex;gap:12px;justify-content:center;align-items:center;padding:16px}button{font:inherit;padding:10px 22px;border:1px solid #aa8dcd;border-radius:24px;background:transparent;color:inherit;cursor:pointer}button[aria-pressed=true]{background:#7750aa;color:white}iframe{border:0;width:100%;height:calc(100vh - 78px)}@media(max-width:600px){nav{padding:10px;gap:6px}button{padding:9px 12px}}</style>
<nav aria-label="Preview theme"><button id="dark" aria-pressed="true">☾ Dark</button><button id="light" aria-pressed="false">☀ Light</button><span>Designed by Maida Kosser</span></nav>
<iframe id="profile" title="Clickable profile preview"></iframe>
<script>const pages=__PAGES__;function theme(t){document.getElementById('profile').srcdoc=pages[t];document.body.style.background=t==='light'?'#fff9fc':'#100e20';document.body.style.color=t==='light'?'#352548':'#f5efff';for(const id of ['dark','light'])document.getElementById(id).setAttribute('aria-pressed',String(id===t));}for(const id of ['dark','light'])document.getElementById(id).onclick=()=>theme(id);theme('dark');</script></html>'''.replace('__PAGES__',data)
    dest=ROOT/'MaidaKosser-theme-preview.html';dest.write_text(html,encoding='utf-8')
    assert '__PAGES__' not in html and not re.search(r'src="assets/',html)
    print(f'Exported {dest.name}: {dest.stat().st_size:,} bytes; both animated themes, self-contained images and external card links.')


if __name__=='__main__':main()
