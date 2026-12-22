"""Thirty artist styles for one picture.

A motif from artist.py is first recorded as flat layers (which colour, which shape, light, pen lines).
Each style then paints those layers in its own technique, so any motif works in any style.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import artist
from artist import Brush, MOTIFS, letter, rect
from paint import BLUE, BLUSH, DEEP, GOLD, H, IVORY, NAVY, NOTE, PH, PW, ROSE, S, SAGE, SAND, SCRIPT, W, Sheet, curve, smooth

FONTS = os.path.join(os.path.dirname(NOTE))
F = lambda n: os.path.join(FONTS, n + '.ttf')

# colour slots in the layers
WALL, C_IV, C_NV, C_BL, C_GD, C_SG, C_BU, C_SA, C_RO, C_DP, TABLE, DISC = range(12)
SLOT = {IVORY: C_IV, NAVY: C_NV, BLUSH: C_BL, GOLD: C_GD, SAGE: C_SG, BLUE: C_BU, SAND: C_SA, ROSE: C_RO, DEEP: C_DP}
BASE = [IVORY, (250, 246, 237), NAVY, BLUSH, GOLD, SAGE, BLUE, SAND, ROSE, DEEP, SAND, BLUSH]
TONE = np.array([.06, .03, .85, .3, .42, .5, .55, .2, .42, 1., .3, .16], np.float32)      # darkness of each slot

ART_Y, ART_R, HORIZON = 852, 338, 1025


def pal(**k):
    names = dict(wall=0, iv=1, nv=2, bl=3, gd=4, sg=5, bu=6, sa=7, ro=8, dp=9, table=10, disc=11)
    c = list(BASE)
    for n, v in k.items():
        c[names[n]] = v
    return np.array(c, np.float32) / 255


class Layers(Brush):
    """Records a motif as flat layers instead of painting it."""

    def __init__(self, cx=W / 2, cy=ART_Y, r=ART_R, horizon=HORIZON, disc=True):
        super().__init__(None, 'flat', cx, cy, r)
        self.i = Image.new('L', (PW, PH), WALL)
        self.s = Image.new('I', (PW, PH), 0)
        self.h = np.full((PH, PW), .5, np.float32)
        self.l = Image.new('L', (PW, PH), 0)
        self.n, self.paths = 0, []
        self.polys = []
        if horizon:
            self._put(np.array([(-20, horizon), (W + 20, horizon), (W + 20, H + 20), (-20, H + 20)], float), TABLE)
        if disc:
            a = np.linspace(0, 2 * np.pi, 60)[:-1]
            self._put(np.c_[cx + np.cos(a) * r * 1.12, cy - r * .1 + np.sin(a) * r * .98], DISC)

    def sub(self, dx, dy, k):
        b = object.__new__(Layers)
        b.__dict__ = dict(self.__dict__, cx=self.cx + dx * self.r, cy=self.cy + dy * self.r, r=self.r * k)
        b.root = getattr(self, 'root', self)
        return b

    def _put(self, q, slot):
        root = getattr(self, 'root', self)
        root.n += 1
        pts = [tuple(p) for p in np.asarray(q) * S]
        ImageDraw.Draw(self.i).polygon(pts, fill=slot)
        ImageDraw.Draw(self.s).polygon(pts, fill=root.n)
        # a new shape hides pen lines that were behind it
        ImageDraw.Draw(self.l).polygon(pts, fill=0)
        a = np.array(pts)
        x0, y0 = np.clip(a.min(0).astype(int), 0, (PW - 1, PH - 1))
        x1, y1 = np.clip(a.max(0).astype(int) + 1, 1, (PW, PH))
        if x1 > x0 and y1 > y0:
            m = Image.new('L', (x1 - x0, y1 - y0))
            ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pts], fill=1)
            gx, gy = np.linspace(0, 1, x1 - x0), np.linspace(0, 1, y1 - y0)
            g = (.62 * gx[None] + .38 * gy[:, None]).astype(np.float32)
            reg = self.h[y0:y1, x0:x1]
            k = np.asarray(m, bool)
            reg[k] = g[k]
        self.polys.append((np.asarray(q), slot))

    def shape(self, pts, color=IVORY, curved=True, ink=True, d=1.):
        q = np.array(self.t(pts))
        if curved:
            q = curve(q, True)
        self._put(q, SLOT.get(color, C_NV))

    def line(self, pts, w=2.8, color=DEEP):
        c = curve(self.t(pts), n=14)
        self.paths.append((c, w, color))
        d = ImageDraw.Draw(self.l)
        r = max(1.6, w * .62 * S)
        for a, b in zip(c * S, c[1:] * S):
            d.line([tuple(a), tuple(b)], fill=255, width=int(r * 2))
            d.ellipse((b[0] - r, b[1] - r, b[0] + r, b[1] + r), fill=255)

    def leaf(self, a, b, color=SAGE, w=.09):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6) * w
        self.shape([a, a + d * .35 + n, a + d * .7 + n * .7, b, a + d * .7 - n * .7, a + d * .35 - n], color)

    def ground(self, x0=-.8, x1=.8, y=.86):
        pass

    def done(self):
        self.idx = np.asarray(self.i)
        self.sid = np.asarray(self.s)
        self.ink = np.asarray(self.l.filter(ImageFilter.GaussianBlur(.7)), np.float32) / 255
        self.subj = (self.idx != WALL) & (self.idx != TABLE) & (self.idx != DISC)
        return self


def m_desk(b):
    """The sample scene: a window, leaves in a vase, an open journal and a cup."""
    sub = b.sub if hasattr(b, 'sub') else lambda dx, dy, k: type(b)(b.p, b.style, b.cx + dx * b.r, b.cy + dy * b.r, b.r * k)
    MOTIFS['window'](sub(.06, -.42, .56))
    MOTIFS['vase'](sub(-.66, .2, .56))
    MOTIFS['cup'](sub(.72, .5, .36))
    MOTIFS['book'](sub(.04, .74, .44))


MOTIFS['desk'] = m_desk


# ---------- raster helpers ----------

def warped(p, L, amount, scale):
    """Shake every layer the same way so edges look hand made."""
    dx = (p.fractal((PH, PW), scale * S, 3) - .5) * 2 * amount * S
    dy = (p.fractal((PH, PW), scale * S, 3) - .5) * 2 * amount * S
    yy, xx = np.mgrid[0:PH, 0:PW]
    j, i = np.clip(yy + dy, 0, PH - 1).astype(int), np.clip(xx + dx, 0, PW - 1).astype(int)
    M = object.__new__(Layers)
    M.__dict__ = dict(L.__dict__, idx=L.idx[j, i], sid=L.sid[j, i], h=L.h[j, i], ink=L.ink[j, i], subj=L.subj[j, i])
    return M


def edges(L, w=2.):
    """Outline mask, w = line width in page units."""
    s = L.sid
    e = np.zeros(s.shape, np.uint8)
    e[:, 1:] |= (s[:, 1:] != s[:, :-1]).astype(np.uint8)
    e[1:] |= (s[1:] != s[:-1]).astype(np.uint8)
    k = max(3, int(w * S) // 2 * 2 + 1)
    im = Image.fromarray(e * 255).filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(.8))
    return np.asarray(im, np.float32) / 255


def grid():
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    return yy, xx


def mix(a, b, m):
    m = m[..., None] if m.ndim == 2 else m
    return a * (1 - m) + np.asarray(b, np.float32) * m


def col(c):
    return np.array(c, np.float32) / 255


def angles(p, sid, spread=np.pi):
    return (p.rng.random(int(sid.max()) + 1) * spread).astype(np.float32)[sid]


def bristle(p, ang_choices=5, length=70, width=2.2):
    """A few full-page brush-grain textures at different angles."""
    out = []
    n = int(np.hypot(PW, PH)) + 8
    for k in range(ang_choices):
        t = p.rng.random((int(n / (width * S)), int(n / (length * S)) + 2)).astype(np.float32)
        im = Image.fromarray(t).resize((n, n), Image.BICUBIC).rotate(k * 180 / ang_choices + 8, Image.BILINEAR)
        o = ((n - PW) // 2, (n - PH) // 2)
        out.append(np.asarray(im.crop((o[0], o[1], o[0] + PW, o[1] + PH))))
    return out


def by_shape(tex, sid, p):
    pick = p.rng.integers(0, len(tex), int(sid.max()) + 1)[sid]
    out = np.zeros(sid.shape, np.float32)
    for k, t in enumerate(tex):
        m = pick == k
        out[m] = t[m]
    return out


def emboss(h, k=1.):
    gy, gx = np.gradient(h)
    return np.clip((gx + gy) * k, -.35, .35)


def voronoi(p, cell, jitter=.9):
    """Nearest-seed map from a jittered grid: (seed id, distance to border-ish, seed x, seed y)."""
    c = cell * S
    gh, gw = int(PH / c) + 6, int(PW / c) + 6
    sx = (np.arange(gw)[None] - 1.5 + (p.rng.random((gh, gw)) - .5) * jitter) * c
    sy = (np.arange(gh)[:, None] - 1.5 + (p.rng.random((gh, gw)) - .5) * jitter) * c
    yy, xx = grid()
    gy, gx = (yy / c + 2).astype(int), (xx / c + 2).astype(int)
    d1 = np.full((PH, PW), 1e9, np.float32)
    d2 = d1.copy()
    best = np.zeros((PH, PW), np.int32)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            j, i = np.clip(gy + oy, 0, gh - 1), np.clip(gx + ox, 0, gw - 1)
            d = np.hypot(xx - sx[j, i], yy - sy[j, i]).astype(np.float32)
            new = d < d1
            d2 = np.where(new, d1, np.minimum(d2, d))
            best = np.where(new, j * gw + i, best)
            d1 = np.where(new, d, d1)
    return best, d2 - d1, sx.ravel(), sy.ravel()


def strokes(p, src, sizes, ang, jitter=.05, aspect=3.2, cover=1.5, mask=None, sid=None, chroma=0.):
    """Paint src again with short brush strokes, large to small. Returns (rgb, height)."""
    im = Image.fromarray((np.clip(src, 0, 1) * 255).astype(np.uint8))
    hm = Image.new('L', im.size, 110)
    d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm)
    for k, w in enumerate(sizes):
        w *= S
        soft = np.asarray(Image.fromarray((np.clip(src, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * .22)))
        n = int(cover * PW * PH / (w * w * aspect))
        xs, ys = p.rng.random(n) * (PW - 1), p.rng.random(n) * (PH - 1)
        for x, y, a, b, g in zip(xs, ys, p.rng.normal(size=n) * .22, p.rng.normal(size=n), p.rng.integers(60, 200, n)):
            j, i = int(y), int(x)
            if mask is not None and k and not mask[j, i]:
                continue
            t = ang[j, i] + a
            q = w * aspect / 2 * (.7 + .3 * abs(b))
            dx, dy = np.cos(t) * q, np.sin(t) * q
            if sid is not None and k:
                for f in (1, .55, .25):
                    ok = True
                    for sg in (-1, 1):
                        j2, i2 = int(y + sg * dy * f), int(x + sg * dx * f)
                        ok &= 0 <= j2 < PH and 0 <= i2 < PW and sid[j2, i2] == sid[j, i]
                    if ok:
                        break
                dx, dy = dx * f, dy * f
            c = soft[j, i] * (1 + b * jitter)
            if chroma:
                c = c + p.rng.normal(size=3) * chroma * 255
            c = np.clip(c, 0, 255).astype(int)
            nx, ny = -np.sin(t) * w / 2, np.cos(t) * w / 2
            poly = [(x - dx + nx, y - dy + ny), (x + dx + nx * .7, y + dy + ny * .7), (x + dx * 1.12, y + dy * 1.12),
                    (x + dx - nx * .7, y + dy - ny * .7), (x - dx - nx, y - dy - ny), (x - dx * 1.08, y - dy * 1.08)]
            d.polygon(poly, fill=tuple(c))
            dh.polygon(poly, fill=int(g))
            dh.line([(x - dx + nx * .7, y - dy + ny * .7), (x + dx + nx * .4, y + dy + ny * .4)], fill=int(min(255, g + 45)), width=max(1, int(w * .16)))
    return np.asarray(im, np.float32) / 255, np.asarray(hm.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255


# ---------- the thirty styles ----------
# each takes (sheet, motif) and paints the page; it returns the lettering settings

def vector(p, motif, style, cy=ART_Y, r=ART_R):
    MOTIFS[motif](Brush(p, style, W / 2, cy, r))


def watercolor(p, m):
    a = np.linspace(0, 2 * np.pi, 10)[:-1]
    p.wash(np.c_[W / 2 + np.cos(a) * 480, 840 + np.sin(a) * 350], BLUE, .42, rough=22, bloom=1.2, edge=.5)
    p.wash(np.c_[W / 2 - 40 + np.cos(a) * 380, 960 + np.sin(a) * 200], BLUSH, .8, rough=20, soft=14, bloom=1, edge=.1)
    p.splatter(930, 520, (50, 30), 9, NAVY, 1, 7)
    vector(p, m, 'watercolor')
    return dict(font=SCRIPT, bold=1, sizes=[70, 66, 62], gap=1.2, top=48, height=256, notey=412)


def pen_sketch(p, m):
    artist.sketch_page(p, 1)
    a = np.linspace(0, 2 * np.pi, 10)[:-1]
    p.wash(np.c_[W / 2 + np.cos(a) * 400, 830 + np.sin(a) * 300], BLUSH, .55, rough=20, bloom=1, edge=.2)
    vector(p, m, 'sketch')
    return dict(font=F('reenie-beanie'), sizes=[136, 124, 112, 100], gap=.86, bold=1)


def collage(p, m):
    artist.collage_page(p, 'navy', 0)
    a = np.linspace(0, 2 * np.pi, 11)[:-1]
    p.cutout(np.c_[W / 2 + np.cos(a) * 480, 858 + np.sin(a) * 350], (240, 220, 180), 8, torn=6)
    p.cutout(rect(70, 50, 1010, 450), IVORY, 7, torn=6, closed_curve=False)
    artist.tape(p, 104, 58, tilt=-.4, color=GOLD)
    artist.tape(p, 976, 58, tilt=.4, color=GOLD)
    vector(p, m, 'collage')
    return dict(font=SCRIPT, foot=IVORY, sizes=[78, 74, 68], gap=1.2, top=88, height=262)


def ink_wash(p, m, ring=True):
    class Sumi(Brush):
        def shape(self, pts, color=IVORY, curved=True, ink=True, d=1.):
            q, t = self.t(pts), float(TONE[SLOT.get(color, 2)])
            p.cover(q, IVORY, .93, rough=1, closed_curve=curved)
            p.wash([(x + 3, y + 2) for x, y in q], (70, 78, 92), .15 + t * 1.5, rough=6, soft=1.5 + 3 * (1 - t), bloom=1.3, edge=.9, closed_curve=curved)
            if t < .1:
                c = curve(q, True) if curved else np.array(list(q) + [q[0]], float)
                p.line(c, 3.4, wobble=2.4, smooth_line=False, density=1.1)

        def leaf(self, a, b, color=SAGE, w=.09):
            a, b = np.array(a, float), np.array(b, float)
            p.stroke(self.t([a, (a + b) / 2, b]), max(11, w * 2 * self.r), (58, 64, 78), 1.4, dry=.4)

        def line(self, pts, w=2.8, color=DEEP):
            p.line(self.t(pts), w * 1.5, (50, 55, 68), 1.5, wobble=2.2)

        def ground(self, x0=-.8, x1=.8, y=.86):
            p.wash(self.t([(x0, y), (0, y - .04), (x1, y), (0, y + .12)]), (90, 96, 110), .8, rough=6, soft=6, edge=0)
    a = np.linspace(.4, 5.9, 24)
    if ring:
        p.stroke(np.c_[W / 2 + np.cos(a) * 440, 858 + np.sin(a) * 345], 56, (72, 78, 92), .75, dry=.62)
    MOTIFS[m](Sumi(p, 'sumi', W / 2, ART_Y, ART_R * .92))
    p.cover(rect(905, 1090, 965, 1155), ROSE, .95, rough=3, closed_curve=False)
    p.text('fi', 935, 1140, 50, NOTE, IVORY, opaque=True)
    return dict(font=F('yuji-syuku'), sizes=[92, 84, 76], gap=1.2, color=(40, 44, 56), bold=1.2)


def gouache(p, m):
    L = warped(p, scene(m), 3, 40)
    P = pal(wall=(214, 205, 186), table=(120, 140, 163), disc=(246, 226, 186), bl=(228, 152, 142))
    t = by_shape(bristle(p, 6, 80, 2.4), L.sid, p)
    im = P[L.idx] * (1 + (t - .5) * .2 + (.5 - L.h) * .16)[..., None]
    im = mix(im, col((250, 246, 236)), L.ink * smooth(.3, .5, t) * .0)
    im = mix(im, P[C_DP], L.ink * smooth(.12, .3, t))
    gap = edges(L, 1.4) * smooth(.45, .62, p.fractal((PH, PW), 90))
    p.img = mix(im, col(IVORY), gap * .8) * (1 + p.tooth * .012)[..., None]
    return dict(font=F('dm-serif-display'), sizes=[92, 84, 76], gap=1.12, foot=IVORY)


def oil(p, m):
    L = scene(m)
    P = pal(wall=(96, 116, 146), table=(188, 148, 112), disc=(240, 214, 172), bl=(214, 132, 122), sa=(214, 170, 120), nv=(32, 46, 78), iv=(250, 240, 220), sg=(116, 140, 104))
    yy, xx = grid()
    im = P[L.idx] * (1.16 - .34 * L.h)[..., None]
    im = mix(im, P[C_DP], L.ink)
    im = im * (1 + .16 * np.exp(-(((xx - PW * .6) / 620) ** 2 + ((yy - PH * .35) / 700) ** 2)))[..., None]
    flow = p.fractal((PH, PW), 420) * 5 + angles(p, L.sid, 1.6)
    fine = Image.fromarray((edges(L, 14) > .2).astype(np.uint8) * 255)
    fine = (np.asarray(fine) > 0) | L.subj
    im, h = strokes(p, im, [34, 18, 9, 5], flow, .055, aspect=2.8, cover=1.9, mask=fine, sid=L.sid)
    im = mix(im, P[C_DP], np.maximum(L.ink, edges(L, 1.6) * L.subj * .55) * .85)
    p.img = np.clip(im * (1 + emboss(h, 1.5))[..., None], 0, 1)
    return dict(font=F('playfair-display'), sizes=[90, 82, 74], gap=1.16, color=IVORY, opaque=True, foot=DEEP)


def pointillism(p, m):
    L = scene(m)
    P = pal(wall=(236, 224, 200), table=(142, 160, 184), disc=(250, 226, 178), bl=(226, 134, 126), nv=(34, 50, 90))
    im = P[L.idx] * (1.12 - .26 * L.h)[..., None]
    im = mix(im, P[C_DP], L.ink)
    src = (np.clip(im, 0, 1) * 255).astype(np.uint8)
    out = Image.new('RGB', (PW, PH), (246, 240, 228))
    d = ImageDraw.Draw(out)
    accents = np.array([GOLD, BLUE, ROSE, NAVY, IVORY, SAGE], float)
    for step, r in ((12, 7.0), (9, 4.6)):
        ys, xs = np.mgrid[0:PH:step, 0:PW:step]
        xs = (xs + p.rng.normal(size=xs.shape) * 3.6).ravel()
        ys = (ys + p.rng.normal(size=ys.shape) * 3.6).ravel()
        o = p.rng.permutation(len(xs))
        u, g = p.rng.random(len(xs)), p.rng.integers(0, 6, len(xs))
        for k in o:
            x, y = xs[k], ys[k]
            c = src[min(PH - 1, max(0, int(y))), min(PW - 1, max(0, int(x)))].astype(float)
            if u[k] < .13:
                c = c * .68 + accents[g[k]] * .32
            c = c * (.92 + .16 * u[k])
            q = r * (.75 + .4 * u[k])
            d.ellipse((x - q, y - q, x + q, y + q), fill=tuple(np.clip(c, 0, 255).astype(int)))
    p.img = np.asarray(out, np.float32) / 255
    return dict(font=F('playfair-display'), sizes=[90, 82, 74], gap=1.16, halo=(246, 236, 216), footplate=(248, 242, 228))


def linocut(p, m):
    L = warped(p, scene(m), 2.4, 30)
    ink = np.isin(L.idx, (WALL, C_NV, C_DP, C_BU)).astype(np.float32)
    yy, xx = grid()
    n = p.fractal((PH, PW), 160)
    ripple = np.sin((np.hypot(xx - PW / 2, yy - 830 * S) / (10.5 * S) + n * 7))
    dash = p.fractal((PH, PW), 46, 2)
    halo = np.asarray(Image.fromarray((L.idx != WALL).astype(np.uint8) * 255).resize((PW // 6, PH // 6)).filter(ImageFilter.GaussianBlur(26)).resize((PW, PH)), np.float32) / 255
    cut = (ripple > .55) & (dash > .47) & (L.idx == WALL) & (halo > .1) & (yy > 480 * S)
    ink[cut] = 0
    tab = np.sin(yy / (6.5 * S) + n * 9 + np.sin(xx / 240) * .8)
    ink[(L.idx == TABLE)] = ((tab > -.1) | (dash < .42))[L.idx == TABLE]
    for slot, a, th in ((C_SG, .9, .1), (C_GD, 0, .55), (C_BL, 1.3, .82), (C_SA, .5, .78), (C_RO, 1.3, .3), (C_BU, .7, -.75)):
        k = L.idx == slot
        s = np.sin((xx * np.sin(a) + yy * np.cos(a)) / (3.9 * S) + n * 6)
        ink[k] = (s > th)[k]
    ink = np.maximum(ink, L.ink > .4)
    e = edges(L, 3.4) > .4
    ink[e & np.isin(L.idx, (C_NV, C_DP, C_BU, WALL))] = 0
    ink[e & ~np.isin(L.idx, (C_NV, C_DP, C_BU, WALL, TABLE))] = 1
    ink = p.blur(ink, 1.3)
    ink = smooth(.42, .6, ink) * (1 - .75 * smooth(.66, .74, p.fractal((PH, PW), 9, 2)) * smooth(.5, .75, p.fractal((PH, PW), 300)) * (yy > 470 * S))
    ink[yy > 1238 * S] = 1
    b = np.array([48, 48]) * S
    yy2 = np.minimum(np.minimum(xx, PW - xx) - b[0], np.minimum(yy, PH - yy) - b[1]) + (dash - .5) * 14
    ink *= smooth(-1, 3, yy2)
    p.img = mix(p.img, col((34, 48, 78)), ink * .97)
    return dict(font=F('londrina-solid'), sizes=[112, 102, 92], gap=1.02, color=IVORY, opaque=True, foot=IVORY, footy=-28, footx=20)


def halftone(v, size, ang, xx, yy):
    """Dot screen: v 0..1 ink coverage."""
    c, s = np.cos(ang), np.sin(ang)
    u, w = (xx * c + yy * s) / size, (-xx * s + yy * c) / size
    d = np.hypot(u - np.round(u), w - np.round(w))
    r = np.sqrt(np.clip(v, 0, 1)) * .74
    return smooth(r + .06, r - .06, d) * (v > .01)


def riso(p, m):
    L = scene(m)
    yy, xx = grid()
    #        wall iv  nv  bl  gd  sg  bu  sa  ro  dp  tab disc
    blue = [.0, .0, 1, .0, .0, .6, .5, .08, .14, 1, .32, .0]
    pink = [.0, .0, .25, .95, .28, .0, .0, .16, .95, .3, .0, .3]
    gold = [.32, .0, .0, .0, .9, .5, .0, .42, .0, .0, .0, .0]
    grain = p.rng.random((PH, PW)).astype(np.float32)
    out = p.img.copy()
    for cov, c, a, off in ((gold, (247, 205, 96), .3, (4, -3)), (pink, (244, 146, 140), 1.05, (-5, 4)), (blue, (44, 66, 128), .72, (3, 5))):
        v = np.array(cov, np.float32)[L.idx]
        v = v * (.8 + .42 * L.h)
        v = np.maximum(v, L.ink * (cov is blue))
        v = np.roll(v, (int(off[1] * S), int(off[0] * S)), (0, 1))
        v[:int(8 * S)] = v[int(8 * S)]
        k = np.where(v > .88, 1., halftone(v, 8.6 * S, a, xx, yy)).astype(np.float32)
        k *= 1 - .5 * (grain > .86) - .12 * p.fractal((PH, PW), 220)
        out *= col(c) ** (np.clip(k, 0, 1))[..., None]
    p.img = out
    return dict(font=F('londrina-solid'), sizes=[112, 102, 92], gap=1.02, color=(44, 62, 120), footplate=(250, 244, 230))


def chalk(p, m):
    L = warped(p, scene(m, disc=False), 2, 26)
    board = col((38, 52, 74)) * (1 + (p.fractal((PH, PW), 420) - .5) * .34)[..., None]
    smear = by_shape(bristle(p, 3, 260, 14), np.zeros_like(L.sid), p)
    board = board + (smear[..., None] - .4) * .06
    c = [(255, 255, 255)] * 12
    for k, v in ((C_BL, (247, 200, 196)), (C_GD, (246, 214, 138)), (C_SG, (184, 210, 174)), (C_BU, (156, 186, 222)), (C_RO, (246, 180, 178)), (C_SA, (238, 222, 194)), (C_NV, (110, 142, 190))):
        c[k] = v
    P = np.array(c, np.float32) / 255
    t = by_shape(bristle(p, 6, 60, 3.4), L.sid, p)
    cov = smooth(.3, .6, t + p.tooth * .08) * .95 * L.subj
    cov = cov * np.where(np.isin(L.idx, (C_IV, C_DP)), .16, 1)
    e = np.maximum(edges(L, 4.2) * (L.subj | np.roll(L.subj, 3, 0)), L.ink) * smooth(-.9, .25, p.tooth + .35)
    im = mix(board, P[L.idx], cov)
    p.img = mix(im, col((250, 248, 240)), np.clip(e * 1.3, 0, 1))
    yy, xx = grid()
    hor = np.exp(-((yy - HORIZON * S - 6 * np.sin(xx / 160)) / 2.6) ** 2) * ~L.subj * smooth(-.7, .4, p.tooth)
    p.img = mix(p.img, col((230, 232, 230)), hor * .7)
    return dict(font=F('fredericka-the-great'), sizes=[92, 84, 76], gap=1.16, color=(250, 248, 240), opaque=True, foot=(230, 232, 230), bold=2)


def crayon(p, m):
    L = warped(p, scene(m), 4.5, 22)
    P = pal(wall=(250, 238, 214), table=(150, 176, 206), disc=(250, 206, 190), gd=(236, 180, 70), sg=(126, 164, 112), bl=(244, 178, 170), ro=(230, 136, 132), nv=(44, 66, 112), bu=(108, 144, 192))
    t = by_shape(bristle(p, 7, 46, 5.2), L.sid, p)
    wax = smooth(-.55, .35, p.tooth * .55 + (t - .42) * 3.4 + .35)
    im = mix(p.img, P[L.idx] * (.97 + .1 * t)[..., None], wax * .95)
    t2 = by_shape(bristle(p, 7, 30, 4), L.sid, p)
    im = mix(im, P[L.idx] * .84, smooth(.6, .74, t2) * .6 * smooth(.35, .8, L.h))
    e = np.maximum(edges(L, 5.4) * (np.random.default_rng(1).random() * 0 + 1), L.ink) * smooth(-1, .1, p.tooth + .3)
    p.img = mix(im, col((52, 58, 84)), e * np.where(L.subj, .82, .3))
    return dict(font=F('gochi-hand'), sizes=[98, 92, 84], gap=1.0, color=(44, 62, 106), bold=1.4, footplate=(248, 242, 228))


def pencil(p, m):
    L = warped(p, scene(m), 1.6, 40)
    paper = np.ones_like(p.img) * col((250, 249, 245)) * (1 + p.tooth * .012)[..., None]
    tone = TONE[L.idx] * (.55 + .8 * L.h)
    cov = np.zeros((PH, PW), np.float32)
    for k, th in enumerate((.08, .32, .58, .8)):
        t = by_shape(bristle(p, 6, 90, 2.1), L.sid if k % 2 == 0 else np.full_like(L.sid, k), p)
        cov += smooth(th, th + .22, tone) * (.34 + .42 * smooth(.35, .7, t))
    cov *= smooth(-1.5, .9, p.tooth)
    e = np.maximum(edges(L, 2.3), L.ink * .95) * smooth(-1.3, .1, p.tooth) * np.where(L.subj, 1, .45)
    im = mix(paper, col((70, 72, 80)), np.clip(cov, 0, .9))
    p.img = mix(im, col((52, 54, 62)), np.clip(e * 1.5, 0, 1))
    for q in ([(60, HORIZON), (1020, HORIZON - 4)], [(130, 470), (128, 1220)], [(952, 470), (955, 1220)]):
        p.line(q, 1.5, (110, 110, 118), 1.4, pencil=True)
    return dict(font=F('cabin-sketch'), sizes=[92, 84, 76], gap=1.12, color=(44, 46, 56), bold=1.6, footplate=(248, 242, 228))


def stained_glass(p, m):
    L = scene(m)
    v, d, sx, sy = voronoi(p, 118, .72)
    bg = ~L.subj
    ident = L.sid * 5003 + np.where(bg, v + 1, 0)
    yy, xx = grid()
    P = pal(wall=(74, 112, 170), table=(48, 74, 128), disc=(244, 190, 172), nv=(30, 52, 116), gd=(248, 190, 70), sg=(96, 158, 112), bu=(96, 150, 208), iv=(252, 244, 222), bl=(246, 168, 162), sa=(244, 216, 160), ro=(226, 130, 130), dp=(20, 28, 48))
    jit = p.rng.random(9973)[ident % 9973].astype(np.float32)
    im = P[L.idx] * (.8 + .42 * jit)[..., None]
    swirl = p.fractal((PH, PW), 130, 5)
    im *= (1 + (swirl - .5) * .5 + emboss(p.fractal((PH, PW), 26, 3), 1.3))[..., None]
    glow = np.exp(-(((xx - PW / 2) / 760) ** 2 + ((yy - 760 * S) / 860) ** 2))
    im = im * (.74 + .5 * glow)[..., None]
    lead = np.maximum(edges(L, 7), smooth(5 * S, 2.6 * S, d) * bg)
    lead = np.maximum(lead, L.ink)
    b = np.minimum(np.minimum(xx, PW - xx), np.minimum(yy, PH - yy)) / S
    lead = np.maximum(lead, smooth(26, 23, b))
    panel = (yy > 78 * S) & (yy < 440 * S) & (xx > 84 * S) & (xx < PW - 84 * S)
    im = np.where(panel[..., None], col((250, 240, 214)) * (1 + (swirl - .5) * .16)[..., None], im)
    lead = np.where(panel, 0, lead)
    fr = np.maximum(np.abs(xx - PW / 2) - (W / 2 - 84) * S, np.abs(yy - 259 * S) - 181 * S)
    lead = np.maximum(lead, smooth(6 * S, 4.4 * S, np.abs(fr)))
    im = mix(im, col((34, 36, 44)) * (1 + 1.2 * emboss(p.blur(lead, 2.4), 2.2))[..., None], lead)
    p.img = np.clip(im, 0, 1)
    return dict(font=F('berkshire-swash'), sizes=[88, 80, 72], gap=1.16, width=820, foot=None)


def mosaic(p, m):
    L = scene(m)
    v, d, sx, sy = voronoi(p, 13.5, .5)
    P = pal(wall=(232, 224, 206), table=(120, 146, 180), disc=(246, 226, 180), bl=(222, 134, 124), sa=(206, 170, 118), nv=(36, 54, 92), gd=(214, 168, 78))
    im0 = mix(P[L.idx], P[C_DP], np.maximum(L.ink * ~L.subj, edges(L, 4.5) * L.subj * .55))
    j, i = np.clip(sy, 0, PH - 1).astype(int), np.clip(sx, 0, PW - 1).astype(int)
    tile = im0[j, i] * (1 + p.rng.normal(size=len(sx)) * .055)[:, None]
    im = tile[v].astype(np.float32)
    k = smooth(.8 * S, 2. * S, d)
    hgt = smooth(1. * S, 5.5 * S, d)
    tilt = p.rng.normal(size=len(sx)).astype(np.float32)[v] * .03
    im = im * (1 + emboss(p.blur(hgt, 1.2), .8) + tilt)[..., None]
    p.img = np.clip(mix(np.ones_like(im) * col((196, 188, 174)) * (1 + p.tooth * .03)[..., None], im, k), 0, 1)
    return dict(font=F('cinzel'), sizes=[78, 72, 66], gap=1.24, color=(30, 44, 76), plate=(244, 238, 224), footplate=(248, 242, 228), bold=.6)


def weave(p, c, step=3.1):
    yy, xx = grid()
    a, b = np.sin(xx * np.pi / (step * S)), np.sin(yy * np.pi / (step * S))
    n1 = np.repeat(p.rng.random((PH // 5 + 1, 1)), 5, 0)[:PH].astype(np.float32)
    n2 = np.repeat(p.rng.random((1, PW // 5 + 1)), 5, 1)[:, :PW].astype(np.float32)
    return col(c) * (1 + .055 * a * b + (n1 - .5) * .07 + (n2 - .5) * .07)[..., None]


def embroidery(p, m):
    L = warped(p, scene(m, disc=False), 1.2, 30)
    linen = weave(p, (233, 224, 206))
    P = pal(gd=(214, 166, 74), bl=(236, 186, 180), nv=(40, 58, 98), iv=(252, 248, 238))
    ang = angles(p, L.sid)
    yy, xx = grid()
    u, v = xx * np.cos(ang) + yy * np.sin(ang), -xx * np.sin(ang) + yy * np.cos(ang)
    th = v / (4.3 * S)
    row = np.floor(th)
    f = th - row
    sheen = np.sin(np.pi * f) ** .6
    seg = (u / (46 * S) + (row * .37) % 1) % 1
    brk = smooth(0, .035, np.minimum(seg, 1 - seg))
    r = p.rng.random(4096).astype(np.float32)[(row.astype(int) * 131 + (u / (46 * S) + (row * .37) % 1).astype(int) * 17) % 4096]
    lit = (.62 + .5 * sheen) * (.93 + .14 * r) * (.78 + .22 * brk) * (1.05 - .2 * np.cos(ang * 2) * .4)
    sh = np.roll(p.blur(L.subj.astype(np.float32), 6), (5, 3), (0, 1))
    im = linen * (1 - .34 * sh)[..., None]
    im = np.where(L.subj[..., None], P[L.idx] * lit[..., None], im)
    e = np.maximum(edges(L, 4.6) * p.blur(L.subj.astype(np.float32), 2) * 1.2, L.ink).clip(0, 1)
    rope = .6 + .5 * np.sin((xx + yy) / (2.6 * S)) ** 2
    p.img = np.clip(mix(im, col((34, 48, 82)) * rope[..., None], smooth(.3, .6, e)), 0, 1)
    # wooden hoop
    q = np.hypot((xx - PW / 2) / 1.12, yy - 848 * S) / S * 1.03
    hoop = smooth(372, 375, q) * smooth(398, 395, q)
    wood = col((196, 156, 104)) * (1 + (by_shape(bristle(p, 1, 200, 3), np.zeros_like(L.sid), p) - .5) * .25 + .3 * np.sin((q - 372) / 26 * np.pi) - .18)[..., None]
    p.img = np.clip(mix(p.img * (1 - .25 * smooth(412, 398, q) * smooth(390, 398, q))[..., None], wood, hoop), 0, 1)
    return dict(font=F('lobster-two'), sizes=[100, 92, 84], gap=1.08, color=(40, 58, 98), stitched=True)


def cross_stitch(p, m):
    L = scene(m)
    c = 7 * S
    gh, gw = int(np.ceil(PH / c)), int(np.ceil(PW / c))
    j, i = np.clip(((np.arange(gh) + .5) * c).astype(int), 0, PH - 1), np.clip(((np.arange(gw) + .5) * c).astype(int), 0, PW - 1)
    P = pal(gd=(216, 168, 76), bl=(226, 146, 140), nv=(38, 56, 98), table=(150, 172, 200), disc=(248, 230, 190))
    idx = L.idx[np.ix_(j, i)].copy()
    idx[(L.ink[np.ix_(j, i)] > .3) & ~np.isin(idx, (C_IV,))] = C_DP
    sid = L.sid[np.ix_(j, i)]
    e = np.zeros_like(idx, bool)
    e[:, 1:] |= sid[:, 1:] != sid[:, :-1]
    e[1:] |= sid[1:] != sid[:-1]
    sub = L.subj[np.ix_(j, i)]
    idx[e & (idx == C_IV) & sub] = C_BU
    fill = idx != WALL
    # lettering is stitched on the same grid
    from PIL import ImageFont
    ft = ImageFont.truetype(F('pixelify-sans'), 17)
    t = Image.new('L', (gw, gh))
    d = ImageDraw.Draw(t)
    d.fontmode = '1'
    for k, s in enumerate(p.lines_for(16)):
        d.text(((gw - d.textlength(s, font=ft)) // 2, 7 + k * 17), s, font=ft, fill=255)
    tx = np.asarray(t) > 0
    idx[tx], fill = C_NV, fill | tx
    for x in range(6, gw - 6):      # little border
        for y in (5, gh - 15):
            if (x // 3) % 2 == 0:
                idx[y, x], fill[y, x] = C_RO, True
    yy, xx = grid()
    gy, gx = np.clip((yy / c).astype(int), 0, gh - 1), np.clip((xx / c).astype(int), 0, gw - 1)
    fy, fx = yy / c - gy, xx / c - gx
    a, b = np.abs(fx - fy), np.abs(fx + fy - 1)
    cloth = weave(p, (240, 233, 219), 2.2)
    hole = np.exp(-((np.minimum(fx, 1 - fx) ** 2 + np.minimum(fy, 1 - fy) ** 2) / .009))
    cloth = cloth * (1 - .4 * hole)[..., None]
    C = P[idx[gy, gx]] * (1 + p.rng.normal(size=(gh, gw)).astype(np.float32)[gy, gx] * .04)[..., None]
    on = fill[gy, gx]
    w = .24
    im = mix(cloth, C * (.72 + .3 * np.cos(np.clip(a / w, 0, 1) * 1.4))[..., None], smooth(w + .05, w, a) * on)
    im = mix(im, C * (.82 + .34 * np.cos(np.clip(b / w, 0, 1) * 1.4))[..., None], smooth(w + .05, w, b) * on)
    p.img = np.clip(im, 0, 1)
    return dict(done=True)


def cyanotype(p, m):
    L = scene(m, disc=False, horizon=None)
    yy, xx = grid()
    n = p.fractal((PH, PW), 320, 5)
    b = np.minimum(np.minimum(xx, PW - xx), np.minimum(yy, PH - yy)) / S
    brush = by_shape(bristle(p, 2, 260, 5), (np.abs(xx - PW / 2) > np.abs(yy - PH / 2)).astype(int), p)
    coat = smooth(16, 60, b + (brush - .5) * 62 + (n - .5) * 26)
    white = 1 - TONE[L.idx] * .72
    white = np.where(L.subj, white, 0) * (.86 + .2 * p.fractal((PH, PW), 90))
    white = np.where(L.subj, np.maximum(white, edges(L, 2) * .95), 0)
    white = np.where(L.ink > .4, np.where(L.subj, white * .35, .9), white)
    white = np.maximum(p.blur(white, 1.1), .3 * p.blur(white, 16))
    for s in range(7):              # pressed ferns around the edge
        pass
    blue = col((22, 62, 122)) * (1 + (n - .5) * .5)[..., None]
    im = mix(blue, col((238, 243, 246)), np.clip(white, 0, 1))
    p.img = mix(p.img, im, coat)
    k = Sheet(9)
    for x0, y0, x1, y1 in ((128, 1215, 118, 900), (962, 1215, 972, 900)):
        fern(p, x0, y0, x1, y1, (226, 236, 244), size=46)
    return dict(font=F('im-fell-english'), sizes=[98, 90, 82], gap=1.1, color=(240, 244, 247), opaque=True, foot=(226, 236, 244), footy=-52, footx=70)


def fern(p, x0, y0, x1, y1, c, n=11, size=74):
    q = curve([(x0, y0), ((x0 + x1) / 2 + (x1 - x0) * .25, (y0 + y1) / 2), (x1, y1)], n=n * 3)
    p.cover(np.vstack([q + 1.5, q[::-1] - 1.5]), c, .85, rough=0, closed_curve=False)
    for k in range(3, len(q) - 2, 4):
        d = q[k + 1] - q[k - 1]
        d = d / np.hypot(*d)
        nrm = np.array([-d[1], d[0]])
        s = size * (1 - k / len(q)) + 10
        for sg in (-1, 1):
            t = q[k] + (nrm * sg + d * .6) * s
            m = (q[k] + t) / 2
            o = np.array([-(t - q[k])[1], (t - q[k])[0]]) * .13
            p.cover([q[k], m + o, t, m - o], c, .8, rough=0)


def one_line(p, m):
    p.img[:] = col((248, 243, 234)) * (1 + p.tooth * .008)[..., None]
    L = scene(m, disc=False, horizon=None)
    seen = np.zeros((PH, PW), np.float32)
    e = p.blur(edges(warped(p, L, 1.6, 60), 1.7), .8)
    ink = np.maximum(smooth(.25, .7, e), L.ink)
    a = np.linspace(0, 2 * np.pi, 9)[:-1]
    for cx, cy, rx, ry, c, r in ((400, 760, 270, 220, BLUSH, .4), (730, 900, 240, 190, SAGE, 1.2), (560, 640, 170, 120, GOLD, 2.2)):
        q = 1 + p.rng.normal(size=8) * .13
        p.wash(np.c_[cx + np.cos(a + r) * rx * q, cy + np.sin(a + r) * ry * q], c, .75, rough=3, bloom=.1, edge=0, grain=.03)
    p.img = mix(p.img, col((38, 50, 72)), ink)
    p.line([(-10, 1118), (180, 1126), (330, 1112)], 2.6, (38, 50, 72), 1.4, wobble=1)
    p.line([(815, 1112), (950, 1126), (1090, 1116)], 2.6, (38, 50, 72), 1.4, wobble=1)
    return dict(font=F('sacramento'), sizes=[136, 126, 114], gap=.98, color=(38, 50, 72), bold=.8)


def midcentury(p, m):
    L = scene(m, disc=False)
    P = pal(wall=(240, 226, 196), table=(94, 132, 146), gd=(224, 164, 58), bl=(236, 172, 156), nv=(38, 58, 86), sg=(140, 160, 104), bu=(122, 164, 172), ro=(214, 128, 110), iv=(252, 246, 230))
    yy, xx = grid()
    im = P[L.idx].copy()
    bg = np.zeros((PH, PW), int)
    d = Image.new('L', (PW, PH))
    dr = ImageDraw.Draw(d)
    for q, c in (([(60, 560), (400, 500), (460, 960), (100, 1010)], 1), ([(560, 480), (1010, 540), (960, 900), (600, 860)], 2)):
        dr.polygon([tuple(z) for z in curve(q, True) * S], fill=c)
    bg = np.asarray(d)
    w = L.idx == WALL
    im[w & (bg == 1)], im[w & (bg == 2)] = col((236, 196, 176)), col((226, 196, 122))
    im *= (1 + (p.rng.random((PH, PW)) - .5) * .06)[..., None]
    ink = np.maximum(edges(L, 2.2) * p.blur(L.subj.astype(np.float32), 2).clip(0, 1), L.ink)
    ink = np.roll(ink, (int(-6 * S), int(7 * S)), (0, 1))      # printed slightly off register
    p.img = mix(im, col((34, 42, 60)), ink)
    for x, y, r in ((190, 545, 52), (915, 600, 66), (880, 1180, 34)):
        for k in range(8):
            t = k * np.pi / 8 + .1
            q = r * (1 if k % 2 else .6)
            p.line([(x - np.cos(t) * q, y - np.sin(t) * q), (x + np.cos(t) * q, y + np.sin(t) * q)], 2.2, wobble=0)
    return dict(font=F('chelsea-market'), sizes=[84, 78, 70], gap=1.18, color=(38, 58, 86), foot=IVORY)


def art_deco(p, m):
    L = scene(m, disc=False, horizon=None)
    yy, xx = grid()
    gold = col((214, 176, 104))
    n = p.fractal((PH, PW), 260)
    foil = gold * (.86 + .34 * n + .1 * np.sin((xx + yy) / 340))[..., None]
    t = np.arctan2(yy - 1090 * S, xx - PW / 2)
    ray = (np.floor(t / (np.pi / 26)) % 2)
    base = np.ones((PH, PW, 3), np.float32) * col((22, 32, 54))
    im = base * (1 + .34 * ray * (yy < 1090 * S) * smooth(440 * S, 560 * S, yy))[..., None]
    edge_r = np.abs(((t / (np.pi / 26)) % 1) - .5)
    d = np.hypot(yy - 1090 * S, xx - PW / 2)
    rl = smooth(1.9 / np.maximum(d, 1) * 13, .6 / np.maximum(d, 1) * 13, .5 - edge_r) * (yy < 1090 * S) * smooth(450 * S, 520 * S, yy)
    im = mix(im, foil, rl * .8)
    P = pal(iv=(244, 234, 210), nv=(30, 48, 84), bl=(232, 190, 178), gd=(206, 164, 88), sg=(74, 112, 104), bu=(84, 118, 160), sa=(226, 204, 160), ro=(210, 152, 146), dp=(20, 28, 46))
    im = np.where(L.subj[..., None], P[L.idx] * (1.18 - .42 * L.h)[..., None], im)
    im = mix(im, foil, np.maximum(edges(L, 2.8), L.ink * .95))
    b = np.minimum(np.minimum(xx, PW - xx), np.minimum(yy, PH - yy)) / S
    cut = (np.minimum(xx, PW - xx) + np.minimum(yy, PH - yy)) / S
    for a, w in ((34, 5), (48, 1.8), (56, 1.8)):
        q = np.minimum(b - a, (cut - 2 * a - 60) / 1.41)
        im = mix(im, foil, smooth(w / 2 + .7, w / 2 - .3, np.abs(q)))
    st = (np.abs(yy - 1096 * S) < 2.4 * S) | (np.abs(yy - 1110 * S) < 1 * S)
    im = mix(im, foil, (st & (b > 90) & ~L.subj).astype(np.float32))
    p.img = np.clip(im, 0, 1)
    return dict(font=F('limelight'), sizes=[80, 74, 68], gap=1.18, color=(226, 190, 120), opaque=True, foot=(214, 176, 104), footy=-46, footx=44, notefont=F('poiret-one'), notesize=44)


def bauhaus(p, m):
    P = pal(gd=(226, 168, 56), bl=(236, 168, 152), nv=(32, 50, 88), sg=(120, 146, 128), bu=(98, 136, 186), iv=(248, 242, 228), ro=(216, 128, 112))
    im = Image.new('RGB', (PW, PH), (240, 232, 214))
    d = ImageDraw.Draw(im)
    s = lambda *a: tuple(v * S for v in a)
    c = lambda k: tuple(int(v * 255) for v in P[k])
    d.rectangle(s(0, 480, 540, 1020), fill=c(C_NV))
    d.pieslice(s(0, 480, 1080, 1560), 180, 270, fill=c(C_BU))
    d.rectangle(s(540, 480, 1080, 1020), fill=c(C_GD))
    d.ellipse(s(610, 510, 1050, 950), fill=c(C_BL))
    for k in range(9):
        d.rectangle(s(0, 1035 + k * 21, 540, 1045 + k * 21), fill=c(C_DP))
    d.polygon([s(540, 1020), s(1080, 1020), s(1080, 1235)], fill=c(C_RO))
    d.polygon([s(540, 1020), s(540, 1235), s(1080, 1235)], fill=c(C_IV))
    L = scene(m, disc=False, horizon=None)
    img = np.asarray(im, np.float32) / 255
    img = np.where(L.subj[..., None], P[L.idx], img)
    img = mix(img, P[C_DP], np.maximum(L.ink, edges(L, 1.4) * p.blur(L.subj.astype(np.float32), 1.5) * 0))
    halo = (edges(L, 7) > .3) & ~L.subj
    img = np.where(halo[..., None], P[C_IV], img)
    p.img = np.clip(img * (1 + (p.rng.random((PH, PW)) - .5) * .075 + (p.fractal((PH, PW), 200) - .5) * .06)[..., None], 0, 1).astype(np.float32)
    return dict(font=F('jost-bold'), sizes=[88, 82, 76], gap=1.06, color=(32, 50, 88), align='l', notefont=F('jost-regular'), notesize=40)


def cubist(p, m):
    L = scene(m)
    P = pal(wall=(206, 196, 178), table=(112, 128, 146), disc=(226, 190, 176), gd=(206, 160, 86), sg=(132, 148, 120))
    im0 = mix(P[L.idx] * (1.1 - .2 * L.h)[..., None], P[C_DP], np.maximum(L.ink, edges(L, 2.2) * .8))
    yy, xx = grid()
    code = np.zeros((PH, PW), np.int64)
    lines = np.zeros((PH, PW), np.float32)
    shade = np.zeros((PH, PW), np.float32)
    for k in range(9):
        a = p.rng.random() * np.pi
        cx, cy = (W / 2 + p.rng.normal() * 260) * S, (830 + p.rng.normal() * 210) * S
        q = (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a)
        code = code * 2 + (q > 0)
        lines = np.maximum(lines, smooth(2.0, .7, np.abs(q)))
        shade += np.sign(q) * np.exp(-np.abs(q) / (74 * S)) * .085
    _, f = np.unique(code, return_inverse=True)
    f = f.reshape(code.shape)
    n = f.max() + 1
    zone = smooth(455 * S, 520 * S, yy)
    ox, oy = p.rng.normal(size=n) * 26 * S, p.rng.normal(size=n) * 20 * S
    sc = 1 + p.rng.normal(size=n) * .07
    jx = PW / 2 + (xx - PW / 2) * (1 + (sc[f] - 1) * zone) + ox[f] * zone
    jy = 830 * S + (yy - 830 * S) * (1 + (sc[f] - 1) * zone) + oy[f] * zone
    im = im0[np.clip(jy, 0, PH - 1).astype(int), np.clip(jx, 0, PW - 1).astype(int)]
    t = by_shape(bristle(p, 6, 50, 3), f.astype(int), p)
    im = im * (1 + (shade + (t - .5) * .16) * zone + (p.rng.normal(size=n) * .05)[f] * zone)[..., None]
    p.img = np.clip(mix(im, col((40, 46, 62)), lines * zone * .85), 0, 1).astype(np.float32)
    return dict(font=F('amatic-sc'), sizes=[140, 128, 116], gap=.96, color=DEEP, foot=IVORY, bold=1)


def palette_knife(p, m):
    L = scene(m)
    P = pal(wall=(226, 214, 194), table=(66, 92, 132), disc=(244, 226, 190), bl=(222, 138, 128), sa=(212, 176, 128), gd=(224, 172, 72), nv=(30, 46, 84), sg=(132, 158, 120))
    im = mix(P[L.idx] * (1.12 - .26 * L.h)[..., None], P[C_DP], L.ink)
    ang = (np.round(p.fractal((PH, PW), 520) * 9) / 9 * 4 + .4 * (L.sid % 3)).astype(np.float32)
    img, h = strokes(p, im, [96, 50, 20, 10], ang, .1, aspect=1.8, cover=1.6, mask=p.blur(L.subj.astype(np.float32), 8) > .12, sid=L.sid)
    img = mix(img, P[C_DP], np.maximum(L.ink, edges(L, 1.6) * L.subj * .5) * .85)
    t = by_shape(bristle(p, 5, 130, 1.7), (h * 40).astype(int), p)
    p.img = np.clip(img * (1 + emboss(h, 3.2) + (t - .5) * .15)[..., None], 0, 1).astype(np.float32)
    return dict(font=F('rock-salt'), sizes=[66, 60, 54], gap=1.52, color=(30, 42, 70), foot=IVORY, halo=(232, 222, 204))


def folk_art(p, m):
    L = scene(m, disc=False)
    P = pal(wall=(34, 48, 80), table=(226, 196, 122), gd=(230, 176, 74), bl=(240, 182, 172), nv=(70, 108, 160), sg=(136, 168, 120), bu=(130, 170, 210), iv=(252, 246, 230), ro=(222, 134, 126), dp=(24, 32, 52))
    p.img = (P[L.idx] * (1 + (p.fractal((PH, PW), 34) - .5) * .09)[..., None]).astype(np.float32)
    p.img = mix(p.img, P[C_DP], L.ink * L.subj)
    p.img = mix(p.img, P[C_IV], L.ink * ~L.subj)
    im = Image.fromarray((np.clip(p.img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    dot = lambda x, y, r, c: d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=c)
    # rows of dots just inside the big shapes
    for q, slot in L.polys:
        area = np.ptp(q[:, 0]) * np.ptp(q[:, 1])
        if slot in (TABLE, C_DP, C_IV) or area < 5200 or min(np.ptp(q, 0)) < 34:
            continue
        cen = q.mean(0)
        e = np.vstack([q, q[:1]])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(e, axis=0).T))]
        for t in np.arange(0, s[-1], 14):
            x, y = np.interp(t, s, e[:, 0]), np.interp(t, s, e[:, 1])
            v = cen - (x, y)
            x, y = np.array([x, y]) + v / (np.hypot(*v) + 1e-6) * 10
            j, i = int(np.clip(y * S, 0, PH - 1)), int(np.clip(x * S, 0, PW - 1))
            if L.idx[j, i] == slot:
                dot(x, y, 2.7, IVORY if slot != C_BL else (222, 134, 126))
    def bloom(x, y, r, c, c2):
        for k in range(6):
            t = k * np.pi / 3
            dot(x + np.cos(t) * r * .62, y + np.sin(t) * r * .62, r * .4, c)
        dot(x, y, r * .32, c2)
    def sprig(x, y, s, up=1):
        for k in range(4):
            for sg in (-1, 1):
                t = [(x, y - up * k * 17 * s), (x + sg * 15 * s, y - up * (k * 17 + 15) * s), (x + sg * 4 * s, y - up * (k * 17 + 17) * s)]
                d.polygon([(a * S, b * S) for a, b in t], fill=(136, 168, 120))
        d.line([(x * S, (y + up * 12 * s) * S), (x * S, (y - up * 70 * s) * S)], fill=(136, 168, 120), width=int(3 * S))
    for x, y, r in ((110, 560, 40), (985, 585, 44), (95, 800, 30), (1000, 815, 28), (200, 480, 24), (880, 478, 26), (60, 690, 16), (1030, 700, 18)):
        bloom(x, y, r, *(((240, 182, 172), (230, 176, 74)) if r > 27 else ((230, 176, 74), IVORY)))
    for x, y, s in ((110, 720, 1), (990, 750, 1), (60, 950, .9), (1020, 950, .9)):
        sprig(x, y, s)
    for x in range(30, W, 60):
        y = 1218
        d.polygon([((x + a) * S, (y + b) * S) for a, b in ((-24, 0), (0, -22), (24, 0), (0, 22))], fill=(34, 48, 80))
        dot(x, y, 7, (240, 182, 172))
        dot(x + 30, y, 5, (222, 134, 126))
        dot(x + 30, 28, 6, (230, 176, 74))
        dot(x, 28, 6, (240, 182, 172))
    p.img = np.asarray(im, np.float32) / 255 * (1 + p.tooth * .01)[..., None]
    return dict(font=F('berkshire-swash'), sizes=[92, 84, 76], gap=1.14, color=IVORY, opaque=True, foot=(34, 48, 80))


def cut_outs(p, m):
    im = p.img
    blocks = [((0, 0, 1080, 470), IVORY), ((0, 470, 400, 860), (232, 178, 168)), ((400, 470, 760, 800), (98, 134, 184)), ((760, 470, 1080, 900), (232, 184, 92)),
              ((0, 860, 400, 1350), (150, 172, 140)), ((400, 800, 760, 1350), (246, 238, 222)), ((760, 900, 1080, 1350), (40, 60, 108))]
    for (x0, y0, x1, y1), c in blocks:
        p.cutout(rect(x0 - 8, y0 - 6, x1 + 8, y1 + 6), c, 2.5, shadow=.2, closed_curve=False)
    def frond(x, y, s, a, c):
        q, n = [], 7
        for k in range(n * 2):
            t = a + (k - n + .5) / n * 1.45 * np.pi / 1.4
            r = s * (1 if k % 2 == 0 else .42)
            q.append((x + np.cos(t) * r, y + np.sin(t) * r))
        q.append((x - np.cos(a) * s * .32, y - np.sin(a) * s * .32))
        p.cutout(q, c, 2, shadow=.22)
    for x, y, s, a, c in ((110, 590, 120, -1.2, IVORY), (965, 600, 118, -2, (232, 178, 168)), (110, 1160, 130, -.7, (40, 60, 108)), (975, 1120, 125, -2.3, (232, 184, 92))):
        frond(x, y, s, a, c)
    vector(p, m, 'collage', r=310)
    return dict(font=F('abril-fatface'), sizes=[90, 82, 74], gap=1.12, color=(40, 60, 108), foot=NAVY, footplate=IVORY)


def woodblock(p, m):
    L = warped(p, scene(m), 1.6, 50)
    yy, xx = grid()
    P = pal(wall=(238, 224, 196), table=(82, 118, 158), disc=(238, 168, 146), nv=(38, 62, 106), gd=(222, 178, 96), sg=(122, 150, 112), bu=(112, 150, 188), bl=(236, 190, 172), iv=(248, 240, 220))
    im = P[L.idx].copy()
    w = L.idx == WALL
    top = smooth(760 * S, 150 * S, yy) ** .9
    im[w] = mix(im, col((64, 100, 146)), top * .92)[w]                       # graded sky
    im[L.idx == DISC] *= (1.12 - .2 * smooth(480 * S, 1100 * S, yy))[L.idx == DISC][:, None]
    # wave pattern on the table
    r = 34 * S
    row = np.floor(yy / (r * .5))
    best = np.zeros((PH, PW), np.float32)
    done = np.zeros((PH, PW), bool)
    for k in (2, 1, 0):
        cy = (row + k) * r * .5 + r * .5
        cx = (np.floor(xx / (2 * r) + ((row + k) % 2) * .5) + .5 - ((row + k) % 2) * .5) * 2 * r
        d = np.hypot(xx - cx, yy - cy) / r
        k2 = (d < 1) & ~done
        best = np.where(k2, smooth(.13, .07, np.abs(((d * 3) % 1) - .92)), best)
        done |= k2
    im = mix(im, col((226, 234, 236)), best * (L.idx == TABLE) * .8)
    cloud = np.zeros((PH, PW), np.float32)
    for x0, x1, y in ((-40, 330, 560), (60, 250, 600), (780, 1130, 610), (860, 1040, 650), (-40, 170, 900), (900, 1120, 880)):
        d = np.hypot(np.maximum(np.maximum(x0 * S - xx, xx - x1 * S), 0), yy - y * S)
        cloud = np.maximum(cloud, smooth(21 * S, 20 * S, d))
    im = mix(im, col((250, 243, 226)), cloud * ~L.subj)
    grain = by_shape(bristle(p, 1, 380, 2.4), np.zeros_like(L.sid), p)
    im *= (1 + (grain - .5) * .13)[..., None]
    key = np.maximum(edges(L, 3.) * p.blur(L.subj.astype(np.float32), 2).clip(0, 1) * 1.4, L.ink).clip(0, 1)
    p.img = np.clip(mix(im, col((30, 38, 60)), key * smooth(.05, .3, grain)), 0, 1).astype(np.float32)
    p.cover(rect(958, 1100, 1010, 1190), (222, 140, 122), .95, rough=2, closed_curve=False)
    p.text('fi', 984, 1158, 50, NOTE, IVORY, opaque=True)
    return dict(font=F('shippori-mincho'), sizes=[86, 80, 72], gap=1.16, color=(250, 244, 230), opaque=True, bold=.6, footplate=(248, 242, 228))


def marbled(p, m):
    yy, xx = grid()
    n1, n2 = p.fractal((PH, PW), 620, 5), p.fractal((PH, PW), 500, 5)
    t = (yy / PH * 5 + n1 * 7 + np.sin(xx / PW * 5 + n2 * 8) * .9)
    comb = np.abs(((xx / (110 * S) + n2 * .6) % 1) - .5) * 1.5
    t = t + comb
    cs = np.array([NAVY, IVORY, BLUSH, IVORY, BLUE, NAVY, GOLD, IVORY, ROSE, BLUE], np.float32) / 255
    f = (t * 3.1) % len(cs)
    i = f.astype(int)
    im = cs[i]
    e = smooth(.05, .0, np.minimum(f - i, 1 - f + i))
    im = mix(im, col((232, 206, 150)), e * .7)
    im = im * (1 + p.tooth * .01)[..., None]
    # an arched ivory label for the picture and words
    d = np.where(yy < 560 * S, np.hypot(xx - PW / 2, yy - 560 * S) - 440 * S, np.maximum(np.abs(xx - PW / 2) - 440 * S, yy - 1218 * S))
    im = im * (1 - .4 * smooth(26, 0, d))[..., None]
    im = mix(im, p.img, smooth(1, -1, d))
    im = mix(im, col((205, 166, 92)), smooth(2.2 * S, 1.2 * S, np.abs(d + 17 * S)))
    L = scene(m, disc=False, horizon=None, r=290, cy=880)
    P = pal(gd=(205, 166, 92))
    im = np.where(L.subj[..., None], P[L.idx] * (1.05 - .1 * L.h)[..., None], im)
    p.img = np.clip(mix(im, col((190, 146, 72)), np.maximum(edges(L, 2.2) * p.blur(L.subj.astype(np.float32), 1.5).clip(0, 1) * 1.6, L.ink).clip(0, 1)), 0, 1).astype(np.float32)
    return dict(font=F('cormorant-bold'), sizes=[74, 70, 66], gap=1.02, width=640, top=232, height=256, foot=NAVY, footplate=IVORY, notesize=46)


def pop_art(p, m):
    L = scene(m)
    yy, xx = grid()
    P = pal(wall=(120, 176, 224), table=(248, 200, 72), disc=(255, 250, 236), nv=(36, 60, 130), gd=(250, 196, 48), bl=(250, 172, 172), sg=(126, 190, 130), bu=(110, 170, 226), ro=(238, 120, 126), iv=(255, 252, 244), sa=(252, 226, 170))
    im = P[L.idx].copy()
    t = np.arctan2(yy - 830 * S, xx - PW / 2)
    ray = (np.floor((t + .1) / (np.pi / 14)) % 2) * (yy > 470 * S)
    im = np.where(((L.idx == WALL) & (ray > 0))[..., None], col((250, 172, 172)), im)
    v = np.where(L.idx == WALL, .3, np.where(L.idx == TABLE, .16, np.where(np.isin(L.idx, (C_BL, C_BU, C_GD, C_SG)), smooth(.45, 1., L.h) * .75, 0)))
    dots = halftone(v.astype(np.float32), 13 * S, .7, xx, yy)
    im = mix(im, np.where((L.idx == WALL)[..., None], col((255, 252, 244)), P[L.idx] * .72), dots * .85)
    im = mix(im, col((18, 22, 38)), np.maximum(edges(L, 6.5), L.ink))
    p.img = im.astype(np.float32)
    # speech box for the words
    q = [(60, 60), (1020, 52), (1026, 452), (560, 456), (470, 530), (455, 458), (54, 452)]
    p.cover([(x + 10, y + 12) for x, y in q], (18, 22, 38), 1, rough=0, closed_curve=False)
    p.cover([(x * 1.0, y) for x, y in q], (18, 22, 38), 1, rough=0, closed_curve=False)
    c = np.mean(q, 0)
    q2 = [(68, 68), (1012, 60), (1018, 444), (553, 448), (480, 510), (466, 450), (62, 444)]
    p.cover(q2, (255, 252, 244), 1, rough=0, closed_curve=False)
    return dict(font=F('bangers'), sizes=[100, 92, 84], gap=1.04, color=(28, 40, 84), foot=(18, 22, 38), bold=.4)


def engraving(p, m):
    L = scene(m)
    yy, xx = grid()
    paper = np.ones_like(p.img) * col((241, 231, 208)) * (1 + (p.fractal((PH, PW), 400) - .5) * .13 + p.tooth * .012)[..., None]
    tone = np.clip(TONE[L.idx] * (.45 + 1.0 * L.h) + .05, 0, 1)
    tone = np.where(L.idx == WALL, 0, tone)
    tone = np.where(L.idx == DISC, 0.0 + .26 * smooth(150 * S, 400 * S, np.hypot(xx - 470 * S, yy - 700 * S)), tone)
    tone = np.where(L.idx == TABLE, .34, tone)
    bend = L.h * 5 + p.fractal((PH, PW), 500) * 3
    ang = np.where(L.subj, angles(p, L.sid, 1.2) - .6, 0)
    v = (yy * np.cos(ang) + xx * np.sin(ang)) / (5.2 * S) + bend * np.where(L.subj, .7, .2)
    tri = np.abs((v % 1) - .5) * 2
    ink = smooth(1 - tone * .95 + .09, 1 - tone * .95 - .09 + .18, tri + .09) * (tone > .06)
    v2 = (yy * np.cos(ang + 1.1) + xx * np.sin(ang + 1.1)) / (5.2 * S)
    ink = np.maximum(ink, smooth(.45, .75, tone) * (np.abs((v2 % 1) - .5) * 2 > .62))
    q = np.hypot((xx - PW / 2) / 1.17, yy - 832 * S) / S * 1.06
    ink = np.where((q > 398) & ~L.subj, 0, ink)
    ink = np.maximum(ink, smooth(1.6, .8, np.abs(q - 402)) + smooth(3, 2.2, np.abs(q - 411)))
    ink = np.maximum(ink, np.maximum(edges(L, 2.) * p.blur(L.subj.astype(np.float32), 2), L.ink))
    ink = np.clip(p.blur(np.clip(ink, 0, 1), .8), 0, 1)
    p.img = mix(paper, col((44, 46, 62)), ink * .93).astype(np.float32)
    return dict(font=F('im-fell-english'), sizes=[96, 88, 80], gap=1.06, color=(44, 46, 62), top=96, height=270)


def scratchboard(p, m):
    L = scene(m, disc=True)
    P = pal(wall=(20, 24, 36), table=(150, 170, 198), disc=(214, 176, 112), nv=(104, 138, 196), gd=(240, 196, 104), bl=(246, 198, 188), sg=(160, 196, 146), bu=(140, 178, 224), iv=(252, 248, 236), dp=(20, 24, 36), sa=(236, 218, 180), ro=(240, 168, 160))
    lum = np.array([0, 1, .42, .8, .8, .6, .55, .8, .7, 0, .3, .5], np.float32)[L.idx] * (1.25 - .75 * L.h)
    yy, xx = grid()
    q = np.hypot(xx - PW / 2, (yy - ART_Y * S)) / S
    lum = np.where(L.idx == DISC, .62 * smooth(430, 150, q), lum)
    lum = np.where(L.idx == TABLE, .34 * smooth(1280 * S, 1010 * S, yy), lum)
    im = Image.new('RGB', (PW, PH), (18, 22, 34))
    d = ImageDraw.Draw(im)
    ang = angles(p, L.sid)
    n = 125000
    xs, ys, u = p.rng.random(n) * (PW - 1), p.rng.random(n) * (PH - 460 * S - 1) + 460 * S, p.rng.random(n)
    jit, ln = p.rng.normal(size=n) * .1, 9 + p.rng.random(n) * 15
    for x, y, r, a, l in zip(xs, ys, u, jit, ln):
        j, i = int(y), int(x)
        if r > lum[j, i]:
            continue
        k = L.idx[j, i]
        t = np.arctan2(y - ART_Y * S, x - PW / 2) if k == DISC else (0 if k == TABLE else ang[j, i])
        t += a
        dx, dy = np.cos(t) * l, np.sin(t) * l
        j2, i2 = min(PH - 1, max(0, int(y + dy))), min(PW - 1, max(0, int(x + dx)))
        if L.sid[j2, i2] != L.sid[j, i]:
            dx = dy = 0 if False else dx * .3
        d.line([(x - dx * .4, y - dy * .4), (x + dx, y + dy)], fill=tuple(int(v * 255) for v in P[k]), width=2)
    img = np.asarray(im, np.float32) / 255
    e = edges(L, 2.0) * p.blur(L.subj.astype(np.float32), 2).clip(0, 1) * 1.5
    img = mix(img, col((250, 244, 228)), np.clip(e, 0, 1) * smooth(-1.6, .2, p.tooth))
    img = mix(img, col((250, 244, 228)), L.ink * ~L.subj)
    p.img = mix(img, col((18, 22, 34)), L.ink * L.subj).astype(np.float32)
    return dict(font=F('amatic-sc'), sizes=[140, 128, 116], gap=.96, color=(250, 244, 228), opaque=True, foot=(214, 176, 112), bold=1)


def scene(m, **k):
    L = Layers(**k)
    MOTIFS[m](L)
    return L.done()


STYLES = [('Watercolor and ink', watercolor), ('Pen sketchbook', pen_sketch), ('Torn paper collage', collage), ('Brush ink wash', ink_wash),
          ('Gouache', gouache), ('Oil painting', oil), ('Pointillism', pointillism), ('Linocut print', linocut), ('Riso print', riso),
          ('Chalkboard', chalk), ('Crayon', crayon), ('Pencil drawing', pencil), ('Stained glass', stained_glass), ('Mosaic tiles', mosaic),
          ('Embroidery', embroidery), ('Cross-stitch', cross_stitch), ('Cyanotype', cyanotype), ('One-line drawing', one_line),
          ('Mid-century print', midcentury), ('Art deco', art_deco), ('Bauhaus shapes', bauhaus), ('Cubist', cubist),
          ('Palette knife', palette_knife), ('Folk art', folk_art), ('Color-block cut-outs', cut_outs), ('Japanese woodblock', woodblock),
          ('Marbled paper', marbled), ('Pop art', pop_art), ('Vintage engraving', engraving), ('Scratchboard', scratchboard)]


# ---------- words on the page ----------

def words(p, text, note, o):
    if o.get('done'):
        return
    top, height = o.get('top', 78), o.get('height', 272)
    width, color = o.get('width', 880), o.get('color', DEEP)
    f, gap, sizes = o['font'], o.get('gap', 1.32), o.get('sizes', [88, 82, 76, 70])
    sizes = list(sizes) + [int(sizes[-1] * k) for k in (.92, .84, .76, .68)]
    ls, s = artist.fit(text, f, sizes, width, height, gap)
    y0 = top + (height - len(ls) * s * gap) / 2 + s * .86
    over = y0 + (len(ls) - 1) * s * gap + .28 * s - (o.get('notey', top + height + 56) - 74)
    y0 -= max(0, min(over, y0 - .76 * s - 58))        # keep air between a long heading and its note
    opaque = o.get('opaque', False)
    if o.get('plate') or o.get('halo'):
        c = o.get('plate') or o['halo']
        q = rect(70, top - 22, W - 70, top + height + 92)
        if o.get('plate'):
            p.cover(q, c, 1, rough=0, closed_curve=False)
            for a, b in zip(q, q[1:] + q[:1]):
                p.line([a, b], 3, color, wobble=0)
        elif o.get('calm'):         # quiet the paint behind the words, fading out above the picture
            yy, _ = grid()
            p.img = mix(p.img, col(c), smooth(520 * S, 330 * S, yy) * o['calm']).astype(np.float32)
        else:
            m, (x0, yy0, x1, yy1) = p._poly(q, 0, 16, False)
            p.img[yy0:yy1, x0:x1] = mix(p.img[yy0:yy1, x0:x1], col(c), m * .78)
    for k, l in enumerate(ls):
        p.text(l, 84 if o.get('align') else W / 2, y0 + k * s * gap, s, f, color, 1.7, anchor='l' if o.get('align') else 'm',
               bold=o.get('bold', 0), opaque=opaque or f != SCRIPT, jitter=.8 if f in (SCRIPT, NOTE) else .25,
               painted=f in (SCRIPT, NOTE))
    ny = o.get('notey', top + height + 56)
    p.text(note, 84 if o.get('align') else W / 2, ny, o.get('notesize', 58), o.get('notefont', NOTE), o.get('notecolor', color), 1.5,
           anchor='l' if o.get('align') else 'm', opaque=True, painted=False)


def foot(p, o):
    if o.get('done') or o.get('foot', NAVY) is None:
        return
    y = 1312 + o.get('footy', 0)
    if o.get('footplate'):
        p.cover(rect(-10, 1264, W + 10, H + 10), o['footplate'], 1, rough=1.5, closed_curve=False)
    if o.get('footcenter'):
        p.text('the flavor of inks' + o.get('page', ''), W / 2, o['footcenter'], 40, NOTE, o.get('foot', NAVY), anchor='m', opaque=True, painted=False)
        return
    p.text('the flavor of inks' + o.get('page', ''), 60 + o.get('footx', 0), y, 40, NOTE, o.get('foot', NAVY), anchor='l', opaque=True, painted=False)


def sample(i, text, note, path, motif='desk'):
    p = Sheet(700 + i)
    p.lines_for = lambda n: _split(text, n)
    o = STYLES[i][1](p, motif)
    p.img = np.asarray(p.img, np.float32).copy()
    words(p, text, note, o)
    foot(p, o)
    p.save(path)


def _split(t, n):
    out, cur = [], ''
    for w in t.split():
        if len(cur + ' ' + w) > n and cur:
            out.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    return out + [cur]
