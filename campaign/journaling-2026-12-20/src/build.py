"""Personal journaling day, New York 20 Dec 2026: 3 carousels, 2 silent text Reels, 5 Threads texts.
Ivory/navy editorial look (Cormorant Garamond, brass frame, Caveat write-in lines). No books, no products.
Run: python3 campaign/journaling-2026-12-20/src/build.py  -> writes slides, reels and manifest.json next to src/."""
import os, json, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = '/home/claude/flavorofinks-instagram'
FD = ROOT + '/fonts/'
OUT = ROOT + '/campaign/journaling-2026-12-20/'
DATE = '2026-12-20'

def CG(s, w='SemiBold'):
    f = ImageFont.truetype(FD + 'CormorantGaramond[wght].ttf', s); f.set_variation_by_name(w); return f
def CGI(s, w='Medium Italic'):
    f = ImageFont.truetype(FD + 'CormorantGaramond-Italic[wght].ttf', s); f.set_variation_by_name(w); return f
def JO(s, w='Medium'):
    f = ImageFont.truetype(FD + 'Jost[wght].ttf', s); f.set_variation_by_name(w); return f
def CV(s, w='Bold'):
    f = ImageFont.truetype(FD + 'Caveat[wght].ttf', s); f.set_variation_by_name(w); return f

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
    mw = mw or W - 200
    for ln in wrap(d, t, f, mw):
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y

def lt(d, x, y, t, f, fill, mw, gap=1.14):
    for ln in wrap(d, t, f, mw):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y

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

# ---------------- carousels (1080x1350) ----------------
W, H = 1080, 1350

def hook_slide(top, big, small, n):
    im = Image.new('RGB', (W, H), IV); d = ImageDraw.Draw(im); frame(d, W, H)
    label(d, 190, top, BR, W)
    y = ct(d, 270, big, CG(100, 'Bold'), NV, W, mw=860, gap=1.05)
    rule(d, y + 40, W)
    ct(d, y + 95, small, CGI(46), NV, W, mw=800)
    ct(d, H - 270, 'keep swiping', CV(58), BR, W)
    foot(d, W, H, BR, n); return im

def item_slide(num, head, note, pen, bg, n):
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); frame(d, W, H)
    d.text((120, 140), num, font=CG(120, 'Bold'), fill=BR)
    y = lt(d, 120, 300, head, CG(70, 'Bold'), NV, W - 240, gap=1.13)
    y = lt(d, 120, y + 22, note, CGI(42), MUT, W - 240, gap=1.22)
    ly = max(y + 110, 900)
    d.text((124, ly - 82), pen, font=CV(52), fill=SG)
    for j in range(3): d.line((120, ly + j * 105, W - 120, ly + j * 105), fill=BR, width=2)
    foot(d, W, H, BR, n); return im

def end_slide(big, small, tag, n):
    im = Image.new('RGB', (W, H), NV); d = ImageDraw.Draw(im); frame(d, W, H)
    y = ct(d, 380, big, CG(92, 'Bold'), IV, W, mw=860, gap=1.06)
    rule(d, y + 45, W)
    ct(d, y + 105, small, CGI(48), BL, W, mw=820)
    label(d, H - 200, tag, BR, W)
    foot(d, W, H, BR, n); return im

CAROUSELS = {
 'carA': dict(
  top='winter solstice  ·  monday dec 21', big='6 journaling prompts for the longest night',
  small='Light a candle. Ten quiet minutes is enough.',
  items=[('What is ready to rest in me this winter?', 'Not everything has to grow right now.'),
         ('What lit up the dark\nparts of my year?', 'A person, a habit, a song, a walk.'),
         ('What am I ready to leave behind with 2026?', 'Write it down. Then turn the page.'),
         ('Where did I find quiet\nthis year, and how do I\nget back there?', 'A place, a time of day, a small ritual.'),
         ('What small light do I want to carry into 2027?', 'One habit, one hope, one word.'),
         ('What do I want to feel when the days get longer again?', 'Lighter? Braver? Calmer? Name it.')],
  pen='by candlelight:', end_big='Save this for tomorrow night.',
  end_small='Send it to someone who loves a quiet ritual.', tag='save  ·  write  ·  share',
  caption=("Winter solstice journaling prompts for the longest night of the year 🕯️\n\n"
           "Monday, December 21 is the winter solstice, the longest night of the year up north. "
           "A candle and ten quiet minutes is enough:\n\n"
           "1. What is ready to rest in me this winter?\n"
           "2. What lit up the dark parts of my year?\n"
           "3. What am I ready to leave behind with 2026?\n"
           "4. Where did I find quiet this year, and how do I get back there?\n"
           "5. What small light do I want to carry into 2027?\n"
           "6. What do I want to feel when the days get longer again?\n\n"
           "Save this for tomorrow night, and send it to someone who loves a quiet ritual.\n\n"
           "#journalingprompts #journaling #journal #cozyjournaling")),
 'carB': dict(
  top='journal layout ideas', big='How to set up your 2027 journal',
  small='Start with these six pages.\nThen just write.',
  items=[('Leave the first two\npages blank.', 'They become your index in March, once you know what the year is about.'),
         ('Write one word for the year.', 'Big letters, middle of the page. Come back to it when you lose the thread.'),
         ('Make a "how I want\n2027 to feel" page.', 'Feelings, not goals. Slow mornings. Fewer rushed Sundays.'),
         ('Start a prompt bank\nat the back.', 'Every good question you find goes here, for the nights you feel stuck.'),
         ('Add a tiny mood grid.', 'Twelve columns, thirty-one rows. One color a day takes ten seconds.'),
         ('Save a page for things to look forward to.', 'Plans, visits, the first warm day. Add to it all year.')],
  pen='sketch it here:', end_big='Save this for the day you open your new journal.',
  end_small='Which page are you adding first? Tell me below.', tag='save  ·  write  ·  share',
  caption=("How to set up your 2027 journal: 6 journal layout ideas for the first pages ✨\n\n"
           "1. Leave the first two pages blank for an index.\n"
           "2. Write one word for the year.\n"
           "3. Make a \"how I want 2027 to feel\" page.\n"
           "4. Start a prompt bank at the back.\n"
           "5. Add a tiny mood grid.\n"
           "6. Save a page for things to look forward to.\n\n"
           "Save this for the day you open your new journal. Which page are you adding first?\n\n"
           "#journalinspiration #journaling #journalwithme #journal")),
 'carC': dict(
  top='save it  ·  fill it in tonight', big='My 2026 on one page',
  small='Six lines. Screenshot it, or copy it into your journal.',
  items=[('The best ordinary day of 2026:', 'Not the big one. The one you would happily live again.'),
         ('Something I learned\nthe hard way:', 'Say it kindly. You were figuring it out.'),
         ('A song, smell or place that was my year:', 'The one that will bring 2026 right back.'),
         ('Something I am\nquietly proud of:', 'Nobody else has to know.'),
         ('Something I am\nleaving in 2026:', 'A habit, a worry, an old excuse.'),
         ('The first thing I want\nto do in 2027:', 'Something small you can do on January 1st.')],
  pen='my 2026:', end_big='Screenshot this and fill it in tonight.',
  end_small='Send it to someone you want to compare answers with.', tag='save  ·  write  ·  share',
  caption=("My 2026 on one page: year-end journaling prompts to fill in tonight 📖\n\n"
           "The best ordinary day of 2026...\n"
           "Something I learned the hard way...\n"
           "A song, smell or place that was my year...\n"
           "Something I'm quietly proud of...\n"
           "Something I'm leaving in 2026...\n"
           "The first thing I want to do in 2027...\n\n"
           "Screenshot it and fill it in tonight, then send it to someone you want to compare answers with.\n\n"
           "#journalingprompts #journaling #journalingcommunity #journal")),
}

REELS = {
 'reelA': dict(
  hook='5 days until Christmas.', sub='Journal these before it gets loud.',
  prompts=['What do I actually want to enjoy this week?',
           'What can I let go of before the 25th?',
           'Who do I want to really talk to, not just see?',
           'What would make this week calm, not perfect?'],
  close='Save this for Christmas week.', close_sub='Send it to someone who needs a quiet minute.',
  caption=("Christmas journaling prompts for the last five days before the 25th 🤍\n\n"
           "What do I actually want to enjoy this week?\n"
           "What can I let go of before the 25th?\n"
           "Who do I want to really talk to, not just see?\n"
           "What would make this week calm, not perfect?\n\n"
           "Save this for Christmas week, and send it to someone who needs a quiet minute.\n\n"
           "#journalingprompts #journaling #journalinspo #slowliving")),
 'reelB': dict(
  hook='Head too loud tonight?', sub='Write it all down, then ask:',
  prompts=["What's actually urgent, and what just feels urgent?",
           "What am I worrying about that hasn't happened?",
           "What's one thing I can do in ten minutes?",
           'What can wait until after the holidays?'],
  close='Save this for the next loud night.', close_sub="Send it to the friend whose brain never switches off.",
  caption=("Brain dump journaling prompts for nights your head won't quiet down 🤍\n\n"
           "Write everything down first. Then ask:\n"
           "What's actually urgent, and what just feels urgent?\n"
           "What am I worrying about that hasn't happened?\n"
           "What's one thing I can do in ten minutes?\n"
           "What can wait until after the holidays?\n\n"
           "Save this for the next loud night.\n\n"
           "#journalingprompts #journaling #journalwithme #journal")),
}

THREADS = {
 'thrA': "Do you reread your old journals, or never look back? Curious which side you're on.",
 'thrB': ("Underrated: the boring journal entries. \"Had soup, it rained, walked the long way home.\" "
          "Years later, those are the pages that take you right back."),
 'thrC': ("3 journal prompts for the last Sunday before Christmas:\n"
          "1. What do I want to protect this week?\n"
          "2. What am I doing out of habit, not joy?\n"
          "3. What would make Friday feel like enough?\n#journalingprompts"),
 'thrD': "Tiny prompt for tonight: what's one moment from this weekend you want to remember? One line is plenty.",
 'thrE': ("Tomorrow is the longest night of the year up north. After that, the days slowly get longer again. "
          "Good night to write down what you're leaving in the dark, and what you're carrying into 2027."),
}

# slot order for New York day 20 Dec; times are IST (Buffer account timezone)
SLOTS = [
 ('2026-12-20T19:00:00+05:30', 'carA', 'instagram'), ('2026-12-20T19:30:00+05:30', 'thrA', 'threads'),
 ('2026-12-20T22:30:00+05:30', 'reelA', 'instagram'), ('2026-12-20T23:30:00+05:30', 'thrB', 'threads'),
 ('2026-12-21T02:00:00+05:30', 'carB', 'instagram'), ('2026-12-21T03:00:00+05:30', 'thrC', 'threads'),
 ('2026-12-21T04:00:00+05:30', 'reelB', 'instagram'), ('2026-12-21T05:30:00+05:30', 'carC', 'instagram'),
 ('2026-12-21T07:00:00+05:30', 'thrD', 'threads'), ('2026-12-21T08:30:00+05:30', 'thrE', 'threads'),
]

def build_carousel(key, c):
    d0 = OUT + key + '/'; os.makedirs(d0, exist_ok=True)
    N = len(c['items']) + 2; files = []; alts = []
    S = [hook_slide(c['top'], c['big'], c['small'], f'1/{N}')]
    alts.append(f"Ivory title page with a brass border: {c['big']}. {c['small']} Keep swiping.".replace('\n', ' '))
    for i, (head, note) in enumerate(c['items']):
        S.append(item_slide(f'{i + 1:02d}', head, note, c['pen'], IV if i % 2 == 0 else SA, f'{i + 2}/{N}'))
        alts.append(f"Journal page {i + 1:02d} in navy serif type: {head} {note} Three ruled lines below, labeled \"{c['pen'][:-1]}\" in handwriting.".replace('\n', ' '))
    S.append(end_slide(c['end_big'], c['end_small'], c['tag'], f'{N}/{N}'))
    alts.append(f"Navy closing page: {c['end_big']} {c['end_small']}".replace('\n', ' '))
    for i, s in enumerate(S):
        p = d0 + f'{i + 1:02d}.jpg'; s.save(p, quality=93); files.append(p)
    return files, alts

# ---------------- reels (1080x1920, silent text) ----------------
RW, RH = 1080, 1920

def reel_frames(key, hook, sub, prompts, close, close_sub):
    d0 = OUT + f'{key}-frames/'; os.makedirs(d0, exist_ok=True); fr = []
    im = Image.new('RGB', (RW, RH), NV); d = ImageDraw.Draw(im); frame(d, RW, RH)
    y = ct(d, 620, hook, CG(106, 'Bold'), IV, RW, mw=900, gap=1.06)
    rule(d, y + 45, RW)
    ct(d, y + 105, sub, CGI(56), BL, RW, mw=860)
    foot(d, RW, RH, BR)
    fr.append((im, 2.4))
    for i, p in enumerate(prompts):
        im = Image.new('RGB', (RW, RH), IV if i % 2 == 0 else SA); d = ImageDraw.Draw(im); frame(d, RW, RH)
        label(d, 360, f'prompt {i + 1} of {len(prompts)}', BR, RW, 28)
        y = ct(d, 470, p, CG(96, 'Bold'), NV, RW, mw=880, gap=1.1)
        ly = max(y + 170, 1150)
        d.text((150, ly - 90), 'write it here:', font=CV(58), fill=SG)
        for j in range(3): d.line((140, ly + j * 120, RW - 140, ly + j * 120), fill=BR, width=2)
        foot(d, RW, RH, BR)
        fr.append((im, 2.4))
    im = Image.new('RGB', (RW, RH), NV); d = ImageDraw.Draw(im); frame(d, RW, RH)
    y = ct(d, 700, close, CG(100, 'Bold'), IV, RW, mw=880, gap=1.08)
    rule(d, y + 45, RW)
    ct(d, y + 105, close_sub, CGI(54), BL, RW, mw=840)
    foot(d, RW, RH, BR)
    fr.append((im, 2.2))
    paths = []
    for i, (im, dur) in enumerate(fr):
        p = d0 + f'{i}.jpg'; im.save(p, quality=93); paths.append((p, dur))
    return paths

def assemble(frames, out, xf=0.4):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for p, dur in frames: cmd += ['-loop', '1', '-framerate', '30', '-t', f'{dur + xf:.2f}', '-i', p]
    total = sum(dur for _, dur in frames) + xf
    cmd += ['-f', 'lavfi', '-t', f'{total:.2f}', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100']
    fl = []; prev = '[0:v]'; off = 0.0
    for i in range(1, len(frames)):
        off += frames[i - 1][1]
        o = f'[v{i}]'
        fl.append(f'{prev}[{i}:v]xfade=transition=fade:duration={xf}:offset={off:.2f}{o}'); prev = o
    fl.append(f'{prev}format=yuv420p[vout]')
    cmd += ['-filter_complex', ';'.join(fl), '-map', '[vout]', '-map', f'{len(frames)}:a',
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-r', '30', '-c:a', 'aac', '-b:a', '128k',
            '-shortest', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)

if __name__ == '__main__':
    posts = {}
    for k, c in CAROUSELS.items():
        files, alts = build_carousel(k, c)
        posts[k] = dict(type='carousel', caption=c['caption'], files=[os.path.relpath(f, ROOT) for f in files], alt_text=alts)
    for k, r in REELS.items():
        fr = reel_frames(k, r['hook'], r['sub'], r['prompts'], r['close'], r['close_sub'])
        out = OUT + f'{k}.mp4'; assemble(fr, out)
        posts[k] = dict(type='reel', caption=r['caption'], files=[os.path.relpath(out, ROOT)],
                        frames=[os.path.relpath(p, ROOT) for p, _ in fr])
    for k, t in THREADS.items():
        posts[k] = dict(type='threads_text', caption=t, files=[])
    man = dict(date=DATE, new_york_day=DATE, timezone='Asia/Kolkata', rules='personal journaling only (owner 18 Dec 2026)',
               channels={'instagram': '6b0d06468541f09ecbf091c8', 'threads': '6b0d0a248541f09ecbf0f107'},
               posts=[dict(slot=s, key=k, channel=ch, **posts[k], buffer_post_id=None) for s, k, ch in SLOTS])
    json.dump(man, open(OUT + 'manifest.json', 'w'), indent=1, ensure_ascii=False)
    print('ok', len(man['posts']), 'posts')
