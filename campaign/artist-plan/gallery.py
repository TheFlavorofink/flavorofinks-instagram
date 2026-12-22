"""One phone-friendly page with every post: python3 gallery.py -> out/gallery/"""
import datetime as dt
import html
import os
from concurrent.futures import ProcessPoolExecutor

import build
from PIL import Image

G = os.path.join(build.HERE, 'out', 'gallery')
CSS = """
:root{color-scheme:light dark;--bg:light-dark(#f7f1e4,#101a30);--ink:light-dark(#16213f,#f4ecdb);--soft:light-dark(#51597a,#b9bfd4);--bar:light-dark(#16213f,#0a1122)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:76px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 'Jost',system-ui,sans-serif;overflow-x:clip}
header,main{max-width:1000px;margin:auto;padding:24px 16px 0}
h1{font-size:clamp(32px,8vw,48px);line-height:1.05;margin:0 0 10px}
header p{margin:0 0 20px;color:var(--soft);max-width:60ch}
nav{position:sticky;top:0;z-index:2;background:var(--bar);display:flex;gap:4px;justify-content:center;padding:8px}
nav a{color:#f4ecdb;text-decoration:none;padding:9px 14px;font-weight:600}
nav a:focus-visible,.row:focus-visible{outline:3px solid #e9a89f;outline-offset:2px}
h2{font-size:32px;margin:16px 0 0}
article{padding:28px 0 32px;border-bottom:1px solid color-mix(in srgb,var(--ink) 22%,transparent)}
h3{font-size:23px;line-height:1.2;margin:0}
article>p{margin:2px 0 12px;color:var(--soft)}
.row{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;margin-inline:-16px;padding-inline:16px;scroll-padding-inline:16px;padding-bottom:10px}
.row img{flex:none;width:min(74vw,300px);aspect-ratio:4/5;object-fit:cover;scroll-snap-align:start;background:color-mix(in srgb,var(--ink) 10%,transparent)}
.cap{max-width:62ch;margin-top:10px}.cap p{margin:0 0 8px}.cap p:last-child{color:var(--soft)}
"""


def strip(a):
    p, dest = a
    week, name = build.names(p)
    im = Image.new('RGB', (540 * 7, 675))
    for n in range(7):
        im.paste(Image.open(os.path.join(build.HERE, 'out', week, name, f'slide_{n + 1}.jpg')).resize((540, 675), Image.LANCZOS), (540 * n, 0))
    im.save(dest, quality=80, optimize=True, progressive=True)


if __name__ == '__main__':
    os.makedirs(G, exist_ok=True)
    e = lambda s: html.escape(s, quote=True)
    posts = build.load()
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(strip, [(p, os.path.join(G, p['date'] + '.jpg')) for p in posts]))
    months, body = [], ''
    for p in posts:
        d = dt.date.fromisoformat(p['date'])
        if f'{d:%B}' not in months:
            months.append(f'{d:%B}')
            body += f'<h2 id="{d:%B}">{d:%B %Y}</h2>'
        art = build.masters.ARTISTS[p['artist']][0]
        imgs = ''.join(f'<img src="{p["date"]}.jpg" loading="lazy" style="object-position:{k / 6 * 100:.3f}% 0" alt="{e(f"Slide {k + 1}: {t}. {n}")}">' for k, (t, n, m) in enumerate(p['pages']))
        cap = ''.join(f'<p>{e(x)}</p>' for x in build.caption(p).strip().split('\n\n'))
        body += (f'<article id="d{p["date"]}"><h3>{d:%A}, {d.day} {d:%B}</h3><p>{e(p["topic"])}, inspired by {e(art)}</p>'
                 f'<div class="row" tabindex="0" role="group" aria-label="Slides for {d.day} {d:%B}">{imgs}</div><div class="cap">{cap}</div></article>')
    nav = ''.join(f'<a href="#{m}">{m[:3]}</a>' for m in months)
    open(os.path.join(G, 'index.html'), 'w', encoding='utf8').write(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Three months of posts</title>'
        '<meta name="claude:search" content="A dated gallery of 90 Instagram carousels with journaling prompts, each in the look of a different famous artist. Scroll by date, swipe through the 7 slides of each post and read its caption. Also: content calendar, post preview.">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@400;600;700&display=swap">'
        f'<style>{CSS}</style></head><body><header><h1>Three months of posts</h1><p>90 carousels, one a day from 23 December 2026 to 22 March 2027. '
        f'Swipe each row sideways to see all 7 slides. The caption is under each post.</p></header><nav aria-label="Months">{nav}</nav><main>{body}</main></body></html>')
