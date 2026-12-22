"""python3 stories.py 1-90 [preview]   Three 1080x1920 Story frames and one Reel cover per day, in the watercolour look.
Every Story works without a sticker (people can reply), and has room to place the matching Instagram sticker on top."""
import json, os, subprocess, sys
from multiprocessing import Pool
from PIL import Image
import render, slides, scenes
from slides import H1, BD, line, fit, art, img, url, esc, AS, INK, accents
W, H, OUT = 1080, 1920, render.OUT
CSS = slides.CSS + f".s{{height:{H}px;background:url('{url(AS + '/paper1920.jpg')}')}} .navy{{background:url('{url(AS + '/navy1920.jpg')}')}}"
def frame(x, k, navy=False):
    c = '#FBF6EA' if navy else INK
    return f"<div class='s{' navy' if navy else ''}'>{x}{slides.wave(1, k, y=1566, col=c)}<div class='abs b' style='left:70px;top:1592px;font-size:60px;color:{c}'>the flavor of inks</div></div>"
def col(x, top, h, st=''): return slides.col(x, top, h, st)
def books(d, w):
    n = len(d['books']); w = w if n == 2 else int(w * 1.15)
    return "<div style='flex:1;display:flex;align-items:center;justify-content:center'>" + ''.join(f"<img src='{url(f)}' style='width:{w}px;height:{int(w*1.5)}px;object-fit:cover;border-radius:3px 7px 7px 3px;box-shadow:0 18px 34px rgba(24,34,58,.34);transform:rotate({(-3, 3)[i % 2]}deg);margin:0 26px'>" for i, f in enumerate(d['books'])) + '</div>'
def opener(d, k):
    a, _ = accents(d); t = fit(BD(d['cat'].lower(), 64, 'margin-bottom:6px') + H1(d['hook'], 104) + line(a) + BD(d['sub'], 74), 720)
    if d['product']: return frame(f"<div class='abs' style='left:60px;top:960px'>{img(f'half_{a}.jpg', 'width:960px;height:560px')}</div>" + col(t + books(d, 330), 262, 1560), k)
    return frame(col(t + art(d['n'], 0, 'margin-top:20px'), 262, 1566), k)
def ask(d):
    p = d['story']; t = p[0]; a, b = accents(d); q, extra = (p[2], p[3]) if t == 'question' else (p[1], p[2])
    kick = p[1].lower() if t == 'question' else {'poll': 'this or that', 'quiz': 'choose one', 'slider': 'how much?'}[t]
    x = fit(BD(kick, 66, 'margin-bottom:6px') + H1(q, 94), 440)
    if t in ('poll', 'quiz'):
        o = [s.strip() for s in extra.split(' / ')]; m = len(o); h = 210 if m == 2 else 148 if m == 3 else 118; cs = [c for c in ('blush', 'sand', 'sage', 'gold') ][:m] if m > 2 else ['blush', 'navy']
        for s, c in zip(o, cs): x += f"<div style='position:relative;width:940px;height:{h}px;margin-top:{26 if m == 2 else 16 if m == 3 else 12}px;flex:none' class='{'ivory' if c == 'navy' else ''}'>{img(f'box_{c}.jpg', f'position:absolute;inset:0;width:940px;height:{h}px')}<div class='b' style='position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;font-size:{78 if m < 4 else 68}px;padding:0 60px'>{esc(s)}</div></div>"
    elif t == 'question':
        ln = ''.join(f"<div class='abs' style='left:50px;right:50px;top:{112+k*100}px;height:3px;background:rgba(112,134,160,.4)'></div>" for k in range(4)); ex = '' if len(extra) > 60 else f"<div class='b' style='position:absolute;left:58px;right:50px;top:16px;font-size:88px;line-height:100px;text-align:left;text-wrap:wrap'>{esc(extra)}</div>"
        x += f"<div style='position:relative;flex:none;margin-top:34px;width:900px;height:450px;background:#FFFDF7;border:4px solid {INK};border-radius:10px 14px 8px 16px;transform:rotate(-1deg)'>{ln}{ex}</div>"
    else:
        x += f"<div style='position:relative;flex:none;width:940px;height:300px;margin-top:40px'>{img('box_sand.jpg', 'position:absolute;inset:0;width:940px;height:300px')}<div style='position:absolute;left:90px;right:90px;top:180px;height:12px;border-radius:6px;background:{INK}'></div><div style='position:absolute;left:430px;top:146px;width:80px;height:80px;border-radius:50%;background:#D9A05A;border:5px solid {INK}'></div><div class='b' style='position:absolute;left:90px;top:66px;font-size:66px'>a little</div><div class='b' style='position:absolute;right:90px;top:66px;font-size:66px'>a lot</div></div>"
    small = art(d['n'], 2, 'margin-top:14px')
    return frame(col(x + f"<div class='b' style='font-size:66px;margin-top:26px;flex:none'>reply with your answer</div>" + small, 262, 1566), 1)
def close(d):
    p = d['story']; fol, end = ((None, p[4]) if p[0] == 'question' else (p[3], p[4])); a, _ = accents(d)
    if not fol: fol, end = end, next(q[0] for k, q in d['slides'] if k == 'C')
    cta = 'tap the link in our bio' if d['product'] or d['n'] in render.PRODUCT else 'read the full post on our page'
    return frame(col(fit(H1(fol, 104) + line(a) + BD(end, 74) + BD(cta, 64, 'margin-top:22px;color:#9A4F48;-webkit-text-stroke-color:#9A4F48'), 720) + art(d['n'], 1, 'margin-top:20px'), 270, 1566), 2)
def job(n):
    d = render.day(n); d['sc'] = scenes.load()[n]; h = opener(d, 0) + ask(d) + close(d) + opener(d, 0); f = f'{render.TMP}/st{n}.html'
    open(f, 'w').write(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style><div id='strip'>{h}</div>"); prev = 'preview' in sys.argv
    return dict(n=n, html=f, out=f'{render.TMP}/sstrip{n}.png', w=W*4, h=H, scale=.3 if prev else 1, base=f"{OUT}/{render.folder(d)}", cat=render.code(d['cat']))
def cut(j):
    im = Image.open(j['out']).convert('RGB')
    if j['scale'] == 1:
        for s in ('Story', 'Reel'): os.makedirs(f"{j['base']}/{s}", exist_ok=True)
        for i in range(4):
            f = f"Story/TFOI_Day{j['n']:03d}_{j['cat']}_Story{i+1}.png" if i < 3 else f"Reel/TFOI_Day{j['n']:03d}_{j['cat']}_ReelCover.png"
            im.crop((W*i, 0, W*i+W, H)).save(f"{j['base']}/{f}")
        im = im.resize((1512, 672), Image.LANCZOS)
    im.save(f"{render.TMP}/sprev{j['n']:03d}.jpg", quality=88); os.remove(j['out'])
if __name__ == '__main__':
    with Pool(4) as p:
        J = p.map(job, render.days(sys.argv[1])); json.dump(dict(jobs=J, fit=slides.FIT), open(render.TMP + '/sjobs.json', 'w')); subprocess.run(['node', slides.BUILD + '/shoot.js', render.TMP + '/sjobs.json'], check=True); p.map(cut, J)
