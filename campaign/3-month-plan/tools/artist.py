"""Hand-made carousels for the 3-month plan (owner's choice, 22 Dec 2026).

Main look: watercolour with pen lines. Two New York days a week use another style:
    Wednesday = ink sketchbook (pen hatching, pencil, one blush accent)
    Saturday  = paper collage (torn and cut paper, tape)
Every slide gets a small picture chosen from its own words. The pictures (motifs) are described once and
each style draws them its own way. The painting engine is campaign/artist-look/paint.py.
"""
import math
import datetime as dt
import os
import re
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'artist-look'))
from paint import (BLUE, BLUSH, DEEP, GOLD, H, IVORY, NAVY, NOTE, ROSE, S, SAGE, SAND, SCRIPT, W, Sheet, curve)  # noqa: E402
from PIL import ImageFont  # noqa: E402

STYLE_BY_WEEKDAY = {2: 'sketch', 5: 'collage'}       # Monday = 0


def style_for(date):
    return STYLE_BY_WEEKDAY.get(dt.date.fromisoformat(date).weekday(), 'watercolor')


# ---------- one drawing vocabulary, three ways to draw it ----------

class Brush:
    """Draws motif shapes given in a -1..1 box centred on (cx, cy)."""

    def __init__(self, p, style, cx, cy, r):
        self.p, self.style, self.cx, self.cy, self.r = p, style, cx, cy, r

    def t(self, pts):
        return [(self.cx + x * self.r, self.cy + y * self.r) for x, y in pts]

    def shape(self, pts, color=IVORY, curved=True, ink=True, d=1.):
        q, p = self.t(pts), self.p
        k = dict(closed_curve=curved)
        if self.style == 'collage':
            p.cutout(q, color, rough=1.6, **k)
            return
        p.cover(q, IVORY, .96, rough=1, **k)
        if self.style == 'watercolor':
            if color != IVORY:
                p.wash(q, color, d * 1.05, rough=3, bloom=.8, **k)
        elif color in (NAVY, DEEP):
            p.hatch(q, DEEP, 9, .9, .42, **k)
            p.hatch(q, DEEP, 10, -.7, .3, **k)
        elif color == BLUSH or color == ROSE:
            p.wash([(x + 7, y + 5) for x, y in q], BLUSH, 1.0, rough=5, bloom=.5, edge=.2, **k)
        elif color == GOLD:
            p.hatch(q, DEEP, 13, 0, .16, **k)
        elif color != IVORY:
            p.hatch(q, DEEP, 12, .9, .22, **k)
        if ink or self.style == 'sketch':
            c = curve(q, True) if curved else np.array(list(q) + [q[0]], float)
            if curved:
                p.line(np.vstack([c, c[:1]]), 2.8, wobble=1.2, smooth_line=False)
            else:
                for a, b in zip(c, c[1:]):
                    p.line([a, b], 2.8, wobble=1.3)

    def disc(self, x, y, rad, color=GOLD, ry=None, **k):
        a = np.linspace(0, 2 * np.pi, 13)[:-1]
        self.shape(np.c_[x + rad * np.cos(a), y + (ry or rad) * np.sin(a)], color, **k)

    def box(self, x0, y0, x1, y1, color=IVORY, **k):
        self.shape([(x0, y0), (x1, y0 + .01), (x1 - .01, y1), (x0 + .01, y1 - .01)], color, curved=False, **k)

    def line(self, pts, w=2.8, color=DEEP):
        self.p.line(self.t(pts), w, color, 1.5, wobble=1.3)

    def leaf(self, a, b, color=SAGE, w=.09):
        """Leaf from its base a to its tip b."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6) * w
        if self.style == 'watercolor':
            q = self.t([a, a + d * .5 + n * .4, b])
            self.p.stroke(q, max(9, w * 1.7 * self.r), color, 1.75, dry=.08)
        else:
            self.shape([a, a + d * .35 + n, a + d * .7 + n * .7, b, a + d * .7 - n * .7, a + d * .35 - n], color, ink=False)
            if self.style == 'sketch':
                self.line([a, b], 1.5)

    def twig(self, pts, color=SAGE, size=.24, start=.3):
        self.line(pts, 3)
        c = curve(pts, n=10)
        idx = np.linspace(int(len(c) * start), len(c) - 2, 6).astype(int)
        for k, j in enumerate(idx):
            d = c[j + 1] - c[j - 1]
            d = d / (np.hypot(*d) + 1e-6)
            n = np.array([-d[1], d[0]])
            s = size * (1.1 - .07 * k)
            for sg in (-1, 1):
                self.leaf(c[j], c[j] + (n * sg * .75 + d * .7) * s, BLUE if (k + (sg > 0)) % 3 == 0 else color, size * .3)
        self.leaf(c[-2], c[-1] + (c[-1] - c[-3]) * .1 + np.array([0, -size * .5]), color, size * .3)

    def ground(self, x0=-.8, x1=.8, y=.86):
        if self.style == 'watercolor':
            self.p.wash(self.t([(x0, y), (0, y - .05), (x1, y), (x1 * .8, y + .1), (x0 * .8, y + .11)]), NAVY, .5,
                        rough=5, soft=6, edge=.05)
        elif self.style == 'sketch':
            self.line([(x0 - .15, y), (0, y + .02), (x1 + .15, y)], 2)
            self.p.hatch(self.t([(x0, y + .02), (x1, y + .02), (x1 * .7, y + .12), (x0 * .6, y + .12)]), DEEP, 10, 0, .22)


# ---------- motifs ----------

def m_cup(b):
    b.ground()
    b.shape([(.46, .0), (.74, -.02), (.92, .14), (.86, .36), (.66, .48), (.4, .52), (.42, .4), (.62, .36), (.76, .25), (.72, .12), (.48, .12)], BLUSH)
    b.shape([(-.61, -.12), (.6, -.12), (.595, .1), (.56, .34), (.5, .53), (.41, .67), (.3, .76), (.18, .8), (-.2, .8), (-.32, .76), (-.43, .67), (-.52, .53), (-.58, .34), (-.61, .1)], BLUSH, curved=False)
    b.disc(0, -.12, .61, IVORY, ry=.13)
    b.disc(0, -.1, .5, NAVY, ry=.085, ink=False)
    for x in (-.26, .04, .32):
        b.line([(x, -.32), (x + .09, -.5), (x - .06, -.68), (x + .06, -.92)], 2.4, BLUE)


def m_candle(b):
    b.ground(-.6, .6)
    b.disc(0, -.62, .3, GOLD, ink=False, d=.45)
    b.box(-.24, -.2, .24, .72, BLUSH)
    b.disc(0, -.2, .24, IVORY, ry=.06)
    b.line([(0, -.2), (.02, -.36)], 3.4)
    b.shape([(0, -.98), (.12, -.66), (.1, -.44), (0, -.36), (-.11, -.45), (-.1, -.66)], GOLD)
    b.disc(0, .76, .52, NAVY, ry=.11)


def m_moon(b):
    a = np.linspace(-1.25, 1.25, 12)
    out = [(.05 + .72 * -np.cos(t), -.05 + .72 * np.sin(t)) for t in a]
    inn = [(.22 + .55 * -np.cos(t), -.05 + .62 * np.sin(t)) for t in a[::-1][1:-1]]
    b.shape(out + inn, GOLD, curved=False)
    for x, y, s in ((.42, -.52, .13), (.7, -.02, .09), (.36, .36, .1), (-.86, -.62, .08), (.05, .02, .06)):
        star(b, x, y, s)
    b.shape([(-.95, .72), (-.5, .52), (-.1, .6), (.4, .5), (.95, .72), (.5, .86), (-.5, .86)], BLUE)


def star(b, x, y, s, color=GOLD):
    q = []
    for i in range(8):
        r = s if i % 2 == 0 else s * .34
        q.append((x + r * np.sin(i * np.pi / 4), y - r * np.cos(i * np.pi / 4)))
    b.shape(q, color, curved=False, ink=False)


def m_stars(b):
    for x, y, s in ((-.05, -.1, .5), (.62, -.6, .26), (-.66, -.62, .22), (.66, .4, .2), (-.6, .52, .28), (.1, .78, .13)):
        star(b, x, y, s, GOLD if s > .24 else BLUSH)


def m_sun(b):
    b.disc(0, -.1, .4, GOLD)
    for i in range(12):
        t = i * np.pi / 6 + .1
        r = .82 if i % 2 else .7
        b.line([(.5 * np.cos(t), -.1 + .5 * np.sin(t)), (r * np.cos(t), -.1 + r * np.sin(t))], 4, GOLD if b.style == 'watercolor' else DEEP)


def m_hills(b):
    b.disc(.35, -.42, .23, GOLD)
    b.shape([(-1.2, .1), (-.75, -.28), (-.4, -.08), (-.05, -.48), (.35, -.02), (.7, -.2), (1.2, .12), (1.15, .5), (-1.15, .5)], BLUE, ink=False)
    b.shape([(-1.25, .4), (-.7, .12), (-.1, .34), (.45, .08), (1.25, .38), (1.15, .72), (-1.15, .72)], NAVY, ink=False)
    b.shape([(-1.1, .66), (-.3, .52), (.5, .62), (1.1, .56), (1.0, .88), (-1.0, .9)], BLUSH, ink=False)


def m_book(b):
    b.ground(-1, 1, .62)
    left = [(-.98, -.42), (-.5, -.55), (0, -.38), (0, .62), (-.5, .45), (-1, .55)]
    b.shape(left, SAND, curved=False)
    b.shape([(-x, y) for x, y in left], IVORY, curved=False)
    for k in range(5):
        y = -.2 + k * .14
        b.line([(.14, y + .02), (.5, y - .07), (.84, y + .01)], 1.7, BLUE)
    b.shape([(-.82, -.28), (-.5, -.36), (-.18, -.24), (-.2, .2), (-.5, .1), (-.82, .2)], BLUSH, ink=False)
    b.disc(-.4, -.14, .07, GOLD, ink=False)


def m_pen(b):
    b.line([(-.98, .74), (-.66, .6), (-.5, .8), (-.2, .62), (-.02, .8), (.3, .66), (.72, .74)], 4.4, NAVY)
    b.shape([(-.62, .18), (-.4, .4), (.72, -.72), (.5, -.94)], NAVY, curved=False)
    b.shape([(-.62, .18), (-.4, .4), (-.86, .64)], GOLD, curved=False)
    b.line([(-.86, .64), (-.6, .36)], 1.8)
    b.shape([(.2, -.66), (.42, -.44), (.36, -.38), (.14, -.6)], GOLD, curved=False)


def m_vase(b):
    for st in ([(-.02, .1), (-.12, -.4), (-.45, -.86)], [(0, .1), (.05, -.4), (.02, -1.0)], [(.02, .1), (.18, -.35), (.5, -.76)]):
        b.twig(st, size=.2, start=.42)
    b.ground(-.6, .7)
    b.shape([(-.17, .02), (.17, .02), (.14, .2), (.38, .5), (.3, .82), (0, .88), (-.3, .82), (-.38, .5), (-.14, .2)], BLUSH)
    b.line([(-.36, .52), (0, .58), (.36, .52)], 1.8)


def m_plant(b):
    for x, y in ((-.62, -.5), (-.36, -.86), (0, -1.0), (.36, -.84), (.62, -.46)):
        b.line([(0, .22), (x * .4, y * .4), (x * .8, y * .85)], 2.6)
        b.leaf((x * .45, y * .45), (x, y), SAGE, .12)
    b.ground(-.55, .6)
    b.shape([(-.42, .2), (.42, .2), (.3, .86), (-.3, .86)], ROSE, curved=False)
    b.box(-.48, .1, .48, .28, ROSE)


def m_flower(b):
    b.line([(0, .95), (-.05, .4), (0, -.2)], 3.6)
    b.leaf((-.03, .6), (-.5, .3), SAGE, .1)
    b.leaf((-.03, .72), (.46, .46), SAGE, .1)
    for i in range(7):
        t = i * 2 * np.pi / 7
        c, s = np.cos(t), np.sin(t)
        q = [(0, 0), (.3 * c - .16 * s, .3 * s + .16 * c), (.56 * c - .1 * s, .56 * s + .1 * c), (.6 * c + .08 * s, .6 * s - .08 * c),
             (.3 * c + .16 * s, .3 * s - .16 * c)]
        b.shape([(x, y - .3) for x, y in q], BLUSH)
    b.disc(0, -.3, .15, GOLD)


def m_window(b):
    b.box(-.72, -.92, .72, .72, NAVY)
    b.box(-.6, -.8, .6, .6, BLUSH)
    b.disc(.28, -.42, .16, GOLD, ink=False)
    b.shape([(-.59, .2), (-.2, 0), (.2, .16), (.59, -.02), (.59, .59), (-.59, .59)], BLUE, curved=False, ink=False)
    b.line([(0, -.8), (0, .6)], 6)
    b.line([(-.6, -.1), (.6, -.1)], 6)
    b.box(-.86, .7, .86, .84, SAND)


def m_letter(b):
    b.ground(-.8, .9, .66)
    b.shape([(-.62, -.72), (.6, -.76), (.62, .2), (-.6, .2)], IVORY, curved=False)
    for k in range(4):
        b.line([(-.42, -.52 + k * .15), (.4, -.54 + k * .15)], 1.8, BLUE)
    b.shape([(-.92, -.2), (0, .3), (.92, -.2), (.92, .68), (-.92, .68)], BLUSH, curved=False)
    b.line([(-.92, .68), (-.16, .22)], 2.2)
    b.line([(.92, .68), (.16, .22)], 2.2)
    b.disc(0, .32, .13, NAVY)


def m_bird(b):
    b.line([(-1, .55), (-.2, .46), (1, .6)], 5)
    b.leaf((.55, .54), (.82, .3), SAGE, .09)
    b.leaf((-.7, .52), (-.92, .28), SAGE, .09)
    b.shape([(-.5, .02), (-.98, .22), (-.9, .36), (-.42, .2)], NAVY, curved=False)
    b.shape([(-.52, .1), (-.2, -.3), (.18, -.52), (.44, -.6), (.6, -.4), (.52, -.05), (.24, .32), (-.14, .38)], BLUE)
    b.shape([(-.42, .12), (-.12, -.2), (.2, -.16), (.1, .12), (-.2, .22)], NAVY)
    b.shape([(.58, -.46), (.82, -.38), (.58, -.32)], GOLD, curved=False)
    b.disc(.42, -.42, .035, DEEP)
    b.line([(.02, .36), (.0, .5)], 3)
    b.line([(.16, .34), (.16, .5)], 3)


def m_rain(b):
    for i, x in enumerate((-.55, -.25, .05, .35, .62)):
        y = .2 + .1 * (i % 2)
        b.shape([(x, y), (x + .07, y + .2), (x, y + .28), (x - .07, y + .2)], BLUE)
        b.line([(x + .1, y + .42), (x + .06, y + .58)], 2.6, BLUE)
    b.shape([(-.85, .02), (-.82, -.3), (-.5, -.42), (-.28, -.74), (.14, -.76), (.34, -.48), (.72, -.42), (.88, -.1), (.7, .1), (0, .1), (-.6, .12)], NAVY, d=.7)


def m_door(b):
    b.shape([(-.3, .8), (.3, .8), (.78, 1.0), (-.78, 1.0)], SAND, curved=False)
    b.shape([(-.52, .82), (-.52, -.46), (-.49, -.62), (-.4, -.78), (-.27, -.89), (-.1, -.95), (.1, -.95), (.27, -.89), (.4, -.78), (.49, -.62), (.52, -.46), (.52, .82)], NAVY, curved=False)
    b.shape([(-.36, .8), (-.36, -.44), (-.33, -.57), (-.26, -.68), (-.16, -.75), (0, -.78), (.16, -.75), (.26, -.68), (.33, -.57), (.36, -.44), (.36, .8)], GOLD, curved=False)
    b.disc(.0, .12, .12, BLUSH, ink=False)
    b.shape([(-.36, .8), (-.36, -.44), (-.62, -.62), (-.62, .96)], BLUSH, curved=False)
    b.disc(-.55, .2, .035, DEEP)
    b.leaf((.72, .82), (.7, .3), SAGE, .1)
    b.leaf((.74, .82), (.95, .42), SAGE, .09)


def m_key(b):
    b.disc(-.5, -.3, .4, GOLD)
    b.disc(-.5, -.3, .2, IVORY)
    b.shape([(-.22, -.1), (-.12, -.22), (.86, .52), (.76, .66)], GOLD, curved=False)
    b.shape([(.5, .44), (.62, .54), (.44, .76), (.32, .66)], GOLD, curved=False)
    b.shape([(.7, .6), (.8, .68), (.66, .86), (.56, .78)], GOLD, curved=False)
    b.line([(-.72, .02), (-.86, .4), (-.6, .62), (-.74, .92)], 4, ROSE)


def m_clock(b):
    b.ground(-.6, .6, .92)
    b.line([(-.42, .6), (-.54, .9)], 7)
    b.line([(.42, .6), (.54, .9)], 7)
    b.disc(0, 0, .76, NAVY)
    b.disc(0, 0, .62, IVORY)
    for i in range(12):
        t = i * np.pi / 6
        b.line([(.5 * np.cos(t), .5 * np.sin(t)), (.56 * np.cos(t), .56 * np.sin(t))], 3)
    b.line([(0, 0), (-.2, -.26)], 5.5)
    b.line([(0, 0), (.3, -.36)], 4)
    b.disc(0, 0, .05, GOLD)


def m_heart(b):
    b.shape([(0, -.38), (.26, -.7), (.66, -.66), (.84, -.3), (.62, .16), (0, .78), (-.62, .16), (-.84, -.3), (-.66, -.66), (-.26, -.7)], BLUSH)
    b.line([(-.52, -.34), (-.4, -.5), (-.2, -.46)], 2.4)
    for x, y in ((-.95, .5), (.92, .48), (.7, -.92)):
        star(b, x, y, .12)


def m_tree(b):
    b.ground(-.8, .8, .92)
    b.shape([(-.09, .9), (-.05, .2), (.05, .2), (.1, .9)], NAVY, curved=False)
    b.line([(0, .4), (-.28, .02)], 4)
    b.line([(.02, .3), (.28, -.06)], 4)
    for x, y, r, c in ((-.42, -.16, .36, SAGE), (.42, -.2, .36, SAGE), (0, -.52, .44, SAGE), (.1, -.1, .26, GOLD)):
        b.disc(x, y, r, c, ink=False, d=1.2)


def m_boat(b):
    b.disc(-.62, -.62, .18, GOLD)
    b.line([(.02, .32), (.04, -.86)], 4)
    b.shape([(.1, -.8), (.66, .18), (.1, .2)], BLUSH, curved=False)
    b.shape([(-.05, -.62), (-.05, .2), (-.5, .2)], IVORY, curved=False)
    b.shape([(-.7, .3), (.78, .28), (.5, .62), (-.44, .62)], NAVY, curved=False)
    for k, y in enumerate((.7, .84)):
        b.line([(-.95 + k * .15, y), (-.6, y - .06), (-.25, y), (.1, y - .06), (.45, y), (.9 - k * .1, y - .05)], 3, BLUE)


def m_lamp(b):
    b.ground(-.6, .6)
    b.shape([(-.3, -.3), (.3, -.3), (.95, .84), (-.95, .84)], GOLD, curved=False, ink=False, d=.35)
    b.line([(0, -.2), (0, .78)], 7)
    b.shape([(-.3, -.92), (.3, -.92), (.56, -.24), (-.56, -.24)], BLUSH, curved=False)
    b.disc(0, .8, .34, NAVY, ry=.08)
    b.line([(.22, -.24), (.24, .04)], 2)


def m_frame(b):
    b.box(-.86, -.7, .86, .7, GOLD)
    b.box(-.68, -.52, .68, .52, IVORY)
    b.disc(.26, -.2, .13, GOLD, ink=False)
    b.shape([(-.66, .2), (-.3, -.12), (.05, .16), (.3, .02), (.66, .22), (.66, .5), (-.66, .5)], NAVY, curved=False, ink=False)
    b.line([(-.4, -.7), (0, -.95), (.4, -.7)], 2.2)


def m_list(b):
    b.shape([(-.58, -.86), (.56, -.9), (.6, .86), (-.55, .9)], IVORY, curved=False)
    for k in range(5):
        y = -.56 + k * .3
        b.box(-.42, y - .07, -.27, y + .08, BLUSH if k < 3 else IVORY)
        if k < 3:
            b.line([(-.4, y), (-.34, y + .06), (-.2, y - .12)], 3.4, NAVY)
        b.line([(-.12, y + .03), (.42, y + .01)], 2.2, BLUE)


def m_house(b):
    b.ground(-.8, .8, .8)
    b.box(.3, -.8, .48, -.4, NAVY)
    b.shape([(-.62, -.14), (.62, -.14), (.62, .8), (-.62, .8)], BLUSH, curved=False)
    b.shape([(-.82, -.1), (0, -.86), (.82, -.1)], NAVY, curved=False)
    b.box(-.14, .3, .18, .8, SAGE)
    for x in (-.46, .32):
        b.box(x, .08, x + .2, .32, GOLD)
    b.line([(.4, -.86), (.48, -.98), (.38, -1.08)], 2.4, BLUE)


def m_mirror(b):
    b.ground(-.5, .5, .95)
    b.disc(0, -.18, .6, GOLD, ry=.76)
    b.disc(0, -.18, .48, BLUE, ry=.63, d=.6)
    b.line([(-.22, -.46), (.06, -.66)], 3, IVORY if b.style == 'collage' else NAVY)
    b.line([(-.24, -.24), (.2, -.56)], 3, NAVY)
    b.shape([(-.08, .56), (.08, .56), (.3, .94), (-.3, .94)], GOLD, curved=False)


def m_music(b):
    b.shape([(-.36, -.72), (.6, -.9), (.6, -.64), (-.36, -.46)], NAVY, curved=False)
    b.line([(-.34, -.6), (-.36, .5)], 7)
    b.line([(.58, -.78), (.56, .32)], 7)
    b.disc(-.54, .52, .22, NAVY, ry=.16)
    b.disc(.38, .34, .22, BLUSH, ry=.16)


def m_path(b):
    m_hills(b)
    b.shape([(-.12, .9), (.3, .9), (.12, .66), (.22, .48), (.08, .34), (.04, .34), (.12, .5), (-.02, .66)], SAND, curved=False, ink=False)


def m_shoes(b):
    b.ground(-.9, .9, .62)
    for x, y, c in ((-.42, -.16, BLUSH), (.1, .1, NAVY)):
        b.shape([(x - .42, y - .3), (x - .06, y - .34), (x + .06, y - .06), (x + .56, y + .14), (x + .62, y + .36), (x - .44, y + .36)], c)
        b.shape([(x - .46, y + .34), (x + .64, y + .34), (x + .62, y + .46), (x - .46, y + .46)], IVORY, curved=False)


def m_phone(b):
    b.shape([(-.42, -.86), (.36, -.9), (.44, .82), (-.36, .86)], NAVY, curved=False)
    b.shape([(-.33, -.7), (.28, -.73), (.34, .62), (-.28, .65)], BLUE, curved=False, d=.6)
    m = Brush(b.p, b.style, b.cx, b.cy - .06 * b.r, b.r * .3)
    a = np.linspace(-1.25, 1.25, 10)
    m.shape([(-.7 * np.cos(t), .7 * np.sin(t)) for t in a] + [(.18 - .5 * np.cos(t), .58 * np.sin(t)) for t in a[::-1][1:-1]], GOLD, curved=False, ink=False)


def m_calendar(b):
    b.box(-.72, -.66, .72, .76, IVORY)
    b.box(-.74, -.7, .74, -.36, NAVY)
    for x in (-.4, .4):
        b.line([(x, -.86), (x, -.58)], 7)
    for r in range(3):
        for c in range(5):
            x, y = -.52 + c * .26, -.12 + r * .28
            b.box(x - .08, y - .08, x + .08, y + .08, BLUSH if (r, c) in ((0, 1), (1, 3), (2, 2)) else SAND, ink=False)
    b.disc(0, .44, .17, IVORY if b.style != 'collage' else BLUSH)
    b.disc(0, .44, .07, GOLD, ink=False)


def m_crescent(b):
    a = np.linspace(-2.2, 2.2, 26)
    k = np.linspace(-1.92, 1.92, 24)
    out = [(-.05 - .7 * np.cos(t), -.08 + .7 * np.sin(t)) for t in a]
    inn = [(.2 - .57 * np.cos(t), -.08 + .59 * np.sin(t)) for t in k[::-1]]
    b.shape(out + inn, GOLD, curved=False)
    for x, y, s in ((.36, -.2, .16), (.72, -.62, .11), (.62, .34, .12), (-.92, -.66, .1), (.1, .1, .08), (-.86, .6, .09)):
        star(b, x, y, s)


def m_jar(b):
    b.shape([(-.42, -.52), (.42, -.52), (.6, -.3), (.62, .6), (.48, .82), (-.48, .82), (-.62, .6), (-.6, -.3)], IVORY)
    for r, row in enumerate(((-.36, -.12, .12, .36), (-.4, -.14, .12, .38), (-.24, .02, .28))):
        for x in row:
            b.disc(x, .64 - r * .2, .135, GOLD, ry=.12)
    b.box(-.46, -.72, .46, -.5, NAVY)
    b.box(-.3, -.36, .3, -.12, BLUSH)
    b.disc(.04, -.95, .13, GOLD)


def m_sprout(b):
    b.shape([(-.7, .5), (-.35, .34), (0, .3), (.35, .34), (.7, .5), (.5, .74), (-.5, .74)], SAND)
    b.line([(0, .36), (-.03, 0), (.02, -.4)], 6, SAGE)
    b.leaf((0, -.02), (-.66, -.36), SAGE, .19)
    b.leaf((.01, -.2), (.62, -.62), SAGE, .19)
    b.leaf((.02, -.4), (-.12, -.92), SAGE, .13)


def m_cradle(b):
    """A pram: folding hood, basket, two wheels."""
    arc = lambda r, a0, a1, n=14: [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), -.06 + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    b.line([(.7, -.04), (.84, -.26), (1.0, -.36)], 7)
    b.shape([(0, -.06)] + arc(.78, 180, 275), BLUSH, curved=False)
    for a in (205, 232):
        b.line([(0, -.06), arc(.78, a, a, 1)[0]], 2.4)
    b.shape([(-.78, -.06), (.78, -.06)] + [(x * .78, -.06 + math.sqrt(1 - x * x) * .6) for x in (.97, .88, .74, .55, .3, 0, -.3, -.55, -.74, -.88, -.97)], NAVY, curved=False)
    b.shape([(.02, -.06), (.12, -.2), (.4, -.24), (.66, -.16), (.72, -.06)], IVORY, curved=False)
    for x in (-.42, .42):
        b.disc(x, .74, .2, GOLD)
        b.disc(x, .74, .07, IVORY)
    b.shape([(-.1, .2), (-.03, .11), (.08, .12), (.11, .22), (.06, .31), (-.06, .42), (-.18, .31), (-.23, .22), (-.2, .12), (-.12, .12)], ROSE, curved=False)


def m_cups(b):
    for dx, c in ((-.48, BLUSH), (.46, BLUE)):
        s = -1 if dx < 0 else 1
        q = lambda pts: [(dx + s * x * .62, y * .62 + .2) for x, y in pts]
        b.shape(q([(.46, .0), (.74, -.02), (.92, .14), (.86, .36), (.66, .48), (.4, .52), (.42, .4), (.62, .36), (.76, .25), (.72, .12), (.48, .12)]), c)
        b.shape(q([(-.61, -.12), (.6, -.12), (.595, .1), (.56, .34), (.5, .53), (.41, .67), (.3, .76), (.18, .8), (-.2, .8), (-.32, .76), (-.43, .67), (-.52, .53), (-.58, .34), (-.61, .1)]), c, curved=False)
        b.disc(dx, .125, .378, IVORY, ry=.09)
        b.disc(dx, .137, .31, NAVY, ry=.058, ink=False)
        b.line([(dx - .06, -.02), (dx + .04, -.14), (dx - .06, -.28), (dx + .03, -.42)], 2.4, BLUE)
    b.shape([(0, -.72), (.08, -.82), (.2, -.8), (.24, -.68), (.17, -.55), (0, -.4), (-.17, -.55), (-.24, -.68), (-.2, -.8), (-.08, -.82)], ROSE)


def m_chair(b):
    for x0, x1 in ((-.5, -.6), (.5, .6)):
        b.shape([(x0 - .05, .6), (x0 + .05, .6), (x1 + .04, .92), (x1 - .04, .92)], NAVY, curved=False)
    b.shape([(-.58, .16), (-.6, -.5), (-.44, -.8), (0, -.88), (.44, -.8), (.6, -.5), (.58, .16)], BLUSH)
    b.box(-.6, .1, .6, .38, IVORY)
    b.box(-.66, .36, .66, .64, BLUSH)
    for s in (-1, 1):
        b.shape([(s * .56, -.02), (s * .72, -.12), (s * .86, -.02), (s * .84, .64), (s * .56, .64)], ROSE)
    b.shape([(-.26, -.42), (.24, -.46), (.28, .04), (-.24, .06)], GOLD, curved=False)


def m_books(b):
    y = .78
    for w, h, c, dx in ((.8, .24, NAVY, 0), (.68, .2, BLUSH, .06), (.74, .24, GOLD, -.05), (.58, .19, SAGE, .04)):
        b.box(dx - w, y - h, dx + w, y, c)
        b.box(dx + w - .16, y - h + .045, dx + w + .01, y - .045, IVORY)
        b.line([(dx - w + .14, y - h + .02), (dx - w + .14, y - .02)], 2.4)
        y -= h
    b.shape([(-.24, -.42), (.18, -.42), (.15, -.16), (.06, -.09), (-.12, -.09), (-.21, -.16)], IVORY, curved=False)
    b.disc(-.03, -.42, .21, NAVY, ry=.045)
    b.line([(-.08, -.52), (0, -.64), (-.08, -.78), (0, -.92)], 2.4, BLUE)


def m_quilt(b):
    cs = (BLUSH, NAVY, GOLD, IVORY, SAGE, BLUE)
    for r in range(4):
        for c in range(4):
            x, y = -.8 + c * .4, -.76 + r * .4
            b.shape([(x, y), (x + .4, y), (x + .4, y + .4), (x, y + .4)], cs[(r * 2 + c) % 6], curved=False)
            if (r + c) % 2 == 0:
                b.shape([(x + .2, y + .06), (x + .34, y + .2), (x + .2, y + .34), (x + .06, y + .2)], cs[(r * 2 + c + 2) % 6], curved=False)


def m_bowl(b):
    b.shape([(.3, -.1), (.72, -.86), (.84, -.8), (.46, -.06)], SAND, curved=False)
    b.shape([(-.76, -.1), (.76, -.1), (.68, .24), (.5, .52), (.26, .68), (-.26, .68), (-.5, .52), (-.68, .24)], BLUSH, curved=False)
    b.disc(0, -.1, .76, IVORY, ry=.15)
    b.disc(0, -.08, .62, GOLD, ry=.1, ink=False)
    b.box(-.28, .66, .28, .78, NAVY)
    b.line([(-.6, .2), (0, .3), (.6, .2)], 2.4)


MOTIFS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('m_')}

# first match wins, so the more specific words come first
WORDS = [
    (r'phone|scroll|app|screen|notif', 'phone'), (r'mirror|see myself|self-image|look at myself|beautiful', 'mirror'),
    (r'candle|flame|glow|holiday|christmas|ritual', 'candle'), (r'coffee|tea\b|drink|mug|cup|warm|cozy|comfort|sip', 'cup'),
    (r'song|music|sound|hear|listen|playlist|loud|quiet|silence', 'music'), (r'letter|dear|send|valentine|thank|message|note to|text', 'letter'),
    (r'timer|time|minute|hour|clock|early|late|today|daily|schedule', 'clock'), (r'week|month|date|calendar|day of|days|sunday|friday|monday|weekend', 'calendar'),
    (r'home|room|house|desk|space|kitchen|corner|declutter', 'house'), (r'window|light|notice|see\b|saw|view|color', 'window'),
    (r'sleep|night|bed|dream|tonight|evening', 'moon'), (r'morning|wake|sunrise|energy|bright|joy|happy', 'sun'),
    (r'rain|weather|worry|worri|sad|cry|heavy|hard|stress|storm|anx', 'rain'), (r'let go|letting|leave|leaving|goodbye|release|drop|put down', 'boat'),
    (r'door|begin|start|open|new|first|enter|invite|say yes', 'door'), (r'walk|step|move|body|shoes|run\b|outside', 'shoes'),
    (r'path|forward|next|toward|future|going|become|becoming|change|plan|goal', 'path'), (r'value|matter|secret|truth|true|key|protect|boundar|no\b', 'key'),
    (r'grow|learn|habit|patien|slow|seed|plant|practice|small|tiny', 'plant'), (r'spring|bloom|flower|season|smell', 'flower'),
    (r'root|strong|proud|tree|steady|survive', 'tree'), (r'love|heart|kind|friend|care|gentle|forgive|hug|people|who', 'heart'),
    (r'list|check|pick|three|review|track|rank|column|priorit', 'list'), (r'write|line|sentence|pen|word|sign|draw|sketch', 'pen'),
    (r'page|journal|read|book|entry|entries|story|notebook|chapter', 'book'), (r'remember|memory|moment|photo|picture|best|favorite|title', 'frame'),
    (r'free|voice|sing|brave|courage|fly|tell', 'bird'), (r'wish|hope|want|magic|celebrat|win|glad|shine|wonder', 'stars'),
    (r'think|mind|idea|thought|question|know|understand', 'lamp'), (r'rest|calm|breath|peace|still|soft', 'vase'),
    (r'feel|mood|need|year|winter', 'hills')]
SPARE = ['vase', 'cup', 'book', 'moon', 'flower', 'bird', 'hills', 'candle', 'lamp', 'plant', 'stars', 'window', 'boat']


def pick(text, used, seed):
    for source in text:                    # headline first, then the note
        for pat, m in WORDS:
            if m not in used and re.search(r'\b(?:%s)' % pat, source.lower()):
                used.add(m)
                return m
    left = [m for m in SPARE if m not in used] or SPARE
    m = left[seed % len(left)]
    used.add(m)
    return m


# ---------- lettering ----------

def wrap(text, font, size, width):
    f = ImageFont.truetype(font, int(size * S))
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if cur and f.getlength(t) > width * S:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    # avoid a single short word alone on the last line
    if len(lines) > 1 and len(lines[-1]) < 6 and ' ' in lines[-2]:
        a, b = lines[-2].rsplit(' ', 1)
        if f.getlength(b + ' ' + lines[-1]) <= width * S:
            lines[-2:] = [a, b + ' ' + lines[-1]]
    return lines, max(f.getlength(x) for x in lines) / S


def fit(text, font, sizes, width, height, gap):
    for s in sizes:
        ls, w = wrap(text, font, s, width)
        if w <= width and len(ls) * s * gap <= height:
            break
    return ls, s


def letter(p, text, top, height, sizes, width=880, font=SCRIPT, gap=1.5, color=DEEP, opaque=False, bold=.8, x=W / 2, center=False,
           density=1.6):
    """Centred block of lettering; returns the y where it ends."""
    ls, s = fit(text, font, sizes, width, height, gap)
    y = top + (max(0, height - len(ls) * s * gap) / 2 if center else 0) + s * (1.05 if font == SCRIPT else .8)
    for l in ls:
        p.text(l, x, y, s, font, color, density, bold=bold, opaque=opaque, jitter=.8)
        y += s * gap
    return y - s * gap + s * (.55 if font == SCRIPT else .3)


# ---------- page furniture ----------

def rect(x0, y0, x1, y1):
    """Rectangle with enough points on its sides to tear or bleed naturally."""
    n = 6
    t = np.linspace(0, 1, n, endpoint=False)
    return [(x0 + (x1 - x0) * k, y0) for k in t] + [(x1, y0 + (y1 - y0) * k) for k in t] + \
           [(x1 - (x1 - x0) * k, y1) for k in t] + [(x0, y1 - (y1 - y0) * k) for k in t]


def thread_line(p, i, n, color=NAVY, opaque=False):
    """One line that runs unbroken through the whole carousel, plus the brand name."""
    x = np.linspace(-10, W + 10, 70)
    g = x + i * W
    y = 1258 + 13 * np.sin(g / 260) + 7 * np.sin(g / 97 + 1)
    if opaque:
        p.gouache(np.c_[x, y][::6], 4, IVORY, .8, dry=.1)
    else:
        p.line(np.c_[x, y], 2, color, 1.2, wobble=0, smooth_line=False)
    k = dict(opaque=opaque, painted=False)
    if i < n - 1:
        p.text('swipe', 950, 1232, 42, NOTE, color, 1.2, **k)
    p.text('the flavor of inks', 60, 1312, 38, NOTE, color, 1.1, anchor='l', **k)
    p.text(f'{i + 1}/{n}', 1000, 1312, 38, NOTE, color, 1.1, **k)


def tape(p, x, y, w=150, tilt=-.12, color=SAND):
    h = 40
    c, s = np.cos(tilt), np.sin(tilt)
    q = [(x + a * c - b * s, y + a * s + b * c) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    p.cover(q, color, .72, rough=1.5, closed_curve=False)


def number(p, style, n, x=W / 2, y=88):
    if style == 'collage':
        a = np.linspace(0, 2 * np.pi, 12)[:-1]
        p.cutout(np.c_[x + 46 * np.cos(a), y + 46 * np.sin(a)], GOLD)
    elif style == 'sketch':
        for r in (44, 48):
            a = np.linspace(.3, 6.7, 40)
            p.line(np.c_[x + r * np.cos(a) * 1.1, y + r * np.sin(a)], 2, wobble=2, smooth_line=False)
    else:
        p.stroke([(x - 60, y + 3), (x, y - 5), (x + 62, y + 1)], 58, BLUSH, 1.5, dry=.2)
    p.text(str(n), x, y + 20, 66, NOTE, DEEP, 1.7)


# ---------- slides ----------

GROUND = {'ivory': (BLUE, .5), 'navy': (NAVY, .5), 'blush': (BLUSH, .95), 'notebook': (SAGE, .55)}
CARD = {'ivory': NAVY, 'navy': BLUE, 'blush': BLUSH, 'notebook': SAND}


def backdrop(p, style, look, cx, cy, r, k):
    """Loose colour behind the picture."""
    if style == 'watercolor':
        c, d = GROUND[look]
        if k % 3 == 1:
            c, d = BLUSH, .85
        elif k % 3 == 2:
            c, d = SAND, .8
        a = np.linspace(0, 2 * np.pi, 9)[:-1] + .3 * k
        q = 1 + p.rng.normal(size=8) * .07
        p.wash(np.c_[cx + np.cos(a) * r * 1.5 * q, cy + np.sin(a) * r * 1.02 * q], c, d * .8, rough=16, bloom=1.1, edge=.45)
        p.splatter(cx + r * 1.35 * (-1) ** k, cy - r * .8, (45, 32), 7, NAVY if k % 2 else ROSE, .9, 6)
    elif style == 'sketch' and k % 2 == 0:
        a = np.linspace(0, 2 * np.pi, 9)[:-1]
        p.wash(np.c_[cx + 14 + np.cos(a) * r * .95, cy + 8 + np.sin(a) * r * .85], BLUSH, .62, rough=14, bloom=.8, edge=.2)


def sketch_page(p, seed):
    """Sketchbook: perforation holes and a few pencil construction lines."""
    for y in range(110, 1230, 84):
        a = np.linspace(0, 2 * np.pi, 9)[:-1]
        p.cover(np.c_[30 + 11 * np.cos(a), y + 11 * np.sin(a)], (120, 126, 138), .8, rough=.4)
    p.line([(64, 40), (62, 1220)], 1.4, (90, 90, 95), 1.3, pencil=True)


def collage_page(p, look, k):
    """Coloured paper ground with an ivory torn card."""
    c = [CARD[look], BLUSH, SAND, BLUE][k % 4] if k else CARD[look]
    p.cover(rect(-30, -30, W + 30, H + 30), c, 1, rough=0, closed_curve=False)
    p.img *= (1 + (p.fractal(p.img.shape[:2], 40, 4) - .5) * .1 + p.tooth * .012)[..., None]
    return c


def hook(o, i, n, seed):
    p, st, look = Sheet(seed), o['style'], o['look']
    used = set()
    m = pick([o['title'], o['sub'], ' '.join(h for h, _ in o['items'])], used, seed)
    dark = st == 'watercolor' and look == 'navy'
    fg = IVORY if dark else DEEP
    if st == 'watercolor':
        if dark:
            p.wash(rect(-60, -60, W + 60, H + 60), NAVY, 1.15, rough=10, bloom=.9, closed_curve=False, edge=0)
            p.cover([(170, 130), (540, 95), (910, 130), (955, 340), (900, 575), (540, 610), (175, 575), (125, 340)], IVORY, .97, rough=14)
            p.wash([(200, 160), (540, 125), (880, 160), (920, 340), (870, 545), (540, 580), (205, 545), (160, 340)], BLUSH, .75,
                   rough=16, soft=5, bloom=1, edge=.1)
        elif look == 'blush':
            p.wash([(90, 80), (540, 45), (990, 85), (1010, 340), (985, 600), (540, 640), (95, 600), (65, 340)], BLUSH, 1.15, rough=20, bloom=1.1)
            p.wash([(110, 90), (540, 60), (970, 95), (960, 210), (540, 250), (120, 220)], BLUE, .55, rough=20, soft=22, edge=0)
        else:
            c = BLUE if look == 'ivory' else SAGE
            p.wash([(90, 80), (540, 45), (990, 85), (1010, 340), (985, 600), (540, 640), (95, 600), (65, 340)], c, .8, rough=20, bloom=1.2, fade_dir=(1.3, .6))
            p.wash([(100, 420), (540, 380), (980, 430), (980, 600), (540, 635), (100, 600)], BLUSH, .8, rough=18, soft=16, edge=0)
        if not dark:
            for q in ([(52, 92), (1030, 84)], [(66, 62), (60, 660)], [(1016, 60), (1020, 660)], [(44, 640), (1034, 646)]):
                p.line(q, 1.7, (90, 90, 95), 1.6, pencil=True)
    elif st == 'sketch':
        sketch_page(p, seed)
        p.wash([(330, 190), (560, 120), (800, 200), (840, 400), (700, 560), (420, 570), (290, 400)], BLUSH, .9, rough=18, bloom=1)
    else:
        c = collage_page(p, look, 0)
        p.cutout([(60, 150), (400, 60), (800, 90), (1040, 230), (1000, 520), (640, 640), (200, 600), (50, 420)], BLUSH if c != BLUSH else NAVY, 5, torn=5)
        p.cutout(rect(70, 640, 1010, 1205), IVORY, 6, torn=6, closed_curve=False)
        tape(p, 150, 650, tilt=-.5, color=GOLD)
        tape(p, 930, 650, tilt=.5, color=GOLD)
    if m in ('hills', 'path'):
        MOTIFS[m](Brush(p, st, W / 2, 335, 290))
    else:
        MOTIFS[m](Brush(p, st, W / 2, 345, 225))
    if o.get('badge'):
        number(p, st, o['badge'], 930, 120)
    y = letter(p, o['title'], 672, 400, [104, 98, 92, 86, 80, 74, 68, 62], 860 if st == 'collage' else 900, gap=1.32, color=fg,
               opaque=dark, bold=1.2, center=True)
    if st == 'watercolor':
        (p.gouache if dark else p.stroke)([(330, 1092), (540, 1082), (760, 1091)], 14, ROSE, *(() if dark else (1.05,)), dry=.5)
    elif st == 'sketch':
        p.line([(300, 1090), (540, 1082), (790, 1092)], 2.6)
        p.line([(330, 1099), (560, 1092), (760, 1100)], 2)
    letter(p, o['sub'], 1108, 110, [56, 52, 48, 44], 800, NOTE, 1.0, fg if dark else NAVY, dark, 0, density=1.5, center=True)
    foot(p, st, i, n, dark, c if st == 'collage' else None)
    return p


def foot(p, st, i, n, dark=False, ground=None):
    if st == 'collage':
        dark = ground in (NAVY,)
    thread_line(p, i, n, IVORY if dark else NAVY, dark)


def item(o, i, n, seed, motif):
    p, st, look = Sheet(seed), o['style'], o['look']
    head, note = o['items'][i - 1]
    k, ground, top, x_w = i - 1, None, 168, 880
    if st == 'sketch':
        sketch_page(p, seed)
    elif st == 'collage':
        ground = collage_page(p, look, k + 1)
    ls, s = fit(head, SCRIPT, [80, 76, 72, 68, 64, 60, 56, 52], 860, 400, 1.42)
    nl = wrap(note, NOTE, 56, 820)[0] if note else []
    bottom = top + len(ls) * s * 1.42 + s * .2 + len(nl) * 58 + 26
    if st == 'collage':
        p.cutout(rect(66, 46, 1014, bottom + 34), IVORY, 6, torn=6, closed_curve=False)
        tape(p, 160, 52, tilt=-.35, color=GOLD if k % 2 else BLUSH)
    number(p, st, i, y=100 if st == 'collage' else 88)
    y = letter(p, head, top, 400, [s], 900, gap=1.42)
    for l in nl:
        y += 60
        p.text(l, W / 2, y, 56, NOTE, NAVY, 1.5)
    t, e = bottom + 30, 1085
    r = min(265, (e - t) / 2 * .94)
    cy = (t + e) / 2
    if st == 'collage':
        t += 20
        cy, r = (t + e) / 2 + 6, min(250, (e - t) / 2 * .9)
        col = BLUSH if ground != BLUSH else SAND
        a = np.linspace(0, 2 * np.pi, 10)[:-1]
        p.cutout(np.c_[W / 2 + np.cos(a) * r * 1.5, cy + np.sin(a) * r * 1.04], col, 7, torn=5)
        p.cutout(rect(66, 1112, 1014, 1206), IVORY, 4, torn=4, closed_curve=False)
    else:
        backdrop(p, st, look, W / 2, cy, r, k)
    MOTIFS[motif](Brush(p, st, W / 2, cy, r * .86))
    w = p.text(o['pen'], 100, 1172, 58, NOTE, NAVY, 1.5, anchor='l')
    p.line([(100 + w + 24, 1178), (700, 1172), (820 if i < n - 1 and st != 'collage' else 975, 1178)], 2.2, NAVY)
    foot(p, st, i, n, ground=ground)
    return p


def end(o, i, n, seed):
    p, st, look = Sheet(seed), o['style'], o['look']
    big, small = o['end']
    ground = None
    if st == 'sketch':
        sketch_page(p, seed)
    elif st == 'collage':
        ground = collage_page(p, look, 0)
        p.cutout(rect(66, 90, 1014, 560), IVORY, 6, torn=6, closed_curve=False)
        tape(p, 540, 92, 190, .04, GOLD)
        a = np.linspace(0, 2 * np.pi, 10)[:-1]
        p.cutout(np.c_[W / 2 + np.cos(a) * 410, 860 + np.sin(a) * 270], BLUSH if ground != BLUSH else SAND, 7, torn=5)
    letter(p, big, 130, 290, [94, 88, 82, 76, 70], 880, gap=1.36, bold=1.1, center=True)
    if st == 'watercolor':
        p.stroke([(320, 442), (540, 432), (770, 441)], 15, ROSE, 1.05, dry=.5)
    letter(p, small, 452, 90, [58, 54, 50, 46], 840, NOTE, 1., NAVY, bold=0, density=1.5, center=True)
    if st != 'collage':
        backdrop(p, st, look, W / 2, 850, 260, 0)
    MOTIFS['book' if seed % 2 else 'cup'](Brush(p, st, W / 2, 850, 235))
    p.text('save  ·  write  ·  share', W / 2, 1190, 54, NOTE, IVORY if ground == NAVY else NAVY, 1.4, opaque=ground == NAVY)
    foot(p, st, i, n, ground=ground)
    return p


ALT = {'watercolor': 'Watercolor and ink page', 'sketch': 'Pen sketchbook page', 'collage': 'Paper collage page'}
PICTURE = {'book': 'an open journal', 'cup': 'a warm cup', 'stars': 'stars', 'hills': 'hills and a sun', 'path': 'a path through hills',
           'rain': 'a rain cloud', 'list': 'a checklist', 'shoes': 'a pair of shoes', 'music': 'a music note', 'frame': 'a framed painting',
           'vase': 'a vase of leaves', 'plant': 'a potted plant'}


def _one(job):
    kind, o, i, n, seed, motif, path = job
    p = hook(o, i, n, seed) if kind == 'hook' else end(o, i, n, seed) if kind == 'end' else item(o, i, n, seed, motif)
    p.save(path)


def build(out, post):
    """Render one carousel. Returns (files, alt texts)."""
    os.makedirs(out, exist_ok=True)
    o = dict(post, style=post.get('style', 'watercolor'), look=post.get('look', 'ivory'))
    n = len(o['items']) + 2
    base = zlib.crc32((o['title'] + o['sub']).encode()) % 100000
    used, jobs = set(), []
    name = lambda i: os.path.join(out, f'{i + 1:02d}.jpg')
    page = ALT[o['style']]
    jobs.append(('hook', o, 0, n, base, None, name(0)))
    alts = [f"{page}, title: {o['title']}. {o['sub']} Swipe for more."]
    for i, (head, note) in enumerate(o['items'], 1):
        m = pick([head, note], used, base + i)
        jobs.append(('item', o, i, n, base + i, m, name(i)))
        alts.append(f"{page} with a picture of {PICTURE.get(m, 'a ' + m)}. Number {i}: {head} {note} "
                    f"A line to write on, labeled \"{o['pen'].rstrip(':')}\".".replace('  ', ' '))
    jobs.append(('end', o, n - 1, n, base + n, None, name(n - 1)))
    alts.append(f"Closing page: {o['end'][0]} {o['end'][1]}")
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
        list(ex.map(_one, jobs))
    return [j[-1] for j in jobs], alts
