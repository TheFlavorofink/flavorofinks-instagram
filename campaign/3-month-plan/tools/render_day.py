"""Render one (or more) New York days of the 3-month plan into media/<DATE>/.

    python3 campaign/3-month-plan/tools/render_day.py 2026-12-21 [2026-12-22 ...]

Writes per day: carA/ carB/ carC/ (1080x1350 slides, 4 rotating looks), reelA.mp4 reelB.mp4 (1080x1920
animated Reels in 3 rotating formats with the brand's own original music), pins/*.jpg (1000x1500, one per carousel, 3 rotating styles), _contact.jpg, and
manifest.json with slots (IST), captions, alt text, files, pin titles/descriptions/boards and empty
buffer_post_id fields. Look = the owner-approved ivory/navy editorial style used since 18 Dec 2026
(Cormorant Garamond, Jost, Caveat; brass frame; blush only as accent; never burgundy).
"""
import os, sys, json, subprocess
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan

ROOT = os.path.abspath(os.path.join(plan.PLAN, '..', '..'))
FD = os.path.join(ROOT, 'fonts') + '/'
MEDIA = os.path.join(plan.PLAN, 'media')


def _f(name, s, w):
    f = ImageFont.truetype(FD + name, s); f.set_variation_by_name(w); return f
def CG(s, w='SemiBold'): return _f('CormorantGaramond[wght].ttf', s, w)
def CGI(s, w='Medium Italic'): return _f('CormorantGaramond-Italic[wght].ttf', s, w)
def JO(s, w='Medium'): return _f('Jost[wght].ttf', s, w)
def CV(s, w='Bold'): return _f('Caveat[wght].ttf', s, w)

IV = (246, 241, 231); SA = (230, 220, 203); NV = (30, 42, 58); SG = (125, 139, 116)
BR = (180, 154, 103); BL = (235, 210, 204); MUT = (98, 104, 116)


def wrap(d, t, f, mw):
    out = []
    for p in t.split('\n'):
        w = ''
        for word in p.split(' '):
            x = (w + ' ' + word).strip()
            if d.textlength(x, font=f) <= mw: w = x
            else: out.append(w); w = word
        out.append(w)
    return out

def ct(d, y, t, f, fill, W, mw=None, gap=1.18):
    for ln in wrap(d, t, f, mw or W - 200):
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y

def lt(d, x, y, t, f, fill, mw, gap=1.14):
    for ln in wrap(d, t, f, mw):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y

def fit(d, t, sizes, mw, maxh, maker, gap):
    """Largest font size whose wrapped text fits maxh."""
    for s in sizes:
        f = maker(s)
        if len(wrap(d, t, f, mw)) * int(s * gap) <= maxh: return f
    return maker(sizes[-1])

def frame(d, W, H, c=BR, m=40):
    d.rectangle((m, m, W - m, H - m), outline=c, width=2)
    d.rectangle((m + 10, m + 10, W - m - 10, H - m - 10), outline=c, width=1)

def foot(d, W, H, c=BR, n=None):
    f = JO(20); t = 'T H E   F L A V O R   O F   I N K S'
    d.text(((W - d.textlength(t, font=f)) / 2, H - 100), t, font=f, fill=c)
    if n: d.text((W - 150, H - 100), n, font=JO(22), fill=c)

def label(d, y, t, c, W, s=26):
    f = JO(s); t = ' '.join(t.upper()); d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c)

def rule(d, y, W, c=BR, w=120):
    d.line((W / 2 - w, y, W / 2 - 14, y), fill=c, width=2); d.line((W / 2 + 14, y, W / 2 + w, y), fill=c, width=2)
    d.polygon([(W / 2, y - 7), (W / 2 + 7, y), (W / 2, y + 7), (W / 2 - 7, y)], outline=c)

# ---------- carousel slides 1080x1350 ----------
W, H = 1080, 1350
NV2 = (40, 55, 74); BLD = (214, 178, 170); PAPER = (250, 247, 240); PLINE = (208, 214, 222)

# Four looks, rotated so a day's three carousels never share one (all inside the approved
# ivory/navy palette, with blush as the occasional accent; no burgundy).
LOOK = {
    'ivory':    dict(hook=IV, fg=NV, acc=BR, sub=NV, items=[IV, SA], head=NV, note=MUT, pen=SG, line=BR, num=BR,
                     end=NV, end_fg=IV, end_sub=BL),
    'navy':     dict(hook=NV, fg=IV, acc=BR, sub=BL, items=[NV, NV2], head=IV, note=BL, pen=BL, line=BR, num=BR,
                     end=IV, end_fg=NV, end_sub=MUT),
    'blush':    dict(hook=BL, fg=NV, acc=NV, sub=NV, items=[IV, BL], head=NV, note=MUT, pen=SG, line=BLD, num=SG,
                     end=NV, end_fg=IV, end_sub=BL),
    'notebook': dict(hook=PAPER, fg=NV, acc=SG, sub=MUT, items=[PAPER, PAPER], head=NV, note=MUT, pen=SG, line=PLINE,
                     num=SG, end=NV, end_fg=IV, end_sub=BL),
}

def paper(d, W, H, top=150, step=66, margin=150):
    for y in range(top, H - 120, step): d.line((60, y, W - 60, y), fill=PLINE, width=2)
    d.line((margin, 60, margin, H - 60), fill=BLD, width=3)

def seal(d, cx, cy, n, c, bg):
    d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), outline=c, width=3, fill=bg)
    f = CG(58, 'Bold'); d.text((cx - d.textlength(n, font=f) / 2, cy - 42), n, font=f, fill=c)

def hook_slide(top, big, small, n, L, look, badge=None):
    im = Image.new('RGB', (W, H), L['hook']); d = ImageDraw.Draw(im)
    if look == 'notebook': paper(d, W, H)
    else: frame(d, W, H, L['acc'])
    y0 = 190
    if badge: seal(d, W // 2, 150, badge, L['acc'], L['hook']); y0 = 225
    label(d, y0, top, L['acc'], W)
    f = fit(d, big, [100, 92, 84, 76], 860, 440, lambda s: CG(s, 'Bold'), 1.05)
    y = ct(d, y0 + 80, big, f, L['fg'], W, mw=860, gap=1.05)
    rule(d, y + 40, W, L['acc'])
    ct(d, y + 95, small, CGI(46), L['sub'], W, mw=800)
    ct(d, H - 270, 'keep swiping', CV(58), L['pen'] if look != 'blush' else NV, W)
    foot(d, W, H, L['acc'], n); return im

def item_slide(num, head, note, pen, i, n, L, look):
    bg = L['items'][i % 2]; im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    if look == 'notebook':
        paper(d, W, H)
        d.text((185, 170), f'{int(num)}.', font=CV(120), fill=L['num'])
        f = fit(d, head, [104, 96, 88, 80, 72, 64], W - 300, 470, lambda s: CV(s, 'Bold'), 1.12)
        y = lt(d, 185, 340, head, f, NV, W - 300, gap=1.12)
        if note: y = lt(d, 185, y + 26, note, CGI(42), L['note'], W - 300, gap=1.22)
        ly = max(y + 120, 960)
        d.text((185, ly - 80), pen, font=CV(50), fill=L['pen'])
        foot(d, W, H, SG, n); return im
    frame(d, W, H, L['acc'] if look != 'blush' else BLD)
    d.text((120, 140), num, font=CG(120, 'Bold'), fill=L['num'])
    f = fit(d, head, [70, 64, 58, 52], W - 240, 400, lambda s: CG(s, 'Bold'), 1.13)
    y = lt(d, 120, 300, head, f, L['head'], W - 240, gap=1.13)
    if note: y = lt(d, 120, y + 22, note, CGI(42), L['note'], W - 240, gap=1.22)
    ly = max(y + 110, 900)
    d.text((124, ly - 82), pen, font=CV(52), fill=L['pen'])
    for j in range(3): d.line((120, ly + j * 105, W - 120, ly + j * 105), fill=L['line'], width=2)
    foot(d, W, H, L['acc'] if look != 'blush' else SG, n); return im

def end_slide(big, small, n, L):
    im = Image.new('RGB', (W, H), L['end']); d = ImageDraw.Draw(im); frame(d, W, H)
    y = ct(d, 380, big, CG(92, 'Bold'), L['end_fg'], W, mw=860, gap=1.06)
    rule(d, y + 45, W)
    ct(d, y + 105, small, CGI(48), L['end_sub'], W, mw=820)
    label(d, H - 200, 'save  ·  write  ·  share', BR, W)
    foot(d, W, H, BR, n); return im

LOOK_ALT = {'ivory': 'Ivory page with a brass border', 'navy': 'Dark navy page with a brass border',
            'blush': 'Soft blush page', 'notebook': 'Lined notebook page'}

def build_carousel(out, p):
    os.makedirs(out, exist_ok=True); N = len(p['items']) + 2
    look = p.get('look', 'ivory'); L = LOOK[look]
    S = [hook_slide(p['kicker'], p['title'], p['sub'], f'1/{N}', L, look, p.get('badge'))]
    alts = [f"{LOOK_ALT[look]}, title: {p['title']}. {p['sub']} Keep swiping."]
    for i, (head, note) in enumerate(p['items']):
        S.append(item_slide(f'{i + 1:02d}', head, note, p['pen'], i, f'{i + 2}/{N}', L, look))
        hand = 'handwritten' if look == 'notebook' else 'serif'
        alts.append(f"{LOOK_ALT[look]}, number {i + 1} in {hand} type: {head} {note} Space below to write, "
                    f"labeled \"{p['pen'].rstrip(':')}\".".replace('  ', ' '))
    S.append(end_slide(p['end'][0], p['end'][1], f'{N}/{N}', L))
    alts.append(f"Closing page: {p['end'][0]} {p['end'][1]}")
    files = []
    for i, s in enumerate(S):
        f = os.path.join(out, f'{i + 1:02d}.jpg'); s.save(f, quality=92); files.append(f)
    return files, alts

# ---------- Reels 1080x1920, three formats, animated ----------
RW, RH = 1080, 1920
FPS = 30
MUSIC = os.path.join(ROOT, 'content', 'music')   # the brand's own original tracks (made by reel.py)

class Card:
    """One scene: a base image, the finished image, and text bands revealed over time."""
    def __init__(self, bg, dur, mode='fade'):
        self.base = Image.new('RGB', (RW, RH), bg); self.full = None; self.bands = []; self.dur = dur; self.mode = mode

def rec_text(d, x, y, t, f, fill, mw, gap, center, bands):
    for ln in wrap(d, t, f, mw):
        w = d.textlength(ln, font=f); xx = (RW - w) / 2 if center else x
        d.text((xx, y), ln, font=f, fill=fill)
        bands.append((int(xx) - 6, int(y - f.size * 0.15), int(xx + w) + 10, int(y + f.size * 1.2)))
        y += int(f.size * gap)
    return y

def card_hook(p, bg, fg, sub, acc, look):
    c = Card(bg, 2.6); d = ImageDraw.Draw(c.base)
    if look == 'notebook': paper(d, RW, RH, 200, 80, 140)
    else: frame(d, RW, RH, acc)
    foot(d, RW, RH, acc); c.full = c.base.copy(); d = ImageDraw.Draw(c.full)
    f = fit(d, p['hook_card'], [106, 96, 88], 900, 500, lambda s: CG(s, 'Bold'), 1.06)
    y = ct(d, 620, p['hook_card'], f, fg, RW, mw=900, gap=1.06)
    rule(d, y + 45, RW, acc); ct(d, y + 105, p['sub'], CGI(56), sub, RW, mw=860)
    c.base = c.full    # hook text is on screen from frame one
    return c

def card_close(p, bg, fg, sub):
    c = Card(bg, 2.4); d = ImageDraw.Draw(c.base); frame(d, RW, RH); foot(d, RW, RH, BR)
    c.full = c.base.copy(); d = ImageDraw.Draw(c.full)
    y = rec_text(d, 0, 700, p['close'][0], CG(100, 'Bold'), fg, 880, 1.08, True, c.bands)
    rule(d, y + 45, RW); rec_text(d, 0, y + 105, p['close'][1], CGI(54), sub, 840, 1.18, True, c.bands)
    return c

def cards_format(p):
    cs = [card_hook(p, NV, IV, BL, BR, 'navy')]
    for i, t in enumerate(p['items']):
        c = Card(IV if i % 2 == 0 else SA, 2.8); d = ImageDraw.Draw(c.base); frame(d, RW, RH)
        label(d, 360, f'prompt {i + 1} of {len(p["items"])}', BR, RW, 28); foot(d, RW, RH, BR)
        c.full = c.base.copy(); d = ImageDraw.Draw(c.full)
        f = fit(d, t, [96, 88, 80, 72], 880, 560, lambda s: CG(s, 'Bold'), 1.1)
        y = rec_text(d, 0, 470, t, f, NV, 880, 1.1, True, c.bands)
        ly = max(y + 170, 1150)
        d.text((150, ly - 90), 'write it here:', font=CV(58), fill=SG)
        for j in range(3): d.line((140, ly + j * 120, RW - 140, ly + j * 120), fill=BR, width=2)
        c.bands.append((130, ly - 100, RW - 130, ly + 250)); cs.append(c)
    return cs + [card_close(p, NV, IV, BL)]

def countdown_format(p):
    cs = [card_hook(p, IV, NV, MUT, BR, 'ivory')]; n = len(p['items'])
    for i, t in enumerate(p['items']):
        c = Card(NV if i % 2 == 0 else NV2, 2.8); d = ImageDraw.Draw(c.base); frame(d, RW, RH)
        foot(d, RW, RH, BR); c.full = c.base.copy(); d = ImageDraw.Draw(c.full)
        num = str(n - i); fn = CG(420, 'Bold')
        x = (RW - d.textlength(num, font=fn)) / 2; d.text((x, 230), num, font=fn, fill=BR)
        c.bands.append((int(x) - 10, 260, int(x + d.textlength(num, font=fn)) + 10, 760))
        label(d, 800, 'left' if i < n - 1 else 'last one', BL, RW, 28); c.bands.append((300, 790, RW - 300, 840))
        f = fit(d, t, [90, 82, 74, 68], 860, 620, lambda s: CG(s, 'Bold'), 1.1)
        rec_text(d, 0, 900, t, f, IV, 860, 1.1, True, c.bands); cs.append(c)
    return cs + [card_close(p, IV, NV, MUT)]

def handwritten_format(p):
    cs = [card_hook(p, PAPER, NV, MUT, SG, 'notebook')]
    for i, t in enumerate(p['items']):
        c = Card(PAPER, 3.0, 'wipe'); d = ImageDraw.Draw(c.base); paper(d, RW, RH, 200, 80, 140)
        d.text((180, 250), f'prompt {i + 1}', font=CV(64), fill=SG); foot(d, RW, RH, SG)
        c.full = c.base.copy(); d = ImageDraw.Draw(c.full)
        f = fit(d, t, [128, 118, 108, 98, 88], RW - 300, 900, lambda s: CV(s, 'Bold'), 1.12)
        h = len(wrap(d, t, f, RW - 300)) * int(f.size * 1.12)
        rec_text(d, 180, max(420, (RH - h) // 2 - 60), t, f, NV, RW - 300, 1.12, False, c.bands); cs.append(c)
    return cs + [card_close(p, NV, IV, BL)]

FORMATS = {'cards': cards_format, 'countdown': countdown_format, 'handwritten': handwritten_format}

def frame_at(c, t):
    """Image of card c, t seconds into it."""
    if not c.bands: return c.full
    im = c.base.copy(); step = 0.32 if c.mode == 'fade' else 0.55
    for k, (x0, y0, x1, y1) in enumerate(c.bands):
        a = (t - 0.25 - k * step) / (0.3 if c.mode == 'fade' else 0.5)
        if a <= 0: break
        box = (max(0, x0), max(0, y0), min(RW, x1), min(RH, y1))
        if a >= 1: im.paste(c.full.crop(box), box[:2]); continue
        if c.mode == 'wipe':
            bx = (box[0], box[1], box[0] + int((box[2] - box[0]) * a), box[3])
            if bx[2] > bx[0]: im.paste(c.full.crop(bx), bx[:2])
        else:
            im.paste(Image.blend(c.base.crop(box), c.full.crop(box), a), box[:2])
    return im

def render_reel(p, mp4, still_dir):
    cards = FORMATS[p.get('format', 'cards')](p); xf = 0.3
    total = sum(c.dur for c in cards); nfr = int(total * FPS)
    track = os.path.join(MUSIC, f"track_{p.get('track', 1):02d}.mp3")
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{RW}x{RH}',
           '-r', str(FPS), '-i', '-', '-stream_loop', '-1', '-i', track,
           '-af', f'volume=0.85,afade=t=in:d=0.4,afade=t=out:st={total - 1.2:.2f}:d=1.2',
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-t', f'{total:.2f}', '-movflags', '+faststart', mp4]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    starts = []; acc = 0
    for c in cards: starts.append(acc); acc += c.dur
    os.makedirs(still_dir, exist_ok=True); stills = []
    for fi in range(nfr):
        t = fi / FPS; ci = max(i for i, s0 in enumerate(starts) if s0 <= t); lt_ = t - starts[ci]
        im = frame_at(cards[ci], lt_)
        if ci + 1 < len(cards) and lt_ > cards[ci].dur - xf:      # cross-fade into the next card
            im = Image.blend(im, cards[ci + 1].base, (lt_ - (cards[ci].dur - xf)) / xf)
        d = ImageDraw.Draw(im); d.rectangle((0, 0, int(RW * t / total), 10), fill=BR)   # progress bar
        pr.stdin.write(im.tobytes())
        if fi == int((starts[ci] + cards[ci].dur - xf - 0.05) * FPS):  # finished card, for the contact sheet
            f = os.path.join(still_dir, f'{ci}.jpg'); im.convert('RGB').save(f, quality=88); stills.append(f)
    pr.stdin.close()
    if pr.wait() != 0: raise RuntimeError('ffmpeg failed for ' + mp4)
    return stills, total

# ---------- Pinterest pins 1000x1500, three styles ----------
PW, PH = 1000, 1500

def pin_footer(d, acc, sub):
    ct(d, PH - 210, 'save this for your next journal session', CV(50), acc, PW)
    f2 = JO(24); t = 'T H E   F L A V O R   O F   I N K S'; d.text(((PW - d.textlength(t, font=f2)) / 2, PH - 110), t, font=f2, fill=sub)

def pin_head(d, p, fg, sub, acc):
    label(d, 120, p['kicker'], acc, PW, 26)
    f = fit(d, p['pin']['title'], [92, 84, 76, 68], 820, 300, lambda s: CG(s, 'Bold'), 1.04)
    y = ct(d, 185, p['pin']['title'], f, fg, PW, mw=820, gap=1.04)
    y = ct(d, y + 10, p['sub'], CGI(42), sub, PW, mw=800, gap=1.15)
    y += 20; d.line((PW / 2 - 60, y, PW / 2 + 60, y), fill=acc, width=4); return y + 50

def pin_items(d, items, top, bottom, fg, acc, box):
    def layout(sz, draw=False, y0=0):
        fi = JO(sz, 'Regular'); fn = CG(int(sz * 1.2), 'Bold'); yy = y0; gap = int(sz * 0.6)
        for i, it in enumerate(items, 1):
            if draw:
                if box: d.rectangle((105, yy + 4, 105 + int(sz * 0.8), yy + 4 + int(sz * 0.8)), outline=acc, width=3)
                else: d.text((100, yy - 6), f'{i:02d}', font=fn, fill=acc)
            for ln in wrap(d, it, fi, 700):
                if draw: d.text((190, yy), ln, font=fi, fill=fg)
                yy += int(sz * 1.3)
            yy += gap
        return yy - gap - y0
    sz = 44
    while sz > 26 and layout(sz) > bottom - top: sz -= 2
    h = layout(sz); layout(sz, True, top + max(0, (bottom - top - h) // 2))

def pin(out, p, variant):
    style = p['pin'].get('style', 'list'); items = [t for t, _ in p['items']]
    if style == 'question':
        bg, fg, sub, acc = (NV, IV, BL, BR)
        im = Image.new('RGB', (PW, PH), bg); d = ImageDraw.Draw(im); frame(d, PW, PH, acc)
        label(d, 130, 'journal prompt for tonight', acc, PW, 26)
        f = fit(d, items[0], [96, 88, 80, 72, 64], 820, 560, lambda s: CG(s, 'Bold'), 1.08)
        y = ct(d, 230, items[0], f, fg, PW, mw=820, gap=1.08)
        rule(d, y + 40, PW, acc); y += 100
        y = ct(d, y, 'if you want to keep going:', CV(52), BL, PW) + 20
        for it in items[1:3]: y = ct(d, y, it, CGI(44), IV, PW, mw=780, gap=1.15) + 24
        ct(d, y + 10, p['pin']['title'], JO(26), BL, PW, mw=800)
        pin_footer(d, acc, sub)
    else:
        if style == 'checklist': bg, fg, sub, acc = (BL, NV, NV, NV)
        else: bg, fg, sub, acc = (NV, IV, BL, BL) if variant else (IV, NV, MUT, BR)
        im = Image.new('RGB', (PW, PH), bg); d = ImageDraw.Draw(im); frame(d, PW, PH, acc)
        top = pin_head(d, p, fg, sub, acc)
        pin_items(d, items, top, PH - 250, fg, acc, style == 'checklist')
        pin_footer(d, acc, sub)
    im.save(out, quality=90)
    return style

def contact(paths, out, cols=10, tw=216):
    ims = [Image.open(p) for p in paths]; th = int(tw * 1.78)
    rows = (len(ims) + cols - 1) // cols; sheet = Image.new('RGB', (cols * tw, rows * th), (255, 255, 255))
    for i, im in enumerate(ims):
        im.thumbnail((tw - 6, th - 6)); sheet.paste(im, ((i % cols) * tw + 3, (i // cols) * th + 3))
    sheet.save(out, quality=80)

def render(date, days):
    posts = plan.build_day(days[date]); out = os.path.join(MEDIA, date); os.makedirs(out, exist_ok=True)
    rel = lambda f: os.path.relpath(f, ROOT); sheet = []; man_posts = []; pins = []
    for p in posts:
        e = dict(slot=p['slot'], key=p['key'], channel=p['channel'], type=p['type'], caption=p['caption'], buffer_post_id=None)
        if p['type'] == 'carousel': e.update(look=p['look'])
        if p['type'] == 'carousel':
            files, alts = build_carousel(os.path.join(out, p['key']), p)
            e.update(files=[rel(f) for f in files], alt_text=alts); sheet += files
            pf = os.path.join(out, 'pins', f"{p['key']}.jpg"); os.makedirs(os.path.dirname(pf), exist_ok=True)
            pin(pf, p, variant=plan._h(p['slot']) % 2 == 0); sheet.append(pf)
            pins.append(dict(file=rel(pf), board=p['pin']['board'], title=p['pin']['title'],
                             style=p['pin']['style'], description=p['pin']['description'], alt_text=f"Pin: {p['title']}. " + ' '.join(t for t, _ in p['items']),
                             buffer_post_id=None))
        elif p['type'] == 'reel':
            mp4 = os.path.join(out, p['key'] + '.mp4')
            stills, total = render_reel(p, mp4, os.path.join(out, p['key'] + '-frames'))
            e.update(files=[rel(mp4)], frames=[rel(f) for f in stills], format=p['format'],
                     music=f"content/music/track_{p['track']:02d}.mp3 (brand's own original track)",
                     seconds=round(total, 1), thumbnail_offset_ms=1200); sheet += stills
        else:
            e.update(files=[])
        man_posts.append(e)
    contact(sheet, os.path.join(out, '_contact.jpg'))
    man = dict(new_york_day=date, theme=days[date]['theme'], timezone='Asia/Kolkata',
               rules='personal journaling only (owner 18 Dec 2026); Threads text only (15 Dec 2026)',
               channels=plan.CHANNELS, posts=man_posts, pins=pins)
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
    return out

if __name__ == '__main__':
    days = plan.parse_all(); errs = plan.validate(days)
    if errs: print('\n'.join(errs)); sys.exit(1)
    for dt in sys.argv[1:]: print('rendered', render(dt, days))
