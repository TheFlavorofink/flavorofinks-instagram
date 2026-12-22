"""python3 package.py MUSEUM_OUT   Copies every day's text files from the museum version and rewrites the lines about the pictures."""
import glob, os, re, shutil, sys
import render, scenes
OLD, OUT = sys.argv[1], render.OUT
DO = {'Coffee': 'holding a mug', 'Device': 'reading a phone', 'CrossedLegs': 'sitting on a stool', 'Whatever': 'shrugging', 'PointingUp': 'raising a finger', 'Explaining': 'with a hand on the chest', 'ArmsCrossed': 'with folded arms', 'CrossedArmsWB': 'standing with folded arms', 'PocketShirt': 'with hands on hips',
      'WalkingWB': 'walking', 'WalkingBW': 'walking', 'WheelChair': 'in a wheelchair', 'DotJacket': 'pointing', 'HandsBackWB': 'sitting on the floor', 'MediumWB': 'crouching', 'OneLegUpWB': 'sitting on the floor', 'OneLegUpBW': 'sitting on the floor', 'ClosedLegWB': 'sitting on the floor', 'ClosedLegBW': 'sitting on the floor'}
DOOD = dict(SittingReading='somebody reading on a chair beside a pile of books', Laying='somebody lying down with a phone', Reading='somebody hidden behind an open book', Meditating='somebody meditating', ReadingSide='somebody reading beside a plant', Dancing='somebody dancing with headphones')
NAME = dict(nightwindow='a window at night', slips='folded slips of paper', blanks='a page with blanks', bubbles='speech bubbles', speech='a speech bubble', books='a pile of books', flowers='flowers', hearts='hearts', shoes='shoes', coins='coins', dishes='dishes', stairs='stairs', tools='tools', street='a street sign', oneflower='a flower', yarn='yarn and needles', sprig='a leafy branch', bread='bread', journal='an open journal', album='a photo album', firework='a firework', tyre='a tyre', armchair='an armchair')
def thing(o): return NAME.get(o) or ('an ' if o[0] in 'aeiou' else 'a ') + o
def join(x): return x[0] if len(x) == 1 else ', '.join(x[:-1]) + ' and ' + x[-1]
def scene(d, k):
    who, obj = [], []
    for t in d['scenes'][k].split():
        if t[0] == '@': obj.append(thing(t[1:])); continue
        a, *r = t.rstrip('<').split(':')
        if a == 'doodle': who.append(DOOD[r[0]]); continue
        c = d['cast'][a]; p = 'a child' if 'kid' in c[4] else 'an older person' if c[0].startswith('Gray') else 'a person'; who.append(p + (' ' + DO[r[1]] if r[1] in DO else ''))
    if who == ['a person'] * 2: who = ['two people']
    return ', next to '.join(who) + (', with ' + join(obj) if obj else '')
D = scenes.load()
for n in range(1, 91):
    d = render.day(n); s = D[n]; b = f'{OUT}/{render.folder(d)}'; o = f'{OLD}/{render.folder(d)}'; nm = f'TFOI_Day{n:03d}'; R = lambda x: open(f'{o}/{nm}_{x}.md', encoding='utf8').read()
    def W(x, t): open(f'{b}/{nm}_{x}.md', 'w', encoding='utf8').write(t); assert not re.search('museum|painting|artwork', t, re.I) or x in ('Threads', 'Checklist'), (n, x, re.search('.*(museum|painting|artwork).*', t, re.I)[0])
    shutil.copyfile(f'{o}/{nm}_Caption.txt', f'{b}/{nm}_Caption.txt'); shutil.copyfile(f'{o}/{nm}_Threads.md', f'{b}/{nm}_Threads.md')
    pic = scene(s, 0); cover = f'1. Cover: "{d["hook"]}" ' + (f"beside the journal cover{'s' if len(d['books']) > 1 else ''} on a watercolour wash" if d['product'] else 'above four numbered flowers around one drawn person' if n == 61 else f'with a watercolour drawing of {pic}')
    W('Caption', re.sub(r'(?m)^1\. Cover: .*$', lambda m: cover, R('Caption')))
    t = R('Story').replace('the hook on the painting', 'the hook with the watercolour drawing').replace('- Colours and art: same painting and paper as the carousel', '- Colours and art: same drawn people and paper as the carousel'); W('Story', t)
    ks = (0, 4, 1, 3, 6, 2) if n % 2 else (0, 1, 4, 5, 6, 2); still = lambda k: 'close view of ' + thing(s['still'][k - 3])
    P = [('drawing of ' + scene(s, k)) if k < 3 else ('drawing of a person with ' + thing(s['still'][k - 3])) if k in (4, 6) else still(k) for k in ks]
    if d['product']: P[0] = 'photo of the journal cover' + ('s' if len(d['books']) > 1 else ''); P[3] = 'photo of the open journal' if n in (28, 48) else 'photo of both journals'
    t = re.sub(r'(?m)^- Visual style: .*$', '- Visual style: pen drawings of people that fill with watercolour while the voice speaks', R('Reel'))
    def row(m):
        i = row.i; row.i += 1; return f'{m[1]}| {P[i]} |'
    row.i = 0; t = re.sub(r'(?m)^(\| [\d.]+s )\| [^|]+ \|', row, t); assert row.i == 6, n
    W('Reel', t.replace('words appear with the voice', 'colour flows into the drawing, words appear with the voice'))
    W('Checklist', re.sub(r'(?m)^- \[x\] Art is public domain.*$', '- [x] The people are drawings, not photos and not real persons. Line drawings are public domain (CC0), voice and music are free to use', R('Checklist')).replace('There are no audience results yet.', 'There are no audience results yet. The visual design score was given to the museum version. The other scores are about the text, which did not change.'))
for x in ('Content-Calendar',): shutil.copytree(f'{OLD}/{x}', f'{OUT}/{x}', dirs_exist_ok=True)
for f in ('README.md', 'LICENCES.md'): shutil.copyfile(f'{render.slides.HERE}/{f}', f'{OUT}/{f}')
