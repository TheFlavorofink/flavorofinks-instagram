"""The 90 carousels in the watercolour-and-ink look: script headlines, handwritten notes, painted people. HTML pages exported to 1080x1350 PNG."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BUILD = os.path.join(os.path.dirname(HERE), 'build'); sys.path.append(BUILD)
import importlib.util
_s = importlib.util.spec_from_file_location('base_slides', BUILD + '/slides.py'); base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
import scenes
esc, url, FIT = base.esc, base.url, base.FIT
W, H, INK = 1080, 1350, '#18223A'
FONTS = os.path.abspath(HERE + '/../../artist-look/fonts'); ART = scenes.ART; AS = os.environ.get('ASSETS', '/tmp/work/hu/assets')
CSS = f"""
@font-face{{font-family:HA;src:url('{url(FONTS + "/homemade-apple.ttf")}')}}
@font-face{{font-family:RB;src:url('{url(FONTS + "/reenie-beanie.ttf")}')}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#fff;color:{INK};font-family:RB}}
#strip{{position:relative;display:flex}}
.s{{position:relative;width:{W}px;height:{H}px;overflow:hidden;flex:none;background:url('{url(AS + "/paper1350.jpg")}')}}
.navy{{background:url('{url(AS + "/navy1350.jpg")}')}}
.abs{{position:absolute}}
.h{{font-family:HA;line-height:1.36;color:{INK};-webkit-text-stroke:1.1px {INK};text-wrap:balance;padding:.06em .12em 0}}
.b{{font-family:RB;line-height:1.02;color:{INK};-webkit-text-stroke:.7px {INK};text-wrap:balance;letter-spacing:.012em}}
.navy .h,.navy .b,.ivory .h,.ivory .b{{color:#FBF6EA;-webkit-text-stroke-color:#FBF6EA}}
.navy .lt .h,.navy .lt .b{{color:{INK};-webkit-text-stroke-color:{INK}}}
.m{{mix-blend-mode:multiply}}
.col{{position:absolute;left:0;top:0;width:{W}px;display:flex;flex-direction:column;align-items:center}}
.fit{{display:flex;flex-direction:column;align-items:center;text-align:center;width:930px;flex:none}}
.art{{flex:1;width:100%;min-height:0;background-size:contain;background-repeat:no-repeat;mix-blend-mode:multiply}}
"""
def H1(t, px, st='', mn=''): return f"<div class='h' data-fs='{px}' style='font-size:{px}px;{st}'>{esc(t)}</div>"
def BD(t, px=62, st=''): return f"<div class='b' data-fs='{px}' style='font-size:{px}px;{st}'>{esc(t)}</div>" if t else ''
def img(name, css, cls=''): return f"<img class='m {cls}' src='{url(AS + '/' + name)}' style='{css}'>"
def line(c='blush', st=''): return img(f'line_{c}.jpg', f'width:460px;height:24px;margin:16px 0 14px;{st}')
def dab(t, c='blush'): return f"<div style='position:relative;width:190px;height:92px;margin-bottom:16px'>{img(f'dab_{c}.jpg', 'position:absolute;inset:0;width:190px;height:92px')}<div class='h' style='position:absolute;inset:0;font-size:78px;line-height:90px;text-align:center;font-family:RB;padding:0'>{t}</div></div>"
def fit(inner, h, mn=.6, st=''): return f"<div class='fit' data-h='{h}' data-min='{mn}' style='max-height:none;{st}'>{inner}</div>"
def art(n, k, st='', pos='50% 100%'): return f"<div class='art' style=\"background-image:url('{url(f'{ART}/{n:03d}_{k}.jpg')}');background-position:{pos};{st}\"></div>"
def wave(n, i, w=W, y=1256, col=INK):
    f = lambda x: y + 7 * math.sin((x + i * w) / 260) + 4 * math.sin((x + i * w) / 97)
    return f"<svg class='abs' style='left:0;top:0;pointer-events:none' width='{w}' height='{y+40}'><path d='M" + ' L'.join(f'{x} {f(x):.1f}' for x in range(-10, w + 11, 30)) + f"' fill='none' stroke='{col}' stroke-width='3.5' stroke-linecap='round'/></svg>"
def foot(i, n, navy=False):
    c = '#FBF6EA' if navy else INK
    return wave(n, i, col=c) + f"<div class='abs b' style='left:56px;top:1278px;font-size:47px;color:{c}'>the flavor of inks</div><div class='abs b' style='right:56px;top:1278px;font-size:47px;color:{c}'>{'swipe' if i == 0 else 'save this' if i == n - 1 else f'{i+1} / {n}'}</div>"
def slide(x, i, n, navy=False): return f"<div class='s{' navy' if navy else ''}'>{x}{foot(i, n, navy)}</div>"
def col(inner, top=60, h=1252, st=''): return f"<div class='col' style='top:{top}px;height:{h-top}px;{st}'>{inner}</div>"
def isbust(d, k): return k > 2 or any(t.rstrip('<').split(':')[-1] in scenes.BUST for t in d['sc']['scenes'][k].split() if t[0] != '@')
def accents(d): c = d['sc']['cols']; ok = [x for x in c if x != 'navy'] or ['blue']; return ('blush' if ok[0] == 'rose' else ok[0]), ('blush' if ok[-1] == 'rose' else ok[-1])

def cover(d, n):
    a, b = accents(d); cat = BD(d['cat'].lower(), 54, 'margin-bottom:6px')
    if d.get('product'):
        bk = d['books']; w = 300 if len(bk) == 2 else 330; pics = ''.join(f"<img src='{url(f)}' style='width:{w}px;height:{int(w*1.5)}px;object-fit:cover;border-radius:3px 7px 7px 3px;box-shadow:0 18px 34px rgba(24,34,58,.34);transform:rotate({(-3, 3)[i % 2]}deg);margin:0 26px'>" for i, f in enumerate(bk))
        t = fit(cat + H1(d['hook'], 86) + line(a) + BD(d['sub'], 68), 600)
        return slide(f"<div class='abs' style='left:60px;top:700px'>{img(f'half_{a}.jpg', 'width:960px;height:540px')}</div>" + col(t + f"<div style='flex:1;display:flex;align-items:center;position:relative'>{pics}</div>"), 0, n)
    top = not isbust(d, 0) and d['n'] % 2 and d['n'] != 61
    t = fit(cat + H1(d['hook'], 90) + line(a) + BD(d['sub'], 68), 600)
    return slide(col(art(d['n'], 0, 'margin-bottom:14px;' , '50% 50%') + t, 40, 1236) if top else col(t + art(d['n'], 0, 'margin-top:16px'), 56, 1256), 0, n)

def inner(d, i, n, kind, p, pn, k):
    a, b = accents(d); tail = p[1] if len(p) > 1 else ''; N = d['n']; c = (a, b)[pn % 2]; lt = 'blush' if a in ('blue', 'blush') else 'sand'; sm = k in (3, 5, 7)
    A = lambda st='', pos=None: art(N, k, st, pos or ('50% 60%' if sm else '50% 100%'))
    if kind == 'P':
        t = fit(dab(pn, c) + H1(p[0], 82) + BD(tail, 68, 'margin-top:18px'), 700)
        flip = (pn + N) % 3 == 0 and k in (1, 2) and not isbust(d, k) or (sm and (pn + N) % 2 == 0)
        return slide(col(A('margin-bottom:18px', '50% 50%') + t, 44, 1230) if flip else col(t + A('margin-top:20px'), 64, 1256), i, n)
    if kind == 'T': return slide(col(fit(H1(p[0], 88) + (line(a) + BD(tail, 68) if tail else ''), 760) + A('margin-top:20px'), 84, 1256), i, n)
    if kind == 'Q':
        t = fit(H1(p[0], 104) + BD(tail, 68, 'margin-top:26px') + f"<img src='{url(AS + '/line_gold.jpg')}' style='width:420px;height:22px;margin-top:34px;filter:invert(1) hue-rotate(180deg);mix-blend-mode:screen'>", 1000)
        return slide(col(t, 130, 1230, 'justify-content:center'), i, n, True)
    if kind == 'M':
        l1, l2 = ('what people say', 'what helps more') if N == 68 else ('myth', 'closer to the truth')
        x = f"<div class='abs' style='left:-30px;top:10px'>{img(f'half_{lt}.jpg', 'width:1140px;height:410px')}</div><div class='abs' style='left:-30px;top:408px'>{img('half_navy.jpg', 'width:1140px;height:470px')}</div>"
        x += col(fit(BD(l1, 58, 'margin-bottom:4px') + H1(p[0], 72, 'text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:#B4584F'), 300, .55, 'width:850px'), 50, 372, 'justify-content:center')
        x += f"<div class='ivory'>{col(fit(BD(l2, 58, 'margin-bottom:4px') + H1(tail, 72), 350, .55, 'width:850px'), 456, 830, 'justify-content:center')}</div>" + col(A(), 868, 1256); return slide(x, i, n)
    if kind == 'V':
        a1, b1, a2, b2 = (p + [''] * 4)[:4]
        one, two = (BD(a1, 62, 'margin-bottom:8px') + H1(b1, 78), BD(a2, 62, 'margin-bottom:8px') + H1(b2, 78)) if b2 else (H1(a1, 92), H1(b1, 92) + BD(a2, 62, 'margin-top:20px'))
        x = f"<div class='abs' style='left:-30px;top:20px'>{img(f'half_{lt}.jpg', 'width:1140px;height:590px')}</div><div class='abs' style='left:-30px;top:620px'>{img('half_navy.jpg', 'width:1140px;height:620px')}</div>"
        x += col(fit(one, 420, st='width:850px'), 80, 560, 'justify-content:center') + f"<div class='ivory'>{col(fit(two, 430, st='width:850px'), 700, 1190, 'justify-content:center')}</div>"
        return slide(x + f"<div class='abs h' style='left:490px;top:566px;width:100px;height:100px;border-radius:50%;background:#FBF6EA;border:4px solid {INK};font-size:42px;line-height:86px;text-align:center;padding:0'>or</div>", i, n)
    if kind == 'L':
        rows = ''.join(f"<div style='display:flex;gap:26px;align-items:center;width:100%;padding:13px 0;border-bottom:3px solid rgba(24,34,58,.28);text-align:left'><div style='position:relative;flex:none;width:96px;height:64px'>{img(f'dab_{(a, b)[j % 2]}.jpg', 'width:96px;height:64px;position:absolute;inset:0')}<div class='b' style='position:absolute;inset:0;text-align:center;font-size:54px;line-height:60px'>{j}</div></div>{BD(it.strip(), 66, 'text-wrap:pretty')}</div>" for j, it in enumerate(p[1].split(';'), 1))
        m = len(p[1].split(';')); return slide(col(fit(H1(p[0], 82, 'margin-bottom:20px') + rows, 1120 if m > 4 else 860) + A('margin-top:16px'), 70, 1256), i, n)
    if kind == 'X':
        def card(lab, text, fs, h, tilt, cc):
            gap = 88; ln = ''.join(f"<div class='abs' style='left:44px;right:44px;top:{104+q*gap}px;height:3px;background:rgba(112,134,160,.38)'></div>" for q in range((h - 110) // gap + 1))
            return f"<div class='b' style='font-size:62px;margin-bottom:10px'>{esc(lab)}</div><div style='position:relative;width:900px;height:{h}px;flex:none;background:#FFFDF7;border:4px solid {INK};border-radius:10px 14px 8px 16px;box-shadow:0 16px 0 -4px {cc};transform:rotate({tilt}deg)'>{ln}<div class='abs fit' data-h='{h-24}' data-min='.6' style='left:50px;width:790px;top:18px;align-items:flex-start;text-align:left'><div class='b' data-fs='{fs}' data-lock='1' style='font-size:{fs}px;line-height:{gap}px;text-wrap:wrap'>{esc(text)}</div></div></div>"
        t1, t2 = 'rgba(219,172,167,.75)', 'rgba(112,134,160,.7)'
        if len(p) > 3: return slide(col(card(p[0], p[1], 90, 430, -1, t1) + "<div style='height:54px'></div>" + card(p[2], p[3], 90, 430, 1, t2), 60, 1250), i, n)
        return slide(col(card(p[0], p[1], 92, 640 if len(p[1]) > 90 else 470, -1, t1) + A('margin-top:36px'), 70, 1256), i, n)
    if kind == 'B':
        x = f"<div class='abs' style='left:60px;top:60px'>{img(f'half_{a}.jpg', 'width:960px;height:700px')}</div><img class='abs' src='{url(d['pages'][p[0]])}' style='left:110px;top:90px;width:860px;height:640px;object-fit:contain;filter:drop-shadow(0 16px 26px rgba(24,34,58,.32))'>"
        return slide(x + col(fit(H1(p[1], 74) + BD(p[2] if len(p) > 2 else '', 60, 'margin-top:14px'), 440), 780, 1240, 'justify-content:center'), i, n)
    if kind == 'C':
        return slide(col(fit(H1(p[0], 86) + line(a) + BD(tail, 68) + BD('@theflavorofinks', 54, 'margin-top:10px'), 620) + art(N, d['endart'], 'margin-top:14px'), 70, 1256), i, n)
    raise SystemExit(kind)

def page(d):
    d['sc'] = scenes.load()[d['n']]; n = len(d['slides']) + 1; out = [cover(d, n)]; pn = 0; d['endart'] = 2
    use = iter([4, 1, 6, 5, 3, 7] if any(k == 'M' for k, _ in d['slides']) else [3, 1, 4, 5, 6, 7] if d['n'] % 2 else [4, 3, 1, 6, 5, 7])
    for i, (k, p) in enumerate(d['slides'], 1):
        if k == 'P': pn += 1
        needs = not (k in 'QVBC' or (k == 'X' and len(p) > 3)); out.append(inner(d, i, n, k, p, pn, next(use) if needs else 0))
    return f"<!doctype html><meta charset='utf-8'><title>Day {d['n']:03d}</title><style>{CSS}</style><div id='strip'>{''.join(out)}</div>", n
