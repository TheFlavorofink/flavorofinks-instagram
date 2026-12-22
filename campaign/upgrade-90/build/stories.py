"""python3 stories.py 1-90 [preview]   Three 1080x1920 Story frames and one Reel cover per day (HTML templates -> PNG).
Every Story works without a sticker (people can reply), and has room to place the matching Instagram sticker on top."""
import json, os, subprocess, sys
from multiprocessing import Pool
from PIL import Image
import content, render, slides
from slides import C, K, H1, BD, art, esc, fit, mono, url
W, H, OUT = 1080, 1920, render.OUT

def sig(dark, k=None):
    c = C['cream'] if dark else C['navy']; dot = '' if k is None else f"<div class='abs' style='left:{96+444*k-9}px;top:1551px;width:20px;height:20px;border-radius:10px;background:{c}'></div>"
    return f"<div class='abs' style='left:0;top:1560px;width:{W}px;height:2px;background:{C['gold']}'></div>{dot}<div class='abs' style='left:96px;top:1584px;font-family:Cor;font-weight:600;font-size:46px;color:{c}'>The Flavor of Inks</div>"

def frame(bg, dark, x, k=None): return f"<div class='s{' dark' if dark else ''}' style='background:{bg};height:{H}px'>{x}{sig(dark, k)}</div>"

def opener(d, a, cover=False):
    prod = d['tpl'] == 'products'; k = None if cover else 0
    if a['kind'] == 'paint' and not prod:
        x = art(a, f'left:0;top:0;width:{W}px;height:{H}px')
        x += "<div class='abs' style='inset:0;background:linear-gradient(180deg,rgba(18,27,40,.82) 0%,rgba(18,27,40,.5) 17%,rgba(18,27,40,.05) 30%,rgba(18,27,40,.12) 36%,rgba(18,27,40,.82) 58%,rgba(18,27,40,.97) 100%)'></div>"
        top = f"<div class='abs' style='left:96px;right:96px;top:286px;display:flex;justify-content:space-between;align-items:center'>{K(d['cat'], 'color:#F3E6C6;font-size:34px')}{mono(True, 70)}</div>"
        return frame(C['navy'], True, x + top + fit('left:96px;width:888px;bottom:420px', H1(d['hook'], 144) + BD(d['sub'], 50, 'margin-top:30px'), 720), k)
    pal = d['pal'] if d['pal'] != 'navy' else 'ivory'
    x = f"<div class='abs' style='left:96px;right:96px;top:286px;display:flex;justify-content:space-between;align-items:center'>{K(d['cat'], 'font-size:34px')}{mono(False, 70)}</div>"
    x += fit('left:96px;width:888px;top:410px', H1(d['hook'], 136) + BD(d['sub'], 48, 'margin-top:26px'), 520)
    if prod:
        n = len(d['books']); w = 390 if n == 2 else 400
        for i, f in enumerate(d['books']): x += f"<img class='abs' src='{url(f)}' style='left:{(140+i*410) if n==2 else 340}px;top:{950+i*12}px;width:{w}px;height:{w*1.45:.0f}px;object-fit:cover;border-radius:3px 8px 8px 3px;box-shadow:0 24px 50px rgba(30,42,58,.38)'>"
    else: x += art(a, 'left:250px;top:940px;width:580px;height:610px', pos=[50, 100])
    return frame(C[pal], False, x, k)

def ask(d, a):
    p = d['story']; t = p[0]; bg = C['mist'] if d['n'] % 3 == 0 else C['cream'] if d['n'] % 3 == 1 else C['ivory']
    q, extra = (p[2], p[3]) if t == 'question' else (p[1], p[2])
    kick = p[1] if t == 'question' else {'poll': 'This or that', 'quiz': 'Choose one', 'slider': 'How much?'}[t]
    x = f"<div class='abs' style='left:96px;right:96px;top:286px;display:flex;justify-content:space-between;align-items:center'>{K(kick, 'font-size:34px;max-width:760px;line-height:1.3')}{mono(False, 70)}</div>"
    x += fit('left:96px;width:888px;top:430px', H1(q, 124), 400)
    if t in ('poll', 'quiz'):
        o = [s.strip() for s in extra.split(' / ')]; m = len(o); h = 200 if m == 2 else 150 if m == 3 else 122; g = 30 if m < 4 else 22; y = 880
        for i, s in enumerate(o):
            dk = m == 2 and i == 1
            x += f"<div class='abs' style='left:96px;top:{y+i*(h+g)}px;width:888px;height:{h}px;border-radius:26px;display:flex;align-items:center;padding:0 48px;background:{C['navy'] if dk else '#fff'};border:2px solid {C['gold']};font-family:Jos;font-weight:500;font-size:{54 if m<4 else 48}px;line-height:1.15;color:{C['cream'] if dk else C['navy']}'>{esc(s)}</div>"
    elif t == 'question':
        ln = ''.join(f"<div class='abs' style='left:56px;right:56px;top:{150+k*104}px;height:2px;background:#dcd3c1'></div>" for k in range(4))
        ex = '' if len(extra) > 60 else f"<div class='hand' style='position:absolute;left:62px;right:60px;top:46px;font-size:74px;line-height:104px'>{esc(extra)}</div>"
        x += f"<div class='abs' style='left:96px;top:890px;width:888px;height:520px;background:#fffdf8;box-shadow:0 18px 44px rgba(30,42,58,.16);transform:rotate(-1deg)'>{ln}{ex}</div>"
    else:
        x += f"<div class='abs' style='left:96px;top:930px;width:888px;height:330px;border-radius:26px;background:#fff;border:2px solid {C['gold']}'><div style='position:absolute;left:60px;right:60px;top:180px;height:16px;border-radius:8px;background:linear-gradient(90deg,{C['mist']},{C['navy']})'></div><div style='position:absolute;left:470px;top:152px;width:72px;height:72px;border-radius:36px;background:{C['gold']};border:6px solid #fff;box-shadow:0 4px 14px rgba(0,0,0,.25)'></div><div class='b' style='position:absolute;left:60px;top:56px;font-size:44px;color:{C['char']}'>a little</div><div class='b' style='position:absolute;right:60px;top:56px;font-size:44px;color:{C['char']}'>a lot</div></div>"
    x += f"<div class='abs b' style='left:96px;top:1466px;font-size:42px;color:{C['brass']};font-weight:500'>Reply with your answer</div>"
    return frame(bg, False, x, 1)

def close(d, a):
    p = d['story']; fol, end = ((None, p[4]) if p[0] == 'question' else (p[3], p[4])); prod = d['tpl'] == 'products'
    if not fol: fol, end = end, next(q[0] for k, q in d['slides'] if k == 'C')
    big = fol; plate = a['kind'] == 'plate'
    x = '' if plate else art(a, f'left:0;top:0;width:{W}px;height:860px', 130, [40, 45]) + f"<div class='abs' style='left:0;top:860px;width:{W}px;height:3px;background:{C['gold']}'></div>"
    body = H1(big, 150 if plate else 116) + BD(end, 52, 'margin-top:36px')
    x += (f"<div class='abs' style='left:96px;top:286px'>{mono(True, 90)}</div>" + fit('left:96px;width:888px;top:560px', body, 800)) if plate else fit('left:96px;width:888px;top:940px', body, 520)
    cta = 'Tap the link in our bio' if prod else 'Read the full post on our page'
    x += f"<div class='abs b' style='left:96px;top:1476px;font-size:42px;color:#D3BC8B;font-weight:500'>{cta}</div>"
    return frame(C['navy'], True, x, 2)

def job(n):
    D, P = content.load(), render.plan(); d, a = render.prepare(n, D, P)
    h = ''.join((opener(d, a), ask(d, a), close(d, a), opener(d, a, True)))
    f = f'/tmp/work/st{n}.html'; open(f, 'w').write(f"<!doctype html><meta charset='utf-8'><style>{slides.CSS}</style><div id='strip'>{h}</div>")
    prev = 'preview' in sys.argv
    return dict(n=n, html=f, out=f'/tmp/work/sstrip{n}.png', w=W*4, h=H, scale=.35 if prev else 1, base=f"{OUT}/{render.folder(d)}", cat=render.code(d['cat']))

def cut(j):
    im = Image.open(j['out']).convert('RGB')
    if j['scale'] == 1:
        for s in ('Story', 'Reel'): os.makedirs(f"{j['base']}/{s}", exist_ok=True)
        for i in range(4):
            f = f"Story/TFOI_Day{j['n']:03d}_{j['cat']}_Story{i+1}.png" if i < 3 else f"Reel/TFOI_Day{j['n']:03d}_{j['cat']}_ReelCover.png"
            im.crop((W*i, 0, W*i+W, H)).save(f"{j['base']}/{f}")
        im = im.resize((1512, 672), Image.LANCZOS)
    im.save(f"/tmp/work/sprev{j['n']:03d}.jpg", quality=88); os.remove(j['out'])

if __name__ == '__main__':
    ns = []
    for x in sys.argv[1].split(','): p, _, q = x.partition('-'); ns += range(int(p), int(q or p) + 1)
    with Pool(4) as p:
        J = p.map(job, ns); json.dump(dict(jobs=J, fit=slides.FIT), open('/tmp/work/sjobs.json', 'w'))
        subprocess.run(['node', render.HERE + '/shoot.js', '/tmp/work/sjobs.json'], check=True); p.map(cut, J)
