"""Preview the same README content; embed local images for the portable copy."""
import base64
import mimetypes
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
STYLE = """
:root{color-scheme:light;--bg:#fffbfe;--panel:#fff;--ink:#31263d;--muted:#6d607a;--line:#e7dfed;--accent:#7750aa}
:root[data-theme=dark]{color-scheme:dark;--bg:#15121c;--panel:#1e1928;--ink:#f2eaf9;--muted:#bcaeca;--line:#3b3049;--accent:#c7a9ed}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.8 system-ui,sans-serif}
main{max-width:880px;margin:36px auto;padding:40px 48px;background:var(--panel);border:1px solid var(--line);border-radius:20px}
h1{font-size:clamp(32px,6vw,48px);letter-spacing:-1.5px;line-height:1.2;margin:12px 0 16px}h2{font-size:23px;margin:36px 0 14px;border-bottom:1px solid var(--line);padding-bottom:10px}h3{font-size:18px;margin:24px 0 6px}
p{margin:12px 0}a{color:var(--accent);text-underline-offset:4px}sub{font-size:13px;vertical-align:baseline;color:var(--muted)}ul{padding-left:24px}li{margin:8px 0}
img{max-width:100%;height:auto;vertical-align:middle}p[align=right]{float:right;margin:0 0 20px 28px}p[align=right] img{border-radius:16px}
h2{clear:both}details{border:1px solid var(--line);padding:12px 16px;border-radius:12px}summary{cursor:pointer;font-weight:600}details img{border:1px solid var(--line)}hr{border:0;border-top:1px solid var(--line);margin-top:32px}
.preview-tools{max-width:880px;margin:20px auto 0;display:flex;justify-content:flex-end;gap:6px;padding:0 12px}.preview-tools button{background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:10px;padding:10px 18px;min-height:44px;font:inherit;cursor:pointer}.preview-tools button[aria-pressed=true]{border-color:var(--accent);color:var(--accent)}a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid var(--accent);outline-offset:4px}
@media(max-width:600px){main{margin:12px;padding:24px 20px;border-radius:14px}p[align=right]{margin-left:14px}p[align=right] img{width:84px}h1{font-size:32px}p a img[width="36"]{width:32px}body{font-size:15px}}
@media(max-width:360px){p[align=right]{float:none;text-align:left;margin:0 0 20px}main{padding:22px 16px}}
"""
SCRIPT = """for (const button of document.querySelectorAll('[data-theme-choice]')) {
  button.addEventListener('click', () => {
    document.documentElement.dataset.theme = button.dataset.themeChoice;
    for (const item of document.querySelectorAll('[data-theme-choice]')) {
      item.setAttribute('aria-pressed', String(item === button));
    }
  });
}"""


def document(body, theme='light'):
    return ('<!doctype html><html lang="en" data-theme="' + theme + '"><head>'
            '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Maida Kosser</title><style>' + STYLE + '</style></head><body>'
            '<div class="preview-tools" role="group" aria-label="Preview theme">'
            '<button type="button" data-theme-choice="light" aria-pressed="' + str(theme=='light').lower() + '">Light</button>'
            '<button type="button" data-theme-choice="dark" aria-pressed="' + str(theme=='dark').lower() + '">Dark</button>'
            '</div><main>' + body + '</main><script>' + SCRIPT + '</script></body></html>')


def write_previews(body):
    for theme in ['light', 'dark']:
        (ROOT / f'preview-{theme}.html').write_text(document(body, theme), encoding='utf-8')
    (ROOT / 'preview.html').write_text(document(body), encoding='utf-8')
    def embed(match):
        path = ROOT / match[1]
        mime = mimetypes.guess_type(str(path))[0] or 'application/octet-stream'
        return 'src="data:' + mime + ';base64,' + base64.b64encode(path.read_bytes()).decode() + '"'
    portable = re.sub(r'src="(assets/[^\"]+)"', embed, body)
    (ROOT / 'MaidaKosser-theme-preview.html').write_text(document(portable), encoding='utf-8')
