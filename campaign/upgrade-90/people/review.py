"""python3 review.py PAGE_DIR   Rebuilds the review page: the new look first, the museum version of each day one tap away (its N.webp and N.mp4 stay as they are)."""
import base64, concurrent.futures as cf, csv, datetime as dt, glob, html, io, os, re, subprocess, sys
from PIL import Image
import render
P = sys.argv[1]; e = html.escape; REC = render.BUILD + '/../records/'
C = list(csv.DictReader(open(REC + 'calendar.csv', encoding='utf-8-sig'))); F = render.slides.FONTS
def media(d):
    n = int(d['Day']); p = glob.glob(f'{render.OUT}/*/*/TFOI_Day{n:03d}_*')[0]; s = sorted(glob.glob(p + '/Carousel/*.png')); W = Image.new('RGB', (len(s) * 440 + 928, 540), '#F8F3E7'); x = 0
    for g, w in ((s, 432), (sorted(glob.glob(p + '/Story/*.png')), 304)):
        for f in g: W.paste(Image.open(f).convert('RGB').resize((w, 540), Image.LANCZOS), (x, 0)); x += w + 8
    W.save(f'{P}/w{n}.webp', 'WEBP', quality=78, method=4); b = io.BytesIO(); Image.open(glob.glob(p + '/Reel/*Cover.png')[0]).convert('RGB').resize((270, 480), Image.LANCZOS).save(b, 'WEBP', quality=70)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', glob.glob(p + '/Reel/*.mp4')[0], '-vf', 'scale=432:768,fps=24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-c:a', 'aac', '-b:a', '56k', '-ac', '1', '-movflags', '+faststart', f'{P}/w{n}.mp4'], check=True)
    cap = open(glob.glob(p + '/*_Caption.txt')[0]).read().strip(); th = re.search(r'\*\*Main post\*\*\s*(.+?)\s*\*\*', open(glob.glob(p + '/*_Threads.md')[0]).read(), re.S)[1]; return n, len(s), cap, th, base64.b64encode(b.getvalue()).decode()
def main():
    font = lambda f: 'data:font/ttf;base64,' + base64.b64encode(open(f'{F}/{f}.ttf', 'rb').read()).decode(); js = 'data:font/woff2;base64,' + base64.b64encode(open(render.BUILD + '/web-fonts/js.woff2', 'rb').read()).decode()
    with cf.ProcessPoolExecutor(4) as ex: M = {r[0]: r for r in ex.map(media, C)}
    cats = sorted({d['Category'] for d in C}); wk = {}; f = lambda s: (lambda x: f'{x.day} {x:%b}')(dt.date.fromisoformat(s)); body = ''
    for d in C: wk.setdefault((int(d['Day']) - 1) // 7, []).append(d)
    def block(n, k, pre, poster, name):
        return f"""<div class='sc' tabindex='0' role='group' aria-label='{name} carousel, scroll sideways'><div class='cr' style='--w:{k*440-8};--x:0;--t:{k*440+928}'><img loading='lazy' src='{pre}{n}.webp' alt='Day {n} carousel, {k} slides'></div></div>
<div class='two'><video controls preload='none' playsinline {f"poster='data:image/webp;base64,{poster}'" if poster else ''} width='432' height='768' src='{pre}{n}.mp4' aria-label='Day {n} Reel'></video><div class='sc st' tabindex='0' role='group' aria-label='Story frames'><div class='cr' style='--w:928;--x:{k*440};--t:{k*440+928}'><img loading='lazy' src='{pre}{n}.webp' alt='Day {n} Story, 3 frames'></div></div></div>"""
    for w, ds in wk.items():
        body += f"<section class='wk' id='w{w+1}'><h2>Week {w+1} <span>{f(ds[0]['Date'])} to {f(ds[-1]['Date'])}</span></h2>"
        for d in ds:
            n, k, cap, th, po = M[int(d['Day'])]
            body += f"""<article data-c="{e(d['Category'])}"><header><p class='meta'><b>Day {n}</b> {d['Weekday']} {f(d['Date'])}<span>{e(d['Category'])}</span></p><h3>{e(d['Hook'])}</h3></header>{block(n, k, 'w', po, 'New look')}
<details><summary>Caption</summary><p class='t'>{e(cap)}</p></details><details><summary>Threads</summary><p class='t'>{e(th)}</p></details><details><summary>Compare with the museum version</summary><div class='mu'>{block(n, k, '', '', 'Museum version')}</div></details></article>"""
        body += '</section>'
    page = f"""<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>90-Day Content Review</title><meta name='claude:search' content='Review page for 90 days of Instagram content by The Flavor of Inks. Carousels, Reels, Stories, captions and Threads texts in the watercolour look with drawn people, each next to its museum painting version.'><style>
@font-face{{font-family:Ha;src:url({font('homemade-apple')})}}@font-face{{font-family:Js;src:url({js});font-weight:300 600}}
:root{{color-scheme:light;--ink:#18223A;--pa:#F8F3E7;--cr:#FFFDF7;--ln:#DDD2BE;--br:#944B44}}*{{box-sizing:border-box}}body{{margin:0;background:var(--pa);color:var(--ink);font:400 17px/1.55 Js,system-ui,sans-serif}}
main{{max-width:1080px;margin:auto;padding:32px 20px 80px}}h1,h2,h3{{font-weight:400;margin:0;text-wrap:balance}}h1,h2{{font-family:Ha,cursive;line-height:1.4}}h1{{font-size:clamp(30px,7vw,50px)}}.in{{max-width:60ch;margin:14px 0 0}}
nav{{position:sticky;top:env(safe-area-inset-top,0px);z-index:2;background:var(--pa);display:flex;gap:10px;padding:14px 0;margin-top:26px;border-bottom:1px solid var(--ln)}}select{{flex:1;min-width:0;max-width:280px;font:inherit;font-size:16px;color:inherit;background:var(--cr);border:1px solid var(--ln);border-radius:6px;padding:11px 10px}}
.wk h2{{font-size:30px;padding:44px 0 6px}}.wk h2 span{{font:400 17px Js,sans-serif;margin-left:8px;color:var(--br)}}.wk{{scroll-margin-top:60px}}article{{padding:26px 0 30px;border-top:1px solid var(--ln)}}.meta{{margin:0 0 4px;font-size:15px}}.meta b{{font-weight:600;margin-right:6px}}.meta span{{color:var(--br);margin-left:12px}}h3{{font-size:23px;font-weight:500;line-height:1.3;margin-bottom:14px}}
.sc{{overflow-x:auto;-webkit-overflow-scrolling:touch;--h:min(400px,96vw)}}.st{{--h:min(340px,76vw)}}.cr{{overflow:hidden;height:var(--h);width:calc(var(--h)*var(--w)/540)}}.cr img{{display:block;height:var(--h);width:calc(var(--h)*var(--t)/540);max-width:none;margin-left:calc(var(--h)*var(--x)/-540)}}.two{{display:flex;gap:16px;margin-top:14px}}video{{height:min(340px,76vw);width:auto;aspect-ratio:9/16;background:var(--ink);flex:none;border-radius:4px}}.st{{min-width:0}}
details{{margin-top:10px}}summary{{cursor:pointer;padding:6px 0;font-weight:500}}.t{{white-space:pre-line;max-width:62ch;margin:4px 0 10px;overflow-wrap:anywhere}}.mu{{padding-top:8px}}[hidden]{{display:none!important}}:focus-visible{{outline:2px solid var(--br);outline-offset:2px}}
</style></head><body><main><h1>90 days, now with people</h1><p class='in'>23 December 2026 to 22 March 2027. The words are the same. The pictures are watercolor drawings of people. Swipe the pictures sideways and tap a Reel to play it. Under each day you can open the museum version to compare. These are small previews, and the full-size files are in your project folder. Nothing is scheduled.</p>
<nav aria-label='Find a day'><select id='w' aria-label='Go to week'>{''.join(f"<option value='w{w+1}'>Week {w+1}, {f(d[0]['Date'])}</option>" for w, d in wk.items())}</select><select id='c' aria-label='Show topic'><option value=''>All topics</option>{''.join(f'<option>{e(c)}</option>' for c in cats)}</select></nav>{body}</main>
<script>const q=s=>document.querySelectorAll(s),w=document.getElementById('w'),c=document.getElementById('c');w.onchange=()=>{{c.value='';show();document.getElementById(w.value).scrollIntoView()}};function show(){{q('article').forEach(a=>a.hidden=!!c.value&&a.dataset.c!==c.value);q('.wk').forEach(s=>s.hidden=!s.querySelector('article:not([hidden])'))}}c.onchange=()=>{{show();scrollTo(0,0)}};document.addEventListener('play',x=>q('video').forEach(v=>v!==x.target&&v.pause()),true)</script></body></html>"""
    open(P + '/index.html', 'w').write(page)
if __name__ == '__main__': main()
