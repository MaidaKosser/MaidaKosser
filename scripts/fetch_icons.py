"""Optional source refresh: pip install resvg-py, then run this script.

Devicon brand artwork is kept with its original colors; brand owners retain rights.
"""
from pathlib import Path
import concurrent.futures
import json
import re
import urllib.request
import resvg_py

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'assets'/'icons'
DEST.mkdir(parents=True, exist_ok=True)
ALIASES = {'nodejs':'nodejs','reactnative':'react','contextapi':'react',
           'reactquery':'reactquery','reactrouter':'reactrouter','reacthookform':'react',
           'nestjs':'nestjs','chartjs':'chartjs','tailwindcss':'tailwindcss',
           'vite':'vitejs','express':'express','technicaldocumentation':'markdown',
           'portfolio':'html5','email':'google','githubactions':'githubactions'}


def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'MaidaKosser-profile'})
    with urllib.request.urlopen(req,timeout=20) as response:return response.read()


def main():
    profile=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    index=json.loads(get('https://raw.githubusercontent.com/devicons/devicon/master/devicon.json'))
    by_name={item['name']:item for item in index}
    labels=profile['skills']+[s['title'] for s in profile['socials']]
    records={}
    def fetch(label):
        key=re.sub('[^a-z0-9]','',label.lower())
        name=ALIASES.get(key,key)
        if key=='email':return key,None  # An envelope is drawn locally, not a Google mark.
        if name not in by_name:return key,None
        variants=by_name[name]['versions']['svg']
        version=next((v for v in ['original','plain','line'] if v in variants),variants[0])
        url=f'https://raw.githubusercontent.com/devicons/devicon/master/icons/{name}/{name}-{version}.svg'
        try:
            data=get(url).decode('utf-8')
            (DEST/(key+'.svg')).write_text(data,encoding='utf-8')
            (DEST/(key+'.png')).write_bytes(resvg_py.svg_to_bytes(svg_string=data,width=64,height=64))
            return key,{'label':label,'source':url,'project':'Devicon','license':'MIT / respective brand terms'}
        except Exception as exc:
            print(f'{label}: {type(exc).__name__}; use the local functional icon.')
            return key,None
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for key,record in pool.map(fetch,labels):
            if record:records[key]=record
    (ROOT/'data/icons.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    (DEST/'README.md').write_text('Brand icons: Devicon (MIT), https://github.com/devicons/devicon . '
        'Brand names and marks remain with their owners. Exact asset URLs are recorded in data/icons.json. '
        'Other interface symbols are original functional illustrations.\n',encoding='utf-8')
    print(f'Saved {len(records)} brand icons.')


if __name__=='__main__':main()
