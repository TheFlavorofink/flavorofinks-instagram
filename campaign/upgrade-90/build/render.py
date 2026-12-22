"""python3 render.py 1-15 [preview]  -> out/<day folder>/Carousel/*.png  (preview = half-size contact sheet only)"""
import json, os, sys, subprocess
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import content, slides, art
from PIL import Image
OUT = os.environ.get('OUT', '/tmp/out90')
picks = {}
for f, base in (('pick.json', 0), ('pick2.json', 400), ('pick3.json', 600)):
    for i, (_, a) in enumerate(json.load(open('/tmp/work/' + f))): picks[base + i] = a

def plan():
    P = {}
    for l in open(HERE + '/plan.txt'):
        if l.startswith('#') or not l.strip(): continue
        q = [x.strip() for x in l.strip().split('|')]
        P[int(q[0])] = dict(art=int(q[1]), kind=q[2], tpl=q[3], pal=q[4], pos=[int(x) for x in q[5].split(',')], trim=[int(x) for x in q[6].split(',')] if q[6] else [3, 3, 3, 3], seq=q[7].split(','))
    return P

def code(s): return ''.join(w.capitalize() for w in s.replace("'", '').replace('&', ' ').replace('-', ' ').split())

def folder(d):
    wk = (d['n'] - 1) // 7 + 1
    return f"{d['date']:%Y-%m}/Week{wk:02d}/TFOI_Day{d['n']:03d}_{d['date']:%Y-%m-%d}_{code(d['cat'])}"

def prepare(n, D, P):
    d, p = D[n], P[n]; d.update(tpl=p['tpl'], pal=p['pal'], seq=p['seq'])
    B = HERE + '/books/'
    d['books'] = [B + f'{x}_cover.jpg' for x in BOOKS.get(n, ('mom', 'dad'))]
    d['pages'] = {k: B + k + '.jpg' for k in ('mom_look', 'dad_look', 'pair', 'mom_cover', 'dad_cover')}
    m = picks[p['art']]; a = dict(key=f"d{n:03d}", id=m['ids'], kind=p['kind'], trim=p['trim'], pos=p['pos'], meta=m, redo=bool(os.environ.get('REDO')))
    os.makedirs(art.OUT, exist_ok=True); a['file'] = art.prep(a); a['size'] = Image.open(a['file']).size
    return d, a
BOOKS = {28: ('mom',), 48: ('dad',)}

def cut(j):
    im = Image.open(j['out']).convert('RGB')
    if j['scale'] == 1:
        for i in range(j['k']): im.crop((1080*i, 0, 1080*i+1080, 1350)).save(f"{j['fo']}/TFOI_Day{j['n']:03d}_{j['cat']}_Carousel_Slide{i+1:02d}.png")
        im = im.resize((im.width*2//5, 540), Image.LANCZOS)
    im.save(f"/tmp/work/prev{j['n']:03d}.jpg", quality=88); os.remove(j['out'])

def job(n):
    D, P = content.load(), plan(); d, a = prepare(n, D, P); h, k = slides.page(d, a)
    fo = f"{OUT}/{folder(d)}/Carousel"; tmp = f"/tmp/work/page{n}.html"; open(tmp, 'w').write(h)
    prev = 'preview' in sys.argv
    if not prev: os.makedirs(fo, exist_ok=True)
    return dict(n=n, k=k, html=tmp, out=f'/tmp/work/strip{n}.png', w=1080*k, h=1350, scale=.4 if prev else 1, fo=fo, cat=code(d['cat']))

if __name__ == '__main__':
    ns = []
    for x in sys.argv[1].split(','):
        a, _, z = x.partition('-'); ns += range(int(a), int(z or a) + 1)
    with Pool(4) as p:
        J = p.map(job, ns); json.dump(dict(jobs=J, fit=slides.FIT), open('/tmp/work/jobs.json', 'w'))
        subprocess.run(['node', HERE + '/shoot.js', '/tmp/work/jobs.json'], check=True)
        p.map(cut, J)
