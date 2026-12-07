import sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

IN, OUT, FONTS = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
IVORY = (246, 241, 231); NAVY = (30, 42, 58); BRASS = (180, 154, 103)
SAND = (230, 220, 203); PAPER = (252, 249, 242); INK = (38, 52, 78)

def font(name, size, w=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
SERIF = lambda s, w=500: font("CormorantGaramond[wght].ttf", s, w)
ITAL = lambda s, w=500: font("CormorantGaramond-Italic[wght].ttf", s, w)
SANS = lambda s, w=400: font("Jost[wght].ttf", s, w)
HAND = lambda s, w=500: font("Caveat[wght].ttf", s, w)

def img(n): return Image.open(os.path.join(IN, n)).convert("RGB")
MOM_SQ = "a2791ede-tool_result_8814434404841160639.png"
DAD_SQ = "60bebe7f-tool_result_1433079430702516750.png"
PAIR = "eb4d9a75-tool_result_660893254791753048.png"
DAD_LOOK = "ba758543-tool_result_2268695481598512119.png"
MOM_LOOK = "4728db48-tool_result_2515251322545294651.png"

def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in t.split():
        x = (cur + " " + w).strip()
        if d.textlength(x, font=f) <= mw: cur = x
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def ctext(d, y, t, f, fill, W, mw=900, g=1.2):
    for l in wrap(d, t, f, mw):
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=fill); y += int(f.size * g)
    return y

def ltext(d, x, y, t, f, fill, mw, g=1.25):
    for l in wrap(d, t, f, mw):
        d.text((x, y), l, font=f, fill=fill); y += int(f.size * g)
    return y

def kicker(d, y, t, W, fill=BRASS):
    f = SANS(24, 500); k = " ".join(t.upper())
    d.text(((W - d.textlength(k, font=f)) / 2, y), k, font=f, fill=fill)

def footer(d, W, H, n, tot, fill=NAVY):
    f = SANS(22, 400); d.text((60, H - 70), "THE FLAVOR OF INKS", font=f, fill=fill)
    t = f"{n} / {tot}"; d.text((W - 60 - d.textlength(t, font=f), H - 70), t, font=f, fill=BRASS)

def shadow_paste(c, im, x, y, angle=0):
    im = im.convert("RGBA")
    if angle: im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    a = im.split()[3]
    blk = Image.new("RGBA", im.size, (30, 42, 58, 80)); blk.putalpha(a.point(lambda v: 80 if v else 0))
    sh.paste(blk, (40, 48), blk); sh = sh.filter(ImageFilter.GaussianBlur(16))
    c.paste(sh, (x - 40, y - 40), sh); c.paste(im, (x, y), im)

def note_card(w, h, lines, hand_size=64):
    card = Image.new("RGB", (w, h), PAPER); d = ImageDraw.Draw(card)
    for yy in range(150, h - 40, 78): d.line([(50, yy), (w - 50, yy)], fill=(226, 218, 204), width=2)
    d.line([(110, 0), (110, h)], fill=(214, 196, 170), width=2)
    y = 100
    for t in lines:
        y = ltext(d, 140, y, t, HAND(hand_size), INK, w - 190, 1.22) + 20
    return card

W, H = 1080, 1350

# ===== A. Carousel: questions I never asked my mom =====
qs = [
    "What did you want to be when you were ten?",
    "Who was your best friend growing up, and what happened to them?",
    "What was the bravest thing you did before I was born?",
    "What do you wish someone had told you at my age?",
    "What's a story about you that I've never heard?",
]
tot = 8; slides = []
c = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(c)
kicker(d, 150, "Before you run out of Christmases", W)
y = ctext(d, 260, "5 questions I never asked my mom", SERIF(92, 500), IVORY, W, 900, 1.1)
y = ctext(d, y + 30, "(and the one I'm asking this Christmas)", ITAL(46), BRASS, W, 900)
card = note_card(780, 420, ["Mom,", "who were you before me?"], 66)
shadow_paste(c, card, 150, 760, angle=-3)
footer(d, W, H, 1, tot, IVORY); slides.append(c)
for i, q in enumerate(qs, 2):
    c = Image.new("RGB", (W, H), IVORY); d = ImageDraw.Draw(c)
    f = HAND(150, 600); n = str(i - 1)
    d.text(((W - d.textlength(n, font=f)) / 2, 120), n, font=f, fill=BRASS)
    card = note_card(860, 640, [q], 76)
    shadow_paste(c, card, 110, 400, angle=random.Random(i).choice([-2, 2, -1, 1]))
    ctext(d, 1130, "Ask it before Christmas is over.", ITAL(40), NAVY, W)
    footer(d, W, H, i, tot); slides.append(c)
c = Image.new("RGB", (W, H), IVORY); d = ImageDraw.Draw(c)
kicker(d, 120, "The one I'm asking this Christmas", W)
y = ctext(d, 200, "Before you were Mom, who were you?", SERIF(76, 500), NAVY, W, 900, 1.1)
y = ctext(d, y + 20, "A whole journal for her answer: 12 chapters, 160+ prompts, 16 framed photo pages.", ITAL(40), NAVY, W, 860, 1.3)
mom = img(MOM_SQ).resize((640, 640), Image.LANCZOS); shadow_paste(c, mom, 220, y + 50)
footer(d, W, H, 7, tot); slides.append(c)
c = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(c)
kicker(d, 170, "Send this to your sibling", W)
y = ctext(d, 260, "Split it with your brother or sister. Give her the pages. Read her story together one day.", SERIF(64, 500), IVORY, W, 900, 1.15)
y += 40
for t in ["The Woman Behind the Word Mom", "The Man Behind the Word Dad", "Paperback on Amazon · printable PDF $14.99", "Links in bio"]:
    y = ctext(d, y, t, SANS(34, 300), IVORY, W, 900, 1.5) + 6
pair = img(PAIR).crop((0, 0, 760, 720)).resize((520, 493), Image.LANCZOS); shadow_paste(c, pair, 280, 790)
footer(d, W, H, 8, tot, IVORY); slides.append(c)
for i, s in enumerate(slides, 1): s.save(os.path.join(OUT, f"questions-{i:02d}.jpg"), quality=92)

# ===== B. Letter to Dad (single 1080x1350 post + Threads image) =====
c = Image.new("RGB", (W, H), SAND); d = ImageDraw.Draw(c)
letter = Image.new("RGB", (860, 1080), PAPER); ld = ImageDraw.Draw(letter)
for yy in range(170, 1040, 70): ld.line([(60, yy), (800, yy)], fill=(230, 222, 208), width=2)
body = ["Dear Dad,", "I know you as the man who fixed things, drove us everywhere and never said much about himself.",
        "I don't know the boy you were. What you dreamed about. Who you were before you were mine.",
        "So this Christmas I'm giving you the pages. Take your time.", "Love, me"]
y = 90
for t in body:
    y = ltext(ld, 80, y, t, HAND(56), INK, 700, 1.26) + 18
shadow_paste(c, letter, 110, 120, angle=-2)
f = SANS(24, 500); t = "T H E   F L A V O R   O F   I N K S"
d.text(((W - d.textlength(t, font=f)) / 2, H - 80), t, font=f, fill=NAVY)
c.save(os.path.join(OUT, "letter-to-dad.jpg"), quality=92)

# ===== C. Gift reveal Reel frames 1080x1920 =====
SW, SH = 1080, 1920
def rframe(top, sub, photo=None, bg=IVORY, fg=NAVY, name="x", big=86):
    c = Image.new("RGB", (SW, SH), bg); d = ImageDraw.Draw(c)
    y = 330 if photo else 760
    y = ctext(d, y, top, SERIF(big, 500), fg, SW, 940, 1.12)
    if sub: y = ctext(d, y + 14, sub, ITAL(56), BRASS, SW, 920, 1.2)
    if photo is not None:
        shadow_paste(c, photo, (SW - photo.width) // 2, max(y + 80, 760))
    f = SANS(26, 400); t = "THE FLAVOR OF INKS"
    d.text(((SW - d.textlength(t, font=f)) / 2, SH - 230), t, font=f, fill=fg)
    c.save(os.path.join(OUT, f"reveal-{name}.png"))

# gift box drawn simply
box = Image.new("RGBA", (620, 560), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
bd.rectangle([40, 180, 580, 540], fill=NAVY); bd.rectangle([20, 120, 600, 220], fill=(40, 55, 76))
bd.rectangle([280, 120, 340, 540], fill=BRASS)
bd.ellipse([170, 30, 300, 140], outline=BRASS, width=22); bd.ellipse([320, 30, 450, 140], outline=BRASS, width=22)
rframe("POV: Mom opens her Christmas gift", None, box, name="01")
rframe("It's not a candle.", "It's not another scarf.", None, name="02", big=104)
rframe("It's a book", "about her.", img(MOM_SQ).resize((820, 820), Image.LANCZOS), name="03", big=104)
rframe("Before she was Mom,", "she was a girl with dreams of her own.", img(MOM_LOOK).resize((960, 540), Image.LANCZOS), name="04")
rframe("12 chapters. 160+ prompts.", "16 framed photo pages for her to fill.", img("1f83994a-tool_result_391217198465649967.png").resize((960, 540), Image.LANCZOS), name="05")
rframe("There's one for Dad too.", "Send this to your sibling.", img(PAIR).crop((0, 0, 760, 720)).resize((860, 815), Image.LANCZOS), name="06")
print("ok")
