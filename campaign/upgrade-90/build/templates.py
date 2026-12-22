"""python3 templates.py   Builds the editable template library (HTML + example PNG), highlight covers and profile picture."""
import json, os, re, shutil, subprocess
from PIL import Image
import content, render, slides, stories, art as A
from slides import C, K, H1, BD, art, fit, mono, foot, url, esc
OUT = render.OUT + '/Templates'; HLO = render.OUT + '/Highlights'
D, P = content.load(), render.plan()
def day(n, tpl=None):
    d, a = render.prepare(n, D, P); d = dict(d); d['tpl'] = tpl or d['tpl']; return d, a
BK = lambda k: url(render.HERE + f'/books/{k}.jpg')
def mini(n, idx, tpl=None):
    d, a = day(n, tpl); d['slides'] = [d['slides'][i] for i in idx] + [d['slides'][-1]]; h, k = slides.page(d, a); return re.search(r"<div id='strip'>(.*)</div>", h, re.S)[1], 1080 * k, 1350
def sq(bg, x, dark=False): return f"<div class='s{' dark' if dark else ''}' style='background:{C[bg]}'>{x}{foot(0, 5, dark).replace('{bg}', C[bg])}</div>", 1080, 1350
def tall(bg, x, dark=False): return stories.frame(C[bg], dark, x), 1080, 1920
top = lambda t, dark=False: f"<div class='abs' style='left:96px;right:96px;top:84px;display:flex;justify-content:space-between;align-items:center'>{K(t)}{mono(dark)}</div>"
cov = lambda k, l, t, w, r=0: f"<img class='abs' src='{BK(k)}' style='left:{l}px;top:{t}px;width:{w}px;height:{int(w*1.5)}px;object-fit:cover;border-radius:3px 8px 8px 3px;box-shadow:0 24px 50px rgba(30,42,58,.38);transform:rotate({r}deg)'>"
pg = lambda k, t, h=640: f"<img class='abs' src='{BK(k)}' style='left:96px;top:{t}px;width:888px;height:{h}px;object-fit:contain;filter:drop-shadow(0 20px 34px rgba(30,42,58,.3))'>"
def build():
    T = []; add = lambda name, purpose, style, r: T.append((name, purpose, style, r))
    for i, (nm, pu, st, a) in enumerate([
        ('Emotional-Full-Painting', 'Feelings, memories, grief', 'one painting fills the cover', (21, [0, 1])), ('Editorial-Panel', 'Teaching with a strong picture', 'painting on top, words on paper', (16, [1, 3])),
        ('Arch-Window', 'Calm self-care topics', 'painting in an arched window', (26, [0, 1])), ('Flower-Plate', 'Gentle, light topics', 'one botanical drawing on paper', (34, [1, 2])),
        ('Side-Strip', 'Lists of questions', 'a narrow strip of a painting', (47, [1, 4])), ('Circle', 'Women, seasons, reviews', 'round window with thin gold rings', (29, [1, 3])),
        ('Book-Cover', 'Journaling how-to', 'the painting on a notebook cover', (23, [1, 2])), ('Letter-Envelope', 'Thank-yous and letters', 'painting as a card in an envelope', (30, [1, 3], 'post')),
        ('Wide-Band', 'Places, travel, community', 'a wide painting across the middle', (37, [1, 4])), ('Pick-One', 'Games and quick answers', 'numbered picture', (61, [0, 2])),
        ('Myth-and-Truth', 'Correcting a common idea', 'light half and navy half', (27, [0, 3])), ('This-or-That', 'Choices and matching', 'two halves with "or" between them', (32, [0, 1]))], 1): add(f'Carousel-{i:02d}_{nm}', pu, st, mini(*a))
    d1, a1 = day(1); d6, a6 = day(6); d13, a13 = day(13); d19, a19 = day(19)
    f = lambda h: (h, 1080, 1920)
    add('ReelCover-01_Full-Painting', 'Most Reels', 'painting with a navy fade', f(stories.opener(d1, a1, True))); add('ReelCover-02_Flower', 'Light topics', 'drawing on paper', f(stories.opener(d6, a6, True)))
    add('ReelCover-03_Journals', 'Reels about the journals', 'both covers', f(stories.opener(d13, a13, True)))
    add('ReelCover-04_Arch', 'Calm topics', 'arched window', tall('ivory', f"<div class='abs' style='left:96px;top:286px'>{K(d19['cat'], 'font-size:34px')}</div>" + fit('left:96px;width:888px;top:370px', H1(d19['hook'], 132), 440) + art(a19, 'left:190px;top:850px;width:700px;height:710px;border-radius:350px 350px 0 0')))
    add('ReelCover-05_Words-Only', 'One strong sentence', 'navy, no picture', tall('navy', f"<div class='abs num' style='left:86px;top:420px;font-size:320px'>&ldquo;</div>" + fit('left:96px;width:888px;top:660px', H1('Slow is still a direction.', 170), 700), True))
    for i, (nm, pu, n) in enumerate([('Poll', 'Two answers', 26), ('Quiz', 'Three or four answers', 65), ('Question', 'Written answers', 40), ('Slider', 'How much, how loud, how often', 36)], 1):
        d, a = day(n); add(f'Story-{i:02d}_{nm}', pu, 'answers printed, sticker goes on top', f(stories.ask(d, a)))
    d, a = day(21); add('Story-05_Closing', 'Last frame, sends people to the post', 'painting above, navy below', f(stories.close(d, a)))
    add('Product-01_Hook-and-Cover', 'Start of a product post', 'journal under a sentence about the person', sq('cream', top('Our journals') + fit('left:96px;width:888px;top:172px', H1('She\'ll never write her life story. She might answer one question.', 112), 360) + cov('mom_cover', 320, 560, 440)))
    add('Product-02_Look-Inside', 'Show real pages', 'open pages on navy', sq('navy', pg('mom_look', 110) + fit('left:96px;width:888px;top:800px', H1('12 chapters, from childhood to today', 98) + BD('160+ prompts and 16 framed photo pages.', 46, 'margin-top:22px'), 410), True))
    li = ''.join(f"<div style='display:flex;gap:34px;align-items:baseline;padding:25px 0;border-top:2px solid #d5c9b2'><span class='num' style='font-size:60px;width:50px;flex:none'>{j}</span>{BD(t, 52)}</div>" for j, t in enumerate(('A birthday with a zero in it', 'A retirement with quiet mornings', 'Someone who tells the same great stories'), 1))
    add('Product-03_Gift-Reasons', 'Gift ideas for any country', 'numbered list', sq('mist', fit('left:96px;width:888px;top:150px', H1('Good reasons to give one', 114, 'margin-bottom:52px') + li, 1040)))
    add('Product-04_One-Prompt-From-The-Book', 'Give a page away', 'prompt with writing lines', sq('ivory', top('From the journal') + ''.join(f"<div class='abs' style='left:96px;right:96px;top:{q}px;height:2px;background:#d8ccb5'></div>" for q in (820, 920, 1020, 1120)) + fit('left:96px;width:888px;top:230px', H1('What did your kitchen smell like when you were ten?', 124), 540)))
    add('Product-05_Link-Story', 'Story with a link sticker', 'cover with room for the sticker under it', tall('cream', fit('left:96px;width:888px;top:290px', H1('Ask him what his first job paid.', 128), 420) + cov('dad_cover', 330, 740, 420) + "<div class='abs b' style='left:96px;right:96px;top:1420px;text-align:center;font-size:42px;color:#84693A'>Link sticker goes here</div>"))
    add('Collection-01_The-Pair', 'Announce both journals', 'two covers side by side', sq('ivory', top('Our journals') + fit('left:96px;width:888px;top:172px', H1('One for each side of the story', 122), 330) + cov('mom_cover', 150, 590, 380) + cov('dad_cover', 550, 604, 380)))
    add('Collection-02_New-In', 'A new journal joins the collection', 'navy with one cover', sq('navy', top('New', True) + fit('left:96px;width:888px;top:172px', H1('A new journal is here', 128), 300) + cov('dad_cover', 320, 540, 440, -2), True))
    d, a = day(83); add('Collection-03_Painting-and-Covers', 'Collection post with art', 'painting behind both covers', sq('ivory', art(a, 'left:0;top:0;width:1080px;height:760px') + cov('mom_cover', 190, 330, 330) + cov('dad_cover', 560, 330, 330) + fit('left:96px;width:888px;top:870px', H1('Two journals, one family', 112) + BD('Both are linked in our bio.', 46, 'margin-top:22px'), 330)))
    add('Preview-01_Open-Pages', 'Inside one journal', 'pages above, facts below', sq('cream', pg('dad_look', 110) + fit('left:96px;width:888px;top:800px', H1('He holds the pen. You ask.', 104) + BD('A page for his signature dish, too.', 46, 'margin-top:22px'), 410)))
    add('Preview-02_Cover-and-Pages', 'Cover and pages together', 'cover on top of the open pages', sq('sand', pg('mom_look', 520, 600) + cov('mom_cover', 120, 420, 250, -4) + fit('left:96px;width:888px;top:110px', H1('Look through it before you decide', 112), 280)))
    add('Preview-03_Facts', 'Size, pages and formats', 'plain facts, no price', sq('ivory', top('The facts') + fit('left:96px;width:888px;top:190px', H1('The Woman Behind the Word Mom', 104, 'margin-bottom:36px') + ''.join(f"<div style='padding:24px 0;border-top:2px solid #d5c9b2'>{BD(t, 50)}</div>" for t in ('6 x 9 in, 176 pages', '12 chapters, more than 160 prompts', 'Family tree, timeline and letters', '16 framed photo pages', 'Paperback or printable PDF')), 1000)))
    return T
def main():
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT + '/assets'); os.makedirs(OUT + '/examples'); os.makedirs(HLO, exist_ok=True); jobs = []; guide = []; T = build()
    fonts = slides.CSS
    for name, pu, st, (h, w, hh) in T:
        doc = f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{name}</title>\n<!-- {name}\nPurpose: {pu}\nArt style: {st}\nEdit: open in a browser and click any text to change it, or edit the words in this file. Swap a picture by replacing the file name in assets/.\nColours: see 01-Brand-Guidelines.md. Fonts: Cormorant Garamond, Jost, Caveat (all SIL OFL). -->\n<style>{fonts}\n[data-fs]:hover{{outline:2px dashed #B49A67}}</style></head><body><div id='strip'>{h}</div><script>document.querySelectorAll('[data-fs]').forEach(e=>e.contentEditable=true);</script></body></html>"
        for u in set(re.findall(r'file://([^\'")]+)', doc)):
            b = os.path.basename(u); shutil.copy(u, f'{OUT}/assets/{b}') if not os.path.exists(f'{OUT}/assets/{b}') else None; doc = doc.replace('file://' + u, 'assets/' + b)
        open(f'{OUT}/{name}.html', 'w', encoding='utf8').write(doc); jobs.append(dict(n=0, html=f'{OUT}/{name}.html', out=f'{OUT}/examples/{name}.png', w=w, h=hh, scale=.5)); guide.append((name, pu, st, f'{w//1080} x 1080 x {hh}' if w > 1080 else f'1080 x {hh}'))
    ICON = {'Start Here': 34, 'Our Journals': 28, 'Book Previews': 23, 'Her Story': 6, 'His Story': 42, 'Journaling': 46, 'Gratitude': 52, 'Self-Growth': 41, 'Together': 45, 'Remembering': 25, 'Gift Ideas': 30, 'About Us': 61}
    for i, (nm, n) in enumerate(ICON.items(), 1):
        d, a = day(n); plate = a['kind'] == 'plate'
        im = art(a, 'left:250px;top:670px;width:580px;height:580px', pos=[50, 50]) if plate else art(a, 'left:210px;top:630px;width:660px;height:660px;border-radius:50%', 120)
        x = im + f"<div class='abs' style='left:180px;top:600px;width:720px;height:720px;border-radius:50%;border:5px solid {C['gold']}'></div>"
        f = f'{HLO}/_{i}.html'; open(f, 'w').write(f"<!doctype html><meta charset='utf-8'><style>{slides.CSS}</style><div id='strip'><div class='s' style='height:1920px;background:{C['cream' if plate else 'ivory']}'>{x}</div></div>"); jobs.append(dict(n=0, html=f, out=f"{HLO}/TFOI_Highlight{i:02d}_{nm.replace(' ', '-')}.png", w=1080, h=1920, scale=1))
    f = f'{HLO}/_p.html'; open(f, 'w').write(f"<!doctype html><meta charset='utf-8'><style>{slides.CSS}</style><div id='strip'><div class='s' style='height:1080px;background:{C['ivory']}'><div class='abs' style='left:190px;top:190px'>{mono(False, 700)}</div></div></div>"); jobs.append(dict(n=0, html=f, out=f'{HLO}/TFOI_Profile_Picture.png', w=1080, h=1080, scale=1))
    json.dump(dict(jobs=jobs, fit=slides.FIT), open('/tmp/work/tjobs.json', 'w')); subprocess.run(['node', render.HERE + '/shoot.js', '/tmp/work/tjobs.json'], check=True)
    for f in os.listdir(HLO):
        if f[0] == '_': os.remove(f'{HLO}/{f}')
    open(OUT + '/Template-Guide.md', 'w').write(f"# {len(guide)} editable templates\n\nOpen any `.html` file in a browser, click a text and type. Pictures are in `assets/`. A finished example of each one is in `examples/`. To save a picture, take a full-size screenshot of the page, or ask Claude to export it.\n\nAll use the same colours, fonts, 96-pixel side margins and signature line from the brand guide. Headlines are 96 to 132 pixels, small text never under 34. The logo is always the FI ring at the top and the name under the gold line.\n\n| Template | Use it for | Art style | Size |\n|---|---|---|---|\n" + '\n'.join('| ' + ' | '.join(g) + ' |' for g in guide) + '\n')
    print(len(guide), 'templates')
if __name__ == '__main__': main()
