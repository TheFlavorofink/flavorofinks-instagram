"""Editable HTML/CSS carousel templates for The Flavor of Inks. One HTML page per post, exported to 1080x1350 PNG."""
import html, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1350
C = dict(ivory='#F6F1E7', cream='#FBF8F1', sand='#E6DCCB', navy='#1E2A3A', char='#333333', sage='#7D8B74',
         mist='#E3E7DC', gold='#B49A67', brass='#84693A')

def url(p): return 'file://' + os.path.abspath(p)
def esc(s): return html.escape(s, quote=False).replace("'", '&rsquo;').replace(' "', ' &ldquo;').replace('"', '&rdquo;') if not s.startswith('"') else '&ldquo;' + esc(s[1:])

CSS = f"""
@font-face{{font-family:Cor;src:url('{url(HERE+"/CormorantGaramond[wght].ttf")}');font-weight:300 700}}
@font-face{{font-family:Cor;font-style:italic;src:url('{url(HERE+"/CormorantGaramond-Italic[wght].ttf")}');font-weight:300 700}}
@font-face{{font-family:Jos;src:url('{url(HERE+"/Jost[wght].ttf")}');font-weight:300 700}}
@font-face{{font-family:Cav;src:url('{url(HERE+"/Caveat[wght].ttf")}');font-weight:400 700}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#fff;font-family:Jos;color:{C['char']};-webkit-font-smoothing:antialiased}}
#strip{{position:relative;display:flex}}
.s{{position:relative;width:{W}px;height:{H}px;overflow:hidden;flex:none}}
.abs{{position:absolute}}
.h{{font-variant-numeric:lining-nums;font-family:Cor;font-weight:600;line-height:1.02;letter-spacing:-.012em;color:{C['navy']};text-wrap:balance}}
.b{{font-family:Jos;font-weight:400;line-height:1.36;text-wrap:pretty}}
.k{{font-family:Jos;font-weight:500;letter-spacing:.16em;text-transform:uppercase;font-size:30px;color:{C['brass']}}}
.art{{background-size:cover;background-repeat:no-repeat}}
.dark .h{{color:{C['cream']}}} .dark .b{{color:#E9E3D6}} .dark .k{{color:#D3BC8B}}
.dark .lt .h{{color:{C['navy']}}} .num{{font-variant-numeric:lining-nums;font-family:Cor;font-style:italic;font-weight:500;color:{C['gold']};line-height:.8}}
.hand{{font-family:Cav;font-weight:600;line-height:1.18;color:#24344d}}
.fit{{display:flex;flex-direction:column}}
"""

def mono(dark, size=58):
    c = C['cream'] if dark else C['navy']
    return f"<svg width='{size}' height='{size}' viewBox='0 0 58 58'><circle cx='29' cy='29' r='27.5' fill='none' stroke='{C['gold']}' stroke-width='1.6'/><text x='28.5' y='38' text-anchor='middle' font-family='Cor' font-weight='600' font-size='27' letter-spacing='-1' fill='{c}'>FI</text></svg>"

def foot(i, n, dark, wide=True):
    """The signature: one gold ink line running through every slide, with an ink dot that moves along as you swipe."""
    y = 1246
    x = 96 + (W - 192) * (i / max(1, n - 1))
    c = C['cream'] if dark else C['navy']
    line = f"<div class='abs' style='left:0;top:{y}px;width:{W}px;height:2px;background:{C['gold']}'></div><div class='abs' style='left:{x-9:.0f}px;top:{y-8}px;width:18px;height:18px;border-radius:9px;background:{c};box-shadow:0 0 0 5px {{bg}}'></div>"
    return line + f"<div class='abs' style='left:96px;right:96px;top:{y+22}px;display:flex;justify-content:space-between;align-items:center;font-size:30px;color:{c}'><span style='font-family:Cor;font-weight:600;font-size:37px'>The Flavor of Inks</span><span style='font-weight:500;letter-spacing:.06em'>{i+1} / {n}</span></div>"

def art(a, css, zoom=100, pos=None, extra=''):
    """Places the artwork so it always fills its window; zoom 100 = whole picture, 200 = a close-up."""
    px, py = pos or a.get('pos', [50, 50]); f = lambda k: float(re.search(rf'(?:^|;){k}:([\d.]+)px', css).group(1))
    if a['kind'] == 'plate': size = 'contain'; extra += ';mix-blend-mode:multiply'
    else:
        w, h = f('width'), f('height'); iw, ih = a['size']; k = max(w / iw, h / ih) * max(1, zoom / 100); size = f'{iw*k:.0f}px {ih*k:.0f}px'
    return f"<div class='abs art' style=\"{css};background-image:url('{url(a['file'])}');background-size:{size};background-position:{px}% {py}%{extra}\"></div>"

def fit(css, inner, h, mn=.62):
    return f"<div class='abs fit' data-h='{h}' data-min='{mn}' style='{css}'>{inner}</div>"

def H1(t, px, st=''): return f"<div class='h' data-fs='{px}' style='font-size:{px}px;{st}'>{esc(t)}</div>"
def BD(t, px=41, st=''): return f"<div class='b' data-fs='{px}' style='font-size:{px}px;{st}'>{esc(t)}</div>" if t else ''
def K(t, st=''): return f"<div class='k' style='{st}'>{esc(t)}</div>"

# ---------- covers ----------
def cover(d, a, n):
    t, pal, cat, hook, sub = d['tpl'], d['pal'], d['cat'], d['hook'], d['sub']
    bg = C[pal]; dark = pal == 'navy'; g = lambda **k: ''
    swipe = "<span style='font-family:Cor;font-style:italic;font-size:38px;font-weight:600'>swipe</span>"
    top = lambda col='': f"<div class='abs' style='left:96px;right:96px;top:84px;display:flex;justify-content:space-between;align-items:center'>{K(cat, col)}{mono(dark)}</div>"
    if t == 'panel':       # premium editorial: painting above, words on paper below
        x = art(a, f'left:0;top:0;width:{W}px;height:760px') + f"<div class='abs' style='left:0;top:760px;width:{W}px;height:3px;background:{C['gold']}'></div>"
        x += fit('left:96px;width:888px;top:812px', K(cat, 'margin-bottom:26px') + H1(hook, 116) + BD(sub, 41, 'margin-top:24px'), 410)
    elif t == 'full':      # emotional storytelling: full painting, words in the quiet part
        dark = True; bg = C['navy']
        x = art(a, f'left:0;top:0;width:{W}px;height:{H}px')
        x += f"<div class='abs' style='inset:0;background:linear-gradient(180deg,rgba(18,27,40,.66) 0%,rgba(18,27,40,0) 24%,rgba(18,27,40,0) 34%,rgba(18,27,40,.80) 66%,rgba(18,27,40,.95) 100%)'></div>"
        x += f"<div class='abs dark' style='left:96px;right:96px;top:84px;display:flex;justify-content:space-between;align-items:center'>{K(cat,'color:#F3E6C6')}{mono(True)}</div>"
        x += f"<div class='dark'>{fit('left:96px;width:888px;bottom:150px', H1(hook, 128) + BD(sub, 42, 'margin-top:26px'), 560)}</div>"
    elif t == 'arch':      # nouveau arch: painting in a tall arched window
        x = top() + fit('left:96px;width:888px;top:176px', H1(hook, 122) + BD(sub, 41, 'margin-top:22px'), 400)
        x += f"<div class='abs' style='left:196px;top:606px;width:688px;height:640px;border-radius:344px 344px 0 0;border:2px solid {C['gold']};border-bottom:0'></div>"
        x += art(a, 'left:214px;top:624px;width:652px;height:622px;border-radius:326px 326px 0 0;overflow:hidden')
    elif t == 'plate':     # botanical luxury: one specimen on paper
        x = art(a, 'left:400px;top:470px;width:640px;height:760px', pos=[100, 100]) + top()
        x += fit('left:96px;width:888px;top:176px', H1(hook, 118), 330) + fit('left:96px;width:330px;top:1010px', BD(sub, 41), 220)
    elif t == 'index':     # golden section: painting takes 38 percent, words take 62
        x = art(a, f'left:0;top:0;width:412px;height:1246px') + f"<div class='abs' style='left:412px;top:0;width:3px;height:1246px;background:{C['gold']}'></div>"
        x += f"<div class='abs' style='right:96px;top:84px'>{mono(dark)}</div>"
        x += fit('left:476px;width:520px;top:250px', K(cat, 'margin-bottom:30px;font-size:27px') + H1(hook, 112) + BD(sub, 41, 'margin-top:30px'), 900)
    elif t == 'circle':    # golden geometric: circles in golden ratio
        r = 330
        rings = ''.join(f"<circle cx='{cx}' cy='{cy}' r='{rr}' fill='none' stroke='{C['gold']}' stroke-width='2'/>" for cx, cy, rr in ((540, 880, 366), (540+366-226, 880-60, 226), (540-366+140, 880+130, 140)))
        x = top() + f"<svg class='abs' style='left:0;top:0' width='{W}' height='{H}'>{rings}</svg>" + art(a, f'left:{540-r}px;top:{880-r}px;width:{2*r}px;height:{2*r}px;border-radius:50%')
        x += fit('left:96px;width:888px;top:176px', H1(hook, 112) + BD(sub, 40, 'margin-top:16px'), 326)
    elif t == 'book':      # modern luxury book design
        x = top() + fit('left:96px;width:888px;top:172px', H1(hook, 116) + BD(sub, 40, 'margin-top:18px'), 350)
        x += f"<div class='abs' style='left:300px;top:560px;width:480px;height:640px;background:{C['navy'] if not dark else C['ivory']};border-radius:6px 14px 14px 6px;box-shadow:0 30px 60px rgba(30,42,58,.32),inset 26px 0 0 rgba(0,0,0,.16)'></div><div class='abs' style='left:352px;top:592px;width:402px;height:576px;border:2px solid {C['gold']};border-radius:4px'></div>"
        x += art(a, 'left:372px;top:612px;width:362px;height:400px') + f"<div class='abs' style='left:372px;top:1040px;width:362px;text-align:center;font-family:Cor;font-weight:600;font-size:50px;line-height:1;color:{C['cream'] if not dark else C['navy']}'>{esc(d.get('spine', 'My Pages'))}</div>"
    elif t == 'post':      # vintage stationery: a card slipped into an envelope
        x = top() + fit('left:96px;width:888px;top:172px', H1(hook, 116) + BD(sub, 40, 'margin-top:18px'), 350)
        x += f"<div class='abs' style='left:190px;top:560px;width:700px;height:560px;background:{C['cream']};box-shadow:0 14px 34px rgba(30,42,58,.22);transform:rotate(-2.2deg)'></div>" + art(a, 'left:216px;top:586px;width:648px;height:508px;transform:rotate(-2.2deg)')
        x += f"<svg class='abs' style='left:110px;top:930px' width='860' height='316' viewBox='0 0 860 316'><path d='M0 0 L430 210 L860 0 L860 316 L0 316Z' fill='#D9CDB8'/><path d='M0 316 L430 150 L860 316Z' fill='#E6DCCB' stroke='#C9B994' stroke-width='2'/><path d='M0 0 L430 210 L860 0' fill='none' stroke='#C9B994' stroke-width='2'/></svg>"
    elif t == 'wide':      # landscape band through the middle
        x = top() + fit('left:96px;width:888px;top:172px', H1(hook, 122) , 330)
        x += art(a, f'left:0;top:540px;width:{W}px;height:540px') + f"<div class='abs' style='left:0;top:528px;width:{W}px;height:2px;background:{C['gold']}'></div><div class='abs' style='left:0;top:1090px;width:{W}px;height:2px;background:{C['gold']}'></div>"
        x += fit('left:96px;width:888px;top:1120px', BD(sub, 43), 110)
    elif t == 'pick':      # choose-one game: numbered flowers
        x = top() + fit('left:96px;width:888px;top:172px', H1(hook, 108) + BD(sub, 40, 'margin-top:14px'), 270)
        x += art(a, 'left:140px;top:456px;width:800px;height:772px')
        for k, (px_, py_) in enumerate(((.24, .30), (.70, .20), (.20, .66), (.72, .80)), 1):
            x += f"<div class='abs' style='left:{140+800*px_-38:.0f}px;top:{456+772*py_-38:.0f}px;width:76px;height:76px;border-radius:38px;background:{C['navy']};border:2px solid {C['gold']};color:{C['cream']};display:flex;align-items:center;justify-content:center;font-family:Jos;font-weight:500;font-size:40px'>{k}</div>"
    elif t == 'products':  # real covers of our two journals
        x = top() + fit('left:96px;width:888px;top:172px', H1(hook, 116) + BD(sub, 40, 'margin-top:18px'), 350)
        for i, f in enumerate(d['books']):
            w = 380 if len(d['books']) == 2 else 440; hh = int(w * 1.5); lft = (150 + i * 400) if len(d['books']) == 2 else 320
            x += f"<img class='abs' src='{url(f)}' style='left:{lft}px;top:{1206-hh+i*14-14}px;width:{w}px;height:{hh}px;object-fit:cover;border-radius:3px 8px 8px 3px;box-shadow:0 24px 50px rgba(30,42,58,.38),inset 8px 0 0 rgba(0,0,0,.2)'>"
    else: raise SystemExit('unknown template ' + t)
    cls = 's dark' if dark else 's'
    return f"<div class='{cls}' style='background:{bg}'>{x}{foot(0, n, dark).replace('{bg}', 'rgba(18,27,40,.0)' if t == 'full' else bg)}</div>"

# ---------- inner slides ----------
def inner(d, a, i, n, kind, p, pn, detail):
    seq = d['seq']; bgn = seq[(i - 1) % len(seq)]
    if kind == 'Q': bgn = 'navy'
    if kind == 'X': bgn = 'sand'
    dark = bgn == 'navy'; bg = C[bgn]; x = ''; plate = a['kind'] == 'plate'
    z, pos = detail
    def band(top, h, zz=None):   # a close-up of the same artwork
        if plate: return art(a, f'left:560px;top:{top}px;width:470px;height:{h}px') if not dark else ''
        return art(a, f'left:0;top:{top}px;width:{W}px;height:{h}px', zz or z, pos)
    tail = p[1] if len(p) > 1 else ''
    if kind == 'P':
        lay = (pn + d['n']) % 3
        num = f"<div class='num' style='font-size:170px;margin-bottom:40px'>{pn}</div>"; lines = ''.join(f"<div class='abs' style='left:96px;right:96px;top:{q}px;height:2px;background:{'#46546a' if dark else '#d8ccb5'}'></div>" for q in (960, 1050, 1140))
        rule = f"<div style='width:96px;height:3px;background:{C['gold']};margin:38px 0 32px'></div>"
        if lay == 0 or (plate and dark):
            x = lines + fit('left:96px;width:888px;top:150px', num + H1(p[0], 128) + rule + BD(tail, 50), 770)
        elif lay == 1:
            if plate: x = art(a, 'left:560px;top:620px;width:480px;height:610px', pos=[100, 100]) + fit('left:96px;width:888px;top:130px', num + H1(p[0], 112) + rule + f"<div style='width:460px'>{BD(tail, 47)}</div>", 900)
            else: x = band(0, 470) + fit('left:96px;width:888px;top:560px', f"<div style='display:flex;gap:44px'><div class='num' style='font-size:170px;flex:none'>{pn}</div><div>{H1(p[0], 108)}{rule}{BD(tail, 48)}</div></div>", 640)
        else:
            if plate: x = art(a, 'left:40px;top:660px;width:440px;height:570px', pos=[0, 100]) + fit('left:96px;width:888px;top:130px', num + H1(p[0], 112) + rule + f"<div style='margin-left:420px;margin-top:120px'>{BD(tail, 47)}</div>", 1000)
            else: x = art(a, 'left:0;top:0;width:350px;height:1246px', max(100, z*.6), pos) + fit('left:416px;width:580px;top:190px', num + H1(p[0], 104) + rule + BD(tail, 48), 1000)
    elif kind == 'T':
        if (i + d['n']) % 2 and not plate:
            x = band(790, 456) + fit('left:96px;width:888px;top:150px', H1(p[0], 116) + BD(tail, 51, 'margin-top:36px'), 610)
        else:
            x = f"<div class='abs' style='left:96px;top:150px'>{mono(dark, 74)}</div>" + fit('left:96px;width:888px;top:300px', H1(p[0], 128) + BD(tail, 55, 'margin-top:46px'), 860)
    elif kind == 'M':
        x = f"<div class='abs' style='left:0;top:0;width:{W}px;height:560px;background:{C['sand']}'></div><div class='abs' style='left:0;top:560px;width:{W}px;height:{H-560}px;background:{C['navy']}'></div>"
        x += fit('left:96px;width:888px;top:120px', K('What people say' if d['n'] == 68 else 'Myth', 'margin-bottom:26px;color:#84693A') + H1(p[0], 112, f"color:#5b5648;text-decoration:line-through;text-decoration-thickness:3px;text-decoration-color:{C['gold']}"), 390)
        x += f"<div class='dark'>{fit('left:96px;width:888px;top:650px', K('What helps more' if d['n'] == 68 else 'Closer to the truth', 'margin-bottom:26px') + H1(tail, 104), 540)}</div>"; dark = True; bg = C['navy']
    elif kind == 'V':
        a1, b1, a2, b2 = (p + ['', '', '', ''])[:4]
        if b2:
            x = f"<div class='abs' style='left:0;top:0;width:{W}px;height:628px;background:{C['ivory']}'></div><div class='lt'>" + fit('left:96px;width:888px;top:130px', K(a1, 'margin-bottom:20px;color:#84693A') + H1(b1, 104), 430) + '</div>' + f"<div class='abs' style='left:0;top:628px;width:{W}px;height:{H-628}px;background:{C['navy']}'></div><div class='abs' style='left:488px;top:576px;width:104px;height:104px;border-radius:52px;background:{C['gold']};display:flex;align-items:center;justify-content:center;font-family:Cor;font-style:italic;font-weight:700;font-size:48px;color:{C['navy']}'>or</div>"
            x += f"<div class='dark'>{fit('left:96px;width:888px;top:730px', K(a2, 'margin-bottom:20px') + H1(b2, 104), 450)}</div>"
        else:
            x = f"<div class='abs' style='left:0;top:0;width:{W}px;height:628px;background:{C['ivory']}'></div><div class='lt'>" + fit('left:96px;width:888px;top:170px', H1(a1, 128), 380) + '</div>' + f"<div class='abs' style='left:0;top:628px;width:{W}px;height:{H-628}px;background:{C['navy']}'></div><div class='abs' style='left:488px;top:576px;width:104px;height:104px;border-radius:52px;background:{C['gold']};display:flex;align-items:center;justify-content:center;font-family:Cor;font-style:italic;font-weight:700;font-size:48px;color:{C['navy']}'>or</div>"
            x += f"<div class='dark'>{fit('left:96px;width:888px;top:760px', H1(b1, 128) + BD(a2, 48, 'margin-top:34px'), 420)}</div>"
        dark = True; bg = C['navy']
    elif kind == 'Q':
        x = f"<div class='abs num' style='left:86px;top:190px;font-size:300px'>&ldquo;</div>" + fit('left:96px;width:888px;top:400px', H1(p[0], 132, 'line-height:1.05') + BD(tail, 50, 'margin-top:36px'), 740)
    elif kind == 'L':
        rows = ''.join(f"<div style='display:flex;gap:34px;align-items:baseline;padding:25px 0;border-top:2px solid {'#46546a' if dark else '#d5c9b2'}'><span class='num' style='font-size:60px;width:50px;flex:none'>{j}</span>{BD(it.strip(), 54)}</div>" for j, it in enumerate(p[1].split(';'), 1))
        x = fit('left:96px;width:888px;top:150px', H1(p[0], 114, 'margin-bottom:52px') + rows, 1040)
    elif kind == 'X':
        def card(top, h, lab, text, fs, tilt):
            ln = ''.join(f"<div class='abs' style='left:60px;right:60px;top:{128+k*102}px;height:2px;background:#dcd3c1'></div>" for k in range(int((h-150)//102)+1))
            return f"<div class='abs' style='left:96px;top:{top}px'>{K(lab, 'color:#84693A')}</div><div class='abs' style='left:96px;top:{top+62}px;width:888px;height:{h}px;background:{C['cream']};box-shadow:0 18px 44px rgba(30,42,58,.18);transform:rotate({tilt}deg)'>{ln}<div class='abs fit' data-h='{h-50}' data-min='.6' style='left:66px;right:60px;top:26px'><div class='hand' data-fs='{fs}' style='font-size:{fs}px;line-height:102px' data-lock='1'>{esc(text)}</div></div></div>"
        if len(p) > 3: x = card(96, 450, p[0], p[1], 92, -.8) + card(660, 450, p[2], p[3], 92, .8)
        else: x = card(150, 860, p[0], p[1], 100, -1)
    elif kind == 'B':
        f = d['pages'][p[0]]
        x = f"<img class='abs' src='{url(f)}' style='left:96px;top:110px;width:888px;height:640px;object-fit:contain;filter:drop-shadow(0 20px 34px rgba(30,42,58,.3))'>" + fit('left:96px;width:888px;top:800px', H1(p[1], 98) + BD(p[2] if len(p) > 2 else '', 46, 'margin-top:22px'), 410)
    elif kind == 'C':
        dark = bgn == 'navy'
        if plate: x = art(a, 'left:290px;top:80px;width:500px;height:590px') if not dark else ''
        else: x = f"<div class='abs' style='left:300px;top:96px;width:480px;height:560px;border-radius:240px 240px 0 0;border:2px solid {C['gold']}'></div>" + art(a, 'left:316px;top:112px;width:448px;height:528px;border-radius:224px 224px 0 0', 100)
        x += fit('left:96px;width:888px;top:700px;text-align:center;align-items:center', H1(p[0], 112) + BD(tail, 47, 'margin-top:26px') + f"<div class='k' style='text-transform:none;letter-spacing:.04em;font-size:38px;margin-top:34px'>@theflavorofinks</div>", 510)
    cls = 's dark' if dark else 's'
    return f"<div class='{cls}' style='background:{bg}'>{x}{foot(i, n, dark).replace('{bg}', bg)}</div>"

FIT = """for(const f of document.querySelectorAll('.fit')){const m=+f.dataset.h,mn=+f.dataset.min;let k=1;const e=[...f.querySelectorAll('[data-fs]')];
const over=()=>f.scrollHeight>m||e.some(x=>x.scrollWidth>x.clientWidth+1);
while(over()&&k>mn){k-=.02;for(const x of e){if(x.dataset.lock){const s=Math.max(64,x.dataset.fs*k);x.style.fontSize=s+'px'}else{const fl=x.classList.contains('b')?34:0;x.style.fontSize=Math.max(fl,x.dataset.fs*k)+'px'}}}
if(over())(window.BAD=window.BAD||[]).push(f.innerText.slice(0,60)+' '+f.scrollHeight+'>'+m)}"""

DETAILS = [(130, [30, 35]), (170, [70, 60]), (120, [55, 25]), (180, [45, 70]), (150, [80, 35]), (165, [20, 65]), (125, [50, 50]), (185, [62, 45])]

def page(d, a):
    n = len(d['slides']) + 1; out = [cover(d, a, n)]; pn = 0
    for i, (k, p) in enumerate(d['slides'], 1):
        if k == 'P': pn += 1
        out.append(inner(d, a, i, n, k, p, pn, DETAILS[(i + d['n']) % len(DETAILS)]))
    return f"<!doctype html><meta charset='utf-8'><title>Day {d['n']:03d}</title><style>{CSS}</style><div id='strip'>{''.join(out)}</div>", n
