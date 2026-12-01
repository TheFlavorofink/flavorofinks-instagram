"""Make one small contact sheet of a day's images, so the team can check every slide and story in a single look.
Usage: python3 contact.py posts/<DATE>   ->  posts/<DATE>/_contact.jpg (not committed)"""
import glob, os, sys
from PIL import Image
d = sys.argv[1]
slides = sorted(glob.glob(f"{d}/slide_*.jpg"), key=lambda p: int(p.rsplit("_", 1)[1].split(".")[0]))
slides += sorted(glob.glob(f"{d}/evening/slide_*.jpg"), key=lambda p: int(p.rsplit("_", 1)[1].split(".")[0]))
stories = sorted(glob.glob(f"{d}/story_*.jpg"))
extra = [f"{d}/reel_cover.jpg"] if os.path.exists(f"{d}/reel_cover.jpg") else []
tiles = [(p, (288, 360)) for p in slides] + [(p, (203, 360)) for p in stories + extra]
w = sum(sz[0] + 8 for _, sz in tiles[:8]) or 300
rows, row, x = [], [], 0
for p, sz in tiles:
    if x + sz[0] > max(w, 2400): rows.append(row); row, x = [], 0
    row.append((p, sz)); x += sz[0] + 8
if row: rows.append(row)
W = max(sum(sz[0] + 8 for _, sz in r) for r in rows); H = len(rows) * 368
sheet = Image.new("RGB", (W, H), "white")
for ri, r in enumerate(rows):
    x = 0
    for p, sz in r:
        sheet.paste(Image.open(p).convert("RGB").resize(sz), (x, ri * 368)); x += sz[0] + 8
sheet.save(f"{d}/_contact.jpg", quality=80)
print(f"{d}/_contact.jpg", f"{len(slides)} slides, {len(stories)} stories, reel cover: {bool(extra)}")
