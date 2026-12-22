"""Pictures and Reels for the 5 extra posts a day, in the same watercolour look as people/.

    python3 make.py art|slides|voice|reels [1-88]     needs people/raster.js, props.py and assets.py to have run once
    python3 make.py media DIR                         DIR/DATE/c2-slide-N.jpg, c3-slide-N.jpg, reel-2.mp4 for the branch post-media

Words: words.json (made by words.py). The people and objects on each slide are chosen here from the words.
"""
import glob, json, os, random, re, shutil, subprocess, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); PEOPLE = HERE + '/../people'; sys.path.insert(0, PEOPLE)
os.environ.setdefault('OUT', '/tmp/work/extra'); os.environ.setdefault('VO', '/tmp/work/vo-extra')
import render, scenes, slides, words
OUT, VO = os.environ['OUT'], os.environ['VO']
W = json.load(open(HERE + '/words.json', encoding='utf-8')); DATES = sorted(W)

PROPS = [('bag|pack', 'bag'), ('candle|lamp', 'candle'), ('window|view|weather', 'window'), ('song|music|playlist|listen', 'cassette'), ('talk|say|tell|ask|conversation|opinion|friend say', 'speech'), ('phone|scroll|screen|text|message', 'phone'), ('photo|picture', 'photo'), ('letter|thank', 'letter'), ('note|list|line', 'note'), ('friend|love|heart|kind|proud', 'hearts'),
         ('sleep|bed|night|evening|rest', 'moon'), ('morning|sun|light|day outside|energy', 'sun'), ('walk|step|outside|outdoor|route|path', 'path'), ('tree|nature|plant|grow|seed|habit|learn', 'seedling'), ('flower|garden|bloom', 'flowers'), ('time|minute|hour|when|timer|wait', 'clock'),
         ('week|month|date|monday|friday|sunday|year|plan|schedule|daily', 'calendar'), ('book|read|chapter|word', 'book'), ('page|journal|write|entry|entries', 'journal'), ('notebook|pen|draw|sketch|color|title', 'notebook'), ('meal|food|cook|dinner|soup|table', 'bowl'), ('coffee|tea|drink|cup|mug', 'mug'), ('home|house|space|room|desk|corner', 'house'),
         ('work|email|job|project|task|goal', 'laptop'), ('money|spend|cost', 'coins'), ('worry|worries|fear|heavy|drain|hard|sad|feeling|mood|weather', 'cloud'), ('person|people|who|myself|me|self', 'mirror'), ('win|celebrat|best|fun|joy|laugh|play', 'firework'), ('leave|start|starting|begin|try|open|new|yes', 'door'), ('memory|remember|moment|surprise', 'frames'), ('big|small|tiny|one', 'jar')]
SPARE = 'candle mug lamp plant notebook window oneflower teapot journal slips sprig bubbles books bag bench radio album bird key'.split()
HAIR = {'a': 'Bun Long LongBangs BunFancy MediumLong Medium Afro CornRows Hijab LongCurly MediumBangsFilled BantuKnots Buns Twists MediumStraight BunCurly TwistsVolumed LongAfro MediumBangs GrayMedium GrayBun'.split(), 'b': 'ShortCurly ShortVolumed ShavedSides ShortMessy ShortWavy FlatTop GrayShort Turban Short Pomp'.split()}
SIT, STAND = 'ClosedLegWB OneLegUpWB ClosedLegBW MediumWB OneLegUpBW CrossedLegs'.split(), 'RestingWB PolkaDots EasingWB CrossedArmsWB ShirtPantsWB WalkingWB BlazerPantsWB'.split()
BUSTS = 'Coffee Explaining PointingUp ButtonShirt PoloSweater StripedShirt SweaterDots Whatever Device DotJacket PocketShirt ShirtCoat BlazerBlackTee Sweater'.split()
WASH = ['blush gold', 'blue sage', 'gold blush', 'sage gold', 'rose blue', 'blue gold', 'blush sage', 'gold sage', 'sand blue', 'sage blush']
SAD = re.compile(r'\b(hard|heavy|worr\w*|anxi\w*|missing|tired|drain\w*|lost|doubt\w*|critic|scared|cry|stress\w*|blues|mistakes?|overwhelm\w*|lonely)\b', re.I); TWO = re.compile(r'\b(friends?|friendship|love|people|connect\w*|relationships?|woman who|women who|thank you)\b', re.I)

def prop(text, used):
    for part in dict.fromkeys((text.split('||')[0], text)):          # the line itself first, then its small second line
        for r, p in PROPS:
            if p not in used and re.search(r'\b(' + r + r')(s|es|d|ed|ing)?\b', part, re.I): used.append(p); return p
    p = next((q for q in random.Random(text).sample(SPARE, len(SPARE)) if q not in used), 'journal'); used.append(p); return p

def who(r, last):
    """Someone who does not look like the people on the posts just before."""
    a = r.choice([x for x in HAIR['a' if r.random() < .72 else 'b'] if x not in last]); last.append(a); del last[:-7]; g = a.startswith('Gray')
    return (a, 2 if g and r.random() < .3 else r.randrange(6), 0 if g else r.randrange(6), r.randrange(8), [])

def everything():
    D, last = {}, []
    for i, date in enumerate(DATES):
        for s, c in ((1000, W[date]['carousels'][0]), (1100, W[date]['carousels'][1]), (1200, W[date]['reel'])):
            n = s + i; r = random.Random(n * 7 + 3); reel = 'lines' in c; T = c['lines'][2:] if reel else [' || '.join(x) for x in c['items']]; head = c['lines'][0] + ' ' + c['lines'][1] if reel else c['hook'] + ' ' + c['sub']
            text = head + ' ' + ' '.join(T); sad = bool(SAD.search(head)); two = bool(TWO.search(head)) and not sad; faces = ['Calm', 'Contempt', 'Solemn'] if sad else ['Smile', 'Calm', 'Cute', 'Smile']
            cast = dict(A=who(r, last)); 
            if two: cast['B'] = who(r, last)
            if re.search(r'\bwom[ae]n\b', head): cast = {k: (r.choice(('Long', 'BunFancy', 'LongCurly', 'MediumStraight')) if k == 'A' else 'Bun', *v[1:]) for k, v in cast.items()}
            used = []; p0 = prop(head, used); f = lambda: r.choice(faces); b = r.sample(BUSTS, 5); full = r.random() < .5
            main = f'A:{f()}:{b[0]} B:{f()}:{b[1]}< @{p0}' if two else f'A:{f()}:{r.choice(SIT + STAND)} @{p0}' if full else f'A:{f()}:{b[0]} @{p0}'
            sc = [main, f'A:{f()}:{r.choice(SIT) if not full else b[2]} @{prop(T[min(3, len(T) - 1)], used)}', f"{'B' if two else 'A'}:{f()}:{b[3]}"]
            order = [3, 4, 5, 1, 7, 6, 8, 9][:len(T)] if not reel else [1, 3, 6, 2] if n % 2 else [4, 5, 6, 2]; still = ['journal', 'mug', 'candle', 'notebook', 'lamp', 'plant', 'books']
            for t, k in zip(T, order):
                if k > 2: still[k - 3] = prop(t, used)
            D[n] = dict(n=n, date=date, cat=re.sub(r' tonight$', '', c['cat']) if not reel else 'journal prompts' if sum(t.endswith('?') for t in T) > 1 else 'a journaling idea', product=False, order=order, count=len(T), endart=2, sc=dict(cols=WASH[(i * 3 + s // 100) % 10].split(), cast=cast, scenes=sc, still=still), src=c,
                        hook=c.get('hook'), sub=c.get('sub'), reel=c.get('lines'))
    return D
D = everything()

def picks(a, sets=(1000, 1100, 1200)): return [s + i - 1 for i in render.days(a) for s in sets]
def paint(n):
    d = D[n]; q, L = d['sc'], d['sc']['cols']; s = d['sc']
    for k, t in enumerate(q['scenes']): scenes.save(scenes.paint_scene(s, t, n * 10 + k, L if k != 1 else L[::-1]), n, k)
    if d['src'].get('kind') == 'F': ks = [3, 5]
    elif d['reel']: ks = [4, 3, 6] if n % 2 else [4, 5, 6]
    else: ks = [k for k in d['order'] if k > 2]
    for k in ks:
        p = q['still'][k - 3]; scenes.save(scenes.paint_scene(s, scenes.extra(s, n, k - 3, p), n * 10 + k, L[::(-1) ** k]) if k in (4, 6, 8) else scenes.still(p, None, n * 10 + k, L), n, k)

def rule(w=760): return f"<div style='width:{w}px;height:0;border-bottom:4px dotted rgba(24,34,58,.55);margin-top:62px'></div>"
def fillin(d, i, n, two, k):
    a, b = slides.accents(d); x = ''
    for j, (t, nudge) in enumerate(two):
        x += slides.H1(t.rstrip(':') + ('' if t.endswith(('?', '.')) else ' ...'), 76, 'margin-top:54px' if j else '') + slides.BD('' if nudge in ('Write it.', 'Write it down.', 'Fill it in.') else nudge, 58, 'margin-top:8px') + rule() + (rule() if len(two) == 1 or k is None else '')
    return slides.slide(slides.col(slides.fit(x, 1130 if k is None else 780) + (slides.art(d['n'], k, 'margin-top:26px') if k is not None else ''), 80, 1250), i, n)
def whole(d, i, n, items):
    a, _ = slides.accents(d)
    rows = ''.join(f"<div style='width:900px;text-align:left;margin-top:20px'>{slides.BD(t.rstrip(':') + ('' if t.endswith(('?', '.')) else ' ...'), 62)}<div style='height:62px;border-bottom:4px dotted rgba(24,34,58,.55)'></div></div>" for t, _ in items)
    return slides.slide(slides.col(slides.fit(slides.BD('the whole page', 54) + slides.H1(d['hook'], 66) + slides.line(a) + rows, 1140), 60, 1250), i, n)

def page(n):
    d = D[n]; c = d['src']; T = c['items']; F = c['kind'] == 'F'; pairs = [T[i:i + 2] for i in range(0, len(T), 2)]; m = (len(pairs) + 3) if F else len(T) + 2
    out = [slides.cover(d, m)]
    if F: out += [fillin(d, i, m, p, (3, None, 5, None)[i - 1]) for i, p in enumerate(pairs, 1)] + [whole(d, m - 2, m, T)]
    else: out += [slides.inner(d, i, m, 'P', [t, b if b not in ('Write it.', 'Write it down.') else ''], i, k) for i, ((t, b), k) in enumerate(zip(T, d['order']), 1)]
    out.append(slides.inner(d, m - 1, m, 'C', list(c['end']), 0, 2)); assert len(out) == m
    return f"<!doctype html><meta charset='utf-8'><style>{slides.CSS}</style><div id='strip'>{''.join(out)}</div>", m

def html(n):
    h, m = page(n); f = f'{OUT}/tmp/page{n}.html'; open(f, 'w').write(h); return dict(n=n, k=m, html=f, out=f'{OUT}/tmp/strip{n}.png', w=1080 * m, h=1350, scale=1)
def cut(j):
    from PIL import Image
    im = Image.open(j['out']).convert('RGB'); n = j['n']; o = f"{OUT}/media/{D[n]['date']}"; os.makedirs(o, exist_ok=True)
    for i in range(j['k']): im.crop((1080 * i, 0, 1080 * i + 1080, 1350)).save(f"{o}/c{2 if n < 1100 else 3}-slide-{i + 1}.jpg", quality=88)
    im.resize((im.width * 3 // 10, 405), Image.LANCZOS).save(f'{OUT}/tmp/prev{n}.jpg', quality=85); os.remove(j['out'])

def voice(ns):
    import kokoro_onnx, soundfile
    K = kokoro_onnx.Kokoro('/tmp/kok/kokoro-v1.0.onnx', '/tmp/kok/voices-v1.0.bin')
    for n in ns:
        for i, l in enumerate(D[n]['reel']):
            f = f'{VO}/{n:03d}_{i}.wav'
            if not os.path.exists(f): a, sr = K.create(l.replace('...', ',').strip(' ,') + ('' if l[-1] in '.?!' else '.'), voice='af_heart', speed=1.0, lang='en-us'); soundfile.write(f, a, sr, subtype='PCM_16')

def reel(n):
    import reel as R
    R.render.day = lambda n: dict(D[n]); R.scenes.load = lambda: {k: v['sc'] for k, v in D.items()}; R.render.folder = lambda d: f"reels/{d['date']}"
    if not hasattr(R, 'real'):
        R.real = subprocess.Popen; R.subprocess = type('S', (), dict(PIPE=subprocess.PIPE, Popen=staticmethod(lambda a, **k: R.real(['23' if x == '20' else x for x in a], **k))))
    r = R.build(n); o = f"{OUT}/media/{D[n]['date']}"; os.makedirs(o, exist_ok=True); shutil.move(glob.glob(f"{OUT}/reels/{D[n]['date']}/Reel/*.mp4")[0], o + '/reel-2.mp4'); return r

def media(to):
    """Copies the pictures and Reels to TO (a checkout of the branch post-media) and writes the new lines of each times.txt."""
    import wave
    for i, date in enumerate(DATES):
        for f in glob.glob(f'{OUT}/media/{date}/*'): shutil.copy(f, f'{to}/{date}/')
        with wave.open(f'{VO}/{1200 + i}_0.wav') as w: first = w.getnframes() / w.getframerate()
        t = f'{words.DAYS}/{date}/times.txt'; T = dict(l.split(': ', 1) for l in open(t).read().strip().splitlines())
        T.update(words.TIMES, **{'threads': words.THREADS, 'reel 2 cover second': f'{first - .03:.2f}'})
        open(t, 'w').write(''.join(f'{k}: {v}\n' for k, v in T.items()))

if __name__ == '__main__':
    if sys.argv[1] == 'media': media(sys.argv[2]); sys.exit()
    what, a = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '1-88'
    for x in (OUT + '/tmp', VO, scenes.ART): os.makedirs(x, exist_ok=True)
    with Pool(4) as p:
        if what == 'art':
            for _ in p.imap_unordered(paint, picks(a)): pass
        elif what == 'slides':
            J = p.map(html, picks(a, (1000, 1100))); f = f'{OUT}/tmp/jobs-{a}.json'; json.dump(dict(jobs=J, fit=slides.FIT), open(f, 'w')); subprocess.run(['node', slides.BUILD + '/shoot.js', f], check=True); p.map(cut, J)
        elif what == 'voice': voice(picks(a, (1200,)))
        elif what == 'reels':
            for r in p.imap_unordered(reel, picks(a, (1200,))): print(*r, flush=True)
