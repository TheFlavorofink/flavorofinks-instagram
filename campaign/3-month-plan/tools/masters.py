"""Thirty looks, each inspired by the signature style of one historical artist.

Every artist here died more than 70 years ago. The looks borrow a manner (brushwork, colour, line, ornament);
no artwork is copied. Credit them as "inspired by", never as the artist's own work.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import styles
from artist import MOTIFS, rect
from paint import BLUE, BLUSH, DEEP, GOLD, H, IVORY, NAVY, NOTE, PH, PW, ROSE, S, SAGE, SAND, SCRIPT, W, Sheet, curve, smooth
from styles import (C_BL, C_BU, C_DP, C_GD, C_IV, C_NV, C_RO, C_SA, C_SG, DISC, HORIZON, TABLE, TONE, WALL, F, angles, bristle, by_shape,
                    col, edges, emboss, grid, mix, pal, scene, strokes, warped)

TAU = 2 * np.pi


class Pen:
    """Flat drawing on the page in page units."""

    def __init__(self, p, flip=True):
        self.p = p
        self.flip = flip and bool(getattr(p, 'slide', 0) % 2)       # every other slide mirrors its background
        self.im = Image.fromarray((np.clip(p.img, 0, 1) * 255).astype(np.uint8))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, q, c, curved=False, line=None, w=2):
        q = curve(q, True) if curved else np.array(q, float)
        if self.flip:
            q = np.c_[W - q[:, 0], q[:, 1]]
        t = [tuple(v) for v in q * S]
        self.d.polygon(t, fill=c)
        if line:
            self.d.line(t + [t[0]], fill=line, width=max(1, int(w * S)), joint='curve')

    def dot(self, x, y, r, c, line=None, w=2, ry=None):
        ry = ry or r
        x = W - x if self.flip else x
        self.d.ellipse(((x - r) * S, (y - ry) * S, (x + r) * S, (y + ry) * S), fill=c, outline=line, width=max(1, int(w * S)))

    def line(self, q, c, w=2, curved=True):
        q = curve(q, n=12) if curved and len(q) > 2 else np.array(q, float)
        if self.flip:
            q = np.c_[W - q[:, 0], q[:, 1]]
        self.d.line([tuple(v) for v in q * S], fill=c, width=max(1, int(w * S)), joint='curve')

    def pie(self, x, y, r, a, b, c):
        if self.flip:
            x, a, b = W - x, 180 - b, 180 - a
        self.d.pieslice(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), a, b, fill=c)

    def leaf(self, x, y, a, l, w, c, vein=None, line=None):
        u, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        o = np.array([x, y])
        self.poly([o, o + u * l * .35 + n * w, o + u * l * .75 + n * w * .6, o + u * l, o + u * l * .75 - n * w * .6, o + u * l * .35 - n * w], c, True, line)
        if vein:
            self.line([o, o + u * l * .9], vein, 1.4)

    def flower(self, x, y, r, c, eye, n=6, line=None):
        for k in range(n):
            t = k * TAU / n
            self.dot(x + np.cos(t) * r * .58, y + np.sin(t) * r * .58, r * .42, c, line, 1.6)
        self.dot(x, y, r * .3, eye, line, 1.6)

    def spiral(self, x, y, r, c, w=3, turns=2.6, a0=0, sg=1):
        t = np.linspace(0, 1, 70)
        a = a0 + sg * t * turns * TAU
        self.line(np.c_[x + np.cos(a) * r * t, y + np.sin(a) * r * t], c, w, False)

    def done(self):
        self.p.img = np.asarray(self.im, np.float32) / 255


def objects(p, m, P, line=None, lw=2.2, shade=.12, fill=1., amount=0, **k):
    """Put the picture on the current page as flat shapes with an optional contour."""
    L = scene(m, disc=False, horizon=None, **k)
    if amount:
        L = warped(p, L, amount, 40)
    im = P[L.idx] * (1 + shade * .5 - shade * L.h)[..., None]
    p.img = mix(p.img, im, L.subj.astype(np.float32) * fill)
    c = col(line) if line else P[C_DP]
    e = L.ink if not line else np.maximum(L.ink, edges(L, lw))
    p.img = np.clip(mix(p.img, c, e), 0, 1).astype(np.float32)
    return L


def ground(p, c, tex=.012):
    p.img = (np.ones_like(p.img) * col(c) * (1 + p.tooth * tex)[..., None]).astype(np.float32)


def bands(stops, t):
    """Colour ramp: stops = [(position, colour)]."""
    x = [s[0] for s in stops]
    return np.stack([np.interp(t, x, [s[1][k] / 255 for s in stops]) for k in range(3)], -1).astype(np.float32)


def outline(p, L, c, w, k=1.):
    near = p.blur(L.subj.astype(np.float32), 2.5).clip(0, .5) * 2
    return mix(p.img, col(c), np.clip(np.maximum(edges(L, w) * near, L.ink) * k, 0, 1)).astype(np.float32)


def van_gogh(p, m):
    L = scene(m, disc=False)
    yy, xx = grid()
    x, y = xx / S, yy / S
    vor = [(150, 560, 130, 1), (930, 600, 150, -1), (60, 860, 100, -1), (1010, 900, 110, 1), (765, 500, 70, 1), (330, 470, 70, -1)]
    if getattr(p, 'slide', 0):         # move the lights around from slide to slide
        vor = [((W - a if p.slide % 2 else a) + p.rng.normal() * 26, max(520, b + p.rng.normal() * 40), c * p.rng.uniform(.8, 1.15), d) for a, b, c, d in vor]
    u, v = np.ones_like(x), .35 * np.sin(x / 130) + .15 * np.sin(y / 60)
    im = bands([(0, (28, 48, 104)), (420, (42, 78, 148)), (760, (88, 134, 186)), (1025, (150, 180, 196))], y + 34 * np.sin(x / 120) + 20 * np.sin(y / 34))
    for cx, cy, r, sg in vor:
        d = np.hypot(x - cx, y - cy)
        g = np.exp(-(d / r) ** 2) * 6
        u += -sg * (y - cy) / (d + 1) * g
        v += sg * (x - cx) / (d + 1) * g
        ring = .5 + .5 * np.cos(d / r * 13)
        im = mix(im, bands([(0, (255, 236, 150)), (.32, (246, 200, 82)), (.7, (176, 204, 190)), (1, (92, 138, 190))], d / r), smooth(1.05, .5, d / r) * (.55 + .45 * ring))
    ang = np.arctan2(v, u).astype(np.float32)
    P = pal(table=(206, 150, 62), bl=(222, 130, 104), nv=(30, 50, 108), sg=(92, 132, 84), bu=(84, 132, 188), gd=(248, 200, 70), iv=(250, 240, 206), sa=(222, 178, 96), dp=(22, 30, 60))
    im = np.where((L.idx == WALL)[..., None], im, P[L.idx] * (1.14 - .3 * L.h)[..., None])
    ang = np.where(L.idx == WALL, ang, np.where(L.idx == TABLE, .12 * np.sin(x / 80), angles(p, L.sid)))
    img, h = strokes(p, im, [24, 13, 7.5], ang.astype(np.float32), .1, aspect=4.4, cover=2.1, sid=L.sid, chroma=.025)
    p.img = np.clip(img * (1 + emboss(h, 2.))[..., None], 0, 1).astype(np.float32)
    p.img = outline(p, L, (24, 34, 72), 3.4, .9)
    if getattr(p, 'slide', 0):         # steam and other loose lines glow against the night
        p.img = mix(p.img, col((255, 244, 206)), L.ink * (L.idx == WALL) * .85).astype(np.float32)
    return dict(font=F('gochi-hand'), sizes=[102, 94, 86], gap=1.02, color=(255, 246, 214), opaque=True, bold=1.6, halo=(30, 52, 108), calm=.76, foot=(44, 30, 24), footplate=(226, 178, 84))


def monet(p, m):
    L = scene(m, disc=False)
    yy, xx = grid()
    x, y = xx / S, yy / S
    n = p.fractal((PH, PW), 260)
    im = bands([(0, (196, 208, 226)), (300, (214, 206, 222)), (600, (176, 200, 206)), (850, (148, 182, 170)), (1000, (122, 160, 168)), (1350, (92, 128, 164))], y + (n - .5) * 420)
    P = pal(bl=(232, 168, 172), nv=(84, 104, 150), sg=(126, 162, 122), bu=(140, 168, 200), gd=(240, 206, 122), iv=(248, 242, 230), sa=(222, 204, 176), dp=(70, 84, 124), ro=(222, 150, 160))
    im = np.where(L.subj[..., None], P[L.idx] * (1.12 - .26 * L.h)[..., None], im)
    im = mix(im, P[C_DP], L.ink * .8)
    # the still life mirrored in the pond
    k = int(1110 * S)
    j = np.clip(2 * k - yy.astype(int) + (np.sin(yy / 9) * 5).astype(int), 0, PH - 1)
    ref = np.roll(L.subj, 0)[j, xx.astype(int)] & (yy > k) & ~L.subj
    im = np.where(ref[..., None], im * .62 + P[L.idx][j, xx.astype(int)] * .38, im)
    p.img = im.astype(np.float32)
    d = Pen(p)
    for cx, cy, r in ((90, 1075, 82), (985, 1100, 88), (215, 1215, 96), (800, 1250, 104), (500, 1262, 74), (1010, 1230, 60), (50, 1290, 70)):
        d.dot(cx, cy, r, (118, 156, 112), ry=r * .26)
        d.dot(cx - r * .1, cy - 5, r * .8, (152, 184, 136), ry=r * .17)
        if r > 73:
            for s, c in ((1, (230, 160, 176)), (.62, (250, 222, 224))):
                for a in np.linspace(np.pi, TAU, 6):
                    d.leaf(cx + r * .2, cy - 6, a, 34 * s, 9 * s, c)
    d.done()
    img, h = strokes(p, p.img, [30, 15, 8], np.where(L.subj, angles(p, L.sid, 1.) - .5, (n - .5) * .8).astype(np.float32), .07, aspect=2.7, cover=1.9,
                     mask=(y > 560), sid=np.where(L.subj, L.sid, 0), chroma=.032)
    p.img = np.clip(img * (1 + emboss(h, 1.))[..., None], 0, 1).astype(np.float32)
    p.img = outline(p, L, (84, 98, 140), 1.4, .55)
    return dict(font=F('sacramento'), sizes=[132, 122, 112, 100, 92], gap=.96, top=56, height=262, notey=410, color=(48, 66, 116), bold=1.5, halo=(232, 230, 236), calm=.76, foot=(48, 66, 116), footplate=(226, 226, 236), notecolor=(48, 66, 116))


def klimt(p, m):
    yy, xx = grid()
    n = p.fractal((PH, PW), 240)
    leaf = np.maximum(np.exp(-((xx % (150 * S)) / 2.) ** 2), np.exp(-((yy % (150 * S)) / 2.) ** 2))
    p.img = (col((206, 164, 78)) * (.86 + .32 * n + .08 * p.fractal((PH, PW), 12, 2) - .1 * leaf)[..., None]).astype(np.float32)
    d = Pen(p)
    br, lt, blk = (150, 104, 38), (240, 212, 134), (34, 34, 46)
    for k in range(64):       # curling tree-of-life scrolls
        x, y, r = p.rng.uniform(10, 1070), p.rng.uniform(470, 1330), p.rng.uniform(26, 62)
        d.spiral(x, y, r, br if k % 3 else lt, 4.2, 2.7, p.rng.random() * 6, 1 if k % 2 else -1)
    q = p.rng
    for x in range(0, W, 34):  # cloak of little tiles along the table
        for y in range(1096, H, 34):
            t = q.integers(0, 9)
            c = [(236, 226, 200), blk, (60, 92, 142), (222, 150, 138), lt, br, (136, 154, 110), lt, br][t]
            d.poly(rect(x + 2, y + 2, x + 32, y + 32), c)
            if t in (1, 2, 5):
                d.dot(x + 17, y + 17, 8, lt)
            elif t in (0, 3):
                d.dot(x + 17, y + 17, 9, blk), d.dot(x + 17, y + 17, 4, lt)
            elif t == 4:
                d.poly([(x + 17, y + 5), (x + 29, y + 29), (x + 5, y + 29)], blk)
    d.done()
    P = pal(gd=(244, 206, 104), bl=(228, 160, 146), nv=(30, 44, 84), sg=(108, 130, 86), iv=(246, 236, 206), sa=(226, 192, 116), dp=(40, 32, 36))
    L = objects(p, m, P, (56, 38, 26), 2.6, .2)
    d = Pen(p, False)
    for q2, slot in L.polys:
        w, h = np.ptp(q2[:, 0]), np.ptp(q2[:, 1])
        if slot in (C_BL, C_SA) and w * h > 5000 and min(w, h) > 60:
            x0, y0 = q2.min(0)
            g = 30 if w < 220 else 46
            for a in range(int(h // g) + 1):
                for e in range(int(w // g) + 1):
                    x, y, z = x0 + (e + .5 + a % 2 * .5) * g, y0 + (a + .5) * g, g * .24
                    t = [(int(np.clip((y + v) * S, 0, PH - 1)), int(np.clip((x + u) * S, 0, PW - 1))) for u, v in ((0, 0), (z * 1.6, 0), (-z * 1.6, 0), (0, z * 1.6), (0, -z * 1.6))]
                    if y < 560 or not all(L.idx[k] == slot for k in t):
                        continue
                    k = (a + e) % 4
                    if k == 0:
                        d.dot(x, y, z, (40, 60, 110)), d.dot(x, y, z * .5, lt)
                    elif k == 1:
                        d.poly([(x, y - z), (x + z, y + z), (x - z, y + z)], (190, 140, 60))
                    elif k == 2:
                        d.dot(x, y, z, lt), d.dot(x, y, z * .5, (40, 60, 110))
                    else:
                        d.poly(rect(x - z * .8, y - z * .8, x + z * .8, y + z * .8), (246, 236, 206))
    d.done()
    p.img = np.clip(p.img * (1 + emboss(p.blur(p.img.mean(-1), 1.5), 1.6))[..., None], 0, 1).astype(np.float32)
    return dict(font=F('federo'), sizes=[92, 84, 76], gap=1.1, color=(38, 34, 48), bold=1.2, halo=(222, 184, 98), calm=.6, foot=(38, 34, 48), footplate=(222, 186, 100))


def hokusai(p, m):
    yy, xx = grid()
    p.img = bands([(0, (214, 196, 158)), (200, (240, 226, 194)), (900, (244, 232, 204))], yy / S)
    d = Pen(p, False)
    dk, md, lt, fo = (30, 58, 110), (78, 122, 168), (168, 198, 214), (250, 245, 230)
    def wave(pts, crest, flip=False):
        flip = flip != bool(getattr(p, 'slide', 0) % 2)
        f = (lambda q: [(W - a, b) for a, b in q]) if flip else (lambda q: q)
        d.poly(f(pts), dk, True)
        c = np.array(f(crest), float)
        for k in range(1, 6):
            o = np.array([(-1 if flip else 1) * -k * 23, k * 34])
            d.line(c + o * np.linspace(.4, 1.5, len(c))[:, None], md if k % 2 else lt, 11 - k)
        e = curve(c, n=14)
        for k, (x, y) in enumerate(e):
            r = p.rng.uniform(9, 19)
            d.dot(x, y, r + 3, dk), d.dot(x, y, r, fo)
        for k in range(0, len(e) - 1, 2):   # foam claws
            t = e[k + 1] - e[k]
            t = t / (np.hypot(*t) + 1e-6)
            nrm = np.array([t[1], -t[0]]) * (-1 if flip else 1)
            a = e[k] + nrm * 12
            tip = a + nrm * 30 + t * 24
            d.poly([a - t * 9, a + nrm * 22 - t * 2, tip, a + nrm * 12 + t * 12, a + t * 9], fo, True, dk, 1.6)
        for k in range(46):
            x, y = e[p.rng.integers(0, len(e))] + p.rng.normal(size=2) * 46 - (0, 44)
            d.dot(x, y, p.rng.uniform(2, 5), fo, dk, .8)
    wave([(-60, 1400), (-60, 700), (40, 590), (170, 530), (300, 545), (360, 630), (300, 622), (240, 680), (230, 800), (300, 940), (480, 1030), (700, 1100), (700, 1400)],
         [(-50, 690), (40, 590), (170, 530), (300, 545), (362, 632)])
    wave([(-60, 1400), (-60, 850), (30, 770), (130, 750), (205, 800), (160, 810), (150, 900), (260, 1010), (480, 1060), (640, 1400)],
         [(-50, 845), (30, 770), (130, 750), (206, 802)], True)
    d.done()
    r = 54 * S          # rows of water across the front
    sea = smooth(1064 * S, 1070 * S, yy + 10 * np.sin(xx / 90))
    t = (yy + 12 * S * np.sin(xx / (52 * S))) / (27 * S)
    s = np.abs((t % 1) - .5) * 2
    water = np.where((s > .72)[..., None], col(lt), np.where((s > .4)[..., None], col(md), col(dk)))
    p.img = mix(p.img, water, sea)
    P = pal(bl=(232, 170, 148), nv=(30, 54, 100), sg=(128, 152, 116), gd=(224, 180, 98), bu=(96, 138, 178), iv=(250, 244, 226), sa=(222, 196, 146), dp=(28, 38, 66))
    L = scene(m, disc=False, horizon=None)
    hal = (edges(L, 11) > .3) & ~L.subj
    p.img = np.where(hal[..., None], col((244, 232, 204)), p.img).astype(np.float32)
    objects(p, m, P, (26, 38, 70), 3, .05)
    p.img = (p.img * (1 + (by_shape(bristle(p, 1, 380, 2.4), np.zeros_like(L.sid), p) - .5) * .1)[..., None]).astype(np.float32)
    return dict(font=F('shippori-mincho'), sizes=[84, 78, 72], gap=1.14, color=(28, 44, 86), bold=1, foot=NAVY, footplate=(244, 232, 204))


def mucha(p, m):
    ground(p, (240, 222, 190))
    n = p.fractal((PH, PW), 300)
    p.img *= (1 + (n - .5) * .1)[..., None]
    d = Pen(p)
    ln, gold, sage, pk = (84, 62, 52), (212, 170, 96), (152, 168, 128), (232, 178, 160)
    d.poly(rect(28, 460, 1052, 1322), (226, 200, 160), line=ln, w=4)
    cx, cy = W / 2, 836
    d.dot(cx, cy, 392, gold, ln, 5), d.dot(cx, cy, 376, (246, 232, 204), ln, 2), d.dot(cx, cy, 318, (206, 214, 204), ln, 5), d.dot(cx, cy, 300, (222, 226, 212), ln, 1.6)
    for k in range(28):        # flower ring
        a = k * TAU / 28
        x, y = cx + np.cos(a) * 347, cy + np.sin(a) * 347
        if k % 2:
            d.flower(x, y, 25, pk, gold, 5, ln)
        else:
            d.leaf(x - np.cos(a) * 24, y - np.sin(a) * 24, a + .5, 48, 9, sage, ln, ln), d.leaf(x - np.cos(a) * 24, y - np.sin(a) * 24, a - .5, 48, 9, sage, ln, ln)
    for sg in (-1, 1):         # whiplash stems in the corners
        for k in range(7):
            o = k * 13
            d.line([(cx + sg * (505 - o * .2), 1306 - o * .2), (cx + sg * (490 - o), 1190 - o * .5), (cx + sg * (400 - o * 1.5), 1225 + o * .2), (cx + sg * (300 - o * 1.6), 1300 - o * .1), (cx + sg * (296 - o), 1268 + o * .4)],
                   ln if k % 2 else gold, 2.6)
        for x, y, r in ((462, 505, 42), (478, 595, 26), (380, 494, 25), (470, 1130, 38), (478, 1048, 23)):
            d.flower(cx + sg * x, y, r, (244, 212, 190) if r > 30 else pk, gold, 6, ln)
        for x, y, a in ((430, 560, 2.3), (410, 535, 2.9), (440, 1080, 3.7), (425, 1160, 3)):
            d.leaf(cx + sg * x, y, a if sg > 0 else np.pi - a, 56, 13, sage, ln, ln)
    d.done()
    P = pal(bl=(226, 164, 146), nv=(84, 98, 118), sg=(140, 158, 112), bu=(146, 168, 176), gd=(222, 180, 100), iv=(250, 240, 218), sa=(224, 198, 154), dp=ln)
    L = objects(p, m, P, ln, 1.8, .2, r=292, cy=884)
    out = p.blur(L.subj.astype(np.float32), 3)
    p.img = mix(p.img, col(ln), smooth(.06, .2, out) * ~L.subj)
    return dict(font=F('federo'), sizes=[96, 88, 80], gap=1.06, color=(92, 62, 50), bold=1, top=54, height=250, notey=392, foot=(92, 62, 50), footcenter=1300)


def matisse(p, m):
    blocks = [((0, 0, 1080, 462), IVORY), ((0, 462, 330, 900), (62, 96, 164)), ((330, 462, 760, 860), (244, 196, 84)), ((760, 462, 1080, 820), (236, 148, 132)),
              ((0, 900, 330, 1350), (240, 176, 168)), ((330, 860, 760, 1350), (246, 240, 224)), ((760, 820, 1080, 1350), (104, 150, 116))]
    for (a, b, c, e), k in blocks:
        p.cutout(rect(a - 8, b - 6, c + 8, e + 6), k, 2, shadow=.16, closed_curve=False)
    def algae(x, y, l, a, c, n=5):
        u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        o, R, Lf = np.array([x, y], float), [], []
        for k in range(n):
            t = l * (k + .4) / n
            w = l * .42 * np.sin(np.pi * (k + 1.1) / (n + 1.2))
            for side, s in ((R, 1), (Lf, -1)):
                side += [o + u * (t - l * .02) + v * s * l * .05, o + u * (t + l * .1) + v * s * w, o + u * (t + l * .19) + v * s * w * .92, o + u * (t + l * .12) + v * s * l * .06]
        p.cutout([o] + R + [o + u * l * 1.12] + Lf[::-1], c, 1.5, shadow=.16)
    for a in ((60, 860, 300, -1.35, IVORY), (1010, 790, 270, -1.75, (62, 96, 164)), (70, 1300, 250, -1.2, (62, 96, 164)), (1000, 1310, 300, -1.8, (244, 196, 84)), (205, 640, 150, -1.1, (240, 176, 168))):
        algae(*a)
    styles.vector(p, m, 'collage', r=300)
    return dict(font=F('londrina-solid'), sizes=[112, 102, 92], gap=1.02, color=(38, 58, 120), footplate=IVORY)


def kandinsky(p, m):
    ground(p, (242, 234, 214))
    yy, xx = grid()
    for x, y, r, c in ((190, 600, 210, BLUE), (900, 620, 230, (246, 196, 100)), (560, 1190, 260, (240, 176, 164)), (980, 1160, 160, (140, 168, 206))):
        p.img = mix(p.img, col(c), np.exp(-(np.hypot(xx / S - x, yy / S - y) / r) ** 2 * 1.6) * .65)
    d = Pen(p)
    k = (28, 32, 50)
    d.dot(160, 590, 112, k), d.dot(160, 590, 92, (78, 74, 140)), d.dot(182, 575, 48, (236, 140, 124)), d.dot(190, 570, 20, k)
    d.dot(930, 560, 74, (60, 104, 176), k, 3), d.dot(930, 560, 44, (248, 206, 92)), d.dot(945, 550, 18, k)
    d.dot(1000, 1010, 58, (240, 160, 146), k, 2), d.dot(1000, 1010, 28, (60, 104, 176))
    d.dot(90, 1190, 46, (248, 206, 92), k, 3), d.dot(330, 1255, 24, (236, 140, 124)), d.dot(860, 1235, 17, k), d.dot(420, 505, 15, (236, 140, 124), k, 2), d.dot(700, 495, 22, (120, 162, 140), k, 2)
    for a, b, w in (((20, 1010), (720, 470), 3), ((60, 1080), (1060, 1130), 5), ((800, 470), (1060, 940), 3), ((780, 1330), (1070, 700), 2), ((30, 760), (400, 1330), 2.4), ((640, 1250), (1060, 1190), 2)):
        d.line([a, b], k, w, False)
    d.poly([(60, 1330), (190, 1050), (330, 1300)], (120, 162, 196), line=k, w=2.6), d.poly([(840, 1330), (1010, 1130), (1060, 1310)], (248, 206, 92), line=k, w=2.6)
    for i in range(5):
        for j in range(4):
            d.poly(rect(850 + i * 30, 690 + j * 30, 880 + i * 30, 720 + j * 30), k if (i + j) % 2 else [(248, 206, 92), (236, 140, 124), IVORY, (120, 162, 196)][(i + 2 * j) % 4])
    for i in range(7):
        d.line([(24 + i * 17, 880), (74 + i * 17, 1000)], k, 2.6, False)
    for i in range(4):
        t = np.linspace(np.pi, TAU, 20)
        d.line(np.c_[560 + i * 60 + np.cos(t) * 30, 1290 + np.sin(t) * 40], k, 3.4, False)
    d.done()
    P = pal(bl=(238, 146, 130), nv=(48, 60, 130), gd=(248, 206, 92), sg=(116, 160, 134), bu=(90, 140, 200), iv=(252, 246, 230), sa=(238, 198, 140), dp=k)
    objects(p, m, P, k, 3, .22, r=305)
    return dict(font=F('poiret-one'), sizes=[96, 88, 80], gap=1.06, color=k, bold=2.4, foot=k, footplate=(242, 234, 214))


def mondrian(p, m):
    ground(p, (247, 243, 232), .006)
    d = Pen(p)
    k, rd, bl, ye = (24, 26, 34), (222, 104, 88), (40, 76, 156), (246, 202, 70)
    for r, c in (((0, 0, 70, 250), bl), ((960, 440, 1080, 720), rd), ((0, 1010, 150, 1350), ye), ((150, 1235, 700, 1350), (247, 243, 232)), ((960, 1100, 1080, 1350), bl), ((0, 440, 150, 640), ye), ((700, 1235, 960, 1350), (228, 230, 230)),
                 ((960, 0, 1080, 90), rd)):
        d.poly(rect(*r), c)
    for q in (((70, 0), (70, 440)), ((0, 250), (70, 250)), ((0, 440), (1080, 440)), ((150, 440), (150, 1350)), ((960, 440), (960, 1350)), ((0, 1010), (150, 1010)), ((0, 640), (150, 640)), ((960, 720), (1080, 720)), ((960, 1100), (1080, 1100)),
              ((150, 1235), (960, 1235)), ((700, 1235), (700, 1350)), ((960, 0), (960, 90)), ((960, 90), (1080, 90))):
        d.line(q, k, 15, False)
    d.done()
    P = pal(bl=rd, nv=bl, gd=ye, sg=bl, bu=(228, 230, 230), iv=(252, 249, 240), sa=ye, ro=rd, dp=k)
    objects(p, m, P, k, 6, 0, r=318)
    p.img = np.clip(p.img * (1 + (by_shape(bristle(p, 2, 160, 3), np.zeros((PH, PW), int), p) - .5) * .05)[..., None], 0, 1).astype(np.float32)
    return dict(font=F('jost-bold'), sizes=[90, 82, 76], gap=1.08, width=840, color=k, notefont=F('jost-regular'), notesize=40, notey=404, height=260, foot=k, footx=345 if d.flip else 122)


def seurat(p, m):
    L = scene(m, disc=False)
    yy, xx = grid()
    x, y = xx / S, yy / S
    P = pal(table=(134, 164, 92), bl=(228, 146, 132), nv=(56, 66, 124), sg=(98, 140, 92), bu=(130, 160, 204), gd=(246, 200, 92), iv=(250, 244, 226), sa=(222, 190, 132), dp=(44, 44, 88))
    sky = bands([(0, (206, 216, 232)), (520, (240, 226, 206)), (1025, (246, 214, 170))], y)
    im = np.where((L.idx == WALL)[..., None], sky, P[L.idx] * (1.14 - .32 * L.h)[..., None])
    sh = np.clip(np.roll(L.subj, (int(34 * S), int(56 * S)), (0, 1)) & (L.idx == TABLE), 0, 1)
    im = mix(im, col((70, 104, 98)), sh * .7)
    im = mix(im, P[C_DP], np.maximum(L.ink, edges(L, 1.6) * L.subj * .5))
    b = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y))
    im = mix(im, col((60, 70, 134)), smooth(29, 27, b))
    src = (np.clip(im, 0, 1) * 255).astype(np.uint8)
    out = Image.new('RGB', (PW, PH), (240, 232, 214))
    d = ImageDraw.Draw(out)
    acc = np.array([(250, 170, 90), (90, 130, 210), (232, 130, 130), (120, 170, 110), (250, 220, 130), (150, 130, 190)], float)
    for step, r in ((10, 6.), (7.5, 3.7)):
        g = np.mgrid[0:PH:step, 0:PW:step].reshape(2, -1) + p.rng.normal(size=(2, int(np.ceil(PH / step)) * int(np.ceil(PW / step)))) * step * .3
        n = g.shape[1]
        u, a = p.rng.random(n), p.rng.integers(0, 6, n)
        c = src[np.clip(g[0], 0, PH - 1).astype(int), np.clip(g[1], 0, PW - 1).astype(int)].astype(float)
        c = np.where((u < .24)[:, None], c * .62 + acc[a] * .38, c) * (.93 + .15 * u)[:, None]
        c = np.clip(c, 0, 255).astype(int)
        q = r * (.75 + .4 * u)
        for k in p.rng.permutation(n):
            yk, xk, qk = g[0, k], g[1, k], q[k]
            d.ellipse((xk - qk, yk - qk, xk + qk, yk + qk), fill=(c[k, 0], c[k, 1], c[k, 2]))
    p.img = np.asarray(out, np.float32) / 255
    return dict(font=F('playfair-display'), sizes=[88, 80, 72], gap=1.14, color=(44, 50, 104), halo=(238, 230, 218), foot=(38, 44, 90), footplate=(238, 230, 218), halo_in=40)


def munch(p, m):
    L = scene(m, disc=False)
    yy, xx = grid()
    x, y = xx / S, yy / S
    w = y + 46 * np.sin(x / 150 + 1.1) + 26 * np.sin(x / 62 + y / 130) + 40 * p.fractal((PH, PW), 500)
    sky = bands([(0, (222, 112, 76)), (90, (244, 168, 82)), (170, (226, 120, 84)), (260, (250, 202, 116)), (360, (232, 134, 90)), (460, (248, 190, 104)), (540, (214, 124, 100)), (640, (242, 186, 116)), (720, (120, 142, 168)), (860, (54, 84, 134)), (960, (96, 130, 160)), (1080, (38, 58, 104))], w)
    tab = bands([(0, (128, 84, 62)), (.33, (178, 120, 78)), (.66, (96, 76, 84)), (1, (128, 84, 62))], ((y * .9 + x * .35 + 14 * np.sin(x / 70)) / 90) % 1)
    P = pal(bl=(236, 178, 150), nv=(30, 42, 82), sg=(84, 116, 92), bu=(84, 118, 158), gd=(250, 204, 98), iv=(246, 232, 200), sa=(214, 170, 112), dp=(26, 30, 56))
    im = np.where((L.idx == WALL)[..., None], sky, np.where((L.idx == TABLE)[..., None], tab, P[L.idx] * (1.14 - .3 * L.h)[..., None]))
    gy, gx = np.gradient(p.blur(w.astype(np.float32) / 2000, 8))
    ang = np.where(L.idx == WALL, np.arctan2(gx, -gy) + np.pi, np.where(L.idx == TABLE, -.37, angles(p, L.sid, .9) + 1.1)).astype(np.float32)
    img, h = strokes(p, im, [22, 12, 6.5], ang, .08, aspect=7.5, cover=2.2, sid=L.sid, chroma=.02)
    p.img = np.clip(img * (1 + emboss(h, .9))[..., None], 0, 1).astype(np.float32)
    p.img = outline(p, warped(p, L, 5, 60), (26, 30, 56), 3.2, .85)
    return dict(font=F('gochi-hand'), sizes=[102, 94, 86], gap=1.02, color=(34, 38, 76), bold=1.8, halo=(250, 202, 128), calm=.76, foot=IVORY)


def fruit(L, xs, slot=GOLD):
    for x, y, r in xs:
        a = np.linspace(0, TAU, 14)[:-1]
        L._put(np.c_[x + np.cos(a) * r * 1.04, y + np.sin(a) * r], slot)


def cezanne(p, m):
    L = styles.Layers(disc=False)
    MOTIFS[m](L)
    fruit(L, ((150, 1130, 52), (240, 1160, 50), (185, 1190, 54), (905, 1160, 52), (985, 1130, 50)), C_GD)
    fruit(L, ((85, 1175, 46), (850, 1200, 46)), C_RO)
    L.done()
    yy, xx = grid()
    n = p.fractal((PH, PW), 210)
    n2 = p.fractal((PH, PW), 130)
    wall = bands([(0, (122, 146, 150)), (.4, (154, 172, 160)), (.6, (188, 184, 154)), (1, (112, 134, 160))], np.clip((n - .5) * 2.4 + .5, 0, 1))
    tab = bands([(0, (172, 122, 78)), (.5, (206, 164, 112)), (1, (226, 206, 170))], np.clip((n2 - .5) * 2.6 + .5, 0, 1))
    P = pal(bl=(214, 142, 118), nv=(52, 70, 104), sg=(104, 130, 92), bu=(112, 142, 166), gd=(234, 168, 72), ro=(214, 112, 82), iv=(240, 236, 222), sa=(212, 178, 126), dp=(44, 56, 86))
    im = np.where((L.idx == WALL)[..., None], wall, np.where((L.idx == TABLE)[..., None], tab, P[L.idx] * (1.24 - .56 * L.h)[..., None]))
    patch = np.round(p.fractal((PH, PW), 170) * 7) / 7
    ang = np.where(L.subj, angles(p, L.sid, .7) - 1.2, -.95 + (patch - .5) * 1.5).astype(np.float32)
    img, h = strokes(p, im, [32, 17, 9], ang, .1, aspect=2.9, cover=1.7, sid=L.sid, chroma=.028)
    p.img = np.clip(img * (1 + emboss(h, 1.2))[..., None], 0, 1).astype(np.float32)
    p.img = outline(p, warped(p, L, 3, 30), (42, 58, 100), 3, .8)
    return dict(font=F('dm-serif-display'), sizes=[94, 86, 78], gap=1.1, color=(34, 46, 78), halo=(206, 208, 192), calm=.76, foot=(34, 46, 78), footplate=(226, 214, 186))


def gauguin(p, m):
    ground(p, (240, 176, 78))
    yy, xx = grid()
    x, y = xx / S, yy / S
    w = y + 38 * np.sin(x / 170 + .6) + 16 * np.sin(x / 70)
    p.img = np.where((w > 560)[..., None], col((232, 140, 110)), p.img)
    p.img = np.where((w > 770)[..., None], col((122, 150, 96)), p.img)
    p.img = np.where((y + 14 * np.sin(x / 120) > 1030)[..., None], col((92, 84, 142)), p.img).astype(np.float32)
    d = Pen(p)
    ln = (34, 44, 88)
    for x0, y0, a0, c in ((-10, 1040, -1.0, (62, 112, 96)), (1090, 1040, -2.14, (62, 112, 96)), (1080, 600, 2.7, (84, 134, 96)), (0, 590, .45, (84, 134, 96))):
        for k in range(5):
            d.leaf(x0, y0, a0 + (k - 2) * .34, 250 - 24 * abs(k - 2), 30, c if k % 2 else (112, 158, 100), ln, ln)
    for x0, y0, r in ((90, 1130, 44), (985, 1150, 48), (190, 1240, 32), (880, 1250, 34)):
        d.flower(x0, y0, r, (246, 214, 196) if r > 40 else (240, 176, 78), (236, 130, 96), 5, ln)
    d.done()
    P = pal(bl=(236, 140, 122), nv=(40, 58, 122), sg=(86, 132, 88), bu=(74, 130, 160), gd=(250, 200, 76), iv=(250, 236, 200), sa=(224, 160, 86), dp=ln)
    objects(p, m, P, ln, 5, .08, amount=4)
    t = by_shape(bristle(p, 5, 60, 3), (w // 210).astype(int).clip(0), p)
    p.img = np.clip(p.img * (.98 + (t - .5) * .22)[..., None] + (p.tooth * .012)[..., None], 0, 1).astype(np.float32)
    return dict(font=F('chelsea-market'), sizes=[84, 78, 70], gap=1.14, color=ln, bold=1, foot=IVORY)


def vermeer(p, m):
    L = scene(m, disc=False)
    yy, xx = grid()
    x, y = xx / S, yy / S
    light = np.exp(-np.maximum(0, (x * .75 + (y - 420) * .55)) / 780)
    P = pal(table=(52, 82, 142), bl=(226, 170, 142), nv=(46, 58, 88), sg=(98, 116, 84), bu=(130, 164, 196), gd=(240, 200, 98), iv=(250, 242, 218), sa=(206, 164, 98), dp=(38, 34, 44))
    wall = bands([(0, (92, 86, 82)), (.45, (178, 166, 144)), (1, (244, 234, 206))], light * 1.15 + (p.fractal((PH, PW), 260) - .5) * .12)
    im = np.where((L.idx == WALL)[..., None], wall, P[L.idx])
    subj = L.subj.astype(np.float32)
    lit = 1.28 - .8 * L.h
    im = np.where(L.subj[..., None], im * lit[..., None] * (.72 + .42 * light)[..., None], im)
    fold = p.fractal((PH, PW), 120, 3) + .5 * np.sin(x / 44 + 5 * p.fractal((PH, PW), 200))
    im = np.where((L.idx == TABLE)[..., None], im * (.62 + .5 * smooth(-.1, 1.2, fold) + .35 * light)[..., None], im)
    sh = p.blur(np.roll(subj, (int(12 * S), int(40 * S)), (0, 1)), 14 * S) * (1 - subj)
    im = im * (1 - .5 * sh)[..., None]
    im = mix(im, P[C_DP], L.ink * .75)
    im = np.stack([p.blur(im[..., k].astype(np.float32), 1.6) for k in range(3)], -1)
    glow = p.blur(im.mean(-1).astype(np.float32), 26)
    p.img = np.clip(im * (.9 + .24 * glow)[..., None], 0, 1).astype(np.float32)
    d = Pen(p, False)                 # tiny pearls of light on the lit edges
    e = np.argwhere(L.subj & (L.h < .3) & (edges(L, 2) > .5))
    for j, i in e[p.rng.integers(0, len(e), 190)]:
        d.dot(i / S, j / S, p.rng.uniform(1.2, 3.), (255, 248, 222))
    for k in range(80):
        xx0, yy0 = p.rng.uniform(0, 560), p.rng.uniform(1040, 1330)
        d.dot(xx0, yy0, p.rng.uniform(1, 2.4), (176, 200, 232))
    d.done()
    return dict(font=F('cormorant-bold'), sizes=[100, 92, 84], gap=.98, color=(40, 36, 52), halo=(232, 220, 192), calm=.76, foot=IVORY)


def rembrandt(p, m):
    L = scene(m, disc=False)
    yy, xx = grid()
    x, y = xx / S, yy / S
    lum = np.exp(-(((x - 500) / 400) ** 2 + ((y - 830) / 330) ** 2))
    n = p.fractal((PH, PW), 300)
    P = pal(table=(112, 72, 38), bl=(216, 146, 104), nv=(62, 50, 48), sg=(118, 108, 58), bu=(136, 128, 108), gd=(246, 194, 92), iv=(250, 226, 176), sa=(196, 140, 78), dp=(26, 18, 16))
    wall = bands([(0, (24, 17, 15)), (.5, (84, 54, 32)), (1, (166, 112, 62))], lum * .9 + (n - .5) * .22)
    im = np.where((L.idx == WALL)[..., None], wall, P[L.idx] * (.42 + .95 * lum)[..., None] * np.where(L.subj, 1.3 - .72 * L.h, .8)[..., None])
    sh = p.blur(np.roll(L.subj.astype(np.float32), (int(16 * S), int(34 * S)), (0, 1)), 12 * S) * ~L.subj
    im = mix(im * (1 - .4 * sh)[..., None], P[C_DP], L.ink * .9)
    ang = np.where(L.subj, angles(p, L.sid), n * 6).astype(np.float32)
    img, h = strokes(p, im, [38, 16, 7, 4.5], ang, .07, aspect=2.6, cover=1.8, sid=L.sid)
    img = np.stack([p.blur(img[..., k], 1.) for k in range(3)], -1)
    p.img = np.clip(img * (1 + emboss(h, 2.4) * (.3 + lum))[..., None], 0, 1).astype(np.float32)
    p.img = outline(p, L, (26, 18, 16), 2.4, .85)
    return dict(font=F('im-fell-english'), sizes=[100, 92, 84], gap=1.04, color=(244, 212, 148), opaque=True, bold=.6, foot=(226, 184, 116))


def turner(p, m):
    L = warped(p, scene(m, disc=False), 5, 60)
    yy, xx = grid()
    x, y = xx / S, yy / S
    d = np.hypot((x - 640) / 1.25, y - 690)
    a = np.arctan2(y - 690, x - 640)
    n = p.fractal((PH, PW), 420, 6)
    sw = p.fractal((PH, PW), 90, 4)
    t = d / 760 + (n - .5) * .75 + .07 * np.sin(a * 3 + d / 90)
    im = bands([(0, (255, 248, 214)), (.2, (252, 226, 152)), (.42, (238, 186, 112)), (.62, (206, 172, 148)), (.82, (134, 152, 178)), (1.1, (78, 100, 142))], t)
    im = mix(im, bands([(0, (250, 222, 150)), (1, (74, 98, 134))], np.clip(np.abs(x - 640) / 520 + (sw - .5) * 1.1, 0, 1)), smooth(960, 1120, y + (n - .5) * 160) * .75)
    P = pal(table=(150, 140, 140), bl=(214, 136, 104), nv=(66, 74, 110), sg=(116, 118, 84), bu=(120, 144, 172), gd=(255, 224, 130), iv=(255, 246, 218), sa=(204, 156, 98), dp=(70, 52, 58))
    haze = (p.blur(L.subj.astype(np.float32), 5) * (.52 + .5 * (sw - .2))).clip(0, .86)
    im = mix(im, P[L.idx] * (1.15 - .4 * L.h)[..., None], haze)
    im = mix(im, P[C_DP], p.blur(np.maximum(L.ink, edges(L, 1.6) * L.subj * .55), 1.3) * .8)
    img, h = strokes(p, im, [44, 20], (a + 1.5 + (n - .5) * 2).astype(np.float32), .035, aspect=3.6, cover=1.3, mask=~(p.blur(L.subj.astype(np.float32), 6) > .02))
    img = np.where((p.blur(L.subj.astype(np.float32), 6) > .02)[..., None], im, np.stack([p.blur(img[..., k], 5) for k in range(3)], -1))
    img = mix(img, P[C_DP], p.blur(L.ink, 1.3) * .8)
    p.img = np.clip(img + ((by_shape(bristle(p, 4, 120, 2.5), (n * 9).astype(int), p) - .5) * .05)[..., None], 0, 1).astype(np.float32)
    return dict(font=F('sacramento'), sizes=[132, 122, 112, 100, 92], gap=.96, top=56, height=262, notey=410, color=(52, 56, 98), bold=1.7, halo=(248, 226, 186), calm=.76, foot=IVORY)


def lautrec(p, m):
    ground(p, (238, 222, 184))
    d = Pen(p)
    k, mu, co, ol = (34, 34, 42), (232, 178, 70), (226, 124, 96), (110, 122, 84)
    d.poly([(-20, 1060), (300, 1010), (700, 1040), (1100, 985), (1100, 1370), (-20, 1370)], mu, True)
    d.poly([(700, 470), (1100, 440), (1100, 1010), (880, 1030), (790, 900), (850, 740), (760, 640)], k, True)      # big flat silhouette
    d.poly([(-30, 520), (130, 480), (230, 640), (170, 800), (250, 960), (120, 1050), (-30, 1060)], ol, True)
    for q in (-1.6, -1.2, -.8, -.4):
        d.line([(1090, 470), (1040 + q * 60, 620), (1080 + q * 40, 800), (1010 + q * 50, 990)], (120, 112, 104), 2.6)
    d.done()
    P = pal(bl=co, nv=k, sg=ol, bu=(150, 162, 150), gd=(248, 200, 88), iv=(248, 238, 212), sa=mu, dp=k)
    L = warped(p, scene(m, disc=False, horizon=None), 4, 26)
    im = P[L.idx]
    p.img = np.where(L.subj[..., None], im, p.img)
    g = p.rng.random((PH, PW)).astype(np.float32)
    sp = np.asarray(Image.fromarray((g[::2, ::2] * 255).astype(np.uint8)).resize((PW, PH), Image.BICUBIC), np.float32) / 255
    den = smooth(.42, .72, p.fractal((PH, PW), 260))
    p.img = mix(p.img, col((238, 222, 184)), smooth(.8, .88, sp) * (.25 + .75 * den))     # spatter
    p.img = mix(p.img, col(k), smooth(.93, .97, np.roll(sp, 77, 0)) * den * .7)
    e = np.maximum(edges(L, 4.6) * p.blur(L.subj.astype(np.float32), 3).clip(0, .5) * 2, L.ink) * smooth(-1.1, .2, p.tooth + .2)
    lite = np.where((grid()[1] < 320 * S) if d.flip else (grid()[1] > 760 * S), 1, 0) * (grid()[0] < 1000 * S)
    p.img = np.where((lite > 0)[..., None] & ~L.subj[..., None], mix(p.img, col((238, 222, 184)), e), mix(p.img, col(k), e)).astype(np.float32)
    return dict(font=F('ranchers'), sizes=[112, 102, 92], gap=1.0, color=(212, 100, 74), bold=.4, foot=k, notecolor=k)


def beardsley(p, m):
    ground(p, (249, 246, 238), .006)
    d = Pen(p)
    k, w = (18, 18, 24), (249, 246, 238)
    d.poly(rect(36, 452, 1044, 1314), w, line=k, w=5)
    d.poly([(40, 1310), (40, 900), (130, 1010), (260, 1075), (430, 1050), (560, 1105), (760, 1080), (900, 1005), (1040, 860), (1040, 1310)], k, True)
    d.poly(rect(0, 1314, W, H), w), d.poly(rect(0, 440, 33, H), w), d.poly(rect(1047, 440, W, H), w)
    d.poly(rect(38, 1240, 1042, 1312), k)
    for cx, sg in ((40, 1), (1040, -1)):    # peacock plumes
        for i in range(7):
            a = -1.45 + i * .2
            l = 430 - 22 * abs(i - 3)
            tip = np.array([cx + sg * np.cos(a) * l * .8, 965 + np.sin(a) * l])
            d.line([(cx, 965), ((cx + tip[0]) / 2 - sg * 26, (965 + tip[1]) / 2), tuple(tip)], k, 1.8)
            for r, c in ((25, w), (19, k), (12, w), (6, k)):
                d.dot(tip[0], tip[1], r, c, k, 1.5, ry=r * 1.35)
    for i in range(16):                     # hair-fine flowing lines in the black
        d.line([(60 + i * 5, 1225), (150 + i * 12, 1120 + i * 4), (330 + i * 9, 1210 + i * 3), (520 + i * 30, 1180 + i * 7), (1030, 1010 + i * 17)], w, 1.3)
    for x in range(70, 1040, 47):
        d.dot(x, 480, 5, k), d.dot(x + 23, 480, 2.4, k)
    d.done()
    P = pal(bl=w, nv=k, sg=k, bu=w, gd=w, iv=w, sa=w, ro=w, dp=k)
    L = scene(m, disc=False, horizon=None, r=320)
    hal = (edges(L, 8) > .3) & ~L.subj
    p.img = np.where(hal[..., None], col(w), p.img).astype(np.float32)
    L = objects(p, m, P, k, 1.9, 0, r=320)
    yy, xx = grid()
    lines = (np.abs(((yy + 10 * np.sin(xx / 40)) / (8 * S)) % 1 - .5) < .09) & (L.idx == C_BU)
    dots = (np.hypot((xx / (13 * S)) % 1 - .5, (yy / (13 * S)) % 1 - .5) < .17) & (L.idx == C_BL) & (L.h > .42)
    p.img = np.where((lines | dots)[..., None], col(k), p.img)
    leafe = edges(L, 2) * (L.idx == C_SG)
    p.img = mix(p.img, col(w), leafe).astype(np.float32)
    return dict(font=F('federo'), sizes=[94, 86, 78], gap=1.08, color=k, bold=.8, foot=w, footy=-26, footx=20)


def morris(p, m):
    ground(p, (30, 48, 82), .01)
    d = Pen(p)
    sg1, sg2, st, cr = (112, 142, 108), (78, 112, 98), (158, 172, 122), (240, 226, 196)
    for sg in (-1, 1):
        X = lambda v: W / 2 + sg * (W / 2 - v)
        for x0, ph in ((60, 0), (250, 1.7), (440, .6)):
            t = np.linspace(-20, 1370, 60)
            q = np.c_[[X(x0 + 66 * np.sin(v / 118 + ph)) for v in t], t]
            d.line(q, st, 6, False)
            for i in range(2, 58, 3):
                a = np.arctan2(*(q[i + 1] - q[i])[::-1])
                for s in (-1, 1):
                    b = a + s * 1.05
                    l = 104 if (i // 3) % 2 else 76
                    d.leaf(*q[i], b, l, l * .24, sg1 if (i + s) % 2 else sg2, st, (24, 38, 66))
                    for g in (.35, .55, .75):   # serrated acanthus notches
                        o = q[i] + np.array([np.cos(b), np.sin(b)]) * l * g
                        for z in (-1, 1):
                            d.line([o, o + np.array([np.cos(b + z * .7), np.sin(b + z * .7)]) * l * .2], st, 1.2, False)
        for x, y, r, c in ((70, 250, 50, (232, 170, 158)), (60, 640, 56, (232, 170, 158)), (72, 1030, 52, (232, 170, 158)), (58, 440, 30, (226, 182, 96)), (66, 840, 32, (226, 182, 96)), (60, 1240, 34, (226, 182, 96)), (75, 60, 32, (226, 182, 96))):
            for s, cc in ((1, c), (.66, cr)):
                for i in range(7):
                    d.leaf(X(x), y, i * TAU / 7 + s, r * s, r * .24 * s, cc, None, (24, 38, 66))
            d.dot(X(x), y, r * .2, (226, 182, 96), (24, 38, 66), 1.5)
    c = np.array([(150, 130), (290, 62), (540, 40), (790, 62), (930, 130), (950, 440), (950, 1000), (930, 1225), (760, 1286), (540, 1300), (320, 1286), (150, 1225), (130, 1000), (130, 440)], float)
    d.poly(c, (244, 234, 210), True, (196, 156, 84), 9)
    d.poly(540 + (c - (540, 0)) * (.955, 1) - (0, 0) if False else (c - (540, 670)) * .96 + (540, 670), (244, 234, 210), True, (30, 48, 82), 2)
    d.done()
    P = pal(bl=(226, 160, 146), nv=(36, 56, 96), sg=(108, 138, 100), bu=(110, 142, 172), gd=(222, 178, 92), iv=(250, 244, 226), sa=(214, 188, 142), dp=(30, 42, 70))
    objects(p, m, P, (30, 42, 70), 2.6, .14, r=285, cy=850)
    return dict(font=F('im-fell-english'), sizes=[88, 80, 74], gap=1.04, width=700, top=130, height=250, notey=462, color=(30, 48, 82), bold=1, footcenter=1238)


def klee(p, m):
    yy, xx = grid()
    x = xx / S + 26 * (p.fractal((PH, PW), 260) - .5) * 2
    y = yy / S + 26 * (p.fractal((PH, PW), 260) - .5) * 2
    cx, cy = np.clip((x + 60) / 108, 0, 11).astype(int), np.clip((y + 60) / 108, 0, 14).astype(int)
    C = np.array([(214, 150, 122), (228, 186, 116), (150, 168, 146), (112, 142, 172), (232, 208, 168), (204, 170, 180), (86, 108, 146), (190, 184, 140), (238, 196, 176), (166, 150, 172)], float) / 255
    g = C[p.rng.integers(0, len(C), (16, 13))]
    g[:5] = g[:5] * .34 + np.array([.95, .9, .8]) * .66
    im = g[cy, cx].astype(np.float32)
    fx, fy = ((x + 60) / 108) % 1, ((y + 60) / 108) % 1
    e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    gran = p.fractal((PH, PW), 70, 5)
    im = im * (.86 + .28 * gran - .16 * np.exp(-e / .03))[..., None] * (1 + p.tooth * .03)[..., None]
    p.img = np.clip(im, 0, 1).astype(np.float32)
    L = warped(p, scene(m, disc=False, horizon=None), 6, 70)
    P = pal(bl=(226, 146, 126), nv=(62, 76, 118), gd=(248, 204, 104), bu=(116, 150, 184), sg=(130, 156, 118), iv=(248, 238, 214), dp=(34, 32, 44))
    p.img = mix(p.img, P[L.idx], L.subj * .62)
    ink = np.maximum(edges(L, 1.5) * p.blur(L.subj.astype(np.float32), 2).clip(0, .5) * 2, L.ink)
    p.img = mix(p.img, col((36, 32, 42)), np.clip(ink * 1.2 + .22 * p.blur(ink, 3), 0, 1)).astype(np.float32)   # oil-transfer line
    k = (36, 32, 42)
    for q in ([(60, 1190), (400, 1180), (700, 1200), (1020, 1186)], [(90, 1215), (90, 1130)], [(120, 1214), (120, 1100)], [(990, 1214), (990, 1090)], [(960, 1212), (960, 1140)], [(880, 560), (980, 560)], [(955, 540), (982, 560), (955, 580)]):
        p.line(q, 2.6, k, 1.6, wobble=1.6)
    a = np.linspace(0, TAU, 20)
    p.line(np.c_[150 + np.cos(a) * 46, 580 + np.sin(a) * 46], 2.6, k, 1.6, wobble=2)
    for t in np.linspace(0, TAU, 9)[:-1]:
        p.line([(150 + np.cos(t) * 56, 580 + np.sin(t) * 56), (150 + np.cos(t) * 78, 580 + np.sin(t) * 78)], 2.2, k, 1.5, wobble=1)
    return dict(font=F('reenie-beanie'), sizes=[116, 108, 100], gap=.9, color=k, bold=1.4, foot=k, footplate=(240, 226, 200))


def marc(p, m):
    yy, xx = grid()
    x, y = xx / S, yy / S
    code = np.zeros((PH, PW), np.int64)
    sh = np.zeros((PH, PW), np.float32)
    for k in range(11):
        if k % 3 == 0:
            cx, cy, r = p.rng.uniform(-200, 1280), p.rng.uniform(500, 1500), p.rng.uniform(300, 640)
            q = np.hypot(x - cx, y - cy) - r
        else:
            a = p.rng.choice([.55, 1.0, 2.1, 2.6]) + p.rng.normal() * .15
            q = (x - W / 2 - p.rng.normal() * 330) * np.cos(a) + (y - 850 - p.rng.normal() * 260) * np.sin(a)
        code = code * 2 + (q > 0)
        sh += np.sign(q) * np.exp(-np.abs(q) / 80) * .12
    _, f = np.unique(code, return_inverse=True)
    f = f.reshape(code.shape)
    C = np.array([(52, 88, 168), (246, 196, 72), (90, 146, 112), (232, 130, 104), (108, 154, 212), (240, 168, 130), (74, 70, 140), (168, 196, 120), (248, 220, 140), (62, 124, 160)], float) / 255
    c = C[p.rng.integers(0, len(C), f.max() + 1)][f].astype(np.float32)
    n = p.fractal((PH, PW), 160)
    im = c * (1 + sh + (n - .5) * .4)[..., None]
    P = pal(bl=(238, 120, 98), nv=(36, 62, 156), sg=(70, 146, 96), bu=(66, 128, 206), gd=(252, 204, 66), iv=(252, 244, 214), sa=(244, 184, 84), dp=(26, 32, 70))
    L = scene(m, disc=False, horizon=None)
    im = np.where(L.subj[..., None], (P[L.idx] * .82 + c * .18) * (1.12 + sh * 1.2 - .22 * L.h)[..., None], im)
    p.img = np.clip(im, 0, 1).astype(np.float32)
    ang = np.where(L.subj, angles(p, L.sid), f * 1.3 % np.pi).astype(np.float32)
    img, h = strokes(p, p.img, [24, 11], ang, .05, aspect=4, cover=1.4, sid=np.where(L.subj, L.sid + 9999, f), chroma=.012)
    p.img = np.clip(img * (1 + emboss(h, .8))[..., None], 0, 1).astype(np.float32)
    p.img = outline(p, L, (26, 32, 70), 4.2)
    return dict(font=F('dm-serif-display'), sizes=[94, 86, 78], gap=1.1, color=(28, 40, 96), halo=(250, 236, 196), calm=.76, foot=(28, 40, 96), footplate=(250, 236, 196))


def gris(p, m):
    r = styles.cubist(p, m)
    yy, xx = grid()
    x, y = xx / S, yy / S
    L = scene(m, disc=False, horizon=None)
    bg = ~L.subj & (y > 500)
    def plane(q):
        i = Image.new('L', (PW, PH))
        ImageDraw.Draw(i).polygon([(a * S, b * S) for a, b in q], fill=1)
        return np.asarray(i, bool)
    wood = plane([(0, 560), (250, 500), (330, 1130), (40, 1220)])
    g = np.sin((x + 16 * np.sin(y / 90) + 30 * p.fractal((PH, PW), 200)) / 3.4)
    p.img = np.where((wood & bg)[..., None], col((196, 150, 94)) * (1 + .12 * g)[..., None], p.img)
    chk = plane([(560, 1060), (1080, 960), (1080, 1350), (640, 1350)])
    u, v = (x * .97 + y * .24) / 44, (-x * .24 + y * .97) / 44
    ck = (np.floor(u) + np.floor(v)) % 2
    p.img = np.where((chk & bg)[..., None], np.where((ck > 0)[..., None], col((240, 234, 218)), col((66, 88, 128))), p.img)
    news = plane([(760, 500), (1060, 540), (1010, 860), (800, 830)])
    tx = (np.abs((y - x * .13) / 17 % 1 - .4) < .18) & (np.repeat(np.repeat(p.rng.random((PH // 25 + 1, PW // 12 + 1)), 25, 0), 12, 1)[:PH, :PW] > .22) & (np.abs((x - 910) / 95 % 1 - .5) < .45)
    p.img = np.where((news & bg)[..., None], np.where(tx[..., None], col((120, 116, 112)), col((232, 222, 200))), p.img)
    e = np.zeros((PH, PW), np.uint8)
    for z in (wood, chk, news):
        i = Image.fromarray(z.astype(np.uint8) * 255)
        e |= np.asarray(i.filter(ImageFilter.MaxFilter(5))) ^ np.asarray(i)
        s = p.blur(np.roll(z.astype(np.float32), (10, 14), (0, 1)), 8) * ~z * bg
        p.img = p.img * (1 - .35 * s)[..., None]
    p.img = np.where(((e > 0) & bg)[..., None], col((36, 40, 56)), p.img)
    # the still life itself, drawn whole again over half of the shards
    P = pal(bl=(214, 150, 132), nv=(38, 54, 92), sg=(116, 138, 110), bu=(116, 140, 164), gd=(214, 168, 92), iv=(244, 238, 222), sa=(200, 160, 108), dp=(30, 34, 50))
    hal = p.blur((edges(L, 9) > .3).astype(np.float32), 2) * ~L.subj
    p.img = (p.img * (1 - .3 * hal)[..., None]).astype(np.float32)
    split = np.sign(np.sin((x * .8 + y * .6) / 62)) * .09
    flat = P[L.idx] * (1.04 + split)[..., None]
    p.img = np.clip(mix(p.img, flat, L.subj * .84), 0, 1).astype(np.float32)
    p.img = outline(p, L, (30, 34, 50), 3)
    return dict(font=F('abril-fatface'), sizes=[92, 84, 76], gap=1.08, color=(34, 44, 74), halo=(206, 196, 178), calm=.76, foot=(34, 44, 74), footplate=(232, 224, 206))


def malevich(p, m):
    ground(p, (246, 243, 234), .014)
    d = Pen(p)
    k = (28, 28, 36)
    def bar(x, y, w, h, a, c):
        u, v = np.array([np.cos(a), np.sin(a)]) * w / 2, np.array([-np.sin(a), np.cos(a)]) * h / 2
        o = np.array([x, y])
        d.poly([o - u - v, o + u - v, o + u + v, o - u + v], c)
    a = -.42
    bar(270, 640, 470, 250, a, k), bar(800, 1010, 520, 210, a, (52, 86, 158)), bar(850, 620, 330, 84, a, (242, 190, 72)), bar(930, 720, 260, 36, a, (224, 112, 90)), bar(190, 1010, 330, 62, a, (224, 112, 90))
    bar(150, 1130, 230, 24, a, k), bar(500, 1230, 620, 40, a * .3, (150, 170, 150)), bar(985, 530, 90, 90, a, (236, 164, 148)), bar(960, 1210, 170, 22, a + 1.57, k), bar(110, 830, 90, 90, a, (242, 190, 72)), bar(640, 520, 200, 14, a, k)
    bar(330, 1180, 300, 10, a + .25, (52, 86, 158)), d.dot(75, 1240, 34, k)
    d.done()
    P = pal(bl=(226, 128, 108), nv=k, sg=(122, 146, 122), bu=(84, 122, 180), gd=(242, 190, 72), iv=(252, 250, 242), sa=(214, 206, 190), dp=k)
    L = scene(m, disc=False, horizon=None)
    hal = (edges(L, 8) > .3) & ~L.subj
    p.img = np.where(hal[..., None], col((246, 243, 234)), p.img).astype(np.float32)
    objects(p, m, P, None, 2, 0)
    p.img = (p.img * (1 + (p.fractal((PH, PW), 14, 3) - .5) * .09)[..., None]).astype(np.float32)
    return dict(font=F('jost-bold'), sizes=[92, 84, 78], gap=1.04, color=k, align='l', notefont=F('jost-regular'), notesize=42, foot=k, footplate=(246, 243, 234))


def af_klint(p, m):
    ground(p, (240, 208, 196), .02)
    p.img *= (1 + (p.fractal((PH, PW), 200, 5) - .5) * .12)[..., None]
    d = Pen(p)
    k = (44, 48, 78)
    lav, blu, yel, crm, pch = (190, 176, 214), (128, 160, 206), (248, 212, 128), (250, 240, 218), (238, 160, 140)
    cx, cy = W / 2, 850
    for r, c, e in ((420, yel, blu), (366, crm, lav), (318, blu, yel), (262, lav, pch), (222, crm, crm)):    # mirrored halves
        d.pie(cx, cy, r, 90, 270, c), d.pie(cx, cy, r, -90, 90, e), d.d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), outline=k, width=3)
    for sg in (-1, 1):
        for i in range(5):
            d.leaf(cx + sg * 452, 1290, -np.pi / 2 + (i - 2) * .42, 108, 19, (yel, lav, crm, lav, blu)[i], k, k)
        d.spiral(cx + sg * 456, 545, 72, k, 3, 3.4, 0, sg), d.spiral(cx + sg * 470, 1130, 34, k, 2.6, 2.6, 1, -sg)
        t = np.linspace(0, 1, 80)
        d.line(np.c_[cx + sg * (235 + t * 215), 1300 - 40 * np.sin(t * np.pi) + 17 * np.sin(t * 40)], k, 2.2, False)
        d.dot(cx + sg * 395, 508, 13, yel, k, 2), d.dot(cx + sg * 510, 760, 11, crm, k, 2), d.dot(cx + sg * 510, 950, 11, blu, k, 2)
    d.done()
    P = pal(bl=(236, 150, 136), nv=(74, 96, 156), sg=(142, 172, 134), bu=(128, 160, 206), gd=yel, iv=(253, 247, 232), sa=(236, 204, 164), dp=k)
    objects(p, m, P, k, 2.4, .06, r=285, cy=860)
    p.img = np.clip(p.img * (1 + p.tooth * .02 + (p.fractal((PH, PW), 60, 4) - .5) * .12)[..., None], 0, 1).astype(np.float32)
    return dict(font=SCRIPT, sizes=[76, 72, 66], gap=1.18, width=960, top=40, height=240, notey=386, color=k, bold=1, footcenter=1334, foot=k)


def durer(p, m):
    L = scene(m, disc=False)
    yy, xx = grid()
    x, y = xx / S, yy / S
    paper = np.ones_like(p.img) * col((238, 226, 200)) * (1 + (p.fractal((PH, PW), 400) - .5) * .14 + p.tooth * .014)[..., None]
    T = TONE.copy()
    T[C_BL], T[C_IV], T[C_NV] = .3, .02, .8
    tone = np.clip(T[L.idx] * (.35 + 1.15 * L.h) + .06 * L.subj, 0, 1)
    vig = np.hypot((x - 560) / 540, (y - 830) / 420)
    tone = np.where(L.idx == WALL, .1 + .5 * smooth(.35, 1.2, vig), tone)
    tone = np.where(L.idx == TABLE, .2 + .35 * smooth(.3, 1.2, vig), tone)
    sh = p.blur(np.roll(L.subj.astype(np.float32), (int(20 * S), int(42 * S)), (0, 1)), 7 * S) * ~L.subj
    tone = np.clip(tone + .5 * sh * np.where(L.idx == TABLE, 1, .45), 0, .92)
    ang = np.where(L.subj, angles(p, L.sid, 1.5) - .7, 0)
    warp = L.h * 7 * L.subj + p.fractal((PH, PW), 420) * 2.4
    ink = np.zeros((PH, PW), np.float32)
    for k, (da, lo) in enumerate(((0, 0), (.95, .28), (-.7, .52))):
        t = np.clip((tone - lo) * 1.35, 0, 1)
        v = (yy * np.cos(ang + da) + xx * np.sin(ang + da)) / (5.8 * S) + warp * (1 if k == 0 else .5)
        tri = 1 - np.abs((v % 1) - .5) * 2
        ink = np.maximum(ink, smooth(1 - t * .75 - .1, 1 - t * .75 + .1, tri) * (t > .02))
    b = np.minimum(np.minimum(x - 50, W - 50 - x), np.minimum(y - 454, 1252 - y))
    ink = np.where(b < 0, 0, ink)
    ink = np.maximum(ink, smooth(2.4, 1.5, np.abs(b)))
    ink = np.maximum(ink, smooth(1.4, .6, np.abs(b + 9)))
    ink = np.maximum(ink, np.maximum(edges(L, 2.6) * p.blur(L.subj.astype(np.float32), 2).clip(0, .5) * 2, L.ink))
    p.img = mix(paper, col((38, 34, 36)), np.clip(p.blur(np.clip(ink, 0, 1), .7), 0, 1) * .94).astype(np.float32)
    return dict(font=F('im-fell-english'), sizes=[100, 92, 84], gap=1.04, color=(38, 34, 36), bold=.8, foot=(38, 34, 36))


def hiroshige(p, m):
    yy, xx = grid()
    x, y = xx / S, yy / S
    p.img = bands([(0, (38, 58, 98)), (240, (96, 126, 158)), (470, (206, 206, 190)), (700, (240, 224, 188)), (900, (244, 190, 150)), (1030, (236, 214, 186))], y)
    d = Pen(p)
    for pts, c in (([(-20, 900), (120, 760), (260, 700), (420, 800), (640, 880), (640, 1060), (-20, 1060)], (132, 158, 172)), ([(480, 1060), (640, 860), (820, 720), (960, 780), (1100, 860), (1100, 1060)], (102, 134, 160)),
                   ([(-20, 1060), (-20, 980), (140, 930), (330, 990), (560, 1060)], (74, 108, 104))):
        d.poly(pts, c, True)
    for k in range(15):       # little pines on the shore
        x0, h = 12 + k * 22 + (k % 3) * 5, 40 + (k * 37 % 34)
        for j in range(3):
            d.poly([(x0, 985 - h + j * 13), (x0 - 12 - j * 3, 985 - h * .6 + j * 14), (x0 + 12 + j * 3, 985 - h * .6 + j * 14)], (46, 78, 82))
    d.done()
    sea = smooth(1024, 1028, y)
    p.img = mix(p.img, bands([(1025, (150, 178, 190)), (1130, (70, 108, 150)), (1350, (34, 56, 98))], y), sea)
    rp = (np.sin(x / 26 + 9 * p.fractal((PH, PW), 160)) + np.sin(y / 5.4)) > 1.35
    p.img = mix(p.img, col((206, 222, 226)), rp * sea * .55)
    mist = sum(np.exp(-((y - yc - 10 * np.sin(x / 200 + yc)) / 17) ** 2) for yc in (850, 965))
    p.img = mix(p.img, col((246, 236, 214)), np.clip(mist, 0, 1) * .85).astype(np.float32)
    P = pal(bl=(236, 172, 150), nv=(36, 56, 96), sg=(112, 142, 108), bu=(118, 152, 180), gd=(226, 182, 98), iv=(250, 242, 222), sa=(216, 184, 134), dp=(28, 36, 60))
    L = objects(p, m, P, (28, 36, 60), 2.6, .04)
    d = Pen(p)                # driving rain
    for k in range(230):
        a, b, l = p.rng.uniform(-60, 1140), p.rng.uniform(430, 1330), p.rng.uniform(120, 330)
        d.line([(a, b), (a - l * .26, b + l)], (62, 76, 104) if k % 3 else (236, 232, 218), .9, False)
    d.poly(rect(952, 492, 1016, 700), (222, 132, 110), line=(28, 36, 60), w=2), d.poly(rect(1022, 492, 1050, 640), (240, 220, 170), line=(28, 36, 60), w=2)
    d.done()
    p.text('fi', W - 984 if d.flip else 984, 612, 62, NOTE, IVORY, opaque=True)
    g = by_shape(bristle(p, 1, 420, 2.2), np.zeros_like(L.sid), p)
    p.img = (p.img * (1 + (g - .5) * .1)[..., None]).astype(np.float32)
    return dict(font=F('shippori-mincho'), sizes=[86, 80, 72], gap=1.14, color=(252, 246, 230), opaque=True, bold=.8, foot=(28, 36, 60), footplate=(240, 228, 200))


def sesshu(p, m):
    for pts, d0, s in (([(-60, 960), (60, 700), (170, 560), (230, 600), (330, 760), (430, 950)], .55, 14), ([(620, 960), (780, 690), (900, 510), (980, 560), (1080, 700), (1140, 960)], .8, 12), ([(300, 940), (470, 800), (560, 760), (680, 860), (760, 950)], .3, 20)):
        p.wash(pts, (84, 92, 104), d0, rough=16, soft=s, bloom=1.5, edge=.7)
    for q, w, k in (([(900, 512), (860, 620), (880, 700), (820, 800)], 26, 1.2), ([(905, 520), (960, 600), (950, 690)], 20, 1.1), ([(172, 560), (140, 660), (160, 740)], 22, 1.), ([(1000, 640), (1060, 720)], 18, 1.)):
        p.stroke(q, w, (44, 48, 60), k, dry=.7)
    for x, y in ((815, 800), (850, 822), (780, 838), (120, 780), (90, 800)):
        for a in (-2.3, -1.6, -.9, -2.9, -.3):
            p.stroke([(x, y), (x + np.cos(a) * 28, y + np.sin(a) * 28)], 7, (36, 40, 52), 1.5, dry=.3)
    yy, _ = grid()
    p.img = mix(p.img, col((246, 242, 232)), smooth(820 * S, 960 * S, yy + 60 * (p.fractal((PH, PW), 300) - .5)) * .92).astype(np.float32)   # mist
    r = styles.ink_wash(p, m, False)
    for q in ([(40, 1190), (260, 1176), (430, 1196)], [(640, 1204), (860, 1186), (1040, 1200)]):
        p.stroke(q, 9, (60, 66, 78), .9, dry=.7)
    return r


def redon(p, m):
    yy, xx = grid()
    x, y = xx / S, yy / S
    n1, n2, n3 = (p.fractal((PH, PW), s, 5) for s in (420, 300, 240))
    im = bands([(0, (70, 96, 160)), (.3, (126, 146, 196)), (.5, (214, 180, 196)), (.7, (246, 200, 160)), (1, (250, 226, 170))], np.clip((n1 - .5) * 1.7 + .32 + .38 * np.exp(-((x - 540) / 420) ** 2 - ((y - 760) / 380) ** 2), 0, 1))
    im = mix(im, col((112, 158, 146)), smooth(.52, .7, n2) * .55)
    p.img = np.clip(im, 0, 1).astype(np.float32)
    d = Pen(p)
    R = p.rng
    pal2 = [(240, 150, 120), (250, 206, 110), (236, 170, 190), (88, 120, 196), (252, 238, 214), (166, 140, 196)]
    spots = [(R.uniform(20, 1060), R.uniform(470, 1320), R.uniform(16, 50)) for _ in range(150)]
    for a, b, r in spots:
        if 170 < a < 910 and 520 < b < 1190:
            continue
        c = pal2[R.integers(0, 6)]
        for k in range(R.integers(7, 12)):
            t = R.random() * TAU
            d.dot(a + np.cos(t) * r * .5, b + np.sin(t) * r * .5, r * R.uniform(.25, .5), tuple(int(np.clip(v + R.normal() * 14, 0, 255)) for v in c))
        d.dot(a, b, r * .24, pal2[R.integers(0, 6)])
        for k in range(2):
            t = R.random() * TAU
            d.leaf(a + np.cos(t) * r * .7, b + np.sin(t) * r * .7, t, r, r * .2, (96, 134, 112))
    for a, b, s in ((235, 560, 1), (860, 520, .8), (900, 700, .6)):   # drifting butterflies
        for z in (-1, 1):
            d.leaf(a, b, -.8 if z > 0 else np.pi + .8, 58 * s, 19 * s, (246, 176, 104), (120, 84, 92)), d.leaf(a, b, .5 if z > 0 else np.pi - .5, 40 * s, 14 * s, (120, 142, 206), (70, 66, 110))
    d.done()
    soft = np.stack([p.blur(p.img[..., k], 5) for k in range(3)], -1)
    P = pal(bl=(236, 142, 122), nv=(66, 82, 146), sg=(98, 140, 112), bu=(118, 150, 206), gd=(252, 208, 108), iv=(254, 244, 220), sa=(232, 188, 136), dp=(52, 48, 92))
    L = warped(p, scene(m, disc=False, horizon=None), 3, 30)
    a = p.blur(L.subj.astype(np.float32), 3)
    im = mix(soft, P[L.idx] * (1.16 - .34 * L.h)[..., None], a * .95)
    im = mix(im, P[C_DP], p.blur(np.maximum(L.ink, edges(L, 1.8) * L.subj * .7), 1.2) * .75)
    t = by_shape(bristle(p, 6, 34, 3), (n3 * 14).astype(int), p)
    p.img = np.clip(im * (1 + (t - .5) * .2 + p.tooth * .055)[..., None], 0, 1).astype(np.float32)   # pastel grain
    return dict(font=SCRIPT, sizes=[76, 72, 66], gap=1.18, width=960, top=60, height=250, notey=404, color=(46, 50, 104), bold=1.4, halo=(246, 226, 214), calm=.76, foot=(46, 50, 104), footplate=(246, 226, 214))


def delaunay(p, m):
    ground(p, (244, 234, 214))
    d = Pen(p)
    C = [(52, 88, 166), (246, 194, 74), (232, 122, 100), (112, 160, 124), (246, 176, 160), (118, 160, 212), (250, 234, 198), (96, 84, 150), (240, 158, 84)]
    def disc(x, y, r, n, o):
        for k in range(n):
            q = r * (1 - k / n)
            for j in range(4):
                d.pie(x, y, q, j * 90 + 20 * (o % 3), j * 90 + 90 + 20 * (o % 3), C[(o + k * 2 + j * (3 if k % 2 else 5)) % 9])
    d.poly(rect(0, 462, W, H), C[5])
    for a in ((130, 1180, 330, 5, 1), (980, 1130, 340, 5, 4), (110, 620, 200, 4, 3), (930, 610, 215, 4, 0), (540, 830, 390, 7, 2)):
        disc(*a)
    d.poly(rect(0, 0, W, 456), (244, 234, 214))
    d.done()
    P = pal(bl=(236, 130, 112), nv=(38, 52, 116), sg=(92, 146, 106), bu=(96, 146, 206), gd=(250, 200, 74), iv=(253, 247, 228), sa=(244, 208, 150), dp=(28, 32, 60))
    L = scene(m, disc=False, horizon=None)
    hal = (edges(L, 10) > .3) & ~L.subj
    p.img = np.where(hal[..., None], col((253, 247, 228)), p.img).astype(np.float32)
    objects(p, m, P, (28, 32, 60), 2.6, .14)
    t = by_shape(bristle(p, 5, 70, 3), L.sid, p)
    p.img = np.clip(p.img * (1 + (t - .5) * .12)[..., None], 0, 1).astype(np.float32)
    return dict(font=F('limelight'), sizes=[80, 74, 68], gap=1.16, color=(38, 52, 116), foot=(38, 52, 116), footplate=(244, 234, 214))


def schiele(p, m):
    ground(p, (222, 200, 162), .02)
    p.img *= (1 + (p.fractal((PH, PW), 260, 5) - .5) * .12)[..., None]
    L = warped(p, warped(p, scene(m, disc=False, horizon=None, cy=850), 9, 80), 3, 16)
    s = L.subj.astype(np.float32)
    halo = smooth(.05, .4, p.blur(s, 13 * S)) * (1 - s) * (.5 + .5 * by_shape(bristle(p, 4, 60, 6), (p.fractal((PH, PW), 200) * 8).astype(int), p))
    p.img = mix(p.img, col((248, 240, 220)), halo * .85)
    P = pal(bl=(214, 116, 82), nv=(54, 60, 82), sg=(110, 124, 74), bu=(116, 140, 156), gd=(230, 158, 58), iv=(246, 234, 206), sa=(198, 150, 94), dp=(34, 28, 32))
    g = p.fractal((PH, PW), 60, 5)
    t = by_shape(bristle(p, 6, 70, 5), L.sid, p)
    cov = (smooth(.3, .5, g + (t - .5) * .6 + (L.h - .3) * .35)) * s
    p.img = mix(p.img, P[L.idx] * (.82 + .4 * g)[..., None], cov * .92)
    e = np.maximum(edges(L, 3.) * p.blur(s, 2).clip(0, .5) * 2, L.ink)
    e2 = edges(warped(p, L, 5, 24), 1.4) * p.blur(s, 5).clip(0, .3) * 3
    p.img = mix(p.img, col((34, 28, 32)), np.clip(e * smooth(-1.5, .1, p.tooth) + e2 * .5, 0, 1)).astype(np.float32)
    for q in ([(70, 1150), (180, 1120), (240, 1158)], [(880, 1130), (960, 1165), (1040, 1120)]):
        p.line(q, 3, (34, 28, 32), 1.6, wobble=4)
    p.cover(rect(925, 1205, 1015, 1275), (214, 116, 82), .9, rough=3, closed_curve=False)
    p.text('fi', 970, 1260, 58, NOTE, IVORY, opaque=True)
    return dict(font=F('rock-salt'), sizes=[64, 58, 52], gap=1.5, color=(34, 28, 32), bold=.6, foot=(34, 28, 32))


def atkins(p, m):
    r = styles.cyanotype(p, m)
    for a in ((150, 1200, 70, 520), (930, 1200, 1010, 520)):
        styles.fern(p, *a, (226, 238, 246), size=60 if a[3] < 600 else 34, n=16)
    return r


ARTISTS = [('Vincent van Gogh', van_gogh), ('Claude Monet', monet), ('Gustav Klimt', klimt), ('Katsushika Hokusai', hokusai), ('Alphonse Mucha', mucha), ('Henri Matisse', matisse),
           ('Wassily Kandinsky', kandinsky), ('Piet Mondrian', mondrian), ('Georges Seurat', seurat), ('Edvard Munch', munch), ('Paul Cézanne', cezanne), ('Paul Gauguin', gauguin),
           ('Johannes Vermeer', vermeer), ('Rembrandt', rembrandt), ('J. M. W. Turner', turner), ('Henri de Toulouse-Lautrec', lautrec), ('Aubrey Beardsley', beardsley), ('William Morris', morris),
           ('Paul Klee', klee), ('Franz Marc', marc), ('Juan Gris', gris), ('Kazimir Malevich', malevich), ('Hilma af Klint', af_klint), ('Albrecht Dürer', durer),
           ('Utagawa Hiroshige', hiroshige), ('Sesshū Tōyō', sesshu), ('Odilon Redon', redon), ('Robert Delaunay', delaunay), ('Egon Schiele', schiele), ('Anna Atkins', atkins)]


def sample(i, text, note, path, motif='desk'):
    p = Sheet(900 + i)
    o = ARTISTS[i][1](p, motif)
    p.img = np.asarray(p.img, np.float32).copy()
    styles.words(p, text, note, o)
    styles.foot(p, o)
    p.save(path)


def slide(i, text, note, path, motif, n, total):
    """One page of a carousel in artist i's look."""
    p = Sheet(900 + i + n * 37)
    p.slide = n - 1
    o = ARTISTS[i][1](p, motif)
    o['page'] = f'   {n}/{total}'
    p.img = np.asarray(p.img, np.float32).copy()
    styles.words(p, text, note, o)
    styles.foot(p, o)
    p.save(path)
