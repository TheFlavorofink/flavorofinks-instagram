"""python3 reel.py 1-90   Builds each day's 1080x1920 Reel: moving painting, words appearing with the voice, our own music, .srt subtitles.
Voice lines come from VO (one WAV per line, made with the free Kokoro voice); timing follows the voice."""
import os, re, subprocess, sys, wave
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import content, render
from slides import C
cv2.setNumThreads(1)
VO, OUT, FPS, W, H = os.environ.get('VO', '/tmp/work/vo'), render.OUT, 30, 1080, 1920
MUSIC = os.path.join(HERE, '../../../content/music')
MOOD = {'Grief & Remembrance': (3, 5), "Mother's Story": (1, 7), "Father's Story": (2, 7), "Grandmother's Story": (1, 5)}
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5)); bgr = lambda h: rgb(h)[::-1]

def font(name, px, wt=600):
    f = ImageFont.truetype(f'{HERE}/{name}', px); f.set_variation_by_axes([wt]); return f

def curly(t): return re.sub(r'(^|\s)"', r'\1“', t).replace('"', '”').replace("'", '’')

def layout(text, width, hmax, start):
    """Wraps the line, shrinking until it fits. Returns the word positions, font and block height."""
    words = curly(text).split()
    for px in range(start, 60, -4):
        f = font('CormorantGaramond[wght].ttf', px); sp = f.getlength(' '); rows, row, x = [], [], 0
        for w in words:
            l = f.getlength(w)
            if row and x + l > width: rows.append(row); row, x = [], 0
            row.append((w, x)); x += l + sp
        rows.append(row); lh = int(px * 1.06)
        if len(rows) > 1 and len(rows[-1]) == 1 and len(rows[-2]) > 2 and px > 80:      # no single word left alone
            w, _ = rows[-2].pop(); x = f.getlength(w) + sp; rows[-1] = [(w, 0), (rows[-1][0][0], x)]
        if len(rows) * lh <= hmax and max(f.getlength(w) for w in words) <= width: break
    return [(w, x, r * lh) for r, row in enumerate(rows) for w, x in row], f, len(rows) * lh + px // 3

def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

def window(src, w, h, path, t):
    """A slow camera move: path = (x0,y0,zoom0,x1,y1,zoom1), focus in 0..1 of the free space."""
    x0, y0, z0, x1, y1, z1 = path; e = t * t * (3 - 2 * t); x, y, z = x0+(x1-x0)*e, y0+(y1-y0)*e, z0+(z1-z0)*e
    ih, iw = src.shape[:2]; k = max(w / iw, h / ih) * z
    M = np.float32([[k, 0, -(iw*k - w) * x], [0, k, -(ih*k - h) * y]])
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def build(n):
    D, P = content.load(), render.plan(); d, a = render.prepare(n, D, P)
    L = d['reel']; V = [dur(f'{VO}/{n:03d}_{i}.wav') for i in range(6)]
    starts, t = [], .12
    for v in V: starts.append(t); t += v + .34
    total = t + 1.35; N = int(total * FPS)
    full = d['tpl'] == 'full'; plate = a['kind'] == 'plate'; prod = d['tpl'] == 'products'
    fx, fy = a['pos'][0] / 100, a['pos'][1] / 100
    dark = full or d['pal'] == 'navy'; paper = C['navy'] if full else C[d['pal']]
    base = Image.new('RGB', (W, H), paper); dr = ImageDraw.Draw(base)
    ink, brass = (C['cream'], '#D3BC8B') if dark else (C['navy'], C['brass'])
    WX, WY, WW, WH = (0, 0, W, H) if full else (0, 0, W, 1010) if d['tpl'] in ('panel', 'wide', 'index') else (120, 330, 840, 720)
    img = Image.open(a['file']).convert('RGB')
    if plate or prod:
        z = Image.new('RGB', (1680, 1440), paper); 
        if plate:
            i = img.copy(); i.thumbnail((1560, 1400)); from PIL import ImageChops
            z.paste(ImageChops.multiply(i, Image.new('RGB', i.size, paper)), ((1680 - i.width)//2, 1440 - i.height))
        imgs = [z]
        if prod:
            imgs = []
            both = [Image.open(b).convert('RGB') for b in d['books']]
            for set_ in ([both] if len(both) > 1 else [both]) + [[Image.open(d['pages'][k]).convert('RGB')] for k in (('mom_look',) if n in (28, 78) else ('dad_look',) if n == 48 else ('mom_look', 'dad_look'))]:
                z = Image.new('RGB', (1680, 1440), paper); x = 0; g = 60
                for i in set_: i.thumbnail((1560 // len(set_) - g, 1330))
                x = (1680 - sum(i.width for i in set_) - g * (len(set_) - 1)) // 2
                for i in set_: z.paste(i, (x, (1440 - i.height)//2)); x += i.width + g
                imgs.append(z)
    else: img.thumbnail((2400, 2400)); imgs = [img]
    src = [cv2.cvtColor(np.asarray(i), cv2.COLOR_RGB2BGR) for i in imgs]
    if plate or prod: paths = [(.5, .5, 1.0, .5, .5, 1.05)] * 6 if prod else [(.5, .6, 1.0, .5, .55, 1.06), (.5, .3, 1.3, .5, .2, 1.36), (.4, .7, 1.3, .6, .6, 1.3), (.6, .2, 1.5, .5, .3, 1.42), (.4, .5, 1.25, .5, .5, 1.15), (.5, .6, 1.06, .5, .6, 1.0)]
    else: paths = [(fx, fy, 1.0, fx, fy, 1.07), (.25, .3, 1.55, .4, .3, 1.6), (.8, .6, 1.5, .65, .6, 1.5), (fx, fy, 1.9, fx, fy, 1.75), (.2, .75, 1.45, .4, .7, 1.45), (fx, fy, 1.16, fx, fy, 1.0)]
    arch = d['tpl'] in ('arch', 'circle', 'book', 'post', 'pick') and not plate and not prod
    mask = None
    if arch:
        m = Image.new('L', (WW, WH), 0); q = ImageDraw.Draw(m)
        q.rounded_rectangle((0, 0, WW, WH*2), 420, fill=255) if d['tpl'] == 'arch' else q.ellipse((60, 0, WW-60, WH), fill=255) if d['tpl'] == 'circle' else q.rectangle((0, 0, WW, WH), fill=255)
        mask = np.asarray(m)
    if not full:
        if WX: dr.text((90, 236), d['cat'].upper(), font=font('Jost[wght].ttf', 30, 500), fill=brass)
        else: dr.rectangle((0, WH, W, WH + 3), fill=C['gold'])
    # signature: gold ink line, brand name
    LY = 1500; dr.rectangle((0, LY, W, LY + 1), fill=C['gold']); dr.text((90, LY + 22), 'The Flavor of Inks', font=font('CormorantGaramond[wght].ttf', 42), fill=ink)
    B = cv2.cvtColor(np.asarray(base), cv2.COLOR_RGB2BGR)
    if full:   # shade the painting towards navy so the words stay readable; line and name stay on top
        y = np.linspace(0, 1, H); al = np.clip(np.interp(y, [0, .14, .30, .52, .78, 1], [.5, .12, .05, .78, .92, .97]), 0, 1)
        mul = np.repeat(np.repeat(((1 - al) * 255).astype('uint8')[:, None, None], W, 1), 3, 2)
        add = (al[:, None, None] * np.array(bgr(C['navy']))[None, None]).astype('uint8').repeat(W, 1)
        sig = (np.abs(B[LY-2:LY+90].astype(int) - np.array(bgr(paper))).sum(2) > 24)
        sigpx = B[LY-2:LY+90]
    TX, TW = 90, 890; TY, TH = (980, 470) if full else (WY + WH + 62, 1460 - (WY + WH + 62))
    col = np.array(bgr(ink), 'float32'); lines = []
    for i, l in enumerate(L):
        pos, f, bh = layout(l, TW, TH - 20, 136 if i == 0 else 120); ch = sum(len(w[0]) for w in pos); c = 0; ws = []
        y0 = (TH - bh) // 2 if not full else TH - bh - 10
        for w, x, y in pos:
            m = Image.new('L', (W - TX, TH), 0); ImageDraw.Draw(m).text((x, y0 + y), w, font=f, fill=255); bb = m.getbbox()
            ws.append((starts[i] + V[i] * .9 * c / ch - .06 if i else -.3 + .5 * c / ch, bb, np.asarray(m.crop(bb)).astype('float32') / 255)); c += len(w)
        lines.append(ws)
    fo = f"{OUT}/{render.folder(d)}/Reel"; os.makedirs(fo, exist_ok=True); name = f"{fo}/TFOI_Day{n:03d}_{render.code(d['cat'])}_Reel"
    # sound: voice lines at their start times over our own music
    ins, flt = [], []
    for i in range(6): ins += ['-i', f'{VO}/{n:03d}_{i}.wav']; flt.append(f'[{i+1}:a]aresample=48000,adelay={int(starts[i]*1000)}[v{i}]')
    tr = MOOD.get(d['cat'], (n % 8 + 1,)); tr = tr[n % len(tr)]
    flt.append(''.join(f'[v{i}]' for i in range(6)) + f'amix=6:normalize=0,apad,atrim=0:{total:.2f},loudnorm=I=-16:TP=-2,aresample=48000[vo]')
    flt.append(f'[7:a]atrim=0:{total:.2f},loudnorm=I=-32:TP=-6,aresample=48000,afade=t=in:d=0.4,afade=t=out:st={total-1.2:.2f}:d=1.2[mu];[vo][mu]amix=2:normalize=0,alimiter=limit=0.95,pan=stereo|c0=c0|c1=c0[a]' )
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *ins, '-stream_loop', '-1', '-i', f'{MUSIC}/track_{tr:02d}.mp3', '-filter_complex', ';'.join(flt), '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '21', '-maxrate', '6M', '-bufsize', '9M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-t', f'{total:.2f}', '-movflags', '+faststart', name + '.mp4'], stdin=subprocess.PIPE)
    ends = starts[1:] + [total]; b0 = [0] + starts[1:]
    def shot(i, t):
        k = 0 if len(src) == 1 else min(len(src) - 1, [0, 0, 1, 1, len(src)-1, 0][i])
        return window(src[k], WW, WH, paths[i], min(1, max(0, (t - b0[i]) / (ends[i] - b0[i] + .3))))
    for fr in range(N):
        t = fr / FPS; i = max(j for j in range(6) if t >= b0[j]); g = shot(i, t); u = t - b0[i]
        if i and u < .3: g = cv2.addWeighted(shot(i-1, t), 1 - u / .3, g, u / .3, 0)
        if full:
            F = cv2.add(cv2.multiply(g, mul, scale=1/255), add); F[LY-2:LY+90][sig] = sigpx[sig]
        else:
            F = B.copy()
            if mask is None: F[WY:WY+WH, WX:WX+WW] = g
            else: cv2.copyTo(g, mask, F[WY:WY+WH, WX:WX+WW])
        for ts, (x0, y0, x1, y1), m in lines[i]:
            o = min(1, (t - ts) / .22)
            if o <= 0: continue
            r = F[TY+y0:TY+y1, TX+x0:TX+x1]; mm = (m * o)[..., None]; r[:] = (r * (1 - mm) + col * mm).astype('uint8')
        cv2.circle(F, (int(90 + 900 * t / total), LY + 1), 11, bgr(ink), -1, cv2.LINE_AA)
        ff.stdin.write(F.tobytes())
    ff.stdin.close(); assert ff.wait() == 0, n
    ts = lambda s: f'{int(s//3600):02d}:{int(s//60)%60:02d}:{int(s)%60:02d},{int(s*1000)%1000:03d}'
    open(name + '.srt', 'w').write('\n'.join(f'{i+1}\n{ts(starts[i])} --> {ts(starts[i]+V[i]+.2)}\n{L[i]}\n' for i in range(6)))
    return n, round(total, 1)

if __name__ == '__main__':
    ns = []
    for x in sys.argv[1].split(','): p, _, q = x.partition('-'); ns += range(int(p), int(q or p) + 1)
    with Pool(4) as p:
        for r in p.imap_unordered(build, ns): print(*r, flush=True)
