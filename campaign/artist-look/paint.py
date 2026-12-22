"""Watercolour, ink and brush-lettering engine for The Flavor of Inks artist look.

Everything is drawn in 1080x1350 coordinates. Pigment multiplies into the paper, so
washes overlap like real watercolour; gouache() covers, like opaque paint.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, S = 1080, 1350, 1.5
PW, PH = int(W * S), int(H * S)

IVORY = (246, 241, 231)
NAVY = (38, 54, 80)
DEEP = (24, 34, 54)
BLUE = (112, 134, 160)
BLUSH = (238, 205, 198)
ROSE = (219, 172, 167)
GOLD = (205, 166, 92)
SAGE = (150, 164, 140)
SAND = (222, 206, 180)

SCRIPT = os.path.join(HERE, "fonts", "homemade-apple.ttf")
NOTE = os.path.join(HERE, "fonts", "reenie-beanie.ttf")


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def curve(pts, closed=False, n=16):
    """Catmull-Rom curve through the points."""
    p = np.asarray(pts, float)
    p = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([p[0], p, p[-1]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2
                         + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1:])
    return np.vstack(out)


class Sheet:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.tooth = .6 * self.noise((PH, PW), 5) + .4 * self.noise((PH, PW), 11)
        self.tooth = (self.tooth - self.tooth.mean()) / self.tooth.std()
        gy, gx = np.gradient(self.tooth)
        light = np.clip((gx + gy) * .035, -.05, .05)
        tone = (self.noise((PH, PW), 500) - .5) * .02
        base = np.array(IVORY, np.float32) / 255
        self.img = (base[None, None] * (1 + light + tone)[..., None]).astype(np.float32)

    # ---- helpers
    def noise(self, shape, scale):
        h, w = shape
        gh, gw = max(2, int(h / scale) + 2), max(2, int(w / scale) + 2)
        g = Image.fromarray(self.rng.random((gh, gw)).astype(np.float32))
        return np.asarray(g.resize((w, h), Image.BICUBIC))

    def fractal(self, shape, scale, octaves=4):
        out, amp, tot = 0, 1, 0
        for i in range(octaves):
            out = out + amp * self.noise(shape, max(2, scale / 2 ** i))
            tot += amp
            amp *= .55
        return out / tot

    def _box(self, pts, pad):
        p = np.asarray(pts) * S
        x0, y0 = np.floor(p.min(0) - pad * S).astype(int)
        x1, y1 = np.ceil(p.max(0) + pad * S).astype(int)
        return max(0, x0), max(0, y0), min(PW, x1), min(PH, y1)

    @staticmethod
    def blur(m, r):
        f = max(1, int(r // 6))
        im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))
        if f > 1:
            s = im.resize((max(1, im.width // f), max(1, im.height // f)), Image.BILINEAR)
            im = s.filter(ImageFilter.GaussianBlur(r / f)).resize(im.size, Image.BICUBIC)
        else:
            im = im.filter(ImageFilter.GaussianBlur(r))
        return np.asarray(im, np.float32) / 255

    def warp(self, m, amount, scale):
        """Push the edge of a mask around so no line looks machine drawn."""
        h, w = m.shape
        dx = (self.fractal((h, w), scale) - .5) * 2 * amount * S
        dy = (self.fractal((h, w), scale) - .5) * 2 * amount * S
        yy, xx = np.mgrid[0:h, 0:w]
        return m[np.clip(yy + dy, 0, h - 1).astype(int), np.clip(xx + dx, 0, w - 1).astype(int)]

    # ---- pigment
    def lay(self, m, box, color, density=1., edge=.5, grain=.12, bloom=.5, fade=None):
        """Lay pigment through a 0..1 mask: pooled edges, blooms and granulation."""
        x0, y0, x1, y1 = box
        sh = m.shape
        low = self.fractal(sh, 170 * S)
        low = (low - low.min()) / (np.ptp(low) + 1e-6)
        d = m * (1 - bloom * .75 + bloom * 1.5 * low)
        d += edge * m * np.clip(1 - self.blur(m, 7 * S), 0, 1) * 1.3
        if bloom > .3:   # backruns: thin dark tide lines where the water stopped
            n = self.fractal(sh, 120 * S, 5)
            d += m * np.exp(-((n - .56) / .006) ** 2) * .22 * bloom
        d *= 1 + grain * self.tooth[y0:y1, x0:x1]
        if fade is not None:
            d *= fade
        t = np.array(color, np.float32) / 255
        self.img[y0:y1, x0:x1] *= t[None, None] ** (np.clip(d, 0, 4) * density)[..., None]

    def _poly(self, pts, rough, soft, closed_curve=True):
        c = curve(pts, True) if closed_curve else np.asarray(pts, float)
        box = self._box(c, rough * 2 + soft * 3 + 12)
        x0, y0, x1, y1 = box
        im = Image.new("L", (x1 - x0, y1 - y0))
        ImageDraw.Draw(im).polygon([(x * S - x0, y * S - y0) for x, y in c], fill=255)
        m = np.asarray(im, np.float32) / 255
        if rough:
            m = self.warp(m, rough * 1.6, 70 * S)
            m = self.warp(m, rough * .5, 12 * S)
        return self.blur(m, max(.5, soft * S)), box

    def wash(self, pts, color, density=1., rough=9, soft=.8, closed_curve=True, fade_dir=None, **k):
        m, box = self._poly(pts, rough, soft, closed_curve)
        fade = None
        if fade_dir:   # (start, end) density from top to bottom
            fade = np.linspace(*fade_dir, m.shape[0])[:, None]
        self.lay(m, box, color, density, fade=fade, **k)

    def cover(self, pts, color, alpha=.95, rough=2, closed_curve=True):
        """Opaque flat paint, used to keep a shape clean over what is behind it."""
        m, (x0, y0, x1, y1) = self._poly(pts, rough, .6, closed_curve)
        a = (m * alpha)[..., None]
        self.img[y0:y1, x0:x1] = self.img[y0:y1, x0:x1] * (1 - a) + np.array(color, np.float32) / 255 * a

    def hatch(self, pts, color=DEEP, gap=9, angle=.9, weight=.35, density=1.3, closed_curve=True):
        """Pen hatching inside a shape. weight 0..1 is how much of the gap the line fills."""
        m, box = self._poly(pts, 0, .5, closed_curve)
        x0, y0, x1, y1 = box
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        t = xx * np.sin(angle) + yy * np.cos(angle)
        t = t / (gap * S) + (self.fractal(m.shape, 90 * S, 3) - .5) * 1.6
        d = np.abs(t - np.round(t)) * 2
        w = weight * (.75 + .6 * self.noise(m.shape, 45 * S))
        self.lay(m * smooth(w + .16, w - .06, d), box, color, density, edge=0, bloom=0, grain=.08)

    def cutout(self, pts, color, rough=2.2, torn=0, shadow=.38, closed_curve=True):
        """A piece of cut or torn paper glued on the page, with a soft shadow."""
        m, (x0, y0, x1, y1) = self._poly(pts, rough, .4, closed_curve)
        off = int(5 * S)
        sh = np.roll(self.blur(m, 5 * S), (off, off // 2), (0, 1)) * shadow
        reg = self.img[y0:y1, x0:x1] * (1 - sh[..., None] * np.array([.75, .7, .6], np.float32))
        fibre = (self.fractal(m.shape, 26 * S, 4) - .5) * .09 + self.tooth[y0:y1, x0:x1] * .012
        c = np.array(color, np.float32) / 255 * (1 + fibre)[..., None]
        if torn:   # white core of the paper shows along the tear
            inner = self.warp(self.blur(m, torn * S), 3, 14 * S)
            k = smooth(.80, .90, inner)[..., None]
            c = np.array((252, 249, 243), np.float32) / 255 * (1 + fibre * .5)[..., None] * (1 - k) + c * k
        m = m[..., None]
        self.img[y0:y1, x0:x1] = reg * (1 - m) + c * m

    def _stroke_mask(self, pts, width, dry, taper=.06):
        c = curve(pts, n=10) * S
        x0, y0, x1, y1 = box = self._box(c / S, width * .8)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        best = np.full(xx.shape, 1e9, np.float32)
        u, v = np.zeros_like(best), np.zeros_like(best)
        L = 0
        last = len(c) - 2
        for i, (a, b) in enumerate(zip(c, c[1:])):
            d = b - a
            l = np.hypot(*d)
            if l < 1e-3:
                continue
            t = ((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / l ** 2
            # the first and last pieces run on past the end, so bristles leave straight marks
            t = np.clip(t, -9e9 if i == 0 else 0, 9e9 if i == last else 1)
            qx, qy = xx - a[0] - t * d[0], yy - a[1] - t * d[1]
            dist = np.hypot(qx, qy)
            k = dist < best
            best[k] = dist[k]
            u[k] = (L + t * l)[k]
            v[k] = (np.sign(qx * -d[1] + qy * d[0]) * dist)[k]
            L += l
        hw = width * S / 2
        # long thin noise = bristles
        tex = np.asarray(Image.fromarray(self.rng.random((60, max(4, int(L / 90) + 3))).astype(np.float32))
                         .resize((900, 420), Image.BICUBIC))
        ui = np.clip(u / L * 899, 0, 899).astype(int)
        vi = np.clip((v / hw + 1.2) / 2.4 * 419, 0, 419).astype(int)
        br = tex[vi, ui]
        edge = 1 + (br - .5) * .28
        m = smooth(edge, edge - .07, np.abs(v) / hw)
        ends = np.minimum(u, L - u) / hw + .3
        m *= smooth(0, .35, ends - (br - .5) * .9 + taper)
        thr = dry * (.35 + .65 * u / L)
        m *= smooth(thr - .12, thr + .12, br + .08 * self.tooth[y0:y1, x0:x1] + .12)
        return m, box, br

    def stroke(self, pts, width, color, density=1., dry=.35, **k):
        m, box, _ = self._stroke_mask(pts, width, dry)
        self.lay(m, box, color, density, **{"edge": .3, "bloom": .35, **k})

    def gouache(self, pts, width, color, alpha=.95, dry=.35):
        m, (x0, y0, x1, y1), br = self._stroke_mask(pts, width, dry)
        c = np.array(color, np.float32) / 255 * (1 + (br - .5) * .13)[..., None]
        a = (m * alpha)[..., None]
        self.img[y0:y1, x0:x1] = self.img[y0:y1, x0:x1] * (1 - a) + c * a

    def panel(self, x0, y0, x1, y1, color, alpha=.98, rough=2):
        """A brushed, opaque rectangle (gouache paper, window light, a label)."""
        x0, y0, x1, y1 = (int(v * S) for v in (x0, y0, x1, y1))
        pad = 12
        m = np.zeros((y1 - y0 + 2 * pad, x1 - x0 + 2 * pad), np.float32)
        m[pad:-pad, pad:-pad] = 1
        m = self.blur(self.warp(m, rough, 40 * S), 1) * alpha
        tex = np.asarray(Image.fromarray(self.rng.random((m.shape[0] // 5, 5)).astype(np.float32))
                         .resize(m.shape[::-1], Image.BICUBIC))
        c = np.array(color, np.float32) / 255 * (1 + (tex - .5) * .05)[..., None]
        ys, xs = slice(y0 - pad, y1 + pad), slice(x0 - pad, x1 + pad)
        self.img[ys, xs] = self.img[ys, xs] * (1 - m[..., None]) + c * m[..., None]

    def line(self, pts, width=2.6, color=DEEP, density=1.5, wobble=1.6, smooth_line=True, pencil=False):
        """Hand-held pen line (or pencil) with uneven pressure."""
        c = curve(pts, n=24) if smooth_line else np.asarray(pts, float)
        seg = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
        n = max(3, int(seg[-1] / 1.2))
        s = np.linspace(0, seg[-1], n)
        c = np.c_[np.interp(s, seg, c[:, 0]), np.interp(s, seg, c[:, 1])]

        def drift(step):
            k = max(2, int(seg[-1] / step) + 2)
            return np.interp(np.linspace(0, k - 1, n), np.arange(k), self.rng.normal(size=k))
        c += np.c_[drift(45), drift(45)] * wobble
        r = width * (1 + .28 * drift(30)).clip(.35, 1.7)
        r *= np.minimum(1, .35 + np.minimum(s, s[-1] - s) / 14)
        box = x0, y0, x1, y1 = self._box(c, 8)
        im = Image.new("L", ((x1 - x0) * 2, (y1 - y0) * 2))
        d = ImageDraw.Draw(im)
        for (x, y), q in zip(c * S * 2, r * S):
            d.ellipse((x - 2 * x0 - q, y - 2 * y0 - q, x - 2 * x0 + q, y - 2 * y0 + q), fill=255)
        m = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
        if pencil:
            m = m * smooth(-.9, .9, self.tooth[y0:y1, x0:x1] + .3)
            density *= .55
        self.lay(m, box, color, density, edge=0, bloom=0, grain=.05)

    def text(self, s, x, y, size, font=SCRIPT, color=DEEP, density=1.7, anchor="m", bold=0, jitter=1., tilt=0,
             painted=True, opaque=False):
        """Lettering, glyph by glyph, with a wandering baseline and pooled pigment."""
        f = ImageFont.truetype(font, int(size * S))
        lig = ['-liga', '-clig', '-dlig'] if features.check('raqm') else None     # glyphs are placed one by one
        adv = [f.getlength(s[:i], features=lig) for i in range(len(s) + 1)]
        ox = x * S - (adv[-1] / 2 if anchor == "m" else 0)
        im = Image.new("L", (PW, PH))
        dr = 0
        for ch, a in zip(s, adv):
            if ch == " ":
                continue
            dr = .6 * dr + self.rng.normal() * size * .012 * jitter * S
            g = Image.new("L", (int(size * S * 3), int(size * S * 3)))
            o = g.width // 3
            ImageDraw.Draw(g).text((o, g.height // 2), ch, font=f, fill=255, anchor="ls",
                                   stroke_width=bold * S)
            g = g.rotate(self.rng.normal() * 1.1 * jitter, Image.BICUBIC, center=(o, g.height // 2))
            im.paste(255, (int(ox + a - o), int(y * S - g.height // 2 + dr)), g)
        if tilt:
            im = im.rotate(tilt, Image.BICUBIC, center=(x * S, y * S))
        bb = im.getbbox()
        box = x0, y0, x1, y1 = max(0, bb[0] - 14), max(0, bb[1] - 14), min(PW, bb[2] + 14), min(PH, bb[3] + 14)
        m = np.asarray(im.crop(box), np.float32) / 255
        if painted:
            m = self.blur(self.warp(m, 1.1, 9 * S), .5)
        if opaque:   # light paint on a dark ground
            a = (m * (.9 + .1 * self.noise(m.shape, 30 * S)))[..., None]
            reg = self.img[y0:y1, x0:x1]
            self.img[y0:y1, x0:x1] = reg * (1 - a) + np.array(color, np.float32) / 255 * a
            return adv[-1] / S
        self.lay(m, box, color, density, edge=.35 if painted else 0, bloom=.45 if painted else 0, grain=.12)
        return adv[-1] / S

    def splatter(self, x, y, spread, n, color, density=1., big=5):
        for _ in range(n):
            px, py = self.rng.normal((x, y), spread)
            r = min(big, .8 + self.rng.exponential(big / 3.2))
            if 12 < px < W - 12 and 12 < py < H - 12:
                a = np.linspace(0, 2 * np.pi, 9)[:-1]
                q = r * (1 + self.rng.normal(size=8) * .12)
                self.wash(np.c_[px + np.cos(a) * q, py + np.sin(a) * q], color, density, rough=.6, soft=.4,
                          bloom=0, edge=.6)

    def save(self, path):
        im = Image.fromarray((np.clip(self.img, 0, 1) * 255 + .5).astype(np.uint8))
        im.resize((W, H), Image.LANCZOS).save(path, quality=94, subsampling=0)
