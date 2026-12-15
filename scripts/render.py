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
    # Keep a still for reduced-motion viewing; animate the actual text regions in GIF.
    im.save(OUT / filename, optimize=True)
    gifname = Path(filename).stem + '.gif'
    regions = TEXT_REGIONS.pop(id(im), [])
    frames = []
    palette = im.quantize(colors=144)
    for n in range(22):
        frame = im.copy(); draw = ImageDraw.Draw(frame)
        # Start complete, then reveal each line left to right before a long readable hold.
        progress = 1 if n == 0 or n >= 15 else (n / 14)
        if progress < 1:
            for x0,y0,x1,y1 in regions:
                edge = int(x0+(x1-x0)*progress)
                if edge < x1:
                    draw.rectangle((edge,y0,x1,y1),fill=BG)
                    draw.line((edge,y0,edge,y1),fill=LILAC,width=2)
        theta=n/22*2*math.pi
        sx=im.width-23; sy=20
        radius=2+int((math.sin(theta)+1)*2)
        draw.line((sx-radius,sy,sx+radius,sy),fill=MINT,width=1)
        draw.line((sx,sy-radius,sx,sy+radius),fill=MINT,width=1)
        frames.append(frame.quantize(palette=palette,dither=Image.Dither.NONE))
    frames[0].save(OUT/gifname,save_all=True,append_images=frames[1:],
                   duration=[2200]+[85]*14+[360]*7,loop=0,disposal=2,optimize=True)
    return OUT.relative_to(ROOT).as_posix() + '/' + gifname


def hero():
    im = base(1200, 490, True)
    d = ImageDraw.Draw(im)
    text(d, (48, 32), 'MK / MERN STACK DEVELOPER', 17, MINT, mono=True)
    text(d, (48, 91), 'MAIDA', 94, WHITE, True)
    text(d, (43, 187), 'KOSSER', 94, LILAC, True)
    text(d, (51, 315), 'Thoughtful code. Clear docs. Reliable software.', 23, WHITE)
    text(d, (51, 355), 'MERN stack / SQA / Documentation', 20, MUTED, mono=True)
    x = 50
    for label in ['WEB + MOBILE', 'SQA + DOCS', 'GIFT UNIVERSITY']:
        x += pill(d, x, 423, label, size=14) + 10
    # Preserve the user's saved portrait, including its existing source watermark.
    d.ellipse((780, 37, 1195, 452), outline=BORDER, width=1)
    d.arc((752, 8, 1220, 477), 270, 370, fill=MINT, width=3)
    portrait = ImageOps.contain(Image.open(ROOT/'assets/maida-kosser.jpg').convert('RGB'), (312, 312))
    mask = Image.new('L', portrait.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 311, 311), 28, fill=255)
    im.paste(portrait, (829, 83), mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((828, 82, 1142, 396), 28, outline=BORDER, width=2)
    pill(d, 899, 411, '<maida />', MINT, 17)
    for x, y in [(788, 153), (1148, 107), (1138, 355), (813, 386)]:
        d.line((x-7, y, x+7, y), fill=LILAC, width=2)
        d.line((x, y-7, x, y+7), fill=LILAC, width=2)
    frames = []
    for n in range(32):
        frame = im.copy()
        f = ImageDraw.Draw(frame)
        theta = n/32*2*math.pi
        x, y = 987+204*math.cos(theta), 245+204*math.sin(theta)
        f.ellipse((x-5, y-5, x+5, y+5), fill=MINT)
        for k, (sx, sy) in enumerate([(765, 68), (1145, 428), (742, 316)]):
            r = 2 + int(2*(math.sin(theta+k)+1)/2)
            f.ellipse((sx-r, sy-r, sx+r, sy+r), fill=LILAC)
        frames.append(frame)
    palette = im.quantize(colors=160)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(OUT/'hero.gif', save_all=True, append_images=frames[1:], duration=100, loop=0, optimize=True, disposal=1)
    save(im, 'hero-still.png')
    return OUT.relative_to(ROOT).as_posix() + '/hero.gif'


def heading(number, label, subtitle):
    im = Image.new('RGB', (1200, 96), BG)
    d = ImageDraw.Draw(im)
    text(d, (10, 17), number, 32, LILAC, mono=True)
    text(d, (80, 11), label, 34, WHITE, True)
    text(d, (81, 58), subtitle, 16, MUTED)
    d.line((1000, 46, 1188, 46), fill=BORDER, width=1)
    name = 'section-' + number + '.png'
    src=save(im,name)
    preview_blocks.append(im)
    return f'<img src="{src}" width="100%" alt="{escape(label)} - {escape(subtitle)}" />'



def project_card(p, i):
    color = ACCENTS[i]
    im = base(580, 330)
    d = ImageDraw.Draw(im)
    text(d, (28, 21), f'PROJECT / {i+1:02d}', 15, color, mono=True)
    d.rounded_rectangle((436, 25, 550, 100), 10, fill=SURFACE, outline=BORDER)
    for k, height in enumerate([17, 29, 23, 42]):
        d.rounded_rectangle((450+k*22, 83-height, 461+k*22, 83), 3, fill=color)
    title_size = 36 if len(p['title']) < 21 else 30
    multiline(d, (28, 92), p['title'], 510, title_size, WHITE, True, title_size+5)
    multiline(d, (29, 158), p['description'], 510, 20, MUTED, leading=28)
    text(d, (29, 260), p['stack'], 16, color)
    link_label = 'EXPLORE REPOSITORY' if 'github.com' in p['url'] else ('VIEW PROJECT' if p['url'] else 'PROJECT HIGHLIGHT')
    text(d, (29, 299), link_label, 13, WHITE, mono=True)
    d.line((534, 302, 549, 287), fill=color, width=2)
    d.line((539, 287, 549, 287, 549, 297), fill=color, width=2)
    return im, save(im, f'project-{i+1:02d}.png')


def certificate_card(c, i):
    im = base(580, 204); d = ImageDraw.Draw(im)
    path = ROOT/c['image'] if c.get('image') else ROOT/'assets/sources/unavailable.png'
    d.rounded_rectangle((19,25,174,174),12,fill=SURFACE,outline=BORDER)
    if path.exists():
        thumb=ImageOps.contain(Image.open(path).convert('RGB'),(147,132))
        im.paste(thumb,(23+(147-thumb.width)//2,31+(132-thumb.height)//2))
    else:
        d.line((64,68,127,68),fill=LILAC,width=2)
        d.line((64,84,127,84),fill=LILAC,width=2)
        text(d,(34,111),'IMAGE PENDING',12,MUTED,mono=True)
    multiline(d,(194,20),c['title'],359,21,WHITE,True,26)
    text(d,(195,84),c['platform']+(' / '+c['date'] if c.get('date') else ''),14,LILAC)
    multiline(d,(195,111),c['note'],350,15,MUTED,leading=21)
    text(d,(195,174),'OPEN CREDENTIAL  /  '+str(i+1).zfill(2),12,MINT,mono=True)
    return im,save(im,f'credential-{i+1:02d}.png')


def about(p):
    im = base(1200, 260, True); d = ImageDraw.Draw(im)
    text(d, (34, 25), 'A LITTLE ABOUT THE PERSON BEHIND THE CODE', 16, MINT, mono=True)
    text(d, (34, 72), 'From a good idea', 43, WHITE, True)
    text(d, (34, 125), 'to a useful experience.', 43, LILAC, True)
    text(d, (37, 205), 'MERN stack / SQA / clear documentation / continuous learning', 17, MUTED)
    d.line((704, 32, 704, 222), fill=BORDER, width=1)
    for i, (value, label) in enumerate([(p['education']['cgpa'].split(' / ')[0], 'CGPA / 4.00'), ('08', 'CERTIFICATES'), ('03', 'INTERNSHIPS')]):
        text(d, (747, 32+i*65), value, 33, [MINT,LILAC,PEACH][i], True)
        text(d, (859, 44+i*65), label, 15, MUTED, mono=True)
    return im, save(im, 'about.png')


def skills():
    p=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    groups=[];y=24
    for i,(label,body) in enumerate(p['skill_groups']):
        chips=[];x=84;row=0
        for item in body.split(' / '):
            width=int(font(17).getlength(item))+63
            if x+width>1165:x=84;row+=1
            chips.append((item,x,y+40+row*51,width));x+=width+9
        groups.append((i,label,y,chips));y+=51*(row+1)+69
    im=base(1200,y+7);d=ImageDraw.Draw(im)
    for i,label,y,chips in groups:
        text(d,(30,y),f'0{i+1}',18,MINT,mono=True)
        text(d,(84,y),label,18,LILAC,True)
        for item,x,cy,width in chips:
            d.rounded_rectangle((x,cy,x+width,cy+40),11,fill=SURFACE,outline=BORDER)
            draw_icon(im,item,x+7,cy+5,30)
            text(d,(x+45,cy+8),item,17,WHITE)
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
    im = base(1200, 220); d = ImageDraw.Draw(im)
    for i, (value, label) in enumerate([(a['current_streak'], 'CURRENT STREAK'),(a['longest_streak'], 'LONGEST STREAK'),(a['followers'],'GITHUB FOLLOWERS')]):
        x = 35+i*397
        text(d, (x, 24), value, 57, [MINT,LILAC,PEACH][i], True)
        text(d, (x, 100), label, 16, MUTED, mono=True)
    text(d, (36, 171), 'Streaks count consecutive UTC contribution days within the displayed calendar.', 17, MUTED)
    return im, save(im, 'streaks.png')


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
    im=base(1200,240,True);d=ImageDraw.Draw(im)
    text(d,(36,30),'HAVE AN IDEA? LET\'S BUILD IT.',16,MINT,mono=True)
    text(d,(34,79),'A little curiosity. A lot of possibility.',43,WHITE,True)
    text(d,(38,159),'maidakosser01@gmail.com',25,LILAC)
    text(d,(38,204),'React / Node.js / NestJS / React Native',16,MUTED)
    return im,save(im,'footer.png')


def experience_card(p):
    im=base(1200,370);d=ImageDraw.Draw(im)
    for i,line in enumerate(p['experience']):
        y=24+i*78
        text(d,(32,y),f'0{i+1}',18,MINT,mono=True)
        multiline(d,(88,y),line,1060,21,WHITE,leading=28)
        d.line((88,y+60,1155,y+60),fill=BORDER)
    text(d,(33,276),'BS SOFTWARE ENGINEERING / GIFT UNIVERSITY / 2026',19,LILAC,True)
    text(d,(33,319),'CGPA 3.7 / 4.00',23,MINT,True)
    return im,save(im,'experience.png')


def badge_card(badge,i):
    im=base(1200,166);d=ImageDraw.Draw(im)
    path=ROOT/badge['image']
    if path.exists():
        icon=ImageOps.contain(Image.open(path).convert('RGBA'),(125,125))
        im.paste(icon,(24,20),icon)
    else:
        d.regular_polygon((86,80,47),6,outline=LILAC,rotation=30)
        text(d,(62,57),'PR' if i==0 else 'Y!',29,MINT,True)
    text(d,(182,27),badge['title'],32,WHITE,True)
    text(d,(185,81),'GITHUB ACHIEVEMENT',15,LILAC,mono=True)
    text(d,(185,119),'Open the achievement on my GitHub profile',18,MUTED)
    return im,save(im,f'badge-{i+1:02d}.png')


def organization_card(org):
    im=base(1200,166);d=ImageDraw.Draw(im)
    path=ROOT/org['image']
    if path.exists():
        icon=ImageOps.contain(Image.open(path).convert('RGB'),(115,115))
        im.paste(icon,(30,24))
    else:
        d.ellipse((34,29,133,128),outline=PEACH,width=3)
        text(d,(60,53),'IQ',30,PEACH,True)
    text(d,(182,27),'@'+org['title'],32,WHITE,True)
    text(d,(185,81),'ORGANIZATION / SOLAR MONITORING',15,LILAC,mono=True)
    text(d,(185,119),'Explore the team and repositories',18,MUTED)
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
    im=base(1200,100);d=ImageDraw.Draw(im)
    draw_icon(im,social['title'],28,20,60)
    text(d,(111,29),social['title'].upper(),23,LILAC,True)
    text(d,(350,34),social['url'].replace('mailto:','').replace('https://',''),17,WHITE)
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


def build():
    p=json.loads((ROOT/'profile.json').read_text(encoding='utf-8'))
    a=json.loads((ROOT/'data/activity.json').read_text(encoding='utf-8'))
    md=['<!-- Original design: Midnight Atelier. Edit profile.json; run scripts/render.py. -->',img(hero(),'Maida Kosser — Software Engineer. React, MERN and React Native. Gujranwala, Pakistan.'),
        '<p align="center"><a href="#about">About</a> · <a href="#stack">Stack</a> · <a href="#projects">Projects</a> · <a href="#experience">Experience</a> · <a href="#certificates">Certificates</a> · <a href="#github">GitHub</a> · <a href="#connect">Connect</a></p>']
    preview_blocks.append(Image.open(OUT/'hero-still.png').copy())
    prose_preview(['ABOUT  /  STACK  /  PROJECTS  /  EXPERIENCE  /  CERTIFICATES  /  GITHUB  /  CONNECT'])
    def section(anchor,num,title,subtitle):
        md.extend(p['about'])
    prose_preview(p['about'])
    section('stack','02','My everyday toolkit.','The tools behind the interfaces and the logic.')
    panel(skills(),'Tech stack: '+', '.join(p['skills']))
    md.append('<details><summary>View the full skill list as text</summary>\n\n'+' · '.join(p['skills'])+'\n\nRESTful APIs · Postman · Vercel · VS Code · Jira · Wireframing · Responsive design\n\n</details>')
    section('projects','03','Selected work.','Real projects. Different problems. Room to keep growing.')
    cards=[]; card_html=[]
    for i,project in enumerate(p['projects']):
        im,src=project_card(project,i);cards.append(im)
        label=f"{project['title']}: {project['description']} Stack: {project['stack']}."
        image=img(src,label,'48%')
        card_html.append(('<a href="'+escape(project['url'],quote=True)+'">'+image+'</a>') if project['url'] else image)
        if i%2:
            pair_preview(cards[-2:])
            md.append('<p align="center">\n'+'\n'.join(card_html[-2:])+'\n</p>')
    md.append('**SolarIQ:** final-year team project; I led frontend development for solar telemetry dashboards, billing and chatbot interfaces. **555 Inventory Management:** stock tracking and daily business workflows. Click any project card to open its repository.')
    md.append('<details><summary>Explore my other public projects</summary>\n\n'+'\n'.join(f"- [{x['title']}]({x['url']})" for x in p['additional_projects'])+'\n\n</details>')
    section('services','04','What I build.','From the first screen to the supporting workflow.')
    panel(services(),'Responsive frontend interfaces · React Native mobile UI · Node and NestJS APIs · SQL and NoSQL database workflows')
    section('experience','05','Learning through building.','Experience, education and meaningful milestones.')
    md.append('| Role | Organisation | Period |\n| --- | --- | --- |\n| MERN Stack Developer Intern | U Devs · Remote | Oct 2025 – Jan 2026 |\n| Frontend Developer Intern | CodeAlpha · Remote | Sep 2025 – Oct 2025 |\n| Frontend Web Development Intern | Elevvo Pathways · Remote | Sep 2025 – Oct 2025 |')
    md.append('**BS Software Engineering · GIFT University · 2026**  \nCGPA: **3.7 / 4.00** · Web and mobile development · Database systems · Software architecture · HCI')
    panel(experience_card(p),'Internship experience and BS Software Engineering at GIFT University; CGPA 3.7 / 4.00.')
    md.append('**Milestones & achievements**')
    panel(milestones(),'Milestones: BS Software Engineering with 3.7 CGPA; frontend lead on the SolarIQ final-year team project; three development internships.')
    section('achievements','06','Trophies & achievements.','GitHub achievements and the team I build with.')
    for i,badge in enumerate(p['github_achievements']):
        im,src=badge_card(badge,i);preview_blocks.append(im)
        md.append('<a href="'+escape(badge['url'],quote=True)+'">'+img(src,badge['title']+' GitHub achievement')+'</a>')
    org=p['organizations'][0];im,src=organization_card(org);preview_blocks.append(im)
    md.append('<a href="'+escape(org['url'],quote=True)+'">'+img(src,'Solar-IQ organization')+'</a>')
    section('certificates','07','Always a student.','Eight credentials across AI, development and design.')
    certs=[]; cert_html=[]
    for i,c in enumerate(p['certificates']):
        im,src=certificate_card(c,i);certs.append(im)
        cert_html.append('<a href="'+escape(c['url'],quote=True)+'">'+img(src,c['title']+' — open credential','48%')+'</a>')
        if i%2:
            pair_preview(certs[-2:])
            md.append('<p align="center">\n'+'\n'.join(cert_html[-2:])+'\n</p>')
    section('github','08','The work, in motion.','Contributions, consistency and the projects behind them.')
    panel(dashboard(a),f"{a['contributions']} contributions; {a['public_repositories']} public repositories; {a['active_days']} active contribution dates; {a['stars']} stars. Updated {a['updated_at'][:10]} UTC.")
    panel(streak_card(a),f"Current contribution streak: {a['current_streak']} days. Longest streak in this calendar: {a['longest_streak']} days. GitHub followers: {a['followers']}.")
    panel(language_card(a),'Primary languages of non-fork public repositories. Counts are repository counts, not proficiency scores.')
    md.append('Streaks use **UTC contribution dates**. The current streak includes yesterday if today is still quiet; the longest streak is limited to the displayed calendar. Figures refresh daily through GitHub Actions.')
    section('top-repo','09','One repository, a closer look.','Public contribution activity, with its source and limits.')
    top=a.get('top_contributed_repo')
    if top:
        im,src=top_repo_card(top);preview_blocks.append(im)
        md.append('<a href="'+escape(top['url'],quote=True)+'">'+img(src,'Top contributed repository: '+top['name']+'; '+top['basis'])+'</a>')
    else:
        panel(unavailable_repo_card(),'Top contributed repository: public ranking unavailable.')
    section('snake','10','A commit at a time.','An animated snake through my real contribution calendar.')
    im,src=snake(a);md.append(img(src,'Animated contribution snake using Maida Kosser’s actual public GitHub contribution calendar.'))
    preview_blocks.append(Image.open(OUT/'contribution-snake.gif').copy().convert('RGB'))
    md.append('[View my GitHub achievements](https://github.com/MaidaKosser?tab=achievements) · [Explore all repositories](https://github.com/MaidaKosser?tab=repositories)')
    md.append('**Milestones I’m proud of:** a Software Engineering degree, frontend leadership on SolarIQ, three development internships, and continued learning through eight certificates.')
    section('quote','11','A thought to code by.','An original line, chosen with care.')
    panel(quote_card(p),p['quote']+' — '+('Quote pending your review.' if p.get('quote_review',{}).get('status')!='approved' else 'Selected profile quote.'))
    section('connect','12','Let’s make something useful.','A conversation is a good place to begin.')
    panel(footer(),'Contact Maida Kosser: maidakosser01@gmail.com. React / Node.js / NestJS / React Native.')
    for i,social in enumerate(p['socials']):
        im,src=social_card(social,i);preview_blocks.append(im)
        md.append('<a href="'+escape(social['url'],quote=True)+'">'+img(src,social['title']+' — connect with Maida Kosser')+'</a>')
    md.append('<p align="center">'+' &nbsp; / &nbsp; '.join('<a href="'+escape(s['url'],quote=True)+'">'+s['title']+'</a>' for s in p['socials'])+'</p>')
    md.append('<p align="center"><sub>Designed by MaidaKosser</sub></p>')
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
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Maida Kosser · Midnight Atelier</title><style>body{margin:0;background:#080c18;color:#d9e0f0;font:16px/1.8 system-ui}main{max-width:1100px;margin:40px auto;padding:24px;border:1px solid #303954;border-radius:22px;background:#0c1020}img{height:auto;vertical-align:top;margin:8px 0;border-radius:14px}a{color:#c4adff;text-decoration:none}p{padding:0 12px}table{width:100%;border-collapse:collapse}td{padding:12px;border-bottom:1px solid #303954}a:focus-visible{outline:3px solid #8de4d1} @media(max-width:600px){main{margin:0;padding:12px;border:0}img[width="48%"]{width:100%}}</style><main>'+''.join(chunks)+'</main></html>'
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
    html='''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MaidaKosser — light & dark preview</title>
<style>body{margin:0;background:#100e20;color:#f5efff;font:15px system-ui}nav{display:flex;gap:12px;align-items:center;justify-content:center;padding:16px;position:sticky;top:0;background:inherit}button,a{font:inherit;border:1px solid #aa8dcd;border-radius:24px;padding:10px 22px;color:inherit;background:transparent;text-decoration:none}button{cursor:pointer}button[aria-pressed=true]{background:#7750aa;color:white}iframe{border:0;width:100%;height:calc(100vh - 78px)}@media(max-width:600px){nav{gap:6px;padding:10px}button,a{padding:9px 12px}}</style>
<nav aria-label="Preview theme"><button id="dark" aria-pressed="true">☾ Dark</button><button id="light" aria-pressed="false">☀ Light</button><a href="README.md">README</a></nav>
<iframe id="profile" title="Clickable README preview" src="preview-dark.html"></iframe>
<script>function theme(t){document.getElementById('profile').src='preview-'+t+'.html';document.body.style.background=t==='light'?'#fff9fc':'#100e20';document.body.style.color=t==='light'?'#352548':'#f5efff';for(const id of ['dark','light'])document.getElementById(id).setAttribute('aria-pressed',String(id===t));}for(const id of ['dark','light'])document.getElementById(id).onclick=()=>theme(id);</script></html>'''
    (ROOT/'preview.html').write_text(html,encoding='utf-8')
    make_comparison()
    print('Built light and dark artwork, adaptive README, and clickable theme preview.')


def make_comparison():
    canvas=Image.new('RGB',(1600,1750),'#e7dfee');d=ImageDraw.Draw(canvas)
    for i,(theme,label,color) in enumerate([('dark','DARK / PLUM + LILAC + ROSE','#100e20'),('light','LIGHT / IVORY + LAVENDER + BERRY','#fff9fc')]):
        x=20+i*790;d.rounded_rectangle((x,18,x+770,1728),20,fill=color)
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
        d.text((x+22,1690),'Designed by MaidaKosser',font=font(19,True),fill='#c4adff' if theme=='dark' else '#7750aa')
    canvas.save(ROOT/'MaidaKosser-light-dark-preview.png',optimize=True)


if __name__=='__main__':build_themes()
