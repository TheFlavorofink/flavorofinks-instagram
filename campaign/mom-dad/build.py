import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

IN = sys.argv[1]
OUT = sys.argv[2]
FONTS = sys.argv[3]
os.makedirs(OUT, exist_ok=True)

IVORY = (246, 241, 231)
NAVY = (30, 42, 58)
BRASS = (180, 154, 103)
SAND = (230, 220, 203)
CHAR = (51, 51, 51)

def font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f

SERIF = lambda s, w=500: font("CormorantGaramond[wght].ttf", s, w)
ITAL = lambda s, w=500: font("CormorantGaramond-Italic[wght].ttf", s, w)
SANS = lambda s, w=400: font("Jost[wght].ttf", s, w)

def img(name):
    return Image.open(os.path.join(IN, name)).convert("RGB")

P = {
    "mom_inside": "1f83994a-tool_result_391217198465649967.png",
    "mom_look": "4728db48-tool_result_2515251322545294651.png",
    "mom_cover": "54f87b2b-tool_result_1678442759083577815.png",
    "dad_sq": "60bebe7f-tool_result_1433079430702516750.png",
    "dad_cover": "7541139d-tool_result_7576950035266492195.png",
    "mom_sq": "a2791ede-tool_result_8814434404841160639.png",
    "dad_look": "ba758543-tool_result_2268695481598512119.png",
    "pair": "eb4d9a75-tool_result_660893254791753048.png",
    "dad_inside": "fc85aacf-tool_result_2119944526011438264.png",
}

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def ctext(d, y, text, f, fill, W, maxw=900, gap=1.18):
    for line in wrap(d, text, f, maxw):
        w = d.textlength(line, font=f)
        d.text(((W - w) / 2, y), line, font=f, fill=fill)
        y += int(f.size * gap)
    return y

def rule(d, y, W, w=160):
    d.line([((W - w) / 2, y), ((W + w) / 2, y)], fill=BRASS, width=2)
    d.ellipse([(W / 2 - 4, y - 4), (W / 2 + 4, y + 4)], fill=BRASS)

def footer(d, W, H, n, total):
    f = SANS(22, 400)
    d.text((60, H - 70), "THE FLAVOR OF INKS", font=f, fill=NAVY, spacing=4)
    t = f"{n} / {total}"
    d.text((W - 60 - d.textlength(t, font=f), H - 70), t, font=f, fill=BRASS)

def paste_photo(c, im, box_w, y, x=None):
    r = box_w / im.width
    im = im.resize((box_w, int(im.height * r)), Image.LANCZOS)
    x = (c.width - box_w) // 2 if x is None else x
    sh = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([30, 34, im.width + 30, im.height + 34], fill=(30, 42, 58, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    c.paste(sh, (x - 30, y - 30), sh)
    c.paste(im, (x, y))
    return y + im.height

# ---------- Carousel 1080x1350 ----------
W, H = 1080, 1350
TOTAL = 7

def slide(n, kicker, head, sub, photo, sub_italic=True):
    c = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(c)
    y = 110
    if kicker:
        f = SANS(24, 500)
        k = " ".join(kicker.upper())
        d.text(((W - d.textlength(k, font=f)) / 2, y), k, font=f, fill=BRASS)
        y += 60
    y = ctext(d, y, head, SERIF(58, 500), NAVY, W, 900)
    y += 14
    rule(d, y + 10, W); y += 40
    if sub:
        y = ctext(d, y, sub, ITAL(36, 500) if sub_italic else SANS(28, 300), NAVY, W, 880, 1.3)
    y = max(y + 40, 520)
    paste_photo(c, img(P[photo]), 1000, y)
    footer(d, W, H, n, TOTAL)
    return c

slides = []
# 1 hook
c = Image.new("RGB", (W, H), IVORY); d = ImageDraw.Draw(c)
y = 120
y = ctext(d, y, "Before they were Mom & Dad,", SERIF(70, 500), NAVY, W, 960)
y = ctext(d, y + 4, "they had whole lives you never asked about.", ITAL(52, 500), BRASS, W, 920, 1.2)
rule(d, y + 30, W)
pair = img(P["pair"]).crop((0, 0, 760, 720))
paste_photo(c, pair, 860, 470)
footer(d, W, H, 1, TOTAL)
slides.append(c)
slides.append(slide(2, "For Mom", "The Woman Behind the Word Mom", "Her childhood, her dreams, the love she gave and the lessons she wants to pass on, in her own words.", "mom_cover"))
slides.append(slide(3, "What's inside", "12 chapters, from childhood to today", "160+ prompts and keepsake pages, 16 framed photo pages, a family tree, a life timeline, letters and a family recipe.", "mom_inside"))
slides.append(slide(4, "A look inside", "Gentle questions, room to write, a frame for every photo", "Tender questions are marked with a small moon, so they can be skipped freely.", "mom_look"))
slides.append(slide(5, "For Dad", "The Man Behind the Word Dad", "The boy he was, the dreams he chased, the work he did and the love he showed.", "dad_cover"))
slides.append(slide(6, "What's inside", "Same 12 chapters, written for him", "160+ prompts, 16 framed photo pages, a family tree, a life timeline, letters and a Dad's Signature Dish page.", "dad_inside"))
# 7 CTA
c = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(c)
y = 150
f = SANS(24, 500); k = " ".join("GIVE IT THIS CHRISTMAS")
d.text(((W - d.textlength(k, font=f)) / 2, y), k, font=f, fill=BRASS); y += 80
y = ctext(d, y, "Give it now. Get it back one day, full of their stories.", SERIF(64, 500), IVORY, W, 900)
rule(d, y + 30, W); y += 80
for line in ["Paperback, 6 x 9 in, 176 pages", "Now on Amazon", "Link in bio"]:
    y = ctext(d, y, line, SANS(34, 300), IVORY, W, 900, 1.5) + 8
sq = img(P["mom_sq"]).resize((380, 380), Image.LANCZOS); c.paste(sq, (130, 860))
sq = img(P["dad_sq"]).resize((380, 380), Image.LANCZOS); c.paste(sq, (570, 860))
f = SANS(22, 400); d.text((60, H - 70), "THE FLAVOR OF INKS", font=f, fill=IVORY)
t = f"{TOTAL} / {TOTAL}"; d.text((W - 60 - d.textlength(t, font=f), H - 70), t, font=f, fill=BRASS)
slides.append(c)
for i, s in enumerate(slides, 1):
    s.save(os.path.join(OUT, f"carousel-{i:02d}.jpg"), quality=92)

# ---------- Story 1080x1920 ----------
SW, SH = 1080, 1920
c = Image.new("RGB", (SW, SH), IVORY); d = ImageDraw.Draw(c)
y = 230
f = SANS(28, 500); k = " ".join("A CHRISTMAS GIFT FOR MOM & DAD")
d.text(((SW - d.textlength(k, font=f)) / 2, y), k, font=f, fill=BRASS); y += 80
y = ctext(d, y, "Before they were Mom & Dad", SERIF(80, 500), NAVY, SW, 960)
y = ctext(d, y + 10, "Two guided journals for the stories only they can tell.", ITAL(46, 500), NAVY, SW, 900, 1.25)
paste_photo(c, img(P["pair"]).crop((0, 0, 760, 720)), 900, y + 60)
ctext(d, 1560, "Printable PDF $14.99 · tap the link", SANS(32, 300), NAVY, SW, 900)
c.save(os.path.join(OUT, "story.jpg"), quality=92)

# ---------- Reel frames 1080x1920 ----------
frames = [
    ("Before she was Mom,", "she was a girl with dreams of her own.", "mom_sq"),
    ("Before he was Dad,", "he was a boy with dreams of his own.", "dad_sq"),
    ("12 chapters. 160+ prompts.", "16 framed photo pages.", "mom_inside"),
    ("Room for every story", "and every photo.", "dad_look"),
    ("Give it this Christmas.", "Get it back full of their stories.", "pair"),
]
for i, (a, b, ph) in enumerate(frames, 1):
    c = Image.new("RGB", (SW, SH), IVORY); d = ImageDraw.Draw(c)
    y = 300
    y = ctext(d, y, a, SERIF(80, 500), NAVY, SW, 960)
    y = ctext(d, y + 6, b, ITAL(56, 500), BRASS, SW, 940, 1.2)
    im = img(P[ph])
    if ph == "pair":
        im = im.crop((0, 0, 760, 720))
    paste_photo(c, im, 960 if im.width > im.height else 820, max(y + 80, 700))
    f = SANS(26, 400); t = "THE FLAVOR OF INKS"
    d.text(((SW - d.textlength(t, font=f)) / 2, SH - 220), t, font=f, fill=NAVY)
    c.save(os.path.join(OUT, f"reel-{i:02d}.png"))
print("ok")
