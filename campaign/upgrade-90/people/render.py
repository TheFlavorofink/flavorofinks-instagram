"""python3 render.py 1-90 [preview]   -> OUT/<day folder>/Carousel/*.png"""
import json, os, subprocess, sys
from multiprocessing import Pool
os.environ.setdefault('OUT', '/tmp/out90h')
import slides
from slides import BUILD
_s = slides.importlib.util.spec_from_file_location('content', BUILD + '/content.py'); content = slides.importlib.util.module_from_spec(_s); _s.loader.exec_module(content)
from PIL import Image
OUT = os.environ['OUT']; TMP = '/tmp/work/hu/tmp'; os.makedirs(TMP, exist_ok=True)
BOOKS = {28: ('mom',), 48: ('dad',)}; PRODUCT = (13, 28, 32, 48, 64, 78, 83)
def code(s): return ''.join(w.capitalize() for w in s.replace("'", '').replace('&', ' ').replace('-', ' ').split())
def folder(d): return f"{d['date']:%Y-%m}/Week{(d['n'] - 1) // 7 + 1:02d}/TFOI_Day{d['n']:03d}_{d['date']:%Y-%m-%d}_{code(d['cat'])}"
def day(n):
    d = content.load()[n]; B = BUILD + '/books/'; d['product'] = n in (28, 48, 64, 83); d['books'] = [f'{B}{x}_cover.jpg' for x in BOOKS.get(n, ('mom', 'dad'))]
    d['pages'] = {k: B + k + '.jpg' for k in ('mom_look', 'dad_look', 'pair', 'mom_cover', 'dad_cover')}; return d
def days(a):
    o = []
    for x in a.split(','): p, _, q = x.partition('-'); o += range(int(p), int(q or p) + 1)
    return o
PREV = 'preview' in sys.argv
def job(n):
    d = day(n); h, k = slides.page(d); f = f'{TMP}/page{n}.html'; open(f, 'w').write(h); fo = f'{OUT}/{folder(d)}/Carousel'
    if not PREV: os.makedirs(fo, exist_ok=True)
    return dict(n=n, k=k, html=f, out=f'{TMP}/strip{n}.png', w=1080*k, h=1350, scale=.3 if PREV else 1, fo=fo, cat=code(d['cat']))
def cut(j):
    im = Image.open(j['out']).convert('RGB')
    if j['scale'] == 1:
        for i in range(j['k']): im.crop((1080*i, 0, 1080*i+1080, 1350)).save(f"{j['fo']}/TFOI_Day{j['n']:03d}_{j['cat']}_Carousel_Slide{i+1:02d}.png")
        im = im.resize((im.width*2//5, 540), Image.LANCZOS)
    im.save(f"{TMP}/prev{j['n']:03d}.jpg", quality=88); os.remove(j['out'])
if __name__ == '__main__':
    with Pool(4) as p:
        J = p.map(job, days(sys.argv[1])); json.dump(dict(jobs=J, fit=slides.FIT), open(TMP + '/jobs.json', 'w')); subprocess.run(['node', BUILD + '/shoot.js', TMP + '/jobs.json'], check=True); p.map(cut, J)
