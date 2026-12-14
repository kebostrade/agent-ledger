#!/usr/bin/env python3
"""Build Station: Winter Challenge — builder-story cut (2:00 max).

Reuses the proof material from the same real run (demo-run.log, gnoweb screenshots)
and re-renders it as a 5-beat story: hook -> what I built -> where I got stuck ->
what another builder can apply -> CTA. Captions are burned in (the listing asks for
subtitles). Durations match the narration segments in ../../audio/s1..s5.ogg.

Run:  python3 build-story.py    (writes story-frames/*.png + story-list.txt)
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (11, 15, 20); FG = (230, 237, 243); MUT = (139, 148, 158)
ACC = (88, 166, 255); GRN = (63, 185, 80); RED = (248, 81, 73); YEL = (210, 153, 34)
SB = '/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf'
SR = '/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf'
SM = '/usr/share/fonts/liberation-mono/LiberationMono-Regular.ttf'

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'story-frames')
LOG = os.path.join(os.path.dirname(HERE), 'demo-run.log')
REPO = 'github.com/kebostrade/agent-ledger'

os.makedirs(OUT, exist_ok=True)


def font(p, s):
    return ImageFont.truetype(p, s)


def canvas():
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 6], fill=ACC)
    return im, d


def center(d, txt, f, y, fill=FG):
    d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=fill)


def wrap(d, txt, f, maxw):
    out, cur = [], ''
    for w in txt.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w
    if cur:
        out.append(cur)
    return out


def caption(d, txt):
    """Burned-in subtitle: semi-transparent band at the bottom, max 2 lines."""
    f = font(SR, 36)
    lines = wrap(d, txt, f, 1720)[:2]
    top = H - 160
    d.rectangle([0, top, W, H], fill=(6, 9, 13))
    d.rectangle([0, top, W, top + 3], fill=(38, 48, 60))
    y = top + 40 if len(lines) == 1 else top + 20
    for ln in lines:
        center(d, ln, f, y, (238, 242, 246))
        y += 48


def footer(d, t='Agent Ledger · Gno realm · Build Station Winter Challenge'):
    d.text((90, H - 210), t, font=font(SR, 24), fill=(90, 100, 112))


def header(d, txt, color=FG):
    d.text((110, 96), txt, font=font(SB, 68), fill=color)


def bullets_frame(title, items, cap, color=ACC, size=44):
    im, d = canvas(); header(d, title); y = 250
    f = font(SR, size)
    for it in items:
        d.ellipse([118, y + 14, 136, y + 32], fill=color)
        for ln in wrap(d, it, f, 1600):
            d.text((168, y), ln, font=f, fill=FG); y += size + 18
        y += 40
    footer(d); caption(d, cap)
    return im


def rows_frame(title, rows, cap):
    im, d = canvas(); header(d, title); y = 240
    for cmd, desc, col in rows:
        d.text((120, y), cmd, font=font(SM, 34), fill=col)
        d.text((120, y + 54), desc, font=font(SR, 34), fill=MUT)
        y += 132
    footer(d); caption(d, cap)
    return im


def terminal_frame(title, lines, cap):
    im, d = canvas(); header(d, title)
    top = 200
    d.rounded_rectangle([90, top, W - 90, top + 620], radius=18, fill=(16, 22, 29), outline=(38, 48, 60), width=2)
    for i in range(3):
        d.ellipse([120 + i * 34, top + 22, 142 + i * 34, top + 44], fill=(60, 70, 84))
    y, f = top + 74, font(SM, 29)
    for ln in lines:
        col = FG
        if ln.startswith('$ '):
            col = ACC
        if '"allowed"' in ln:
            col = GRN
        if '"denied' in ln:
            col = RED
        if ln.startswith('HEIGHT'):
            col = MUT
        d.text((130, y), ln, font=f, fill=col); y += 40
    footer(d); caption(d, cap)
    return im


def facts_frame(title, rows, cap, big=None):
    im, d = canvas(); header(d, title)
    y = 220
    if big:
        center(d, big, font(SB, 62), y, YEL); y += 130
    for label, val, col in rows:
        d.text((120, y), label, font=font(SR, 34), fill=MUT)
        d.text((120, y + 46), val, font=font(SM, 34), fill=col)
        y += 118
    footer(d); caption(d, cap)
    return im


def shot_frame(path, cap):
    im, d = canvas()
    src = Image.open(path).convert('RGB')
    r = min((W - 180) / src.width, (H - 400) / src.height)
    im2 = src.resize((int(src.width * r), int(src.height * r)), Image.LANCZOS)
    x, y = (W - im2.width) // 2, 110
    d.rectangle([x - 3, y - 3, x + im2.width + 2, y + im2.height + 2], outline=ACC, width=3)
    im.paste(im2, (x, y)); footer(d); caption(d, cap)
    return im


def title_frame(cap):
    im, d = canvas()
    center(d, 'Agent Ledger', font(SB, 120), 250)
    center(d, 'An on-chain policy gate and public audit trail for AI agents', font(SR, 42), 410, MUT)
    d.line([(W // 2 - 300, 530), (W // 2 + 300, 530)], fill=(40, 50, 62), width=2)
    center(d, '3 passing tests · real chain run · MIT', font(SR, 36), 580, (120, 130, 142))
    center(d, 'honest status: package deployed to testnet and PARKED by the approver — not live',
           font(SR, 34), 660, YEL)
    footer(d); caption(d, cap)
    return im


def cta_frame(cap):
    im, d = canvas(); header(d, 'Public repo — link below', GRN)
    center(d, REPO, font(SM, 56), 300, ACC)
    y = 460
    for label, val in [('next step', 'mainnet deploy — 541,900 ugnot storage (0.000542 GNOT) + ~9,350 ugnot gas'),
                       ('blocked on', 'package approver enabling the deployment (chain policy, not code)'),
                       ('proof', '3 tests passing · demo-run.log · parked tx 0e5afb41…')]:
        d.text((140, y), label.upper(), font=font(SB, 26), fill=MUT)
        for i, ln in enumerate(wrap(d, val, font(SR, 38), 1600)):
            d.text((140, y + 44 + i * 48), ln, font=font(SR, 38), fill=FG)
        y += 150
    footer(d); caption(d, cap)
    return im


# real run log, cut at the first denial (same seam as the proof cut)
raw = [l for l in open(LOG).read().strip().split('\n')]
cut = [i for i, l in enumerate(raw) if 'withdraw' in l][0]
t1 = [l for l in raw[:cut] if l.strip()]
t2 = [l for l in raw[cut:] if l.strip()]

frames = [
    # B1 hook — 14.5s
    (title_frame('I deployed a policy gate for AI agents to a public testnet. '
                 'The chain accepted it, then refused to run the code.'), 14.5),
    # B2 what I built — 30.3s
    (bullets_frame('What I built', [
        'A policy gate that sits between an agent and the actions it wants to take',
        'Deny by default: with no policy the agent can do nothing',
        'Every verdict, approval or denial, written on chain with a reason and a block height'],
        'Deny by default: no policy, no action. The safe state is not "allow until configured".'), 10.0),
    (rows_frame('How it decides', [
        ('$ SetPolicy(agent, max=2/epoch, actions="swap,read")', "the owner sets the agent's rules", ACC),
        ('agent -> Request(action, hash)', 'the agent asks BEFORE it acts', ACC),
        ('allowed / denied', 'the realm decides, not the agent', GRN),
        ('Render("")', 'anyone reads the trail in gnoweb', RED)],
        'Two gates: an action whitelist and a per-epoch budget. The realm decides, not the agent.'), 10.0),
    (terminal_frame('Real run — policy set, requests allowed', t1,
                    'Real run: policy set, two requests allowed, each with a block height.'), 10.3),
    # B3 where I got stuck — 28.4s
    (facts_frame('Where I got stuck', [
        ('addpkg accepted and committed at height', '1 812 596', FG),
        ('gas used', '9 347 702', FG),
        ('verdict from the chain', 'PARKED — waiting for a package approver', YEL),
        ('tx', '0e5afb41888296fd8c1fabaf4317d2de6a49ed9daa...', ACC)],
        'The deploy landed at block 1,812,596 — and the package was parked, not rejected.', big='NOT an error. PARKED.'), 11.0),
    (facts_frame('The confusing part', [
        ('gnoweb', '404 — package not found', RED),
        ('vm/qrender + vm/qfile', '"not available"', RED),
        ('same answer for', 'gno.land/r/gnoland/home (a built-in)', MUT)],
        "The explorer said 404 and the VM said 'not available'. It looks exactly like broken code."), 7.0),
    (facts_frame('So I ran a control experiment', [
        ('a 10-line counter, deployed the same way', 'accepted, committed', FG),
        ('what the UI said about it', 'identical 404 / "not available"', RED),
        ('conclusion', 'the network accepts deploys and parks them', GRN)],
        'A ten-line counter behaved exactly the same. The fault was never the realm.',
        big='CONTROL: 10-line counter -> same 404'), 10.4),
    # B4 what another builder can apply — 28.9s
    (bullets_frame('What another builder can apply', [
        'Ship a control artifact: it separates "my code is wrong" from "the environment is closed" in 10 minutes',
        'Verify with the VM metadata query, not the UI — the UI answers 404 for packages the chain already committed'],
        'Deploy a control artifact. It is the cheapest diagnostic you will ever run.', GRN), 15.0),
    (bullets_frame('What another builder can apply (2/2)', [
        'Read the chain\'s code-submission policy BEFORE you debug your code',
        'A parked package is a governance state, not a failure of your build'],
        'Read the chain\'s code-submission policy before debugging your code.', GRN), 13.9),
    # B5 CTA — 13.7s
    (cta_frame('Realm, tests and the run log are public. Next step is mainnet once an approver enables the package.'), 13.7),
]

for i, (im, _) in enumerate(frames):
    im.save(os.path.join(OUT, f's{i:02d}.png'))

lst = '\n'.join(f"file '{OUT}/s{i:02d}.png'\nduration {d}" for i, (_, d) in enumerate(frames[:-1]))
lst += f"\nfile '{OUT}/s{len(frames)-1:02d}.png'\n"
open(os.path.join(HERE, 'story-list.txt'), 'w').write(lst)
print('frames', len(frames), 'planned seconds', sum(d for _, d in frames))
