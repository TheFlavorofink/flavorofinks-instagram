"""python3 scenes.py 1-90   Paints each day's pictures from scenes.txt into ART/NNN_K.jpg (K = 0 main, 1-2 other people, 3-7 still lifes; _i = pen lines only, for the Reels)."""
import os, sys
from multiprocessing import Pool
import cv2, numpy as np
import person, paint
from paint import Scene, prop, W, H
ART = os.environ.get('ART', '/tmp/work/hu/art'); HERE = os.path.dirname(os.path.abspath(__file__)); BUST = 'BlazerBlackTee ButtonShirt Dress ArmsCrossed Coffee Device DotJacket Explaining PocketShirt PoloSweater ShirtCoat StripedShirt Sweater SweaterDots Whatever Shirt SportyShirt PointingUp Turtleneck'.split()
FLOOR = 'ClosedLegWB ClosedLegBW HandsBackWB MediumWB OneLegUpWB OneLegUpBW'.split()
# height of each prop when it stands next to somebody, and where it hangs (w = on the wall, s = sky, f = floor)
BIG = dict(window=('w', 560), nightwindow=('w', 560), mirror=('w', 430), clock=('w', 270), calendar=('w', 330), shelf=('w', 330), firework=('s', 420), sun=('s', 330), moon=('s', 300), cloud=('s', 300), bird=('s', 210), hearts=('s', 300), bubbles=('s', 330), speech=('s', 300), photo=('w', 330), blanks=('w', 330), house=('f', 560), door=('f', 900), tree=('f', 900), stairs=('f', 640), path=('f', 600), street=('f', 860),
           bus=('f', 520), chair=('f', 620), lamp=('f', 520), plant=('f', 520), flowers=('f', 520), oneflower=('f', 600), sprig=('f', 640), table=('f', 420), suitcase=('f', 330), dishes=('f', 330), candle=('f', 380), radio=('f', 330), laptop=('f', 260), cradle=('f', 380), armchair=('f', 600), bed=('f', 420), bench=('f', 460), tyre=('f', 330), flag=('f', 720), coat=('w', 480), dress=('w', 480), letter=('f', 280), coins=('f', 260), yarn=('f', 300), pot=('f', 360), bowl=('f', 290))

def load():
    D = {}
    for l in open(HERE + '/scenes.txt'):
        if l[0] == '#' or not l.strip(): continue
        n, cols, cast, *sc, still = l.strip().split('|'); C = {}
        for x in cast.split(';'): k, _, v = x.partition('='); q = v.split(','); C[k] = (q[0], *map(int, q[1:4]), q[4:])
        assert len(sc) == 3, n
        D[int(n)] = dict(cols=cols.split(), cast=C, scenes=[s.strip() for s in sc], still=still.split())
    return D

def figure(d, tok):
    flip = tok.endswith('<'); tok = tok.rstrip('<'); k, *r = tok.split(':')
    if k == 'doodle': c = d['cast']['A']; return person.person(tok, c[1], c[2], c[3], flip), 'doodle', r[0], False
    c = d['cast'][k]; kid = 'kid' in c[4]; spec = '/'.join([c[0], r[0], r[1]] + c[4])
    return person.person(spec, c[1], c[2], c[3], flip), 'bust' if r[1] in BUST else 'floor' if r[1] in FLOOR else 'seat' if r[1] == 'CrossedLegs' else 'wide' if r[1] in ('Bike', 'WheelChair') else 'stand', r[1], kid

HT = dict(bust=1000, stand=1230, floor=960, seat=1080, wide=1120)
def paint_scene(d, text, seed, cols):
    s = Scene(seed); toks = text.split(); P = [figure(d, t) for t in toks if t[0] != '@']; O = [t[1:] for t in toks if t[0] == '@']; r = np.random.default_rng(seed); m = len(P)
    s.wash(cols[0], 750 + r.integers(-50, 50), 620, 640, 470, .85, .15)
    if len(cols) > 1: q = seed // 10 + seed % 10; s.wash(cols[1], (240, 1260, 1230, 270)[q % 4], (990, 960, 420, 400)[q % 4], 220, 180, .6, .16, 2)
    base = 1262; anyb = any(p[1] == 'bust' for p in P)
    if P[0][1] == 'doodle': f = P[0][0]; z = min(1340 / f['a'].shape[1], 1130 / f['a'].shape[0]); s.put(f, 750, 1240, z=z); s.splat('navy', 180, 200); return s
    if not anyb and P[0][1] != 'wide': s.ground(base - 26)
    xs = {1: [750] if not O else [530], 2: [400, 1100], 3: [290, 760, 1220]}[m]; full = all(p[1] in ('stand', 'floor', 'seat') for p in P)
    if m == 2 and full: xs = [400, 1010] if O else [480, 1020]
    # objects behind the people
    slots = {1: [1190, 1230], 2: [740, 130], 3: [1000, 130]}[m]
    for j, o in enumerate(O[:2]):
        kind, h = BIG.get(o, ('f', 300)); f = prop(o); h *= 1.35 if m == 1 and len(O) == 1 and kind == 'f' and h < 400 else 1; w_ = f['a'].shape[1] * h / f['a'].shape[0]
        if w_ > 560: h *= 560 / w_
        if m == 1: x, b = (1180 - j * 60, 60 + h + (420 if j and BIG.get(O[0], ('f',))[0] in 'ws' else 0)) if kind in 'ws' else (1180 + (60 if j else 0), base)
        elif kind in 'ws': x, b = 740, 40 + h * (.8 if anyb else 1); h *= .8 if anyb else 1
        else: x, b = (735 if full else 750), base; h *= .8 if full else .7
        if m == 1 and kind == 'f' and len(O) == 2 and all(BIG.get(q, ('f',))[0] == 'f' for q in O): x = (1010, 1290)[j]; h *= .8
        if m == 2 and anyb and kind == 'f': front = (f, x, h); s.front = front; continue
        s.put(f, x, b, h=h)
    order = sorted(range(m), key=lambda i: P[i][3])
    for i in order:
        f, kind, body, kid = P[i]; h = HT[kind] * (.93 if m > 1 and kind == 'bust' else .97 if m > 1 else 1) * (1.06 if kind == 'bust' and m == 1 else 1); b = H + 4 if kind == 'bust' else base
        if m == 3: h *= .93
        if kid: h *= .80
        fh, fw = f['a'].shape; lim = 900 if m == 1 else 730 if m == 2 else 480
        if kind == 'wide': lim = 1300 if not O else 1000; xs = [750]
        if fw * h / fh > lim: h = lim * fh / fw
        if kind == 'seat': sx = xs[i] + (1 if toks[i].endswith('<') else -1) * h * .10; s.put(prop('stool'), sx, base, h=h * .43)
        s.put(f, xs[i], b, h=h)
    if getattr(s, 'front', None): s.put(s.front[0], 750, H - 8, h=s.front[2])
    s.splat('navy' if cols[0] not in ('navy',) else 'rose', (180, 1320)[(seed // 2) % 2] if not O else 170, 150); return s

def still(name, second, seed, cols):
    s = Scene(seed); f = prop(name); h, w = f['a'].shape; s.wash(cols[seed % len(cols)], 750, 690, 520, 400, .8, .16); z = min(900 / w, 940 / h); s.put(f, 730, 690 + h * z / 2, z=z)
    s.splat('rose' if seed % 2 else 'navy', 1240, 260); s.splat('gold', 260, 1040, 6); return s

POSES = 'Explaining StripedShirt ButtonShirt PocketShirt ShirtCoat PointingUp PoloSweater Whatever Device DotJacket'.split()
def extra(d, n, k, obj):
    """Somebody from the day's cast next to one of its objects."""
    used = ' '.join(d['scenes']); free = [b for b in POSES if b not in used]; who = sorted(d['cast'])[(k // 2) % len(d['cast'])]; sad = any(f in used for f in ('Contempt', 'Solemn', 'Tired', 'Concerned'))
    body = free[(n + k) % len(free)]; f = (('Calm', 'Contempt') if sad else ('Smile', 'Cute', 'Calm'))[(n + k // 2) % (2 if sad else 3)]; return f'{who}:{f}:{body} @{obj}'

def save(s, n, k):
    a, b = s.image(), s.image(False); cv2.imwrite(f'{ART}/{n:03d}_{k}.jpg', a[..., ::-1], [1, 94]); cv2.imwrite(f'{ART}/{n:03d}_{k}_i.jpg', b[..., ::-1], [1, 90])

def flowers(d, seed, cols):
    """Day 61: the pick-a-flower game, four numbered flowers around one person."""
    from PIL import Image, ImageDraw, ImageFont
    s = Scene(seed); s.wash(cols[0], 750, 640, 660, 470, .85, .15); f = figure(d, 'A:Smile:Explaining')[0]; s.put(f, 750, H + 4, h=860); im = Image.new('L', (W, H), 0); q = ImageDraw.Draw(im)
    fo = ImageFont.truetype(HERE + '/../../artist-look/fonts/reenie-beanie.ttf', 170)
    for k, (x, b) in enumerate(((150, 700), (180, 1210), (1340, 700), (1310, 1210)), 1): s.put(prop(f'fl{k}'), x, b, h=430); q.text((x + (110 if x < 750 else -170), b - 170), str(k), font=fo, fill=255, stroke_width=3, stroke_fill=255)
    s.I = np.maximum(s.I, np.asarray(im) / 255.); return s

def job(n):
    d = load()[n]; L = d['cols']
    for k, t in enumerate(d['scenes']): save(flowers(d, 610, L) if (n, k) == (61, 0) else paint_scene(d, t, n * 10 + k, L if k != 1 else L[::-1]), n, k)
    for k, t in enumerate(d['still'][:5]): save(paint_scene(d, extra(d, n, k, t), n * 10 + k + 3, L[::(-1)**k]) if k in (1, 3) else still(t, None, n * 10 + k + 3, L), n, k + 3)
    return n

def check():
    D = load(); assert sorted(D) == list(range(1, 91)), set(range(1, 91)) - set(D); import json; P = json.load(open(paint.PROPS + '/props.json')); ls = os.listdir(person.RAW); bad = []
    for n, d in D.items():
        for o in d['still'] + [t[1:] for s in d['scenes'] for t in s.split() if t[0] == '@']:
            if o not in P: bad.append((n, o))
        for c in d['cast'].values():
            if f'hair_{c[0]}.png' not in ls: bad.append((n, c[0]))
        for s in d['scenes']:
            for t in s.split():
                if t[0] == '@': continue
                q = t.rstrip('<').split(':')
                if q[0] == 'doodle': bad += [(n, t)] if q[1] not in person.DO else []
                elif f'face_{q[1]}.png' not in ls or q[2] not in person.B or q[0] not in d['cast']: bad.append((n, t))
    return bad

if __name__ == '__main__':
    os.makedirs(ART, exist_ok=True); print('problems:', check()); ns = []
    for x in sys.argv[1].split(','): p, _, q = x.partition('-'); ns += range(int(p), int(q or p) + 1)
    with Pool(4) as p:
        for n in p.imap_unordered(job, ns): print(n, end=' ', flush=True)
