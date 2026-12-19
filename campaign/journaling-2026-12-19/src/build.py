"""Personal journaling day, New York 19 Dec 2026: 3 carousels, 2 silent text Reels, 5 Threads texts.
Ivory/navy editorial look (Cormorant Garamond, brass frame, Caveat write-in lines). No books, no products.
Run: python3 campaign/journaling-2026-12-19/src/build.py  -> writes slides, reels and manifest.json next to src/."""
import os, json, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = '/home/claude/flavorofinks-instagram'
FD = ROOT + '/fonts/'
OUT = ROOT + '/campaign/journaling-2026-12-19/'
DATE = '2026-12-19'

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
  top='for the last two weeks of 2026', big='6 year-end journaling prompts',
  small='One a night is plenty. A pen and whatever paper is nearby.',
  items=[('What did I do this year that January me would not believe?', 'Big or small. Both count.'),
         ('Which small moment from 2026 do I want to remember in ten years?', 'Not the photo-worthy one. The real one.'),
         ('What did I stop apologizing for this year?', 'Resting, saying no, taking my time.'),
         ('Who made this year lighter, and do they know it?', 'Write their name. Then maybe text them.'),
         ('What did I keep saying yes to that I am done with?', 'Be honest. This page is only for you.'),
         ('What do I want 2027 to feel like on an ordinary Tuesday?', 'Not the big goals. The everyday feeling.')],
  pen='my answer:', end_big='Save this for the quiet week after Christmas.',
  end_small='Which prompt are you starting with? Tell me in the comments.', tag='save  ·  write  ·  share',
  caption=("Year-end journaling prompts for the last two weeks of 2026 📖\n\n"
           "One a night is plenty:\n"
           "1. What did I do this year that January me wouldn't believe?\n"
           "2. Which small moment from 2026 do I want to remember in ten years?\n"
           "3. What did I stop apologizing for this year?\n"
           "4. Who made this year lighter, and do they know it?\n"
           "5. What did I keep saying yes to that I'm done with?\n"
           "6. What do I want 2027 to feel like on an ordinary Tuesday?\n\n"
           "Save this for the quiet week after Christmas. Which one are you starting with?\n\n"
           "#journalingprompts #journaling #selfreflection #reflectionquestions #journal")),
 'carB': dict(
  top='before january 1st', big="How to start\na journal you'll\nactually keep",
  small="You don't need a routine.\nYou need a smaller page.",
  items=[('Pick the notebook you are not afraid to ruin.', 'A plain one is easier to write in than a precious one.'),
         ('Make the first page messy on purpose.', 'Write the date and one scribbled line. The blank page loses its power.'),
         ('Shrink the goal to three lines.', 'What happened, how it felt, what I need. That is a full entry.'),
         ('Tie it to something you already do.', 'Next to your morning coffee, or right after you brush your teeth at night.'),
         ('Keep a prompt ready for the blank nights.', 'Try this one: what was the best ten minutes of my day?'),
         ('Missed a day? Just write today\'s date.', 'No catching up, no guilt. The journal waits for you.')],
  pen='try it here:', end_big='Save this for\nJanuary 1st.',
  end_small='Send it to the friend who buys a new journal every year.', tag='save  ·  write  ·  share',
  caption=("How to start a journal you'll actually keep, before January 1st ✨\n\n"
           "1. Pick the notebook you're not afraid to ruin.\n"
           "2. Make the first page messy on purpose.\n"
           "3. Shrink the goal to three lines.\n"
           "4. Tie it to something you already do.\n"
           "5. Keep a prompt ready for the blank nights.\n"
           "6. Missed a day? Write today's date and keep going.\n\n"
           "Save this for January 1st, and send it to the friend who buys a new journal every year.\n\n"
           "#journalingforbeginners #journaling #journaltips #journalingprompts #selfreflection")),
 'carC': dict(
  top='save it  ·  fill it in tonight', big='A gratitude journal page for tonight',
  small='Six lines, five minutes. Copy them into your journal, or write on a screenshot.',
  items=[('Today I am grateful for a small thing:', 'The warm mug counts. The good parking spot counts.'),
         ('Someone who made today easier:', 'Write their name.'),
         ('A sound, smell or taste I want to remember:', 'December is full of these.'),
         ('Something I handled better than I expected:', 'Give yourself the credit.'),
         ('Something I am looking forward to this week:', 'Even if it is just a slow Sunday morning.'),
         ('One word for how today felt:', 'Circle it. Keep it.')],
  pen='write it here:', end_big="Save this page for the nights you don't know what to write.",
  end_small='Send it to someone who journals.', tag='save  ·  write  ·  share',
  caption=("Gratitude journal prompts for tonight: one page, five minutes 🕯️\n\n"
           "Today I'm grateful for a small thing...\n"
           "Someone who made today easier...\n"
           "A sound, smell or taste I want to remember...\n"
           "Something I handled better than I expected...\n"
           "Something I'm looking forward to this week...\n"
           "One word for how today felt...\n\n"
           "Save this for the nights you don't know what to write, and send it to someone who journals.\n\n"
           "#journalingprompts #journaling #selfreflection #journalingforbeginners #journal")),
}

def build_carousel(key, c):
    d0 = OUT + key + '/'; os.makedirs(d0, exist_ok=True)
    N = len(c['items']) + 2; files = []; alts = []
    S = [hook_slide(c['top'], c['big'], c['small'], f'1/{N}')]
    alts.append(f"Ivory title page with a brass border: {c['big']}. {c['small']} Keep swiping.".replace('\n', ' '))
    for i, (head, note) in enumerate(c['items']):
        S.append(item_slide(f'{i + 1:02d}', head, note, c['pen'], IV if i % 2 == 0 else SA, f'{i + 2}/{N}'))
        alts.append(f"Journal page {i + 1:02d} in navy serif type: {head} {note} Three ruled lines below, labeled \"{c['pen'][:-1]}\" in handwriting.")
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

REELS = {
 'reelA': dict(
  hook='Blank journal page?', sub='Start with one of these.',
  prompts=["What's taking up the most space in my head right now?",
           "What did I need today that I didn't get?",
           'What went better than I expected this week?',
           'What can I let stay unfinished tonight?'],
  close='Save this for the next blank page.', close_sub='Send it to someone who journals.',
  caption=("Journaling prompts for when you open the page and nothing comes 🤍\n\n"
           "What's taking up the most space in my head right now?\n"
           "What did I need today that I didn't get?\n"
           "What went better than I expected this week?\n"
           "What can I let stay unfinished tonight?\n\n"
           "Save this for the next blank page.\n\n"
           "#journalingprompts #journaling #journalingforbeginners #selfreflection #journal")),
 'reelB': dict(
  hook='Before you write a single 2027 goal,', sub='journal these first.',
  prompts=['What actually worked for me in 2026?',
           "What did I want this year that I don't want anymore?",
           'Where did my time really go?',
           'What would make 2027 feel lighter, not just bigger?'],
  close="Save this for New Year's Eve.", close_sub='Send it to your goal-setting friend.',
  caption=("New Year journaling prompts to answer before you set a single 2027 goal ✨\n\n"
           "What actually worked for me in 2026?\n"
           "What did I want this year that I don't want anymore?\n"
           "Where did my time really go?\n"
           "What would make 2027 feel lighter, not just bigger?\n\n"
           "Save this for New Year's Eve, and send it to your goal-setting friend.\n\n"
           "#journalingprompts #journaling #reflectionquestions #selfreflection #newyearresolutions")),
}

THREADS = {
 'thrA': "Morning pages or bedtime journaling? Tell me which one actually stuck for you, and why.",
 'thrB': ("Writing something down doesn't have to fix it. Sometimes it just moves it out of your head "
          "and onto the page, and that's enough for one night."),
 'thrC': ("3 journal prompts for a slow Saturday:\n"
          "1. What did I do this week that I'm quietly proud of?\n"
          "2. What am I putting off, and what's the smallest first step?\n"
          "3. What would real rest look like this weekend?\n#journaling"),
 'thrD': "Before bed, write down one thing that went right today. Just one. Small is fine.",
 'thrE': ("Less than a week until Christmas. Before it gets loud, write down what you want to remember "
          "about this December. Not the to-do list. The moments."),
}

# slot order for New York day 19 Dec; times are IST (Buffer account timezone)
SLOTS = [
 ('2026-12-19T19:00:00+05:30', 'carA', 'instagram'), ('2026-12-19T19:30:00+05:30', 'thrA', 'threads'),
 ('2026-12-19T22:30:00+05:30', 'reelA', 'instagram'), ('2026-12-19T23:30:00+05:30', 'thrB', 'threads'),
 ('2026-12-20T02:00:00+05:30', 'carB', 'instagram'), ('2026-12-20T03:00:00+05:30', 'thrC', 'threads'),
 ('2026-12-20T04:00:00+05:30', 'reelB', 'instagram'), ('2026-12-20T05:30:00+05:30', 'carC', 'instagram'),
 ('2026-12-20T07:00:00+05:30', 'thrD', 'threads'), ('2026-12-20T08:30:00+05:30', 'thrE', 'threads'),
]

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
