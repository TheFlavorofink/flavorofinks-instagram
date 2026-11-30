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

def build(d):
    spec = json.load(open(f"{d}/reel.json"))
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
