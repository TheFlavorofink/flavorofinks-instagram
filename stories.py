"""The Flavor of Inks: Instagram story frames (1080x1920) in the brand style.

Usage: python3 stories.py stories.json out_dir
       python3 stories.py --light posts/<DATE>     (renders light.json "stories" into story_1.jpg … story_3.jpg)
stories.json: {"<name>": [frame, frame, ...], ...}
Frame kinds:
  {"kind": "title", "kicker": "...", "title": "...", "script": "...", "sub": "..."}
  {"kind": "list",  "kicker": "...", "title": "...", "script": "...", "items": [["Bold", " rest"], ...] or ["plain", ...], "footer": "..."}
  {"kind": "note",  "kicker": "...", "title": "...", "script": "...", "note": "...", "lines": 3, "hint": "..."}
  {"kind": "share", "kicker": "...", "title": "...", "script": "...", "img": "posts/<DATE>/slide_1.jpg", "footer": "..."}
Text limits (checked): title 18, script 18, sub 120, note 110, hint 30, footer 50, each list item 80 characters.
Safe zone: nothing important above y=250 or below y=1580 (Instagram's own buttons sit there).
"""
import json, os, sys, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from designer import spray, PAL, DEFS, esc
GRAIN = '<svg class="grain" width="1080" height="1920"><rect width="100%" height="100%" filter="url(#n)"/></svg>'

W, H = 1080, 1920
DROP = ('<svg width="24" height="31" viewBox="0 0 34 44"><path d="M17 2 C17 2 4 20 4 29 a13 13 0 0 0 26 0 '
        f'C30 20 17 2 17 2Z" fill="{PAL["rose"]}"/></svg>')

CSS = f'''*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;color:{PAL["plum"]}}}
.bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 30% 30%,#FBF3F0 0%,#F1DCD6 62%,#E9CBC4 100%)}}
.bg.paper{{background:radial-gradient(ellipse at 20% 15%,#FFFAF7 0%,{PAL["paper"]} 55%,{PAL["paper2"]} 100%)}}
.grain{{position:absolute;inset:0;opacity:.14;mix-blend-mode:multiply}}
.flora{{position:absolute;inset:0}}
.wrap{{position:absolute;left:100px;right:100px;top:270px;bottom:470px;display:flex;flex-direction:column;justify-content:center}}
.kicker{{font-family:'Jost';font-weight:500;font-size:28px;letter-spacing:.34em;text-transform:uppercase;color:{PAL["rose"]}}}
h1{{font-family:'Cormorant Garamond';font-weight:600;font-size:116px;line-height:1.02;margin-top:60px}}
.script{{display:block;font-family:'Parisienne';font-weight:400;font-size:var(--ss,136px);line-height:1.08;color:{PAL["rose"]};margin-left:-4px}}
.sub{{font-family:'Jost';font-weight:300;font-size:44px;line-height:1.5;margin-top:56px;color:{PAL["plum_soft"]}}}
ul{{list-style:none;margin-top:60px}}
li{{display:flex;gap:30px;font-family:'Jost';font-weight:300;font-size:44px;line-height:1.4;padding:34px 0;border-bottom:2px solid {PAL["line"]}}}
li:last-child{{border-bottom:0}} li b{{font-weight:500}}
.dot{{flex:0 0 20px;height:20px;border-radius:50%;background:{PAL["petal"]};margin-top:20px;box-shadow:0 0 0 8px {PAL["petal2"]}}}
.footer{{font-family:'Caveat';font-size:58px;color:{PAL["rose"]};margin-top:44px}}
.note{{position:relative;margin-top:70px;background:#FFFDFB;padding:60px 56px 50px;transform:rotate(-1.4deg);
  box-shadow:0 16px 34px rgba(62,42,53,.10),0 2px 6px rgba(62,42,53,.08);font-family:'Cormorant Garamond';font-weight:600;font-size:64px;line-height:1.16}}
.tape{{position:absolute;top:-24px;left:50%;width:200px;height:50px;margin-left:-100px;transform:rotate(3deg);
  background:repeating-linear-gradient(90deg,rgba(151,168,143,.45) 0 10px,rgba(151,168,143,.30) 10px 20px)}}
.lines{{margin-top:40px;position:relative}} .lines div{{height:72px;border-bottom:2px solid {PAL["line"]}}}
.hand{{position:absolute;top:8px;left:2px;font-family:'Caveat';font-size:50px;color:{PAL["rose"]};font-weight:400}}
.shot{{margin:56px auto 0;width:560px;transform:rotate(-2deg)}} .shot img{{width:560px;display:block;box-shadow:0 26px 50px rgba(62,42,53,.22),0 4px 12px rgba(62,42,53,.14)}}
.brand{{position:absolute;left:0;right:0;top:1500px;display:flex;justify-content:center;align-items:center;gap:14px;
  font-family:'Cormorant Garamond';font-style:italic;font-weight:600;font-size:40px}}
'''

def frame(f, i):
    paper = "paper" if f["kind"] != "title" else ""
    flora = f'<svg class="flora" width="{W}" height="{H}">{spray(1110, 40 if i % 2 else 120, 140, 0.95, 50 + i)}{spray(-30, 1760, -15, 0.6, 70 + i)}</svg>'
    head = f'<div class="kicker">{esc(f["kicker"])}</div><h1>{esc(f["title"])}<span class="script" style="--ss:{136 if len(f['script']) <= 13 else 112}px">{esc(f["script"])}</span></h1>'
    if f["kind"] == "title":
        body = f'<p class="sub">{esc(f["sub"])}</p>'
    elif f["kind"] == "list":
        lis = "".join(f'<li><span class="dot"></span><span><b>{esc(it[0])}</b>{esc(it[1])}</span></li>' if isinstance(it, list)
                      else f'<li><span class="dot"></span><span>{esc(it)}</span></li>' for it in f["items"])
        body = f'<ul>{lis}</ul>' + (f'<div class="footer">{esc(f["footer"])}</div>' if f.get("footer") else "")
    elif f["kind"] == "share":
        body = (f'<div class="shot"><img src="file://{os.path.abspath(f["img"])}"></div>'
                + (f'<div class="footer">{esc(f["footer"])}</div>' if f.get("footer") else ""))
    else:
        lines = "".join("<div></div>" for _ in range(f.get("lines", 3)))
        body = (f'<div class="note"><span class="tape"></span>{esc(f["note"])}</div>'
                + (f'<div class="lines"><span class="hand">{esc(f["hint"])}</span>{lines}</div>' if f.get("hint") else ""))
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{DEFS}'
            f'<div class="bg {paper}"></div>{GRAIN}{flora}<div class="wrap">{head}{body}</div>'
            f'<div class="brand">{DROP}<span>The Flavor of Inks</span></div></body></html>')

LIM = {"title": 18, "script": 18, "sub": 120, "note": 110, "hint": 30, "footer": 50}

def validate(spec):
    errs = []
    for name, frames in spec.items():
        for i, f in enumerate(frames, 1):
            for k, mx in LIM.items():
                if len(f.get(k, "")) > mx:
                    errs.append(f"{name} {i}: {k} is {len(f[k])} chars (max {mx})")
            for it in f.get("items", []):
                t = "".join(it) if isinstance(it, list) else it
                if len(t) > 80: errs.append(f"{name} {i}: list item over 80 chars")
            if f["kind"] == "share" and not os.path.exists(f.get("img", "")):
                errs.append(f"{name} {i}: image not found {f.get('img')}")
    return errs

async def main(spec, out):
    from playwright.async_api import async_playwright
    from PIL import Image
    os.makedirs(out, exist_ok=True); problems = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, frames in spec.items():
            for i, f in enumerate(frames, 1):
                pg = await b.new_page(viewport={"width": W, "height": H})
                hp = os.path.abspath(f"{out}/_frame.html"); open(hp, "w").write(frame(f, i))
                await pg.goto(f"file://{hp}"); await pg.evaluate("document.fonts.ready")
                await pg.evaluate("Promise.all([...document.images].map(im => im.complete ? 1 : new Promise(r => { im.onload = im.onerror = r; })))")
                await pg.wait_for_timeout(250)
                broken = await pg.evaluate("[...document.images].filter(im => !im.naturalWidth).length")
                if broken: problems.append(f"{name} {i}: image failed to load")
                bottom = await pg.evaluate("document.querySelector('.wrap').getBoundingClientRect().bottom")
                if bottom > 1460: problems.append(f"{name} {i}: content ends at {bottom:.0f}px (max 1460)")
                png = f"{out}/{name}_{i}.png"; await pg.screenshot(path=png); await pg.close()
                Image.open(png).convert("RGB").save(png[:-4] + ".jpg", quality=92); os.remove(png)
        await b.close()
    if os.path.exists(f"{out}/_frame.html"): os.remove(f"{out}/_frame.html")
    print(json.dumps({"ok": not problems, "problems": problems}))

if __name__ == "__main__":
    if sys.argv[1] == "--light":
        d = sys.argv[2]; light = json.load(open(f"{d}/light.json"))
        spec, outdir = {"story": light["stories"]}, d
        if len(light.get("story_alt", [])) != len(light["stories"]) or len(light.get("threads", [])) != len(light["stories"]):
            print(json.dumps({"ok": False, "problems": ["light.json needs one story_alt and one threads text per story"]})); sys.exit(1)
        bad = [i for i, t in enumerate(light["threads"], 1) if len(t) > 480]
        if bad:
            print(json.dumps({"ok": False, "problems": [f"threads text {i} is over 480 characters" for i in bad]})); sys.exit(1)
    else:
        spec, outdir = json.load(open(sys.argv[1])), sys.argv[2]
    errs = validate(spec)
    if errs:
        print(json.dumps({"ok": False, "problems": errs}, indent=1)); sys.exit(1)
    asyncio.run(main(spec, outdir))
