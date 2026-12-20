"""Render one (or more) New York days of the 3-month plan into media/<DATE>/.

    python3 campaign/3-month-plan/tools/render_day.py 2026-12-21 [2026-12-22 ...]

Writes per day: carA/ carB/ carC/ (1080x1350 slides), reelA.mp4 reelB.mp4 (1080x1920 silent text
Reels, 30 fps, silent AAC track), pins/*.jpg (1000x1500, one per carousel), _contact.jpg, and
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

def hook_slide(top, big, small, n):
    im = Image.new('RGB', (W, H), IV); d = ImageDraw.Draw(im); frame(d, W, H)
    label(d, 190, top, BR, W)
    f = fit(d, big, [100, 92, 84, 76], 860, 440, lambda s: CG(s, 'Bold'), 1.05)
    y = ct(d, 270, big, f, NV, W, mw=860, gap=1.05)
    rule(d, y + 40, W)
    ct(d, y + 95, small, CGI(46), NV, W, mw=800)
    ct(d, H - 270, 'keep swiping', CV(58), BR, W)
    foot(d, W, H, BR, n); return im

def item_slide(num, head, note, pen, bg, n):
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); frame(d, W, H)
    d.text((120, 140), num, font=CG(120, 'Bold'), fill=BR)
    f = fit(d, head, [70, 64, 58, 52], W - 240, 400, lambda s: CG(s, 'Bold'), 1.13)
    y = lt(d, 120, 300, head, f, NV, W - 240, gap=1.13)
    if note: y = lt(d, 120, y + 22, note, CGI(42), MUT, W - 240, gap=1.22)
    ly = max(y + 110, 900)
    d.text((124, ly - 82), pen, font=CV(52), fill=SG)
    for j in range(3): d.line((120, ly + j * 105, W - 120, ly + j * 105), fill=BR, width=2)
    foot(d, W, H, BR, n); return im

def end_slide(big, small, n):
    im = Image.new('RGB', (W, H), NV); d = ImageDraw.Draw(im); frame(d, W, H)
    y = ct(d, 380, big, CG(92, 'Bold'), IV, W, mw=860, gap=1.06)
    rule(d, y + 45, W)
    ct(d, y + 105, small, CGI(48), BL, W, mw=820)
    label(d, H - 200, 'save  ·  write  ·  share', BR, W)
    foot(d, W, H, BR, n); return im

def build_carousel(out, p):
    os.makedirs(out, exist_ok=True); N = len(p['items']) + 2
    S = [hook_slide(p['kicker'], p['title'], p['sub'], f'1/{N}')]
    alts = [f"Ivory title page with a brass border: {p['title']}. {p['sub']} Keep swiping."]
    for i, (head, note) in enumerate(p['items']):
        S.append(item_slide(f'{i + 1:02d}', head, note, p['pen'], IV if i % 2 == 0 else SA, f'{i + 2}/{N}'))
        alts.append(f"Journal page {i + 1:02d} in navy serif type: {head} {note} Three ruled lines below, "
                    f"labeled \"{p['pen'].rstrip(':')}\" in handwriting.".replace('  ', ' '))
    S.append(end_slide(p['end'][0], p['end'][1], f'{N}/{N}'))
    alts.append(f"Navy closing page: {p['end'][0]} {p['end'][1]}")
    files = []
    for i, s in enumerate(S):
        f = os.path.join(out, f'{i + 1:02d}.jpg'); s.save(f, quality=92); files.append(f)
    return files, alts

# ---------- Reels 1080x1920 ----------
RW, RH = 1080, 1920

def reel_frames(out, p):
    os.makedirs(out, exist_ok=True); fr = []
    im = Image.new('RGB', (RW, RH), NV); d = ImageDraw.Draw(im); frame(d, RW, RH)
    f = fit(d, p['hook_card'], [106, 96, 88], 900, 500, lambda s: CG(s, 'Bold'), 1.06)
    y = ct(d, 620, p['hook_card'], f, IV, RW, mw=900, gap=1.06)
    rule(d, y + 45, RW); ct(d, y + 105, p['sub'], CGI(56), BL, RW, mw=860); foot(d, RW, RH, BR)
    fr.append((im, 2.4))
    for i, t in enumerate(p['items']):
        im = Image.new('RGB', (RW, RH), IV if i % 2 == 0 else SA); d = ImageDraw.Draw(im); frame(d, RW, RH)
        label(d, 360, f'prompt {i + 1} of {len(p["items"])}', BR, RW, 28)
        f = fit(d, t, [96, 88, 80, 72], 880, 560, lambda s: CG(s, 'Bold'), 1.1)
        y = ct(d, 470, t, f, NV, RW, mw=880, gap=1.1)
        ly = max(y + 170, 1150)
        d.text((150, ly - 90), 'write it here:', font=CV(58), fill=SG)
        for j in range(3): d.line((140, ly + j * 120, RW - 140, ly + j * 120), fill=BR, width=2)
        foot(d, RW, RH, BR); fr.append((im, 2.4))
    im = Image.new('RGB', (RW, RH), NV); d = ImageDraw.Draw(im); frame(d, RW, RH)
    y = ct(d, 700, p['close'][0], CG(100, 'Bold'), IV, RW, mw=880, gap=1.08)
    rule(d, y + 45, RW); ct(d, y + 105, p['close'][1], CGI(54), BL, RW, mw=840); foot(d, RW, RH, BR)
    fr.append((im, 2.2))
    paths = []
    for i, (im, dur) in enumerate(fr):
        f = os.path.join(out, f'{i}.jpg'); im.save(f, quality=92); paths.append((f, dur))
    return paths

def assemble(frames, out, xf=0.4):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for p, dur in frames: cmd += ['-loop', '1', '-framerate', '30', '-t', f'{dur + xf:.2f}', '-i', p]
    total = sum(dur for _, dur in frames) + xf
    cmd += ['-f', 'lavfi', '-t', f'{total:.2f}', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100']
    fl = []; prev = '[0:v]'; off = 0.0
    for i in range(1, len(frames)):
        off += frames[i - 1][1]; o = f'[v{i}]'
        fl.append(f'{prev}[{i}:v]xfade=transition=fade:duration={xf}:offset={off:.2f}{o}'); prev = o
    fl.append(f'{prev}format=yuv420p[vout]')
    cmd += ['-filter_complex', ';'.join(fl), '-map', '[vout]', '-map', f'{len(frames)}:a',
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-r', '30', '-c:a', 'aac', '-b:a', '96k',
            '-shortest', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)

# ---------- Pinterest pins 1000x1500 ----------
PW, PH = 1000, 1500

def pin(out, p, dark):
    bg, fg, sub, acc = (NV, IV, BL, BL) if dark else (IV, NV, MUT, BR)
    im = Image.new('RGB', (PW, PH), bg); d = ImageDraw.Draw(im); frame(d, PW, PH, acc)
    label(d, 120, p['kicker'], acc, PW, 26)
    f = fit(d, p['title'], [92, 84, 76, 68], 820, 300, lambda s: CG(s, 'Bold'), 1.04)
    y = ct(d, 185, p['title'], f, fg, PW, mw=820, gap=1.04)
    y = ct(d, y + 10, p['sub'], CGI(42), sub, PW, mw=800, gap=1.15)
    y += 20; d.line((PW / 2 - 60, y, PW / 2 + 60, y), fill=BL if not dark else BR, width=4); y += 50
    top, bottom = y, PH - 250
    items = [t for t, _ in p['items']]
    def layout(sz, draw=False, y0=0):
        fi = JO(sz, 'Regular'); fn = CG(int(sz * 1.2), 'Bold'); yy = y0; gap = int(sz * 0.6)
        for i, it in enumerate(items, 1):
            if draw: d.text((100, yy - 6), f'{i:02d}', font=fn, fill=acc)
            for ln in wrap(d, it, fi, 700):
                if draw: d.text((190, yy), ln, font=fi, fill=fg)
                yy += int(sz * 1.3)
            yy += gap
        return yy - gap - y0
    sz = 44
    while sz > 26 and layout(sz) > bottom - top: sz -= 2
    h = layout(sz); layout(sz, True, top + max(0, (bottom - top - h) // 2))
    ct(d, PH - 210, 'save this for your next journal session', CV(50), acc, PW)
    f2 = JO(24); t = 'T H E   F L A V O R   O F   I N K S'; d.text(((PW - d.textlength(t, font=f2)) / 2, PH - 110), t, font=f2, fill=sub)
    im.save(out, quality=90)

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
        if p['type'] == 'carousel':
            files, alts = build_carousel(os.path.join(out, p['key']), p)
            e.update(files=[rel(f) for f in files], alt_text=alts); sheet += files
            pf = os.path.join(out, 'pins', f"{p['key']}.jpg"); os.makedirs(os.path.dirname(pf), exist_ok=True)
            pin(pf, p, dark=p['key'] == 'carB'); sheet.append(pf)
            pins.append(dict(file=rel(pf), board=p['pin']['board'], title=p['pin']['title'],
                             description=p['pin']['description'], alt_text=f"Pin: {p['title']}. " + ' '.join(t for t, _ in p['items']),
                             buffer_post_id=None))
        elif p['type'] == 'reel':
            fr = reel_frames(os.path.join(out, p['key'] + '-frames'), p)
            mp4 = os.path.join(out, p['key'] + '.mp4'); assemble(fr, mp4)
            e.update(files=[rel(mp4)], frames=[rel(f) for f, _ in fr]); sheet += [f for f, _ in fr]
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
