"""The Flavor of Inks — Instagram carousel designer.

Usage:  python3 designer.py spec.json out_dir      (render)
        python3 designer.py --check spec.json     (validate copy limits only)
Builds one wide HTML canvas (n x 1080 by 1350), renders it with Playwright and
slices it into slide_1.png ... slide_n.png (1080x1350, 4:5 portrait).

Spec format (JSON):
{
  "cover":  {"kicker": "...", "title": "3 prompts for a", "script": "slower December", "sub": "..."},
  "slides": [
     {"kind": "prompt", "text": "...", "hint": "write it here...", "label": "This week's deep question" (optional)},
     {"kind": "tip", "title": "...", "text": "..."},
     {"kind": "promo", "title": "...", "text": "...", "cover_img": "path/to/cover.png", "badge": "New"}
  ],
  "cta": {"title": "Save this for", "script": "tonight", "items": [["Bold part.", " rest"], ...]}
}
"""
import json, math, random, sys, os, asyncio, html

W, H = 1080, 1350
PAL = dict(paper="#F6F3EE", paper2="#EEE7DF", plum="#3E2A35", plum_soft="#6E5A64",
           rose="#B4727A", blush="#EBD2CC", petal="#E2ABA6", petal2="#F2D6D1",
           sage="#97A88F", sage2="#B9C5AF", gold="#B9975B", line="#E3D6CE")

def esc(s):
    s = s.replace("...", "\u2026").replace("'", "\u2019")
    return html.escape(s, quote=False)

# ---------- botanical drawing ----------
def leaf(x, y, ang, L, Wd, fill, op):
    # leaf pointing along angle `ang` (degrees) from base (x,y)
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
            f'<path d="M0 0 Q {L*0.45:.1f} {-Wd:.1f} {L:.1f} 0 Q {L*0.45:.1f} {Wd:.1f} 0 0Z" fill="{fill}" opacity="{op}"/>'
            f'<path d="M2 0 L {L*0.85:.1f} 0" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="1.2"/></g>')

def blossom(x, y, r, rnd, main=None, light=None):
    main = main or PAL["petal"]; light = light or PAL["petal2"]
    n = rnd.choice([5, 5, 6])
    rot0 = rnd.uniform(0, 72)
    out = [f'<g transform="translate({x:.1f},{y:.1f})">']
    for i in range(n):
        a = rot0 + i * 360 / n
        out.append(f'<ellipse cx="0" cy="{-r*0.55:.1f}" rx="{r*0.42:.1f}" ry="{r*0.62:.1f}" '
                   f'transform="rotate({a:.1f})" fill="{main}" opacity=".62"/>')
    for i in range(n):
        a = rot0 + 36 + i * 360 / n
        out.append(f'<ellipse cx="0" cy="{-r*0.38:.1f}" rx="{r*0.26:.1f}" ry="{r*0.42:.1f}" '
                   f'transform="rotate({a:.1f})" fill="{light}" opacity=".75"/>')
    out.append(f'<circle r="{r*0.16:.1f}" fill="{PAL["gold"]}" opacity=".9"/>')
    for i in range(7):
        a = rnd.uniform(0, 2*math.pi); d = r * rnd.uniform(0.18, 0.3)
        out.append(f'<circle cx="{d*math.cos(a):.1f}" cy="{d*math.sin(a):.1f}" r="{r*0.035:.1f}" fill="{PAL["plum"]}" opacity=".35"/>')
    out.append('</g>')
    return "".join(out)

def bud(x, y, ang, s):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
            f'<ellipse cx="0" cy="{-s*0.6:.1f}" rx="{s*0.38:.1f}" ry="{s*0.62:.1f}" fill="{PAL["rose"]}" opacity=".55"/>'
            f'<path d="M0 0 Q {-s*0.45:.1f} {-s*0.35:.1f} {-s*0.15:.1f} {-s*0.75:.1f} M0 0 Q {s*0.45:.1f} {-s*0.35:.1f} {s*0.15:.1f} {-s*0.75:.1f}" '
            f'stroke="{PAL["sage"]}" stroke-width="2" fill="none"/></g>')

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    x = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
    y = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]
    dx = 3*u*u*(p1[0]-p0[0]) + 6*u*t*(p2[0]-p1[0]) + 3*t*t*(p3[0]-p2[0])
    dy = 3*u*u*(p1[1]-p0[1]) + 6*u*t*(p2[1]-p1[1]) + 3*t*t*(p3[1]-p2[1])
    return x, y, math.degrees(math.atan2(dy, dx))

def spray(ox, oy, rot, scale, seed):
    """A watercolour floral spray: curved stem, leaves, blossoms, buds, dots."""
    rnd = random.Random(seed)
    p0, p1, p2, p3 = (0, 0), (90, -60), (190, -40), (300, -150)
    out = [f'<g transform="translate({ox},{oy}) rotate({rot}) scale({scale})" filter="url(#wc)">']
    out.append(f'<path d="M{p0[0]} {p0[1]} C {p1[0]} {p1[1]}, {p2[0]} {p2[1]}, {p3[0]} {p3[1]}" '
               f'stroke="{PAL["sage"]}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    # side stem
    q = bez(p0, p1, p2, p3, 0.45)
    out.append(f'<path d="M{q[0]:.1f} {q[1]:.1f} Q {q[0]+40:.1f} {q[1]+70:.1f} {q[0]+120:.1f} {q[1]+80:.1f}" '
               f'stroke="{PAL["sage"]}" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    for i, t in enumerate([0.12, 0.22, 0.33, 0.52, 0.62, 0.74, 0.84]):
        x, y, a = bez(p0, p1, p2, p3, t)
        side = -1 if i % 2 else 1
        col = PAL["sage"] if i % 3 else PAL["sage2"]
        out.append(leaf(x, y, a + side * rnd.uniform(40, 62), rnd.uniform(46, 64), rnd.uniform(13, 18), col, round(rnd.uniform(.55, .8), 2)))
    out.append(blossom(p3[0], p3[1], 62, rnd))
    out.append(blossom(q[0] + 125, q[1] + 82, 44, rnd, PAL["blush"], "#FBE3DE"))
    x, y, a = bez(p0, p1, p2, p3, 0.68)
    out.append(blossom(x + 10, y - 48, 34, rnd))
    out.append(bud(*bez(p0, p1, p2, p3, 0.9)[:2], 20, 26))
    out.append(bud(q[0] + 40, q[1] + 52, 140, 20))
    for i in range(14):
        x = rnd.uniform(120, 360); y = rnd.uniform(-230, 20)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(2.5,5):.1f}" fill="{rnd.choice([PAL["gold"], PAL["rose"], PAL["petal"]])}" opacity=".55"/>')
    out.append('</g>')
    return "".join(out)

def vine(total_w):
    """A delicate vine that runs across every slide (rewards the swipe)."""
    base, amp = 1188, 14
    def y(x): return base + amp * math.sin(2 * math.pi * x / 1080 + 0.6)
    pts = " ".join(f"{x},{y(x):.1f}" for x in range(-20, total_w - 140, 6))
    out = [f'<polyline points="{pts}" fill="none" stroke="{PAL["sage"]}" stroke-width="2.4" stroke-linecap="round" opacity=".9"/>']
    rnd = random.Random(7)
    for i, x in enumerate(range(60, total_w - 200, 92)):
        slope = math.degrees(math.atan(amp * 2 * math.pi / 1080 * math.cos(2 * math.pi * x / 1080 + 0.6)))
        side = -1 if i % 2 else 1
        out.append(leaf(x, y(x), slope + side * 48 - (0 if side > 0 else 0), 30, 9, PAL["sage"] if i % 3 else PAL["sage2"], .75))
    end = total_w - 146
    out.append(f'<g filter="url(#wc)">{blossom(end, y(end), 26, rnd)}</g>')
    return f'<svg class="vine" width="{total_w}" height="{H}" viewBox="0 0 {total_w} {H}">{"".join(out)}</svg>'

# ---------- page pieces ----------
DROP = ('<svg width="24" height="31" viewBox="0 0 34 44"><path d="M17 2 C17 2 4 20 4 29 a13 13 0 0 0 26 0 '
        f'C30 20 17 2 17 2Z" fill="{PAL["rose"]}"/></svg>')
BRAND = f'<div class="brand">{DROP}<span>The Flavor of Inks</span></div>'
GRAIN = '<svg class="grain" width="1080" height="1350"><rect width="100%" height="100%" filter="url(#n)"/></svg>'

def flowers_svg(parts):
    return f'<svg class="flora" width="1080" height="1350" viewBox="0 0 1080 1350">{"".join(parts)}</svg>'

def cover(c, n):
    fl = flowers_svg([spray(1105, 20, 140, 0.95, 11), spray(-40, 1165, -10, 0.38, 12)])
    return f'''<section class="slide cover">{GRAIN}{fl}
      <div class="kicker">{esc(c["kicker"])}</div>{f'<div class="daybadge">{esc(c["badge"])}</div>' if c.get("badge") else ""}
      <h1>{esc(c["title"])}<span class="script">{esc(c["script"])}</span></h1>
      <p class="sub">{esc(c.get("sub",""))}</p>
      <div class="swipe">Swipe <span>&#8594;</span></div>{BRAND}</section>'''

NUM_WORDS = ["one", "two", "three", "four", "five", "six", "seven"]

def inner(s, i, n, idx):
    fl = flowers_svg([spray(1100, 0, 140, 0.64, 20 + i)])
    count = f'<div class="count">{i:02d} / {n:02d}</div>'
    if s["kind"] == "prompt":
        nl = s.get("lines") or (6 if len(s["text"]) < 60 else 5 if len(s["text"]) < 95 else 4)
        lines = "".join("<div></div>" for _ in range(nl))
        return f'''<section class="slide page">{GRAIN}{fl}<div class="kicker">{esc(s.get("label", "Prompt"))}</div>{count}
          <div class="num">no. {NUM_WORDS[idx]}</div>
          <p class="prompt">{esc(s["text"])}</p>
          <div class="lines"><span class="hand">{esc(s.get("hint","write it here..."))}</span>{lines}</div>{BRAND}</section>'''
    if s["kind"] == "tip":
        note = f'<div class="note"><span class="tape"></span>{esc(s["try"])}</div>' if s.get("try") else ""
        return f'''<section class="slide page">{GRAIN}{fl}<div class="kicker">Journaling tip</div>{count}
          <div class="num">no. {NUM_WORDS[idx]}</div>
          <h3>{esc(s["title"])}</h3><p class="body">{esc(s["text"])}</p>{note}{BRAND}</section>'''
    if s["kind"] == "promo":
        img = s.get("cover_img", "")
        badge = f'<div class="badge">{esc(s["badge"])}</div>' if s.get("badge") else ""
        return f'''<section class="slide page promo">{GRAIN}{fl}<div class="kicker">From our shelf</div>{count}
          <div class="book">{badge}<img src="file://{os.path.abspath(img)}"></div>
          <h3>{esc(s["title"])}</h3><p class="body">{esc(s["text"])}</p>
          <div class="where">{esc(s.get("where", "Find it on Amazon · link in bio"))}</div>{BRAND}</section>'''
    raise ValueError(s["kind"])

def cta(c, i, n):
    fl = flowers_svg([spray(1105, 10, 140, 0.78, 40)])
    items = "".join(f'<li><span class="dot"></span><span><b>{esc(b)}</b>{esc(r)}</span></li>' for b, r in c["items"])
    return f'''<section class="slide page">{GRAIN}{fl}<div class="kicker">Before you go</div><div class="count">{i:02d} / {n:02d}</div>
      <h2>{esc(c["title"])}<span class="script">{esc(c["script"])}</span></h2><ul class="cta">{items}</ul>{BRAND}</section>'''

CSS = f'''
*{{box-sizing:border-box;margin:0;padding:0}}
body{{height:1350px;position:relative;background:{PAL["paper"]};overflow:hidden;display:flex}}
.slide{{position:relative;flex:0 0 1080px;width:1080px;height:1350px;padding:112px 100px 0;overflow:hidden;color:{PAL["plum"]}}}
.page{{background:radial-gradient(ellipse at 15% 8%,#FFFAF7 0%,{PAL["paper"]} 50%,{PAL["paper2"]} 100%)}}
.cover{{background:radial-gradient(ellipse at 30% 35%,#F9EEEA 0%,#F1DCD6 60%,#E9CBC4 100%)}}
.grain{{position:absolute;inset:0;opacity:.16;mix-blend-mode:multiply;pointer-events:none}}
.flora{{position:absolute;inset:0;pointer-events:none}}
.kicker{{position:relative;font-family:'Jost';font-weight:500;font-size:24px;letter-spacing:.34em;text-transform:uppercase;color:{PAL["rose"]}}}
.count{{position:absolute;bottom:72px;right:100px;font-family:'Jost';font-weight:400;font-size:24px;letter-spacing:.2em;color:{PAL["plum_soft"]};opacity:.7}}
h1{{position:relative;font-family:'Cormorant Garamond';font-weight:600;font-size:112px;line-height:1.02;margin-top:190px;max-width:880px}}
.script{{display:block;font-family:'Parisienne';font-weight:400;color:{PAL["rose"]};line-height:1.05;letter-spacing:0}}
h1 .script{{font-size:150px;margin-top:6px;margin-left:-6px}}
.daybadge{{position:relative;display:inline-block;margin-top:36px;background:{PAL["rose"]};color:#fff;font-family:'Jost';font-weight:500;font-size:26px;letter-spacing:.24em;text-transform:uppercase;padding:14px 30px;border-radius:40px;box-shadow:0 6px 14px rgba(180,114,122,.25)}}
.sub{{position:relative;font-family:'Jost';font-weight:300;font-size:36px;line-height:1.5;margin-top:46px;max-width:720px;color:{PAL["plum_soft"]}}}
.swipe{{position:absolute;right:100px;bottom:250px;font-family:'Jost';font-weight:500;font-size:24px;letter-spacing:.3em;text-transform:uppercase;color:{PAL["rose"]}}}
.swipe span{{letter-spacing:0;font-size:30px}}
.num{{position:relative;display:inline-block;font-family:'Parisienne';font-size:120px;line-height:1;color:{PAL["rose"]};margin-top:90px;padding:0 26px 0 8px;z-index:0;isolation:isolate}}
.num::before{{content:"";position:absolute;left:-14px;right:-6px;top:44%;height:50px;background:repeating-linear-gradient(90deg,rgba(226,171,166,.30) 0 10px,rgba(226,171,166,.20) 10px 20px);transform:rotate(-2.5deg);z-index:-1;border-radius:2px}}
.prompt{{position:relative;font-family:'Cormorant Garamond';font-weight:600;font-size:74px;line-height:1.13;margin-top:22px;max-width:880px}}
.lines{{position:relative;margin-top:64px}}
.lines div{{height:76px;border-bottom:2px solid {PAL["line"]}}}
.hand{{position:absolute;top:10px;left:4px;font-family:'Caveat';font-size:52px;color:{PAL["rose"]};opacity:.85}}
h3{{position:relative;font-family:'Cormorant Garamond';font-weight:600;font-size:80px;line-height:1.08;margin-top:22px;max-width:880px}}
.body{{position:relative;font-family:'Jost';font-weight:300;font-size:42px;line-height:1.55;margin-top:40px;max-width:860px;color:{PAL["plum"]}}}
.promo .book{{position:relative;margin-top:56px;width:430px}}
.promo .book img{{width:430px;display:block;box-shadow:0 30px 60px rgba(75,58,66,.25),0 6px 14px rgba(75,58,66,.18)}}
.badge{{position:absolute;top:-22px;right:-40px;z-index:2;background:{PAL["rose"]};color:#fff;font-family:'Jost';font-weight:500;font-size:22px;letter-spacing:.2em;text-transform:uppercase;padding:12px 22px;border-radius:40px}}
.note{{position:relative;margin-top:64px;margin-left:30px;width:760px;background:#FFFDFB;padding:44px 48px 40px;transform:rotate(-1.6deg);box-shadow:0 14px 30px rgba(62,42,53,.10),0 2px 6px rgba(62,42,53,.08);font-family:'Caveat';font-size:52px;line-height:1.25;color:{PAL["rose"]}}}
.note .tape{{position:absolute;top:-22px;left:50%;width:180px;height:46px;margin-left:-90px;transform:rotate(3deg);background:repeating-linear-gradient(90deg,rgba(151,168,143,.45) 0 10px,rgba(151,168,143,.30) 10px 20px)}}
.where{{position:relative;margin-top:30px;font-family:'Caveat';font-size:48px;color:{PAL["rose"]}}}
h2{{position:relative;font-family:'Cormorant Garamond';font-weight:600;font-size:110px;line-height:1;margin-top:150px}}
h2 .script{{font-size:140px;margin-top:4px}}
.cta{{position:relative;margin-top:60px;list-style:none;max-width:860px}}
.cta li{{display:flex;gap:28px;align-items:flex-start;font-family:'Jost';font-weight:300;font-size:38px;line-height:1.4;padding:30px 0;border-bottom:2px solid {PAL["line"]}}}
.cta li:last-child{{border-bottom:0}}
.cta b{{font-weight:500}}
.dot{{flex:0 0 18px;height:18px;border-radius:50%;background:{PAL["petal"]};margin-top:18px;box-shadow:0 0 0 7px {PAL["petal2"]}}}
.brand{{position:absolute;left:100px;bottom:62px;display:flex;align-items:center;gap:14px;font-family:'Cormorant Garamond';font-style:italic;font-weight:600;font-size:38px;color:{PAL["plum"]}}}
.vine{{position:absolute;left:0;top:0;pointer-events:none;z-index:5}}
'''

DEFS = '''<svg width="0" height="0" style="position:absolute"><defs>
<filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>
<feColorMatrix values="0 0 0 0 .45  0 0 0 0 .35  0 0 0 0 .35  0 0 0 .8 0"/></filter>
<filter id="wc" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="3" result="t"/>
<feDisplacementMap in="SourceGraphic" in2="t" scale="5"/><feGaussianBlur stdDeviation=".35"/></filter></defs></svg>'''

LIMITS = {"cover.badge": 14, "cover.kicker": 40, "cover.title": 18, "cover.script": 15, "cover.sub": 80,
          "prompt.text": 110, "prompt.hint": 32, "tip.title": 48, "tip.text": 170, "tip.try": 70,
          "promo.title": 40, "promo.text": 150, "cta.title": 16, "cta.script": 12, "cta.bold": 28, "cta.rest": 48}

def validate(spec):
    errs = []
    def chk(key, val):
        if val and len(val) > LIMITS[key]:
            errs.append(f"{key} is {len(val)} chars (max {LIMITS[key]}): {val!r}")
    for k in ("badge", "kicker", "title", "script", "sub"):
        chk("cover." + k, spec["cover"].get(k, ""))
    if not 3 <= len(spec["slides"]) <= 8:
        errs.append("need 3-8 content slides")
    for s in spec["slides"]:
        for k in ("text", "hint", "title", "try"):
            if f"{s['kind']}.{k}" in LIMITS:
                chk(f"{s['kind']}.{k}", s.get(k, ""))
        if s["kind"] == "promo" and not os.path.exists(s.get("cover_img", "")):
            errs.append(f"promo cover image missing: {s.get('cover_img')}")
    chk("cta.title", spec["cta"]["title"]); chk("cta.script", spec["cta"]["script"])
    for b, r in spec["cta"]["items"]:
        chk("cta.bold", b); chk("cta.rest", r)
    return errs

def build_html(spec):
    n = 1 + len(spec["slides"]) + 1
    parts = [cover(spec["cover"], n)]
    for k, s in enumerate(spec["slides"]):
        parts.append(inner(s, k + 2, n, k))
    parts.append(cta(spec["cta"], n, n))
    return n, f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body style="width:{n*W}px">{DEFS}{"".join(parts)}{vine(n*W)}</body></html>'''

async def render(html_path, n, out_dir):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W * n, "height": H})
        await pg.goto(f"file://{html_path}")
        await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(400)
        # overflow check: nothing may run into the vine/footer zone
        over = await pg.evaluate("""() => {
            const bad = [];
            document.querySelectorAll('.slide').forEach((sl, i) => {
              const lim = sl.classList.contains('cover') ? 1010 : 1135;
              const x0 = sl.getBoundingClientRect().left;
              sl.querySelectorAll('.prompt,.body,h1,h2,h3,.cta,.lines,.sub,.note,.where,.book').forEach(e => {
                const r = e.getBoundingClientRect();
                if (r.bottom > lim || r.right - x0 > 1000) bad.push(`slide ${i+1}: ${e.className || e.tagName}`);
              });
            });
            return bad; }""")
        for i in range(n):
            await pg.screenshot(path=f"{out_dir}/slide_{i+1}.png", clip={"x": W*i, "y": 0, "width": W, "height": H})
        await b.close()
        return over

if __name__ == "__main__":
    if sys.argv[1] == "--check":          # validate copy only, no rendering
        errs = validate(json.load(open(sys.argv[2])))
        print(json.dumps({"ok": not errs, "errors": errs}, indent=1)); sys.exit(1 if errs else 0)
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    errs = validate(spec)
    if errs:
        print(json.dumps({"ok": False, "errors": errs}, indent=1)); sys.exit(1)
    os.makedirs(out, exist_ok=True)
    n, doc = build_html(spec)
    hp = os.path.abspath(f"{out}/carousel.html"); open(hp, "w").write(doc)
    over = asyncio.run(render(hp, n, out))
    # export Instagram-ready JPEGs
    from PIL import Image
    for i in range(1, n + 1):
        Image.open(f"{out}/slide_{i}.png").convert("RGB").save(f"{out}/slide_{i}.jpg", quality=92)
        os.remove(f"{out}/slide_{i}.png")
    print(json.dumps({"ok": not over, "slides": n, "overflow": over}))
