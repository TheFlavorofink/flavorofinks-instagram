"""The Flavor of Inks: short Reels (1080x1920, about 11 seconds) in the brand style, with original soft music.

Usage: python3 reel.py posts/<DATE>          (reads posts/<DATE>/reel.json, writes reel.mp4 and reel_cover.jpg)
reel.json:
{
  "scenes": [  three story frames in stories.py format, shown in order, e.g.
    {"kind": "title", "kicker": "...", "title": "...", "script": "...", "sub": "..."},      <- the hook (first 3 seconds)
    {"kind": "note",  "kicker": "...", "title": "...", "script": "...", "note": "...", "hint": "...", "lines": 2},
    {"kind": "title", "kicker": "...", "title": "Save this for", "script": "tonight", "sub": "Follow for a gentle prompt every day"}
  ],
  "caption": "...", "alt": "..."
}
The music is generated here from scratch (soft chords and a music-box melody), so it is original and free to use.

"Journal with me" style (set "style": "journal_with_me"): the middle scene shows a prompt on a taped note and a
handwritten answer appearing line by line on ruled paper, with a pen following the words:
  "scenes": [ {hook frame}, {"kind": "write", "kicker": "...", "prompt": "...", "lines": ["...", "...", "..."]}, {cta frame} ]
Up to 4 handwritten lines, each at most 34 characters, written as a sample answer in first person.
"""
import json, os, sys, asyncio, subprocess, random
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stories

SR = 44100
DUR = [3.6, 5.6, 3.8]   # seconds per scene
XF = 0.7                # crossfade between scenes

def music(seconds, seed, path):
    rnd = random.Random(seed)
    t = np.arange(int(seconds * SR)) / SR
    out = np.zeros_like(t)
    def note(f, start, length, amp, harmonics=(1, .35, .12), attack=.8, release=1.6):
        i0, n = int(start * SR), int((length + release) * SR)
        tt = np.arange(n) / SR
        env = np.minimum(1, tt / attack) * np.where(tt < length, 1, np.exp(-(tt - length) * 3 / release))
        w = sum(a * np.sin(2 * np.pi * f * k * tt) for k, a in enumerate(harmonics, 1))
        seg = out[i0:i0 + n]; seg += (amp * env * w)[:len(seg)]
    # gentle progression (C major family), each chord ~2.9s
    prog = [[261.63, 329.63, 392.00, 493.88], [220.00, 261.63, 329.63, 392.00],
            [174.61, 220.00, 261.63, 329.63], [196.00, 246.94, 293.66, 392.00]]
    rnd.shuffle(prog[1:])
    step = 2.9
    for i in range(int(seconds / step) + 1):
        for f in prog[i % 4]:
            note(f / 2, i * step, step, .045)
            note(f, i * step + .05, step, .03, harmonics=(1, .2))
    # music-box melody, pentatonic
    scale = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.5]
    tt = .4
    while tt < seconds - 1.2:
        note(rnd.choice(scale), tt, .25, .05, harmonics=(1, .5, .25, .1), attack=.01, release=1.4)
        tt += rnd.choice([.45, .6, .75, .9])
    # soft reverb
    ir_t = np.arange(int(1.8 * SR)) / SR
    ir = np.random.default_rng(seed).standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2) * .02
    ir[0] = 1
    wet = np.convolve(out, ir)[:len(out)]
    mix = .65 * out + .35 * wet
    fade = int(1.2 * SR)
    mix[:fade] *= np.linspace(0, 1, fade); mix[-fade:] *= np.linspace(1, 0, fade)
    mix = mix / (np.abs(mix).max() + 1e-9) * .5
    stereo = np.stack([mix, np.roll(mix, int(.012 * SR))], axis=1)
    wavfile.write(path, SR, (stereo * 32767).astype(np.int16))

WRITE_CSS = """
.wrapw{position:absolute;left:100px;right:100px;top:300px}
.promptw{position:relative;margin-top:46px;background:#FFFDFB;padding:56px 54px 48px;transform:rotate(-1.2deg);
  box-shadow:0 16px 34px rgba(62,42,53,.10),0 2px 6px rgba(62,42,53,.08);font-family:'Cormorant Garamond';font-weight:600;font-size:62px;line-height:1.16;color:#3E2A35}
.ruled{position:relative;margin-top:80px}
.row{height:96px;border-bottom:2px solid #E3D6CE;position:relative}
.hw{position:absolute;left:6px;bottom:8px;font-family:'Caveat';font-size:66px;color:#7A4652;white-space:nowrap;display:inline-block;clip-path:inset(0 100% 0 0)}
.pen{position:absolute;width:70px;height:70px;transform:rotate(-35deg);transform-origin:10% 90%;opacity:0}
"""
PEN = ('<svg class="pen" id="pen" viewBox="0 0 70 70"><path d="M6 64 L14 46 L52 8 L62 18 L24 56 Z" fill="#B4727A"/>'
       '<path d="M6 64 L14 46 L24 56 Z" fill="#3E2A35"/><path d="M48 12 L58 22" stroke="#F6F3EE" stroke-width="3"/></svg>')

def write_page(f):
    from designer import PAL, DEFS, esc, spray
    rows = "".join(f'<div class="row"><span class="hw">{esc(t)}</span></div>' for t in f["lines"])
    rows += '<div class="row"></div>' * max(0, 5 - len(f["lines"]))
    flora = f'<svg class="flora" width="1080" height="1920">{spray(1110, 40, 140, 0.95, 61)}{spray(-30, 1760, -15, 0.6, 62)}</svg>'
    js = """<script>
    function setProgress(p){
      const hs=[...document.querySelectorAll('.hw')]; const lens=hs.map(h=>h.textContent.length);
      const total=lens.reduce((a,b)=>a+b,0); let chars=Math.min(total, p*total/0.88); const pen=document.getElementById('pen');
      let penSet=false; const base=document.querySelector('.ruled').getBoundingClientRect();
      hs.forEach((h,i)=>{ const f=Math.max(0,Math.min(1,chars/lens[i])); chars-=lens[i];
        h.style.clipPath='inset(0 '+(100-f*100)+'% 0 0)';
        if(!penSet && f<1){ const r=h.getBoundingClientRect(); pen.style.left=(r.left-base.left+r.width*f-8)+'px';
          pen.style.top=(r.top-base.top+r.height-62)+'px'; pen.style.opacity=f>0||i>0?1:0; penSet=true; } });
      if(!penSet) pen.style.opacity=0; }
    </script>"""
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{stories.CSS}{WRITE_CSS}</style></head><body>{DEFS}'
            f'<div class="bg paper"></div>{stories.GRAIN}{flora}<div class="wrapw"><div class="kicker">{esc(f["kicker"])}</div>'
            f'<div class="promptw"><span class="tape"></span>{esc(f["prompt"])}</div><div class="ruled">{rows}{PEN}</div></div>'
            f'<div class="brand">{stories.DROP}<span>The Flavor of Inks</span></div>{js}</body></html>')

async def write_frames(f, outdir, seconds=6.4, fps=15):
    from playwright.async_api import async_playwright
    hp = os.path.abspath(f"{outdir}/_write.html"); open(hp, "w").write(write_page(f))
    n = int(seconds * fps)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto(f"file://{hp}"); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
        for i in range(n):
            await pg.evaluate(f"setProgress({i/(n-1):.4f})")
            await pg.screenshot(path=f"{outdir}/w_{i:03d}.png", type="png")
        await b.close()
    os.remove(hp)
    return n / fps

def build_write(d, spec):
    scenes = spec["scenes"]; w = scenes[1]; errs = []
    if len(scenes) != 3 or w.get("kind") != "write": errs.append("journal_with_me needs 3 scenes with a 'write' scene in the middle")
    if not 1 <= len(w.get("lines", [])) <= 4: errs.append("write scene needs 1-4 lines")
    errs += [f"line too long (max 34): {t}" for t in w.get("lines", []) if len(t) > 34]
    if len(w.get("prompt", "")) > 110: errs.append("prompt over 110 characters")
    errs += stories.validate({"reel": [scenes[0], scenes[2]]})
    if errs:
        print(json.dumps({"ok": False, "problems": errs}, indent=1)); sys.exit(1)
    tmp = f"{d}/_reel"; os.makedirs(tmp, exist_ok=True)
    asyncio.run(stories.main({"scene": [scenes[0], scenes[2]]}, tmp))
    wdur = asyncio.run(write_frames(w, tmp))
    d1, d3 = 2.8, 3.4
    total = d1 + wdur + d3 - 2 * XF
    music(total + .1, hash(d) % 1000, f"{tmp}/music.wav")
    zoom = lambda i, dur: f"[{i}:v]scale=1296:2304,zoompan=z='1+0.04*on/{int(dur*30)}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1,format=yuv420p[v{i}]"
    filters = [zoom(0, d1), "[1:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p[v1]", zoom(2, d3).replace("[2:v]", "[2:v]")]
    off1 = d1 - XF; off2 = off1 + wdur - XF
    filters.append(f"[v0][v1]xfade=transition=fade:duration={XF}:offset={off1}[x1]")
    filters.append(f"[x1][v2]xfade=transition=fade:duration={XF}:offset={off2},fade=t=in:st=0:d=0.4[vout]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-framerate", "30", "-loop", "1", "-t", f"{d1}", "-i", f"{tmp}/scene_1.jpg",
           "-framerate", "15", "-i", f"{tmp}/w_%03d.png",
           "-framerate", "30", "-loop", "1", "-t", f"{d3}", "-i", f"{tmp}/scene_2.jpg",
           "-i", f"{tmp}/music.wav", "-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "3:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", f"{d}/reel.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(f"{tmp}/scene_1.jpg", f"{d}/reel_cover.jpg")
    for f in os.listdir(tmp): os.remove(f"{tmp}/{f}")
    os.rmdir(tmp)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{d}/reel.mp4"],
                         capture_output=True, text=True).stdout.strip()
    print(json.dumps({"ok": True, "style": "journal_with_me", "video": f"{d}/reel.mp4", "seconds": round(float(dur), 1)}))

def build(d):
    spec = json.load(open(f"{d}/reel.json"))
    if spec.get("style") == "journal_with_me":
        return build_write(d, spec)
    scenes = spec["scenes"]
    errs = stories.validate({"reel": scenes})
    if len(scenes) != 3: errs.append("reel.json needs exactly 3 scenes")
    if errs:
        print(json.dumps({"ok": False, "problems": errs}, indent=1)); sys.exit(1)
    tmp = f"{d}/_reel"; os.makedirs(tmp, exist_ok=True)
    asyncio.run(stories.main({"scene": scenes}, tmp))
    total = sum(DUR) - XF * (len(DUR) - 1)
    music(total + .1, hash(d) % 1000, f"{tmp}/music.wav")
    inputs, filters = [], []
    for i, dur in enumerate(DUR):
        inputs += ["-framerate", "30", "-loop", "1", "-t", f"{dur}", "-i", f"{tmp}/scene_{i+1}.jpg"]
        frames = int(dur * 30)
        filters.append(f"[{i}:v]scale=1296:2304,zoompan=z='1+0.05*on/{frames}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1,format=yuv420p[v{i}]")
    off1 = DUR[0] - XF; off2 = off1 + DUR[1] - XF
    filters.append(f"[v0][v1]xfade=transition=fade:duration={XF}:offset={off1}[x1]")
    filters.append(f"[x1][v2]xfade=transition=fade:duration={XF}:offset={off2},fade=t=in:st=0:d=0.4[vout]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", f"{tmp}/music.wav",
           "-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "3:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", f"{d}/reel.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(f"{tmp}/scene_1.jpg", f"{d}/reel_cover.jpg")
    for f in os.listdir(tmp): os.remove(f"{tmp}/{f}")
    os.rmdir(tmp)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{d}/reel.mp4"],
                         capture_output=True, text=True).stdout.strip()
    print(json.dumps({"ok": True, "video": f"{d}/reel.mp4", "seconds": round(float(dur), 1)}))

if __name__ == "__main__":
    build(sys.argv[1])
