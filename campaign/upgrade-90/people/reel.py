"""python3 reel.py 1-90   Each day's 1080x1920 Reel: pen drawings that fill with watercolour, words appearing with the voice, our own music, .srt subtitles.
Voice lines come from VO (one WAV per line, free Kokoro voice); the timing follows the voice."""
import math, os, re, subprocess, sys, wave
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import paint, render, scenes, slides
cv2.setNumThreads(1)
VO, OUT, FPS, W, H = os.environ.get('VO', '/tmp/work/vo'), render.OUT, 30, 1080, 1920
MUSIC = os.path.join(slides.HERE, '../../../content/music'); INK = (58, 34, 24)
MOOD = {'Grief & Remembrance': (3, 5), "Mother's Story": (1, 7), "Father's Story": (2, 7), "Grandmother's Story": (1, 5)}
HA, RB = slides.FONTS + '/homemade-apple.ttf', slides.FONTS + '/reenie-beanie.ttf'
TX, TY, TW, TH = 60, 300, 960, 490; AY, AH = 792, 776          # words, picture
curly = lambda t: re.sub(r'(^|\s)"', r'\1“', t).replace('"', '”').replace("'", '’')
def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

def layout(text, start):
    words = curly(text).split()
    def wrap(f, width):
        sp = f.getlength(' '); rows, row, x = [], [], 0
        for w in words:
            l = f.getlength(w)
            if row and x + l > width: rows.append((row, x - sp)); row, x = [], 0
            row.append((w, x)); x += l + sp
        return rows + [(row, x - sp)]
    for px in range(start, 50, -4):
        f = ImageFont.truetype(HA, px); lh = int(px * 1.34); rows = wrap(f, TW - 40)
        if len(rows) * lh <= TH - 40 and max(r[1] for r in rows) <= TW - 30: break
    for width in range(300, TW - 40, 20):         # narrowest block with the same number of rows: no lonely last word
        q = wrap(f, width)
        if len(q) == len(rows) and max(r[1] for r in q) <= TW - 30: rows = q; break
    y0 = (TH - len(rows) * lh) // 2
    return [(w, (TW - rw) / 2 + x, y0 + r * lh) for r, (row, rw) in enumerate(rows) for w, x in row], f

def picture(n, k):
    return [cv2.resize(cv2.imread(f'{scenes.ART}/{n:03d}_{k}{s}.jpg'), (900, 780), interpolation=cv2.INTER_AREA) for s in ('_i', '')]

def book(files):
    """The real covers and pages stay real photos, on a wash."""
    w = cv2.resize(cv2.imread(slides.AS + '/half_blush.jpg'), (900, 660)); im = np.full((780, 900, 3), 255, 'uint8'); im[60:720] = w
    o = Image.fromarray(im[..., ::-1]); P = [Image.open(f).convert('RGB') for f in files]
    for p in P: p.thumbnail((820 // len(P) - 30, 620))
    x = (900 - sum(p.width for p in P) - 30 * (len(P) - 1)) // 2
    for p in P: o.paste((205, 195, 190), (x + 8, (780 - p.height) // 2 + 12, x + 8 + p.width, (780 - p.height) // 2 + 12 + p.height)); o.paste(p, (x, (780 - p.height) // 2)); x += p.width + 30
    a = np.asarray(o)[..., ::-1].copy(); return [a, a]

def build(n):
    d = render.day(n); L = d['reel']; V = [dur(f'{VO}/{n:03d}_{i}.wav') for i in range(6)]; starts, t = [], .12
    for v in V: starts.append(t); t += v + .34
    total = t + 1.35; N = int(total * FPS); a, _ = (d.update(sc=scenes.load()[n]), slides.accents(d))[1]
    pics = [picture(n, k) for k in ((0, 4, 1, 3, 6, 2) if n % 2 else (0, 1, 4, 5, 6, 2))]
    if d['product']: pics[0] = book(d['books']); pics[3] = book([d['pages'][{28: 'mom_look', 48: 'dad_look'}.get(n, 'pair')]])
    base = cv2.imread(slides.AS + '/paper1920.jpg'); wy = lambda x: 1566 + 7 * math.sin(x / 260) + 4 * math.sin(x / 97)
    cv2.polylines(base, [np.array([(x * 16, int(wy(x) * 16)) for x in range(-10, W + 11, 6)])], False, INK, 4, cv2.LINE_AA, 4)
    im = Image.fromarray(base[..., ::-1]); q = ImageDraw.Draw(im); q.text((70, 1592), 'the flavor of inks', font=ImageFont.truetype(RB, 60), fill=INK[::-1], stroke_width=1, stroke_fill=INK[::-1])
    f = ImageFont.truetype(RB, 64); c = d['cat'].lower(); q.text(((W - f.getlength(c)) / 2, 232), c, font=f, fill=INK[::-1], stroke_width=1, stroke_fill=INK[::-1]); B = np.asarray(im)[..., ::-1].copy()
    col = np.array(INK, 'float32'); lines = []
    for i, l in enumerate(L):
        pos, f = layout(l, 112 if i == 0 else 104); tot = sum(len(w[0]) for w in pos); ch = 0; ws = []
        for w, x, y in pos:
            m = Image.new('L', (W, TH + 80), 0); ImageDraw.Draw(m).text((TX + x, y), w, font=f, fill=255, stroke_width=1, stroke_fill=255); bb = m.getbbox()
            ws.append((starts[i] + V[i] * .9 * ch / tot - .06 if i else -.3 + .5 * ch / tot, bb, np.asarray(m.crop(bb)).astype('float32') / 255)); ch += len(w)
        lines.append(ws)
    fo = f"{OUT}/{render.folder(d)}/Reel"; os.makedirs(fo, exist_ok=True); name = f"{fo}/TFOI_Day{n:03d}_{render.code(d['cat'])}_Reel"
    ins, flt = [], []
    for i in range(6): ins += ['-i', f'{VO}/{n:03d}_{i}.wav']; flt.append(f'[{i+1}:a]aresample=48000,adelay={int(starts[i]*1000)}[v{i}]')
    tr = MOOD.get(d['cat'], (n % 8 + 1,)); tr = tr[n % len(tr)]
    flt.append(''.join(f'[v{i}]' for i in range(6)) + f'amix=6:normalize=0,apad,atrim=0:{total:.2f},loudnorm=I=-16:TP=-2,aresample=48000[vo]')
    flt.append(f'[7:a]atrim=0:{total:.2f},loudnorm=I=-32:TP=-6,aresample=48000,afade=t=in:d=0.4,afade=t=out:st={total-1.2:.2f}:d=1.2[mu];[vo][mu]amix=2:normalize=0,alimiter=limit=0.95,pan=stereo|c0=c0|c1=c0[a]')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *ins, '-stream_loop', '-1', '-i', f'{MUSIC}/track_{tr:02d}.mp3', '-filter_complex', ';'.join(flt), '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '20', '-maxrate', '6M', '-bufsize', '9M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-t', f'{total:.2f}', '-movflags', '+faststart', name + '.mp4'], stdin=subprocess.PIPE)
    ends = starts[1:] + [total]; b0 = [0] + starts[1:]; X, Y = np.meshgrid(np.linspace(-1, 1, 900, dtype='float32'), np.linspace(-1, 1, 780, dtype='float32'))
    grow = [np.clip(.62 * np.hypot(X - sx, Y - .2) + .5 * paint.noise(1 + i % 3, *paint.CLOUD)[100*i:100*i+780, 100:1000], 0, 1.7) for i, sx in enumerate((-.3, .3, -.2, .2, -.4, .1))]
    paperart = B[AY:AY+AH].copy()
    def shot(i, t):
        u = t - b0[i]; ink, full = pics[i]; p = min(1, (u + (.25 if i == 0 else 0)) / 1.15)
        if p < 1:
            e = p * p * (3 - 2 * p); m = np.clip((e * 2.1 - grow[i]) * 5, 0, 1); m8 = (m * 255).astype('uint8')[..., None].repeat(3, 2); g = cv2.add(cv2.multiply(full, m8, scale=1/255), cv2.multiply(ink, 255 - m8, scale=1/255))
        else: g = full
        z = .94 + .05 * min(1, u / (ends[i] - b0[i] + .3)); r = .5 * math.sin(t * 1.5 + i); M = cv2.getRotationMatrix2D((450, 780), r, z); M[0, 2] += 90; M[1, 2] += AH - 780 + 2
        return cv2.warpAffine(g, M, (W, AH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    for fr in range(N):
        t = fr / FPS; i = max(j for j in range(6) if t >= b0[j]); g = shot(i, t); u = t - b0[i]
        if i and u < .3: g = cv2.addWeighted(shot(i-1, t), 1 - u / .3, g, u / .3, 0)
        F = B.copy(); F[AY:AY+AH] = cv2.multiply(paperart, g, scale=1/255)
        for ts, (x0, y0, x1, y1), m in lines[i]:
            o = min(1, (t - ts) / .22)
            if o <= 0: continue
            r = F[TY+y0:TY+y1, x0:x1]; mm = (m * o)[..., None]; r[:] = (r * (1 - mm) + col * mm).astype('uint8')
        x = 70 + 940 * t / total; cv2.circle(F, (int(x), int(wy(x))), 13, (88, 156, 208), -1, cv2.LINE_AA); cv2.circle(F, (int(x), int(wy(x))), 13, INK, 3, cv2.LINE_AA)
        ff.stdin.write(F.tobytes())
    ff.stdin.close(); assert ff.wait() == 0, n
    ts = lambda s: f'{int(s//3600):02d}:{int(s//60)%60:02d}:{int(s)%60:02d},{int(s*1000)%1000:03d}'
    open(name + '.srt', 'w').write('\n'.join(f'{i+1}\n{ts(starts[i])} --> {ts(starts[i]+V[i]+.2)}\n{L[i]}\n' for i in range(6)))
    return n, round(total, 1)

if __name__ == '__main__':
    with Pool(int(os.environ.get('JOBS', 4))) as p:
        for r in p.imap_unordered(build, render.days(sys.argv[1])): print(*r, flush=True)
