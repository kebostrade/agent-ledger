
import os, json
from PIL import Image, ImageDraw, ImageFont

W,H=1920,1080
BG=(11,15,20); FG=(230,237,243); MUT=(139,148,158); ACC=(88,166,255); GRN=(63,185,80); RED=(248,81,73)
SB='/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf'
SR='/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf'
SM='/usr/share/fonts/liberation-mono/LiberationMono-Regular.ttf'
v='/home/ec2-user/money/gno-agent-ledger/video'

def font(p,s): return ImageFont.truetype(p,s)
def canvas():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,6], fill=ACC)
    return im,d
def center(d,txt,f,y,fill=FG):
    w=d.textlength(txt,font=f); d.text(((W-w)/2,y),txt,font=f,fill=fill)
def wrap(d,txt,f,maxw):
    words=txt.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def footer(d,txt='Agent Ledger · Gno.land · Gnome Tavern 2026'):
    d.text((90,H-70),txt,font=font(SR,26),fill=(90,100,112))

def slide_title():
    im,d=canvas()
    center(d,'Agent Ledger',font(SB,130),330)
    center(d,'Полісі-гейт і публічний журнал для AI-агентів',font(SR,46),510,MUT)
    d.line([(W//2-260,640),(W//2+260,640)],fill=(40,50,62),width=2)
    center(d,'кожен дозвіл і кожна відмова — назавжди в ланцюгу',font(SR,32),690,(120,130,142))
    footer(d,'Gno.land · Gnome Tavern 2026 · Dima Hlushchenko')
    return im

def slide_bullets(title,items,color=ACC,sub=None):
    im,d=canvas()
    d.text((110,150),title,font=font(SB,74),fill=FG)
    y=300
    f=font(SR,44)
    for it in items:
        d.ellipse([118,y+16,138,y+36],fill=color)
        for ln in wrap(d,it,f,1580):
            d.text((170,y),ln,font=f,fill=FG); y+=62
        y+=34
    if sub: d.text((110,H-160),sub,font=font(SR,30),fill=MUT)
    footer(d)
    return im

def slide_terms():
    im,d=canvas()
    d.text((110,120),'Що це дає',font=font(SB,74),fill=FG)
    rows=[('$ gnokey call SetPolicy(...)','власник задає політику агента',ACC),
          ('$ agent -> Request(action, hash)','агент питає дозволу ПЕРЕД дією',ACC),
          ('allowed / denied','realm вирішує, не агент',GRN),
          ('Render()','трейл читається будь-ким у gnoweb',RED)]
    y=270
    for cmd,desc,col in rows:
        d.text((120,y),cmd,font=font(SM,38),fill=col)
        d.text((120,y+58),desc,font=font(SR,34),fill=MUT)
        y+=150
    footer(d)
    return im

def slide_terminal(lines,caption):
    im,d=canvas()
    d.text((110,110),caption,font=font(SB,56),fill=FG)
    # вікно терміналу
    top=230; hgt=760
    d.rounded_rectangle([90,top,W-90,top+hgt],radius=18,fill=(16,22,29),outline=(38,48,60),width=2)
    for i in range(3):
        d.ellipse([120+i*34,top+22,142+i*34,top+44],fill=(60,70,84))
    y=top+78; f=font(SM,30)
    for ln in lines:
        col=FG
        if ln.startswith('$ '): col=ACC
        if '"allowed"' in ln: col=GRN
        if '"denied' in ln: col=RED
        if ln.startswith('HEIGHT'): col=MUT
        d.text((130,y),ln,font=f,fill=col); y+=42
    footer(d)
    return im

def slide_shot(path,caption,zoom_top=False):
    im,d=canvas()
    d.text((110,90),caption,font=font(SB,54),fill=FG)
    src=Image.open(path).convert('RGB')
    maxw=W-180; maxh=H-330
    r=min(maxw/src.width, maxh/src.height)
    im2=src.resize((int(src.width*r),int(src.height*r)), Image.LANCZOS)
    x=(W-im2.width)//2; y=200
    d.rectangle([x-3,y-3,x+im2.width+2,y+im2.height+2],outline=ACC,width=3)
    im.paste(im2,(x,y))
    footer(d)
    return im

# --- збираємо кадри
terms=open('/home/ec2-user/money/gno-agent-ledger/demo-run.log').read().strip().split('\n')
cut=[i for i,l in enumerate(terms) if 'withdraw' in l][0]
t1=[l for l in terms[:cut] if l.strip()]
t2=[l for l in terms[cut:] if l.strip()]

frames=[]
frames.append((slide_title(),5))
frames.append((slide_bullets('Проблема',[
 'Агент, який може рухати гроші, не може бути сам собі суддею',
 'Дозволи й відмови живуть у логах, які ніхто не перевіряє',
 'Немає публічного місця, де видно: кому агент що дозволив'],RED),7))
frames.append((slide_terms(),7))
frames.append((slide_terminal(t1,'1. Власник задає політику — агент отримує дозвіл'),8))
frames.append((slide_terminal(t2,'2. Realm відмовляє — і записує причину'),8))
frames.append((slide_shot(f'{v}/hi-top.png','3. Трейл у gnoweb: 4 записи, 1 агент з політикою'),6))
frames.append((slide_shot(f'{v}/hi-table.png','4. Кожен рядок: seq, агент, дія, вердикт, причина, блок'),8))
frames.append((slide_bullets('Що це доводить',[
 '2 дозволи, 2 відмови — усі з причиною, всі публічні',
 'deny-by-default: без політики агент не може нічого',
 'realm задеплоєний на onyx testnet (tx 0e5afb41…)',
 'код, 3 тести і демо-лог — у публічному репо'],GRN,sub='github.com/kebostrade · MIT · Gno v1.8.1-rc.1'),6))

for i,(im,_) in enumerate(frames):
    im.save(f'{v}/f{i:02d}.png')

lst='\n'.join(f"file '{v}/f{i:02d}.png'\nduration {dur}" for i,(im,dur) in enumerate(frames))
lst+=f"\nfile '{v}/f{len(frames)-1:02d}.png'"
open(f'{v}/list.txt','w').write(lst)
print('frames:',len(frames),'total',sum(d for _,d in frames),'s')
