"""Original Midnight Atelier artwork, GitHub README, and an honest local preview."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from html import escape
from datetime import date
import json
import math
import re
import textwrap
import hashlib
import base64
import io

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'generated'
OUT.mkdir(parents=True, exist_ok=True)
THEME = 'dark'
BORDER = '#3e3453'
SURFACE = '#221b34'
BG = '#100e20'
PANEL = '#201a32'
WHITE = '#f1f1fc'
MUTED = '#a9b3cc'
LILAC = '#c4adff'
MINT = '#e9b5d2'
PEACH = '#ffccac'
BLUE = '#9cbdff'
ACCENTS = [PEACH, LILAC, MINT, BLUE, MINT, LILAC]
preview_blocks = []
TEXT_REGIONS = {}


def font(size, bold=False, mono=False):
    if mono:
        names = ['C:/Windows/Fonts/consola.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf']
    elif bold:
        names = ['C:/Windows/Fonts/segoeuib.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
    else:
        names = ['C:/Windows/Fonts/segoeui.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
    for name in names:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    raise RuntimeError('Install DejaVu Sans fonts before rendering artwork.')


def text(d, xy, value, size=20, fill=None, bold=False, mono=False):
    fill = WHITE if fill is None else fill
    f = font(size, bold, mono)
    d.text(xy, str(value), font=f, fill=fill)
    box = d.textbbox(xy, str(value), font=f)
    TEXT_REGIONS.setdefault(id(d._image), []).append(box)


def wrap(value, width, size=22, bold=False):
    f = font(size, bold)
    lines, line = [], ''
    for word in value.split():
        test = (line + ' ' + word).strip()
        if f.getlength(test) > width and line:
            lines.append(line)
            line = word
        else:
            line = test
    return lines + ([line] if line else [])


def multiline(d, xy, value, width, size=22, fill=None, bold=False, leading=None):
    fill = MUTED if fill is None else fill
    lines = wrap(value, width, size, bold)
    for i, line in enumerate(lines):
        text(d, (xy[0], xy[1] + i * (leading or size + 9)), line, size, fill, bold)
    return len(lines) * (leading or size + 9)


def base(w, h, glow=False):
    im = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(im)
    if glow:
        layer = Image.new('RGBA', (w, h))
        ld = ImageDraw.Draw(layer)
        ld.ellipse((w*.4, -h*.8, w*1.4, h*1.4), fill=(106, 79, 188, 65))
        ld.ellipse((-w*.3, h*.4, w*.4, h*1.9), fill=(37, 133, 128, 40))
        layer = layer.filter(ImageFilter.GaussianBlur(80))
        im = Image.alpha_composite(im.convert('RGBA'), layer).convert('RGB')
        d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, w-2, h-2), 22, outline=BORDER, width=2)
    return im


def pill(d, x, y, label, color=None, size=15):
    color = LILAC if color is None else color
    width = int(font(size, mono=True).getlength(label)) + 30
    d.rounded_rectangle((x, y, x+width, y+33), 16, fill=SURFACE, outline=BORDER)
    text(d, (x+15, y+6), label, size, color, mono=True)
    return width


def save(im, filename):
    im.save(OUT / filename, optimize=True)
    gifname=Path(filename).stem+'.gif'
    regions=TEXT_REGIONS.pop(id(im),[])
    palette=im.quantize(colors=160);frames=[]
    seed=sum(map(ord,filename))
    for n in range(20):
        frame=im.copy();d=ImageDraw.Draw(frame);t=n/20*2*math.pi
        x=im.width-25;y=20
        if filename.startswith('credential'):
            # A moving ribbon glint beside, never across, the original certificate.
            gx=im.width-105+int((math.sin(t)+1)*26)
            d.line((gx,im.height-18,gx+22,im.height-18),fill=MINT,width=2)
        elif filename.startswith('project'):
            sparkle(d,x,y,3+math.sin(t+seed),LILAC)
            d.ellipse((x-10+math.cos(t)*9,y+10+math.sin(t)*9,x-7+math.cos(t)*9,y+13+math.sin(t)*9),fill=MINT)
        elif filename=='skills.png':
            cx=102+(n//4)*198
            d.ellipse((cx-4,im.height-16,cx+4,im.height-8),fill=LILAC)
        else:
            sparkle(d,x,y,3+1.5*math.sin(t),MINT)
        if regions and not filename.startswith('credential'):
            x0,y0,x1,y1=regions[0];span=min(x1-x0,85)
            xx=x0+(x1-x0-span)*(math.sin(t)*.5+.5)
            d.line((xx,y1+4,xx+span,y1+4),fill=LILAC,width=1)
        frames.append(frame.quantize(palette=palette,dither=Image.Dither.NONE))
    frames[0].save(OUT/gifname,save_all=True,append_images=frames[1:],duration=110,loop=0,optimize=True,disposal=2)
    return OUT.relative_to(ROOT).as_posix()+'/'+gifname


def sparkle(d,x,y,r,color):
    d.polygon([(x,y-r),(x+r*.35,y-r*.35),(x+r,y),(x+r*.35,y+r*.35),(x,y+r),(x-r*.35,y+r*.35),(x-r,y),(x-r*.35,y-r*.35)],fill=color)


def bloom(d,cx,cy,r,color):
    for k in range(6):
        a=k*math.pi/3;x=cx+math.cos(a)*r*.57;y=cy+math.sin(a)*r*.57
        d.ellipse((x-r*.36,y-r*.36,x+r*.36,y+r*.36),outline=color,width=2)
    d.ellipse((cx-r*.13,cy-r*.13,cx+r*.13,cy+r*.13),fill=color)


def hero():
    im=base(1200,450,True);d=ImageDraw.Draw(im)
    # Original orbit-and-petal monogram; the rejected photo is never drawn.
    d.ellipse((741,13,1181,441),outline=BORDER,width=2)
    d.arc((759,31,1163,423),210,355,fill=MINT,width=3)
    bloom(d,766,94,41,LILAC);bloom(d,1151,365,34,MINT)
    d.rounded_rectangle((823,67,1131,375),28,fill=SURFACE,outline=LILAC,width=2)
    # Photographs are never baked into a palette-limited GIF. An approved original,
    # when supplied, is rendered as a separate, untouched image in the README.
    d.ellipse((845,89,1110,353),fill=BG,outline=BORDER,width=2)
    text(d,(879,147),'MK',99,LILAC,True)
    bloom(d,978,305,24,MINT)
    text(d,(49,37),'MAIDA / SOFTWARE ENGINEER',16,MINT,mono=True)
    text(d,(45,91),'MAIDA',83,WHITE,True)
    text(d,(42,177),'KOSSER',83,LILAC,True)
    text(d,(50,283),'Soft hues. Sharp logic.',27,WHITE)
    pill(d,49,343,'MERN  /  SQA  /  DOCS',MINT,16)
    text(d,(51,399),'GUJRANWALA, PK  /  GIFT UNIVERSITY',13,MUTED,mono=True)
    pill(d,889,394,'<maida />',LILAC,15)
    d.line([(555,303),(587,288),(619,306),(651,289),(683,304)],fill=MINT,width=2)
    p=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    if p['photo'].get('approved_for_display'):
        # Preserve the exact uploaded photo inside SVG, avoiding GIF color quantization.
        raw=(ROOT/p['photo']['path']).read_bytes()
        encoded=base64.b64encode(raw).decode('ascii')
        buffer=io.BytesIO();im.save(buffer,format='PNG')
        background=base64.b64encode(buffer.getvalue()).decode('ascii')
        svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="450" viewBox="0 0 1200 450">'
             '<title>Maida Kosser — original unedited photograph, Moonlit Bloom</title>'
             f'<image href="data:image/png;base64,{background}" width="1200" height="450"/>'
             f'<image id="original-photo" href="data:image/webp;base64,{encoded}" x="837" y="81" width="280" height="280" preserveAspectRatio="xMidYMid meet"/>')
        for i,(x,y) in enumerate([(697,92),(721,349),(1146,92),(782,389)]):
            svg+=f'<circle cx="{x}" cy="{y}" r="3" fill="{MINT}"><animate attributeName="opacity" values=".25;1;.25" dur="3s" begin="{i*.3}s" repeatCount="indefinite"/></circle>'
        svg+=f'<circle r="4" fill="{MINT}"><animateMotion dur="8s" repeatCount="indefinite" path="M 1170 227 A 209 205 0 1 1 752 227 A 209 205 0 1 1 1170 227"/></circle></svg>'
        (OUT/'hero.svg').write_text(svg,encoding='utf-8')
        still=im.copy();portrait=ImageOps.contain(Image.open(io.BytesIO(raw)).convert('RGB'),(280,280))
        still.paste(portrait,(837+(280-portrait.width)//2,81+(280-portrait.height)//2))
        still.save(OUT/'hero-still.png',optimize=True);TEXT_REGIONS.pop(id(im),None)
        return OUT.relative_to(ROOT).as_posix()+'/hero.svg'
    frames=[];palette=im.quantize(colors=192)
    for n in range(36):
        frame=im.copy();fd=ImageDraw.Draw(frame);t=n/36*math.pi*2
        for k,(x,y) in enumerate([(697,92),(721,349),(1146,92),(782,389)]):
            sparkle(fd,x,y+math.sin(t+k)*5,4+math.sin(t+k),[LILAC,MINT,PEACH,BLUE][k])
        x=961+209*math.cos(t);y=227+205*math.sin(t)
        fd.ellipse((x-4,y-4,x+4,y+4),fill=MINT)
        frames.append(frame.quantize(palette=palette,dither=Image.Dither.NONE))
    frames[0].save(OUT/'hero.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=True,disposal=2)
    im.save(OUT/'hero-still.png',optimize=True);TEXT_REGIONS.pop(id(im),None)
    return OUT.relative_to(ROOT).as_posix()+'/hero.gif'


def heading(number,label,subtitle):
    im=Image.new('RGB',(1200,72),BG);d=ImageDraw.Draw(im)
    d.regular_polygon((29,32,23),6,fill=SURFACE,outline=BORDER,rotation=30)
    text(d,(17,19),number,17,LILAC,mono=True)
    text(d,(75,10),label,31,WHITE,True)
    d.line([(915,34),(945,25),(975,37),(1005,26),(1035,37),(1065,26),(1095,35),(1125,26),(1155,34)],fill=BORDER,width=2)
    src=save(im,'section-'+number+'.png');preview_blocks.append(im)
    return f'<img src="{src}" width="100%" alt="{escape(label)}" />'


def project_card(p,i):
    im=Image.new('RGB',(580,245),BG);d=ImageDraw.Draw(im);color=ACCENTS[i]
    if i%3==2:
        d.polygon([(26,6),(550,6),(574,30),(574,219),(552,239),(26,239),(6,219),(6,27)],fill=SURFACE,outline=BORDER,width=2)
    else:
        d.rounded_rectangle((5,5,574,239),30 if i%3==0 else 17,fill=SURFACE,outline=BORDER,width=2)
    if i%3==1:
        for x in [5,574]:d.ellipse((x-10,108,x+10,128),fill=BG,outline=BORDER,width=1)
    text(d,(27,23),f'0{i+1} / BUILT WITH CARE',12,color,mono=True)
    image_path=ROOT/p.get('image','assets/projects/unavailable.png')
    if image_path.is_file():
        thumb=ImageOps.contain(Image.open(image_path).convert('RGB'),(142,80))
        im.paste(thumb,(405+(142-thumb.width)//2,18+(80-thumb.height)//2))
        text(d,(411,103),'REPO DIAGRAM',9,color,mono=True)
    else:
        draw_project_art(d,i,483,65,color)
    text(d,(26,79),p['title'],32,WHITE,True)
    multiline(d,(28,129),p['description'],497,17,MUTED,leading=23)
    text(d,(28,193),p['stack'],13,color)
    text(d,(28,218),'OPEN REPO',11,WHITE,mono=True)
    d.line((531,221,547,205),fill=color,width=2);d.line((538,205,547,205,547,214),fill=color,width=2)
    return im,save(im,f'project-{i+1:02d}.png')


def draw_project_art(d,i,x,y,color):
    if i==0:
        d.ellipse((x-19,y-27,x+19,y+11),outline=color,width=2)
        for k in range(8):
            a=k*math.pi/4;d.line((x+math.cos(a)*24,y-8+math.sin(a)*24,x+math.cos(a)*32,y-8+math.sin(a)*32),fill=color,width=2)
        d.polygon([(x-47,y+17),(x+22,y+17),(x+37,y+42),(x-34,y+42)],fill=BG,outline=color,width=2)
        for j in range(3):d.line((x-30+j*17,y+18,x-17+j*17,y+41),fill=color,width=1)
    elif i==1:
        d.polygon([(x,y-34),(x+34,y-20),(x+26,y+18),(x,y+37),(x-26,y+18),(x-34,y-20)],outline=color,width=2)
        d.line((x-14,y,x-3,y+12,x+18,y-13),fill=color,width=3)
    elif i==2:
        d.rectangle((x-27,y-33,x+27,y+34),fill=BG,outline=color,width=2)
        for j in range(3):d.line((x-16,y-17+j*12,x+16,y-17+j*12),fill=color,width=2)
        d.line((x-16,y+22,x+3,y+22),fill=color,width=3)
    elif i==3:
        for ox,oy in [(-22,-15),(18,6),(-24,26)]:
            xx=x+ox;yy=y+oy
            d.polygon([(xx,yy-14),(xx+19,yy-4),(xx,yy+7),(xx-19,yy-4)],fill=BG,outline=color,width=2)
            d.line((xx-19,yy-4,xx-19,yy+15,xx,yy+25,xx+19,yy+15,xx+19,yy-4),fill=color,width=2)
            d.line((xx,yy+7,xx,yy+25),fill=color,width=2)
    elif i==4:
        d.polygon([(x-12,y-32),(x+12,y-32),(x+12,y-4),(x+34,y+27),(x+27,y+36),(x-27,y+36),(x-34,y+27),(x-12,y-4)],fill=BG,outline=color,width=2)
        d.line((x-20,y+13,x+20,y+13),fill=color,width=2)
        d.ellipse((x-8,y+19,x-3,y+24),fill=color);d.ellipse((x+8,y+25,x+12,y+29),fill=color)
    else:
        d.rounded_rectangle((x-42,y-29,x+42,y+31),10,fill=BG,outline=color,width=2)
        d.line((x-42,y-12,x+42,y-12),fill=color,width=1)
        for j in range(3):d.ellipse((x-31+j*11,y-23,x-26+j*11,y-18),fill=color)
        d.line((x-12,y-2,x-23,y+9,x-12,y+20),fill=color,width=2)
        d.line((x+12,y-2,x+23,y+9,x+12,y+20),fill=color,width=2)


def certificate_card(c,i):
    im=Image.new('RGB',(580,176),BG);d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,4,575,171),19,fill=SURFACE,outline=BORDER,width=2)
    for yy in [52,87,122]:d.ellipse((154,yy-2,158,yy+2),fill=BORDER)
    path=ROOT/c['image'] if c.get('image') else ROOT/'assets/sources/unavailable.png'
    if path.is_file():
        thumb=ImageOps.contain(Image.open(path).convert('RGB'),(128,116))
        xx=16+(128-thumb.width)//2;yy=29+(116-thumb.height)//2
        d.rectangle((xx-3,yy-3,xx+thumb.width+3,yy+thumb.height+3),fill='#fffdfd',outline=BORDER)
        im.paste(thumb,(xx,yy))
    else:
        text(d,(22,65),'HEC / AI',16,LILAC,True)
        text(d,(19,94),'IMAGE NEEDED',10,MUTED,mono=True)
    multiline(d,(179,24),c['title'],362,20,WHITE,True,25)
    text(d,(180,91),c['platform'],13,LILAC)
    text(d,(180,117),c.get('date',''),12,MUTED)
    text(d,(180,145),'OPEN CREDENTIAL',11,MINT,mono=True)
    return im,save(im,f'credential-{i+1:02d}.png')


def about(p):
    im=Image.new('RGB',(1200,185),BG);d=ImageDraw.Draw(im)
    for i,(value,label) in enumerate([('3.7','CGPA / 4.00'),('08','CREDENTIALS'),('03','INTERNSHIPS')]):
        x=13+i*398;y=14+(i%2)*15
        d.rounded_rectangle((x,y,x+375,y+137),66,fill=SURFACE,outline=BORDER,width=2)
        color=[LILAC,MINT,PEACH][i]
        d.ellipse((x+19,y+18,x+120,y+119),outline=color,width=2)
        text(d,(x+36,y+41),value,34,color,True)
        text(d,(x+144,y+57),label,17,WHITE,True)
        sparkle(d,x+345,y+29,5,color)
    return im,save(im,'about.png')


def skills():
    p=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    im=base(1200,445);d=ImageDraw.Draw(im)
    for i,item in enumerate(p['featured_skills']):
        x=8+(i%5)*238;y=15+(i//5)*103
        d.rounded_rectangle((x+9,y+1,x+216,y+87),21,fill=SURFACE)
        draw_icon(im,item,x+89,y+9,39)
        label='Documentation' if item=='Technical Documentation' else item
        w=font(15).getlength(label)
        text(d,(x+113-w/2,y+58),label,15,WHITE)
    return im,save(im,'skills.png')


def services():
    im = base(1200, 410); d = ImageDraw.Draw(im)
    items=[('MERN web apps','React / Express / MongoDB','React'),
           ('Mobile interfaces','React Native / Expo','React Native'),
           ('Backend APIs','Node.js / NestJS / GraphQL','Node.js'),
           ('SQA & testing','Test cases / functional testing','SQA'),
           ('Documentation','Clear technical & project docs','Technical Documentation'),
           ('Creative tools','WordPress / InVideo','WordPress')]
    for i,(title,body,icon) in enumerate(items):
        x=29+(i%3)*397;y=22+(i//3)*198
        draw_icon(im,icon,x,y,45)
        text(d,(x,y+62),title,27,WHITE,True)
        text(d,(x,y+109),body,17,MUTED)
    return im, save(im, 'services.png')


def milestones():
    im = base(1200, 220); d = ImageDraw.Draw(im)
    for i, (label, title, body) in enumerate([
        ('ACADEMIC MILESTONE', '3.7 / 4.00', 'BS Software Engineering · GIFT'),
        ('TEAM PROJECT', 'Frontend Lead', 'SolarIQ · final-year project'),
        ('PRACTICAL EXPERIENCE', '3 internships', 'MERN + frontend development')]):
        x=32+i*397
        color=[LILAC,MINT,PEACH][i]
        d.regular_polygon((x+19,34,18),6,outline=color,rotation=30)
        text(d,(x+50,22),label,12,color,mono=True)
        text(d,(x,81),title,33,WHITE,True)
        text(d,(x,155),body,17,MUTED)
    return im,save(im,'achievements.png')


def dashboard(a):
    im = base(1200, 266, True); d = ImageDraw.Draw(im)
    text(d, (30, 20), 'GITHUB / PUBLIC CONTRIBUTION CALENDAR', 16, MINT, mono=True)
    pairs = [(a['contributions'],'CONTRIBUTIONS'),(a['public_repositories'],'PUBLIC REPOS'),(a['active_days'],'ACTIVE DAYS'),(a['stars'],'REPO STARS')]
    for i, (value, label) in enumerate(pairs):
        x = 31+i*298
        text(d, (x, 69), value, 61, [LILAC,MINT,PEACH,BLUE][i], True)
        text(d, (x+3, 150), label, 14, MUTED, mono=True)
    text(d, (34, 222), f"Public GitHub data · updated {a['updated_at'][:10]} UTC · repository stars exclude forks", 15, MUTED)
    return im, save(im, 'github-stats.png')


def streak_card(a):
    im = base(1200, 170); d = ImageDraw.Draw(im)
    for i, (value, label) in enumerate([(a['current_streak'], 'CURRENT STREAK'),(a['longest_streak'], 'LONGEST STREAK'),(a['followers'],'GITHUB FOLLOWERS')]):
        x=35+i*397;color=[MINT,LILAC,PEACH][i]
        if i==0:
            d.polygon([(x+31,23),(x+55,63),(x+49,92),(x+31,104),(x+9,91),(x+6,69),(x+21,46),(x+22,67)],fill=color)
            d.ellipse((x+23,75,x+39,98),fill=BG)
        elif i==1:
            d.rounded_rectangle((x+9,31,x+53,77),10,outline=color,width=3)
            d.arc((x-3,37,x+25,72),80,280,fill=color,width=3)
            d.arc((x+38,37,x+66,72),260,100,fill=color,width=3)
            d.line((x+31,77,x+31,98,x+13,98,x+49,98),fill=color,width=3)
        else:
            d.ellipse((x+15,31,x+45,61),outline=color,width=3)
            d.arc((x+2,66,x+60,116),180,360,fill=color,width=3)
        text(d,(x+90,27),value,51,color,True)
        text(d,(x,129),label,14,MUTED,mono=True)
    return im, save(im, 'streaks.png')


def momentum_card(a):
    sample=a['days'][-84:]
    weekly=[sum(day['count'] for day in sample[i:i+7]) for i in range(0,len(sample),7)]
    im=base(1200,295);d=ImageDraw.Draw(im)
    text(d,(31,20),'A LITTLE MOMENTUM / REAL CONTRIBUTIONS',16,LILAC,mono=True)
    text(d,(852,22),str(sum(weekly))+' / last 84 days',16,MUTED)
    ceiling=max(weekly) or 1;x0=79;y0=222;w=1055;h=141
    for fraction in [0,.5,1]:
        yy=y0-h*fraction;d.line((x0,yy,x0+w,yy),fill=BORDER,width=1)
        text(d,(31,yy-9),f'{ceiling*fraction:g}',12,MUTED,mono=True)
    points=[(x0+i*w/max(1,len(weekly)-1),y0-v/ceiling*h) for i,v in enumerate(weekly)]
    for i in range(len(points)-1):d.line((points[i],points[i+1]),fill=LILAC,width=3)
    for i,(x,y) in enumerate(points):
        d.ellipse((x-5,y-5,x+5,y+5),fill=MINT,outline=BG,width=1)
        if weekly[i]:sparkle(d,x,y,8,MINT)
    for idx in [0,len(weekly)//2,len(weekly)-1]:
        x=points[idx][0];label=sample[min(idx*7,len(sample)-1)]['date'][5:]
        text(d,(x-18,239),label,12,MUTED,mono=True)
    text(d,(33,269),'12 consecutive 7-day periods / UTC / GitHub public calendar',12,MUTED)
    return im,save(im,'momentum.png')


def language_card(a):
    im = base(1200, 230); d = ImageDraw.Draw(im)
    text(d, (30, 23), 'LANGUAGES / MY PUBLIC REPOSITORIES', 16, MINT, mono=True)
    langs = sorted(a['languages'].items(), key=lambda t: -t[1]); total = sum(v for _,v in langs) or 1
    x = 32
    for i, (lang, count) in enumerate(langs):
        width = int(1136*count/total)
        d.rectangle((x, 74, x+width-3, 96), fill=ACCENTS[i%6]); x += width
    for i, (lang, count) in enumerate(langs):
        x = 33+(i%4)*288; y = 118+(i//4)*30
        d.ellipse((x,y+5,x+8,y+13),fill=ACCENTS[i%6])
        text(d,(x+18,y),f'{lang} · {count}',16,WHITE)
    text(d,(33,201),'Primary language per non-fork repository; this is a project mix, not a skill score.',14,MUTED)
    return im, save(im,'languages.png')


def snake(a):
    days = a['days']; start = date.fromisoformat(days[0]['date'])
    # GitHub calendars begin on Sunday; keep columns consistent even for truncated feeds.
    offset = (start.weekday()+1)%7
    colors = (['#262035','#514064','#83669b','#b18cd0','#d9b5ef'] if THEME == 'dark' else ['#eee4f4','#ddc9eb','#b595d0','#9168b2','#714493'])
    im = base(1200, 280); d = ImageDraw.Draw(im)
    text(d,(32,19),'THE CONTRIBUTION GARDEN',18,MINT,mono=True)
    columns = math.ceil((len(days)+offset)/7)
    step = min(21, 1120/columns); size = step-5; x0=39; y0=73
    positions = []
    for i, day in enumerate(days):
        col,row=divmod(i+offset,7)
        x=x0+col*step;y=y0+row*step
        d.rounded_rectangle((x,y,x+size,y+size),3,fill=colors[day['level']])
        positions.append((x+size/2,y+size/2))
    text(d,(34,245),f"{a['contributions']} contributions · {days[0]['date']} to {days[-1]['date']} · public GitHub calendar",15,MUTED)
    # A custom serpentine traversal visits real calendar cells; no borrowed artwork.
    order=sorted(range(len(days)),key=lambda i: ((i+offset)//7, ((i+offset)%7) if ((i+offset)//7)%2==0 else 6-((i+offset)%7)))
    points=[positions[i] for i in order]; rank={idx:k for k,idx in enumerate(order)}
    path='M '+' L '.join(f'{x:.1f},{y:.1f}' for x,y in points)
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="280" viewBox="0 0 1200 280" role="img"><title>Maida Kosser contribution snake, real public calendar</title><rect width="1200" height="280" rx="22" fill="{BG}"/><g font-family="Segoe UI,DejaVu Sans,sans-serif"><text x="32" y="40" fill="{MINT}" font-size="18">THE CONTRIBUTION GARDEN</text>']
    for i,day in enumerate(days):
        x,y=positions[i]; t=0.02+0.91*rank[i]/max(1,len(days)-1)
        svg.append(f'<rect x="{x-size/2:.1f}" y="{y-size/2:.1f}" width="{size:.1f}" height="{size:.1f}" rx="3" fill="{colors[day["level"]]}"><title>{day["date"]}: {day["count"]} contributions</title><animate attributeName="opacity" values="1;1;0.17;0.17;1" keyTimes="0;{t:.5f};{t+.001:.5f};0.97;1" dur="38s" repeatCount="indefinite"/></rect>')
    for j in range(7,-1,-1):
        radius=6 if j else 8
        svg.append(f'<g><circle r="{radius}" fill="{MINT if j==0 else LILAC}"/><animateMotion path="{path}" dur="38s" begin="{j*.1}s" calcMode="linear" repeatCount="indefinite"/></g>')
    svg.append(f'<text x="34" y="264" font-size="15" fill="{MUTED}">{a["contributions"]} contributions · {days[0]["date"]} to {days[-1]["date"]} · public GitHub calendar</text></g></svg>')
    (OUT/'contribution-snake.svg').write_text(''.join(svg),encoding='utf-8')
    frames=[]
    for n in range(110):
        frame=im.copy();fd=ImageDraw.Draw(frame);k=int(n/109*(len(order)-1))
        for idx in order[:k]:
            x,y=positions[idx];fd.rounded_rectangle((x-size/2,y-size/2,x+size/2,y+size/2),3,fill=colors[0])
        for j in range(7,-1,-1):
            x,y=points[max(0,k-j)];r=8 if j==0 else 6
            fd.ellipse((x-r,y-r,x+r,y+r),fill=MINT if j==0 else LILAC)
        frames.append(frame)
    palette = im.quantize(colors=96)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(OUT/'contribution-snake.gif',save_all=True,append_images=frames[1:],duration=160,loop=0,optimize=True,disposal=1)
    return im,OUT.relative_to(ROOT).as_posix()+'/contribution-snake.svg'


def footer():
    im=base(1200,140,True);d=ImageDraw.Draw(im)
    bloom(d,1105,70,36,MINT)
    text(d,(34,24),"LET'S BUILD SOMETHING THOUGHTFUL.",25,WHITE,True)
    text(d,(36,79),'maidakosser01@gmail.com',21,LILAC)
    return im,save(im,'footer.png')


def signature():
    im=Image.new('RGB',(1200,170),BG);d=ImageDraw.Draw(im)
    d.arc((104,-72,1096,247),8,172,fill=BORDER,width=2)
    for cx,cy,r,color in [(112,78,29,LILAC),(1086,82,31,MINT)]:
        bloom(d,cx,cy,r,color)
    for x,y,r in [(201,53,5),(995,40,5),(1017,122,4),(171,128,4)]:
        sparkle(d,x,y,r,MINT)
    for value,y,size,color,bold in [('Designed by',31,18,MUTED,False),('Maida Kosser',62,43,LILAC,True)]:
        width=font(size,bold).getlength(value)
        text(d,(600-width/2,y),value,size,color,bold)
    d.line((487,132,560,132),fill=BORDER,width=1)
    d.line((640,132,713,132),fill=BORDER,width=1)
    sparkle(d,600,132,6,MINT)
    return im,save(im,'signature.png')


def experience_card(p):
    im=base(1200,190);d=ImageDraw.Draw(im)
    items=[('U Devs','MERN internship','Oct 2025 - Jan 2026'),('CodeAlpha','Frontend internship','Sep - Oct 2025'),('Elevvo Pathways','Frontend internship','Sep - Oct 2025')]
    for i,(org,role,period) in enumerate(items):
        x=31+i*397
        d.ellipse((x,28,x+13,41),fill=ACCENTS[i])
        text(d,(x+24,20),org,24,WHITE,True)
        text(d,(x,76),role,18,LILAC)
        text(d,(x,119),period,15,MUTED)
    return im,save(im,'experience.png')


def internship_card(item,i):
    im=base(380,184);d=ImageDraw.Draw(im)
    d.ellipse((19,21,31,33),fill=ACCENTS[i])
    draw_icon(im,'LinkedIn',320,17,34)
    text(d,(43,17),item['title'],23,WHITE,True)
    multiline(d,(23,67),item['role'],326,17,LILAC,leading=23)
    text(d,(23,122),item['period'],14,MUTED)
    text(d,(23,158),'OPEN LINKEDIN',11,MINT,mono=True)
    return im,save(im,f'internship-{i+1:02d}.png')


def badge_card(badge,i):
    im=base(1200,130);d=ImageDraw.Draw(im);path=ROOT/badge['image']
    if path.exists():
        icon=ImageOps.contain(Image.open(path).convert('RGBA'),(101,101));im.paste(icon,(20,15),icon)
    text(d,(156,24),badge['title'],29,WHITE,True)
    text(d,(158,76),'GITHUB ACHIEVEMENT / OPEN BADGE',13,LILAC,mono=True)
    bloom(d,1103,66,31,LILAC)
    return im,save(im,f'badge-{i+1:02d}.png')


def organization_card(org):
    im=base(1200,126);d=ImageDraw.Draw(im);path=ROOT/org['image']
    if path.exists():
        icon=ImageOps.contain(Image.open(path).convert('RGB'),(84,84));im.paste(icon,(28,21))
    text(d,(156,24),'@'+org['title'],29,WHITE,True)
    text(d,(158,74),'SOLAR MONITORING / TEAM WORK',13,LILAC,mono=True)
    return im,save(im,'organization.png')


def top_repo_card(top):
    im=base(1200,210);d=ImageDraw.Draw(im)
    text(d,(32,21),'TOP CONTRIBUTED REPO / RECENT PUBLIC COMMITS',16,MINT,mono=True)
    text(d,(32,66),top['name'],30,WHITE,True)
    text(d,(34,118),str(top['count'])+' '+top.get('metric','contribution-related public events'),19,LILAC)
    multiline(d,(34,160),top['basis'],1120,15,MUTED,leading=22)
    return im,save(im,'top-repo.png')


def unavailable_repo_card():
    im=base(1200,160);d=ImageDraw.Draw(im)
    text(d,(32,25),'TOP CONTRIBUTED REPOSITORY',18,LILAC,True)
    text(d,(32,72),'Public contribution ranking is not available in the latest data.',22,WHITE)
    text(d,(32,117),'Explore my repositories through the project cards above.',17,MUTED)
    return im,save(im,'top-repo-unavailable.png')


def quote_card(p):
    im=base(1200,220,True);d=ImageDraw.Draw(im)
    pending=p.get('quote_review',{}).get('status')!='approved'
    text(d,(35,22),'ORIGINAL DEV QUOTE'+(' / AWAITING YOUR CHOICE' if pending else ''),15,MINT,mono=True)
    multiline(d,(35,69),p['quote'],1120,31,WHITE,True,leading=42)
    text(d,(36,179),'MAIDA KOSSER / A LITTLE MAGIC, A LOT OF LOGIC',14,LILAC,mono=True)
    return im,save(im,'quote.png')


def social_card(social,i):
    im=base(280,154);d=ImageDraw.Draw(im)
    draw_icon(im,social['title'],106,13,68)
    width=font(30,True).getlength(social['title'])
    text(d,(140-width/2,104),social['title'],30,LILAC,True)
    return im,save(im,f'social-{i+1:02d}.png')


def draw_icon(im,label,x,y,size):
    key=re.sub('[^a-z0-9]','',label.lower())
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x,y,x+size,y+size),max(5,size//5),fill='#fffafc',outline=BORDER)
    path=ROOT/'assets/icons'/(key+'.png')
    if path.is_file():
        icon=ImageOps.contain(Image.open(path).convert('RGBA'),(size-10,size-10))
        im.paste(icon,(x+(size-icon.width)//2,y+(size-icon.height)//2),icon)
        return
    # Functional symbols for skills without a brand mark.
    col='#7750aa';w=max(1,size//18);a=x+size*.22;b=y+size*.24
    if key=='email':
        d.rectangle((a,b,x+size*.8,y+size*.75),outline=col,width=w)
        d.line((a,b,x+size*.51,y+size*.53,x+size*.8,b),fill=col,width=w)
    elif key in ['invideo','video']:
        d.rounded_rectangle((a,b,x+size*.8,y+size*.77),size//10,outline=col,width=w)
        d.polygon([(x+size*.43,y+size*.36),(x+size*.65,y+size*.5),(x+size*.43,y+size*.66)],fill=col)
    elif key in ['sqa','testcasedesign']:
        d.ellipse((a,b,x+size*.72,y+size*.72),outline=col,width=w)
        d.line((x+size*.65,y+size*.67,x+size*.82,y+size*.85),fill=col,width=w+1)
        d.line((x+size*.32,y+size*.47,x+size*.44,y+size*.58,x+size*.62,y+size*.37),fill=col,width=w)
    else:
        d.rounded_rectangle((a,b,x+size*.76,y+size*.82),size//12,outline=col,width=w)
        for k in range(3):
            yy=y+size*(.39+k*.13)
            d.line((x+size*.34,yy,x+size*.65,yy),fill=col,width=w)


def img(src,alt,width='100%'):
    return f'<img src="{src}" alt="{escape(alt,quote=True)}" width="{width}" />'


def pair_preview(images):
    im=Image.new('RGB',(1200,max(x.height for x in images)),BG)
    for i,x in enumerate(images):im.paste(x,(i*620,0))
    preview_blocks.append(im)


def prose_preview(lines):
    rows=[]
    for line in lines:
        rows.extend(wrap(line,1120,22));rows.append('')
    im=Image.new('RGB',(1200,max(50,len(rows)*32+22)),BG);d=ImageDraw.Draw(im)
    for i,line in enumerate(rows):text(d,(30,12+i*32),line,22,WHITE)
    preview_blocks.append(im)


def project_notes(p):
    return '<details><summary>Project notes</summary><ul>'+''.join(
        '<li><a href="'+escape(item['url'],quote=True)+'">'+escape(item['title'])+'</a>: '+
        escape(item.get('details',item['description']))+'</li>' for item in p['projects'])+'</ul></details>'


def build():
    p=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    a=json.loads((ROOT/'data/activity.json').read_text(encoding='utf-8'))
    md=['<!-- Original design: Moonlit Bloom. Edit profile.json; run scripts/render.py. -->',img(hero(),'Maida Kosser — Software Engineer. React, MERN and React Native. Gujranwala, Pakistan.'),
        '<p align="center"><a href="#about">About</a> · <a href="#stack">Stack</a> · <a href="#projects">Projects</a> · <a href="#experience">Experience</a> · <a href="#certificates">Certificates</a> · <a href="#github">GitHub</a> · <a href="#connect">Connect</a></p>']
    preview_blocks.append(Image.open(OUT/'hero-still.png').copy())
    prose_preview(['ABOUT  /  STACK  /  PROJECTS  /  EXPERIENCE  /  CERTIFICATES  /  GITHUB  /  CONNECT'])
    def section(anchor,num,title,subtitle):
        md.extend([f'<a name="{anchor}"></a>',heading(num,title,subtitle)])
    def panel(fn,alt):
        im,src=fn;preview_blocks.append(im);md.append(img(src,alt))
    section('about','01','A little about me.','Software engineering with a creative point of view.')
    panel(about(p),'GIFT University graduate / CGPA 3.7 / 4.00 / 8 certificates / 3 internships')
    md.append(p['display_about'])
    prose_preview([p['display_about']])
    section('stack','02','My little toolkit.','The tools behind the interfaces and the logic.')
    panel(skills(),'Tech stack: '+', '.join(p['skills']))
    md.append('<details><summary>View the full skill list as text</summary>\n\n'+' · '.join(p['skills'])+'\n\nRESTful APIs · Postman · Vercel · VS Code · Jira · Wireframing · Responsive design\n\n</details>')
    section('projects','03','Made with care.','Real projects. Different problems. Room to keep growing.')
    cards=[]; card_html=[]
    for i,project in enumerate(p['projects']):
        im,src=project_card(project,i);cards.append(im)
        label=f"{project['title']}: {project['description']} Stack: {project['stack']}."
        image=img(src,label,'48%')
        card_html.append(('<a href="'+escape(project['url'],quote=True)+'">'+image+'</a>') if project['url'] else image)
        if i%2:
            pair_preview(cards[-2:])
            md.append('<p align="center">\n'+'\n'.join(card_html[-2:])+'\n</p>')
    md.append(project_notes(p))
    md.append('<details><summary>Explore my other public projects</summary>\n\n'+'\n'.join(f"- [{x['title']}]({x['url']})" for x in p['additional_projects'])+'\n\n</details>')
    section('services','04','What I do.','From the first screen to the supporting workflow.')
    panel(services(),'Responsive frontend interfaces · React Native mobile UI · Node and NestJS APIs · SQL and NoSQL database workflows')
    section('experience','05','My journey.','Experience, education and meaningful milestones.')
    internship_images=[];internship_html=[]
    for i,item in enumerate(p['internships']):
        im,src=internship_card(item,i);internship_images.append(im)
        internship_html.append('<a href="'+escape(item['url'],quote=True)+'">'+img(src,item['title']+' / '+item['role']+' / open LinkedIn','32%')+'</a>')
    row=Image.new('RGB',(1200,184),BG)
    for i,im in enumerate(internship_images):row.paste(im,(i*410,0))
    preview_blocks.append(row)
    md.append('<p align="center">'+' '.join(internship_html)+'</p>')
    section('achievements','06','Little wins.','GitHub achievements and the team I build with.')
    for i,badge in enumerate(p['github_achievements']):
        im,src=badge_card(badge,i);preview_blocks.append(im)
        md.append('<a href="'+escape(badge['url'],quote=True)+'">'+img(src,badge['title']+' GitHub achievement')+'</a>')
    org=p['organizations'][0];im,src=organization_card(org);preview_blocks.append(im)
    md.append('<a href="'+escape(org['url'],quote=True)+'">'+img(src,'Solar-IQ organization')+'</a>')
    section('certificates','07','Collected credentials.','Eight credentials across AI, development and design.')
    certs=[]; cert_html=[]
    for i,c in enumerate(p['certificates']):
        im,src=certificate_card(c,i);certs.append(im)
        cert_html.append('<a href="'+escape(c['url'],quote=True)+'">'+img(src,c['title']+' — open credential','48%')+'</a>')
        if i%2:
            pair_preview(certs[-2:])
            md.append('<p align="center">\n'+'\n'.join(cert_html[-2:])+'\n</p>')
    section('github','08','GitHub in motion.','Contributions, consistency and the projects behind them.')
    panel(dashboard(a),f"{a['contributions']} contributions; {a['public_repositories']} public repositories; {a['active_days']} active contribution dates; {a['stars']} stars. Updated {a['updated_at'][:10]} UTC.")
    panel(streak_card(a),f"Current contribution streak: {a['current_streak']} days. Longest streak in this calendar: {a['longest_streak']} days. GitHub followers: {a['followers']}.")
    panel(momentum_card(a),'Real contributions in twelve consecutive seven-day periods ending '+a['days'][-1]['date']+'.')
    panel(language_card(a),'Primary languages of non-fork public repositories. Counts are repository counts, not proficiency scores.')
    md.append('<details><summary>About these stats</summary>\n\nUTC contribution dates. The current streak can include yesterday when today is quiet; the longest streak is limited to the displayed calendar. Language counts reflect primary repository languages.\n\n</details>')
    section('top-repo','09','A closer look.','Public contribution activity, with its source and limits.')
    top=a.get('top_contributed_repo')
    if top:
        im,src=top_repo_card(top);preview_blocks.append(im)
        md.append('<a href="'+escape(top['url'],quote=True)+'">'+img(src,'Top contributed repository: '+top['name']+'; '+top['basis'])+'</a>')
    else:
        panel(unavailable_repo_card(),'Top contributed repository: public ranking unavailable.')
    section('snake','10','My contribution garden.','An animated snake through my real contribution calendar.')
    im,src=snake(a);md.append(img(src,'Animated contribution snake using Maida Kosser’s actual public GitHub contribution calendar.'))
    preview_blocks.append(Image.open(OUT/'contribution-snake.gif').copy().convert('RGB'))
    md.append('[View my GitHub achievements](https://github.com/MaidaKosser?tab=achievements) · [Explore all repositories](https://github.com/MaidaKosser?tab=repositories)')
    md.append('**Milestones I’m proud of:** a Software Engineering degree, frontend leadership on SolarIQ, three development internships, and continued learning through eight certificates.')
    section('quote','11','A thought I keep.','An original line, chosen with care.')
    panel(quote_card(p),p['quote']+' — '+('Quote pending your review.' if p.get('quote_review',{}).get('status')!='approved' else 'Selected profile quote.'))
    section('connect','12','Let’s make something useful.','A conversation is a good place to begin.')
    panel(footer(),'Contact Maida Kosser: maidakosser01@gmail.com. React / Node.js / NestJS / React Native.')
    social_images=[];social_html=[]
    for i,social in enumerate(p['socials']):
        im,src=social_card(social,i);social_images.append(im)
        social_html.append('<a href="'+escape(social['url'],quote=True)+'">'+img(src,social['title']+' - connect with Maida Kosser','23%')+'</a>')
    row=Image.new('RGB',(1200,154),BG)
    for i,im in enumerate(social_images):row.paste(im,(i*305,0))
    preview_blocks.append(row)
    md.append('<p align="center">'+' '.join(social_html)+'</p>')
    im,src=signature();preview_blocks.append(im)
    md.append(img(src,'Designed by Maida Kosser — original Moonlit Bloom profile design'))
    (ROOT/f'README-{THEME}.md').write_text('\n\n'.join(md)+'\n',encoding='utf-8')
    # Actual image assets composed for a shareable design overview, not a browser screenshot.
    height=sum(b.height for b in preview_blocks)+24*(len(preview_blocks)+1)
    full=Image.new('RGB',(1280,height),BG);y=24
    for block in preview_blocks:full.paste(block,(40,y));y+=block.height+24
    full.save(ROOT/f'MaidaKosser-README-{THEME}.png',optimize=True)
    top=full.crop((0,0,1280, min(2800,height)))
    top.save(ROOT/f'MaidaKosser-first-look-{THEME}.png',optimize=True)
    # A simple clickable visual preview uses the same files and content as the README.
    body='\n\n'.join(md)
    chunks=[]
    for chunk in body.split('\n\n'):
        if chunk.startswith('<'):
            chunks.append(chunk)
        elif chunk.startswith('|'):
            rows=[line.split('|')[1:-1] for line in chunk.splitlines() if '---' not in line]
            chunks.append('<table>'+''.join('<tr>'+''.join('<td>'+escape(cell.strip())+'</td>' for cell in row)+'</tr>' for row in rows)+'</table>')
        else:
            safe=escape(chunk)
            safe=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',safe)
            safe=re.sub(r'\[(.*?)\]\((https://[^)]+)\)',r'<a href="\2">\1</a>',safe)
            chunks.append('<p>'+safe.replace('\n','<br>')+'</p>')
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Maida Kosser / Moonlit Bloom</title><style>body{margin:0;background:#080c18;color:#d9e0f0;font:16px/1.8 system-ui}main{max-width:1100px;margin:40px auto;padding:24px;border:1px solid #303954;border-radius:22px;background:#0c1020}img{height:auto;vertical-align:top;margin:8px 0;border-radius:14px}a{color:#c4adff;text-decoration:none}p{padding:0 12px}table{width:100%;border-collapse:collapse}td{padding:12px;border-bottom:1px solid #303954}a:focus-visible{outline:3px solid #8de4d1} @media(max-width:600px){main{margin:0;padding:12px;border:0}img[width="48%"]{width:100%}}</style><main>'+''.join(chunks)+'</main></html>'
    html=html.replace('background:#080c18','background:'+BG).replace('color:#d9e0f0','color:'+WHITE).replace('background:#0c1020','background:'+BG).replace('color:#c4adff','color:'+LILAC).replace('#303954',BORDER)
    (ROOT/f'preview-{THEME}.html').write_text(html,encoding='utf-8')
    print('Rendered README, original artwork, animated snake and visual previews.')


def configure_theme(theme):
    global THEME, OUT, BG, PANEL, WHITE, MUTED, LILAC, MINT, PEACH, BLUE, ACCENTS, BORDER, SURFACE
    THEME=theme
    if theme=='dark':
        BG='#100e20';WHITE='#f5efff';MUTED='#b7acc6';LILAC='#c4adff'
        MINT='#f2b7cf';PEACH='#f7c6a3';BLUE='#a4c7ee';BORDER='#3e3453';SURFACE='#221b34'
    else:
        BG='#fff9fc';WHITE='#352548';MUTED='#6c5b7a';LILAC='#7750aa'
        MINT='#ac4f7d';PEACH='#975331';BLUE='#426a9a';BORDER='#dacee6';SURFACE='#f1e7f7'
    PANEL=SURFACE;ACCENTS=[PEACH,LILAC,MINT,BLUE,MINT,LILAC]
    OUT=ROOT/'assets/generated'/theme;OUT.mkdir(parents=True,exist_ok=True)
    preview_blocks.clear();TEXT_REGIONS.clear()


def theme_picture(match):
    tag=match.group(0)
    src=re.search(r'src="([^"]+)"',tag)[1]
    if '/light/' not in src:return tag
    dark=src.replace('/light/','/dark/')
    return ('<picture><source media="(prefers-color-scheme: dark)" srcset="'+dark+'" />'
            '<source media="(prefers-color-scheme: light)" srcset="'+src+'" />'+tag+'</picture>')


def build_themes():
    for theme in ['dark','light']:
        configure_theme(theme);build()
    light=(ROOT/'README-light.md').read_text(encoding='utf-8')
    adaptive=re.sub(r'<img\b[^>]*>',theme_picture,light)
    (ROOT/'README.md').write_text(adaptive,encoding='utf-8')
    from export_preview import write_preview
    write_preview(portable=False,filename='preview.html')
    write_preview()
    make_comparison()
    print('Built light and dark artwork, adaptive README, and clickable theme preview.')


def make_comparison():
    canvas=Image.new('RGB',(1600,1680),'#e7dfee');d=ImageDraw.Draw(canvas)
    for i,(theme,label,color) in enumerate([('dark','DARK / PLUM + LILAC + ROSE','#100e20'),('light','LIGHT / IVORY + LAVENDER + BERRY','#fff9fc')]):
        x=20+i*790;d.rounded_rectangle((x,18,x+770,1658),20,fill=color)
        d.text((x+22,40),label,font=font(19,True),fill='#c4adff' if theme=='dark' else '#7750aa')
        y=92
        for name in ['hero-still.png','about.png','skills.png']:
            im=Image.open(ROOT/'assets/generated'/theme/name).convert('RGB');w=726
            im=im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
            canvas.paste(im,(x+22,y));y+=im.height+20
        for a,b in [('project-01.png','project-04.png'),('credential-04.png','credential-07.png')]:
            for j,name in enumerate([a,b]):
                im=Image.open(ROOT/'assets/generated'/theme/name).convert('RGB');w=354
                im=im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
                canvas.paste(im,(x+22+j*372,y))
            y+=im.height+18
        for name in ['momentum.png','streaks.png']:
            im=Image.open(ROOT/'assets/generated'/theme/name).convert('RGB');w=726
            im=im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
            canvas.paste(im,(x+22,y));y+=im.height+18
        for j in range(4):
            im=Image.open(ROOT/'assets/generated'/theme/f'social-{j+1:02d}.png').convert('RGB')
            im=im.resize((171,94),Image.Resampling.LANCZOS)
            canvas.paste(im,(x+22+j*185,y))
        im=Image.open(ROOT/'assets/generated'/theme/'signature.png').convert('RGB')
        im=im.resize((726,103),Image.Resampling.LANCZOS)
        canvas.paste(im,(x+22,1535))
    canvas.save(ROOT/'MaidaKosser-light-dark-preview.png',optimize=True)


if __name__=='__main__':build_themes()
