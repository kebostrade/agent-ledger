
import os
from PIL import Image, ImageDraw, ImageFont
W,H=1920,1080
BG=(11,15,20); FG=(230,237,243); MUT=(139,148,158); ACC=(88,166,255); GRN=(63,185,80); RED=(248,81,73)
SB='/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf'
SR='/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf'
SM='/usr/share/fonts/liberation-mono/LiberationMono-Regular.ttf'
v='/home/ec2-user/money/gno-agent-ledger/video'
def font(p,s): return ImageFont.truetype(p,s)
def canvas():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); d.rectangle([0,0,W,6],fill=ACC); return im,d
def center(d,txt,f,y,fill=FG):
    d.text(((W-d.textlength(txt,font=f))/2,y),txt,font=f,fill=fill)
def wrap(d,txt,f,maxw):
    out=[];cur=''
    for w in txt.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: out.append(cur);cur=w
    if cur: out.append(cur)
    return out
def footer(d,t='Agent Ledger · Gno.land · Gnome Tavern 2026'):
    d.text((90,H-70),t,font=font(SR,26),fill=(90,100,112))

def title():
    im,d=canvas(); center(d,'Agent Ledger',font(SB,130),330)
    center(d,'An on-chain policy gate and public audit trail for AI agents',font(SR,44),510,MUT)
    d.line([(W//2-260,640),(W//2+260,640)],fill=(40,50,62),width=2)
    center(d,'every approval and every denial — permanently on chain',font(SR,32),690,(120,130,142)); footer(d); return im

def bullets(t,items,color=ACC,sub=None):
    im,d=canvas(); d.text((110,150),t,font=font(SB,74),fill=FG); y=300; f=font(SR,44)
    for it in items:
        d.ellipse([118,y+16,138,y+36],fill=color)
        for ln in wrap(d,it,f,1580): d.text((170,y),ln,font=f,fill=FG); y+=62
        y+=34
    if sub: d.text((110,H-160),sub,font=font(SR,30),fill=MUT)
    footer(d); return im

def terms():
    im,d=canvas(); d.text((110,120),'What it does',font=font(SB,74),fill=FG); y=270
    rows=[('$ gnokey call SetPolicy(...)',"the owner sets the agent's rules",ACC),
          ('$ agent -> Request(action, hash)','the agent asks BEFORE it acts',ACC),
          ('allowed / denied','the realm decides, not the agent',GRN),
          ('Render()','anyone reads the trail in gnoweb',RED)]
    for c,desc,col in rows:
        d.text((120,y),c,font=font(SM,38),fill=col); d.text((120,y+58),desc,font=font(SR,34),fill=MUT); y+=150
    footer(d); return im

def terminal(lines,caption):
    im,d=canvas(); d.text((110,110),caption,font=font(SB,56),fill=FG)
    top=230; d.rounded_rectangle([90,top,W-90,top+760],radius=18,fill=(16,22,29),outline=(38,48,60),width=2)
    for i in range(3): d.ellipse([120+i*34,top+22,142+i*34,top+44],fill=(60,70,84))
    y=top+78; f=font(SM,30)
    for ln in lines:
        col=FG
        if ln.startswith('$ '): col=ACC
        if '"allowed"' in ln: col=GRN
        if '"denied' in ln: col=RED
        if ln.startswith('HEIGHT'): col=MUT
        d.text((130,y),ln,font=f,fill=col); y+=42
    footer(d); return im

def shot(path,caption):
    im,d=canvas(); d.text((110,90),caption,font=font(SB,54),fill=FG)
    src=Image.open(path).convert('RGB'); r=min((W-180)/src.width,(H-330)/src.height)
    im2=src.resize((int(src.width*r),int(src.height*r)),Image.LANCZOS)
    x=(W-im2.width)//2; y=200
    d.rectangle([x-3,y-3,x+im2.width+2,y+im2.height+2],outline=ACC,width=3)
    im.paste(im2,(x,y)); footer(d); return im

terms_lines=open('/home/ec2-user/money/gno-agent-ledger/demo-run.log').read().strip().split('\n')
cut=[i for i,l in enumerate(terms_lines) if 'withdraw' in l][0]
t1=[l for l in terms_lines[:cut] if l.strip()]; t2=[l for l in terms_lines[cut:] if l.strip()]

frames=[(title(),5),
 (bullets('The problem',['An agent that can move money must not be its own judge',
  'Approvals and denials live in logs nobody checks',
  'No public place shows what an agent was allowed to do'],RED),7),
 (terms(),7),
 (terminal(t1,'1. The owner sets the policy — the agent gets a verdict'),8),
 (terminal(t2,'2. The realm denies — and records the reason'),8),
 (shot(f'{v}/hi-top.png','3. The trail in gnoweb: 4 entries, 1 agent with a policy'),6),
 (shot(f'{v}/hi-table.png','4. Each row: seq, agent, action, verdict, reason, block'),8),
 (bullets('What this proves',['2 approvals, 2 denials — each with a reason, all public',
  'deny-by-default: with no policy an agent can do nothing',
  'realm deployed to onyx testnet (tx 0e5afb41…), parked pending the approver',
  'code, 3 tests and this demo log in a public repo'],GRN,
  sub='github.com/kebostrade · MIT · Gno v1.8.1-rc.1'),6)]

for i,(im,_) in enumerate(frames): im.save(f'{v}/e{i:02d}.png')
lst='\n'.join(f"file '{v}/e{i:02d}.png'\nduration {dur}" for i,(im,dur) in enumerate(frames))+f"\nfile '{v}/e{len(frames)-1:02d}.png'"
open(f'{v}/list-en.txt','w').write(lst)
print('frames',len(frames),'sum',sum(d for _,d in frames))
