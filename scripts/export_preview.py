"""One-page preview with shared navigation, in-place theme switching and large socials."""
from pathlib import Path
import base64
from html import escape
import json
import mimetypes
import re
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]


def write_preview(portable=True,filename='MaidaKosser-theme-preview.html'):
    profile=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    html=(ROOT/'preview-dark.html').read_text(encoding='utf-8')
    if re.search(r'(?m)^(?:<<<<<<<(?: .*)?|=======|>>>>>>>(?: .*)?)$',html):
        raise ValueError('Resolve conflict markers in preview-dark.html before exporting')
    if html.lower().count('<!doctype html') != 1:
        raise ValueError('The source preview must contain exactly one HTML document')
    body=html.split('<main>',1)[1].rsplit('</main>',1)[0]
    body=re.sub(r'<p align="center"><a href="#about">.*?</p>','',body,count=1,flags=re.S)
    socials=[]
    labels={'Portfolio':'Explore my work','LinkedIn':'maida-kosser','GitHub':'@MaidaKosser','Email':'maidakosser01@gmail.com'}
    for item in profile['socials']:
        key=re.sub('[^a-z0-9]','',item['title'].lower());icon='assets/icons/'+key+'.png'
        if not (ROOT/icon).is_file():icon='assets/generated/dark/social-04.png'
        socials.append('<a class="social-link" href="'+escape(item['url'],quote=True)+'"><img src="'+icon+'" width="52" height="52" alt="" /><span>'+escape(item['title'])+'<small>'+escape(labels.get(item['title'],''))+'</small></span></a>')
    row='<div class="social-links" aria-label="Social links">'+''.join(socials)+'</div>'
    body=re.sub(r'<p align="center">(?:(?!</p>).)*social-01\.gif(?:(?!</p>).)*</p>',row,body,flags=re.S)
    body=re.sub(r'<a href="(?=(?:https?://|mailto:))','<a target="_blank" rel="noopener noreferrer" href="',body)
    sources={'dark':[],'light':[]};cache={}
    def source(path):
        if not portable:return path
        if path not in cache:
            mime=mimetypes.guess_type(path)[0] or 'application/octet-stream'
            cache[path]='data:'+mime+';base64,'+base64.b64encode((ROOT/path).read_bytes()).decode('ascii')
        return cache[path]
    def index_image(match):
        path=match[1];i=len(sources['dark']);sources['dark'].append(source(path));sources['light'].append(source(path.replace('/dark/','/light/')))
        if path.endswith('.svg'):
            svg=(ROOT/path).read_text(encoding='utf-8')
            view=re.search(r'viewBox="([^"]+)"',svg)
            width,height=map(float,view[1].split()[2:]) if view else (1200,280)
        else:
            with Image.open(ROOT/path) as im:width,height=im.size
        initial=('src="'+sources['dark'][i]+'" fetchpriority="high" ' if i==0 else '')
        return initial+'data-image-index="'+str(i)+'" style="aspect-ratio:'+str(width)+' / '+str(height)+'" decoding="async"'
    body=re.sub(r'src="(assets/[^"]+)"',index_image,body)
    data=json.dumps(sources,ensure_ascii=True).replace('<',r'\u003c')
    template='''<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Maida Kosser - Moonlit Bloom</title>
<style>
:root{--bg:#100e20;--ink:#f5efff;--muted:#b7acc6;--accent:#c4adff;--line:#3e3453;--surface:#221b34;color-scheme:dark}:root[data-theme=light]{--bg:#fff9fc;--ink:#352548;--muted:#6c5b7a;--accent:#7750aa;--line:#dacee6;--surface:#f1e7f7;color-scheme:light}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:115px}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 system-ui}a{color:var(--accent)}.profile-header{position:sticky;top:0;z-index:20;background:var(--bg);border-bottom:1px solid var(--line)}.header-inner{max-width:1180px;margin:auto;padding:12px 20px;display:flex;align-items:center;gap:20px;flex-wrap:wrap}.brand{font-weight:800;color:var(--accent);font-size:22px;text-decoration:none}.section-nav{display:flex;gap:17px;flex:1;flex-wrap:wrap}.section-nav a{font-size:15px;text-decoration:none;padding:8px 0}.section-nav a:hover{text-decoration:underline;text-underline-offset:7px}.theme-controls{display:flex;padding:4px;border:1px solid var(--line);border-radius:28px;gap:3px}button{font:600 15px system-ui;border:0;border-radius:22px;padding:10px 16px;min-height:42px;background:transparent;color:var(--ink);cursor:pointer}button[aria-pressed=true]{background:var(--accent);color:var(--bg)}button:focus-visible,a:focus-visible{outline:3px solid var(--accent);outline-offset:4px}
main{max-width:1148px;margin:20px auto;padding:20px;border:1px solid var(--line);border-radius:22px}#profile>img{max-width:100%;height:auto;margin:10px 0;border-radius:16px}#profile p img{height:auto;vertical-align:top;margin:8px 0;border-radius:14px}p{padding:0 8px}summary{cursor:pointer;color:var(--accent);padding:10px}details{margin:12px 0}table{width:100%;border-collapse:collapse}td{padding:12px;border-bottom:1px solid var(--line)}
.social-links{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:20px 0}.social-link{display:flex;gap:12px;align-items:center;padding:19px 14px;min-height:100px;background:var(--surface);border:1px solid var(--line);border-radius:20px;text-decoration:none;color:var(--ink);transition:transform .18s,border-color .18s}.social-link:hover{transform:translateY(-3px);border-color:var(--accent)}.social-link img{width:52px;height:52px;object-fit:contain;flex-shrink:0;background:#fffafc;padding:6px;border-radius:12px}.social-link span{font-size:19px;font-weight:750;min-width:0}.social-link small{display:block;font-weight:400;font-size:12px;color:var(--muted);overflow-wrap:anywhere;line-height:1.5;margin-top:4px}
@media(max-width:900px){.header-inner{gap:10px}.section-nav{order:3;flex-basis:100%;gap:17px;flex-wrap:nowrap;overflow-x:auto}.theme-controls{margin-left:auto}.social-links{grid-template-columns:repeat(2,minmax(0,1fr))}main{margin:12px;padding:12px}}@media(max-width:550px){#profile p img[width="48%"],#profile p img[width="32%"]{width:100%}.social-links{gap:9px}.social-link{padding:15px 10px;gap:9px}.social-link img{width:44px;height:44px}.social-link span{font-size:17px}.social-link small{font-size:11px}main{margin:0;border:0;border-radius:0}.brand{font-size:20px}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.social-link{transition:none}}

@media(max-width:380px){.social-link{flex-direction:column;text-align:center;align-items:center;gap:8px;min-height:144px}.social-link span{font-size:17px;width:100%}.social-link small{overflow-wrap:anywhere}}
/* Stable section targets and a compact, accessible mobile menu. */
html{scroll-padding-top:calc(var(--header-height,80px) + 14px)}
#profile>a[name],#profile>a[id]{display:block;height:0;margin:0;scroll-margin-top:0}
#profile>img{display:block}
.menu-toggle{display:none}
@media(max-width:980px){.header-inner{gap:8px;padding:12px 16px}.brand{margin-right:auto;font-size:20px}.theme-controls{margin-left:0;order:2}.theme-controls button{font-size:14px;padding:9px 11px}.menu-toggle{order:3;display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;padding:10px;background:var(--surface);border:1px solid var(--line);border-radius:13px}.section-nav{order:4;display:none;flex-basis:100%;min-width:0;flex-wrap:wrap;overflow:visible;margin-top:7px;padding-top:10px;border-top:1px solid var(--line);gap:4px 8px}.section-nav.is-open{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.section-nav a{padding:10px 12px;min-height:44px;border-radius:10px;font-size:15px;background:var(--surface);white-space:nowrap}}

</style></head><body><header class="profile-header"><div class="header-inner"><a class="brand" href="#top" aria-label="Maida Kosser, back to top">MK ✦</a><nav class="section-nav" id="section-nav" aria-label="Profile sections"><a href="#about">About</a><a href="#stack">Toolkit</a><a href="#projects">Projects</a><a href="#experience">Journey</a><a href="#certificates">Certificates</a><a href="#github">GitHub</a><a href="#connect">Connect</a></nav><div class="theme-controls" role="group" aria-label="Color theme"><button type="button" id="light" aria-pressed="false">☀ Light</button><button type="button" id="dark" aria-pressed="true">☾ Dark</button></div><button class="menu-toggle" type="button" id="menu-toggle" aria-controls="section-nav" aria-expanded="false" aria-label="Open navigation menu"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div></header><main id="profile"><a id="top"></a>__BODY__</main>
<script>const themeImages=__SOURCES__;function theme(mode){if(!themeImages[mode])return;document.documentElement.dataset.theme=mode;document.querySelectorAll('img[data-image-index]').forEach(img=>{const next=themeImages[mode][Number(img.dataset.imageIndex)];if(img.getAttribute('src')!==next)img.src=next;});for(const id of ['dark','light'])document.getElementById(id).setAttribute('aria-pressed',String(id===mode));}for(const id of ['dark','light'])document.getElementById(id).addEventListener('click',event=>{event.preventDefault();theme(id);});theme('dark');
const menuButton=document.getElementById('menu-toggle');
const sectionNav=document.getElementById('section-nav');
function syncHeaderHeight(){document.documentElement.style.setProperty('--header-height',Math.ceil(document.querySelector('.profile-header').getBoundingClientRect().height)+'px');}
function closeMenu(){menuButton.setAttribute('aria-expanded','false');menuButton.setAttribute('aria-label','Open navigation menu');sectionNav.classList.remove('is-open');syncHeaderHeight();}
menuButton.addEventListener('click',()=>{const open=menuButton.getAttribute('aria-expanded')!=='true';menuButton.setAttribute('aria-expanded',String(open));menuButton.setAttribute('aria-label',open?'Close navigation menu':'Open navigation menu');sectionNav.classList.toggle('is-open',open);syncHeaderHeight();});
sectionNav.querySelectorAll('a').forEach(link=>link.addEventListener('click',closeMenu));
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&menuButton.getAttribute('aria-expanded')==='true'){closeMenu();menuButton.focus();}});
new ResizeObserver(syncHeaderHeight).observe(document.querySelector('.profile-header'));
matchMedia('(min-width:981px)').addEventListener('change',event=>{if(event.matches)closeMenu();});
syncHeaderHeight();
</script></body></html>'''
    result=template.replace('__BODY__',body).replace('__SOURCES__',data)
    result=result.replace('MK ?', 'MK &#10022;').replace('>? Light<','>&#9728; Light<').replace('>? Dark<','>&#9790; Dark<')
    assert result.lower().count('<!doctype html') == 1
    dest=ROOT/filename;dest.write_text(result,encoding='utf-8')
    assert '<iframe' not in result and 'href="README-dark.md"' not in result
    print(f'Exported {filename}: one header, same-page sections, in-place theme toggle, large social links.')


if __name__=='__main__':write_preview()
