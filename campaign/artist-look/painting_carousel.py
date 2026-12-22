"""Carousel: "If this year were a painting" (7 slides, artist look)."""
import os
import sys
import numpy as np
from paint import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "media"
ONLY = [int(a) for a in sys.argv[2:]] or range(1, 8)
os.makedirs(OUT, exist_ok=True)


def thread(p, i):
    """One ink line that runs unbroken through all seven slides."""
    x = np.linspace(-10, W + 10, 70)
    g = x + (i - 1) * W
    y = 1258 + 13 * np.sin(g / 260) + 7 * np.sin(g / 97 + 1)
    p.line(np.c_[x, y], 2.0, NAVY, 1.2, wobble=0, smooth_line=False)
    if i < 7:
        p.text("swipe", 960, 1236, 40, NOTE, NAVY, 1.2, painted=False)
    p.text("the flavor of inks", 60, 1306, 36, NOTE, NAVY, 1.1, anchor="l", painted=False)


def prompt(p, n, lines, y=196, size=72):
    p.stroke([(480, 92), (540, 84), (602, 90)], 58, BLUSH, 1.5, dry=.2)
    p.text(str(n), W / 2, 108, 66, NOTE, DEEP, 1.7)
    for k, l in enumerate(lines):
        p.text(l, W / 2, y + 36 + k * 112, size, bold=.7)


def s1(p):
    # sky, painted wet into wet and left unfinished at the edges
    p.wash([(120, 130), (420, 85), (760, 105), (968, 140), (985, 400), (950, 590), (540, 600), (130, 585), (92, 360)],
           BLUSH, 1.15, rough=20, soft=2, bloom=.8, fade_dir=(.45, 1.35))
    p.wash([(130, 110), (520, 80), (960, 120), (970, 250), (700, 290), (400, 235), (110, 290)],
           BLUE, .95, rough=26, soft=22, bloom=.9, edge=0, fade_dir=(1.3, .3))
    a = np.linspace(0, 2 * np.pi, 13)[:-1]
    for y, half in ((264, 27), (286, 44), (310, 44), (334, 27)):   # lift the sky so the sun stays bright
        p.gouache([(715 - half, y), (715, y), (715 + half, y)], 28, (250, 236, 205), .9, dry=0)
    p.wash(np.c_[715 + 54 * np.cos(a), 300 + 54 * np.sin(a)], GOLD, 1.0, rough=3, bloom=.7, edge=.8)
    # hills, far to near
    p.wash([(95, 470), (230, 400), (350, 440), (480, 350), (610, 430), (760, 385), (985, 465), (975, 640), (100, 640)],
           BLUE, .95, rough=8, bloom=.7, fade_dir=(1.3, .35))
    p.wash([(85, 560), (250, 500), (420, 545), (600, 480), (800, 550), (1000, 505), (985, 690), (90, 680)],
           NAVY, .62, rough=8, bloom=.8, fade_dir=(1.35, .45))
    p.wash([(100, 640), (300, 585), (520, 625), (760, 580), (975, 625), (960, 715), (700, 735), (380, 715), (130, 730)],
           NAVY, 1.15, rough=10, bloom=.75)
    p.gouache([(300, 690), (520, 682), (700, 692)], 9, IVORY, .7, dry=.55)
    p.gouache([(560, 708), (700, 703), (830, 708)], 6, IVORY, .6, dry=.55)
    for x, h in ((205, 150), (246, 195), (290, 130)):   # three pines
        p.line([(x, 648), (x + 1, 648 - h)], 4.5, DEEP, 1.7, wobble=.6)
        for j in range(8):
            t = j / 8
            w = 5 + 30 * t
            yy = 648 - h * (1 - t * .86)
            p.line([(x - w, yy + 7), (x, yy), (x + w, yy + 8)], 6, DEEP, 1.6, wobble=1.5)
    # pencil construction lines left showing
    for q in ([(62, 118), (1018, 108)], [(74, 88), (68, 752)], [(1004, 84), (1010, 750)], [(58, 738), (1022, 744)]):
        p.line(q, 1.7, (90, 90, 95), 1.6, pencil=True)
    p.splatter(880, 770, (75, 26), 13, NAVY, 1.1, 7)
    p.splatter(175, 790, (60, 25), 7, ROSE, 1.1, 6)
    p.text("If this year", W / 2, 905, 112, bold=1.3)
    p.text("were a painting", W / 2, 1050, 106, bold=1.3)
    p.stroke([(300, 1108), (520, 1096), (790, 1106)], 17, ROSE, 1.05, dry=.5)
    p.text("5 journal prompts for a quiet evening", W / 2, 1176, 56, NOTE, NAVY, 1.5)


def s2(p):
    prompt(p, 1, ["What color would it", "be, mostly?"])
    sw = [((290, 520), NAVY, 1.15, "deep water"), ((770, 500), BLUSH, 1.5, "slow mornings"),
          ((300, 810), GOLD, 1.15, "late sun"), ((775, 800), SAGE, 1.25, "almost spring")]
    for (x, y), c, d, name in sw:
        q = [(x - 165, y - 62), (x - 60, y - 88), (x + 90, y - 76), (x + 170, y - 40), (x + 160, y + 62),
             (x + 20, y + 84), (x - 130, y + 74)]
        p.wash(q, c, d, rough=13, bloom=1.1, edge=.7)
        p.text(name, x, y + 142, 56, NOTE, DEEP, 1.4)
    p.wash([(490, 610), (545, 585), (590, 625), (560, 680), (505, 670)], BLUE, 1.0, rough=8, bloom=1)
    p.splatter(540, 740, (45, 40), 9, NAVY, .9, 6)
    p.text("mine would be", 330, 1108, 60, NOTE, NAVY, 1.4)
    p.line([(480, 1118), (700, 1113), (930, 1119)], 2.2, NAVY, 1.3)


def s3(p):
    prompt(p, 2, ["Where did the", "light come from?"])
    # room in shadow, painted around a lit window
    p.wash([(120, 462), (540, 446), (960, 462), (975, 800), (955, 1150), (560, 1180), (125, 1155), (105, 800)],
           NAVY, 1.05, rough=16, bloom=.9)
    p.wash([(170, 540), (300, 530), (280, 900), (180, 1090)], NAVY, .5, rough=10, soft=20, edge=0, bloom=.8)
    x0, y0, x1, y1 = 385, 520, 715, 870
    p.panel(x0, y0, x1, y1, (251, 241, 220))
    p.wash([(x0 + 5, y0 + 5), (550, y0), (x1 - 5, y0 + 5), (x1, 690), (x1 - 8, y1), (550, y1 + 4), (x0 + 4, y1), (x0, 690)],
           BLUSH, .75, rough=5, soft=6, edge=0, bloom=1, fade_dir=(1.3, .2))
    a = np.linspace(0, 2 * np.pi, 11)[:-1]
    p.wash(np.c_[625 + 40 * np.cos(a), 610 + 40 * np.sin(a)], GOLD, 1.0, rough=3, bloom=.4)
    # the light it throws on the floor
    for dx in (0, 172):
        for k in range(3):
            p.gouache([(300 + dx + 44 * k, 1112), (350 + dx + 44 * k, 1030), (412 + dx + 44 * k, 938)], 54,
                      (244, 220, 186), .62, dry=.3)
    for q in ([(x0, y0), (x1, y0 + 3)], [(x0, y1), (x1, y1 - 2)], [(x0, y0), (x0 + 2, y1)], [(x1, y0), (x1 - 2, y1)],
              [(550, y0), (549, y1)], [(x0, 688), (x1, 691)]):
        p.line(q, 6, DEEP, 1.9, wobble=1.8)
    p.line([(x0 - 30, y1 + 16), (x1 + 32, y1 + 13)], 9, DEEP, 1.9)
    # small plant on the sill
    p.wash([(424, 812), (482, 812), (474, 870), (432, 870)], ROSE, 1.6, rough=2, closed_curve=False)
    for dx, dy in ((-34, -82), (-12, -112), (16, -98), (36, -64)):
        bx, by = 453 + dx, 812 + dy
        p.line([(453, 812), (453 + dx * .3, 812 + dy * .6), (bx, by)], 2.6, DEEP, 1.7)
        p.stroke([(453 + dx * .55, 812 + dy * .62), (bx, by), (bx + dx * .25, by - 8)], 17, SAGE, 2.6, dry=.1)


def s4(p):
    prompt(p, 3, ["What did I leave", "in the shadows?"])
    # long cast shadow, then the vase itself in pen and a light wash
    p.wash([(420, 1122), (470, 1085), (590, 1040), (690, 1020), (760, 1024), (830, 990), (862, 1002), (806, 1052),
            (752, 1096), (640, 1128), (500, 1140)], NAVY, .62, rough=6, soft=2.2, bloom=.9)
    for q in ([(840, 996), (905, 930), (940, 850)], [(842, 996), (930, 960), (1000, 905)], [(840, 996), (920, 942), (978, 850)]):
        p.line(q, 3, NAVY, .8)
        c = curve(q, n=8)
        for j in range(5, len(c) - 1, 3):
            t = (c[j + 1] - c[j - 1]) / np.hypot(*(c[j + 1] - c[j - 1]))
            for sg in (-1, 1):
                e = c[j] + np.array([-t[1], t[0]]) * sg * 20 + t * 22
                p.stroke([c[j], (c[j] + e) / 2, e], 13, NAVY, .55, dry=.05)
    p.wash([(375, 850), (455, 850), (445, 905), (505, 990), (490, 1100), (415, 1125), (335, 1100), (322, 990), (385, 905)],
           BLUSH, 1.05, rough=5, bloom=.9)
    p.wash([(445, 905), (505, 990), (490, 1100), (425, 1122), (462, 1000)], BLUE, .9, rough=6, soft=7, edge=.1)
    p.line([(372, 848), (384, 905), (322, 990), (336, 1100), (415, 1126), (492, 1100), (506, 990), (446, 905), (458, 848)], 3.4)
    p.line([(372, 848), (415, 860), (458, 848), (415, 838), (372, 848)], 2.8)
    p.line([(330, 1010), (415, 1026), (504, 1008)], 1.8, density=1.1)
    p.line([(130, 1132), (330, 1122)], 2.2)
    p.line([(520, 1128), (900, 1118)], 1.6, density=.9)
    stems = ([(415, 850), (395, 700), (330, 560), (300, 470)], [(425, 850), (470, 690), (560, 590), (610, 480)],
             [(420, 850), (430, 720), (445, 600), (440, 455)])
    for st in stems:
        p.line(st, 3)
        c = curve(st, n=12)
        for j in range(12, len(c) - 1, 4):
            (x, y), d = c[j], c[j + 1] - c[j - 1]
            nrm = np.array([-d[1], d[0]]) / np.hypot(*d)
            for sgn in (-1, 1):
                l = 46 * (1.15 - .5 * j / len(c))
                e = c[j] + nrm * sgn * l + d / np.hypot(*d) * l * .75
                m = (c[j] + e) / 2 + nrm * sgn * 5
                p.stroke([(x, y), m, e], 21, SAGE if (j // 4 + sgn) % 3 else BLUE, 1.7, dry=.08)
    p.splatter(790, 560, (70, 30), 7, NAVY, .6, 5)
    p.text("be gentle here.", 800, 660, 64, NOTE, NAVY, 1.4, tilt=3)


def s5(p):
    prompt(p, 4, ["What would I", "paint over?"])
    p.wash([(130, 478), (520, 460), (940, 474), (965, 780), (945, 1130), (540, 1160), (140, 1135), (112, 800)],
           BLUE, .9, rough=16, bloom=1)
    sc = [((190, 590), (420, 540), (640, 630), (880, 545)), ((180, 720), (430, 640), (560, 790), (900, 690)),
          ((210, 900), (470, 830), (650, 960), (890, 850)), ((190, 1060), (420, 1000), (700, 1090), (900, 1010))]
    for q, c in zip(sc, (NAVY, ROSE, NAVY, GOLD)):
        p.stroke(q, 74, c, 1.25, dry=.32)
    # the cover-up: thick ivory gouache, dragged until the brush runs dry
    for y, a, b, d in ((590, 170, 730, .16), (678, 150, 800, .18), (768, 165, 690, .16), (856, 175, 620, .24)):
        p.gouache([(a, y + 8), ((a + b) / 2, y - 8), (b, y - 2)], 112, (248, 243, 233), .97, dry=d)
    # flat brush, just lifted
    p.wash([(740, 745), (826, 790), (802, 842), (712, 798)], SAND, 1.5, rough=3, closed_curve=False)
    p.gouache([(722, 772), (748, 790), (770, 806)], 40, (250, 246, 238), .95, dry=.3)
    for t in np.linspace(0, 1, 7):
        p.line([(712 + 90 * t, 798 + 44 * t), (740 + 86 * t, 746 + 45 * t)], 1.4, DEEP, 1.1, wobble=.8)
    p.wash([(746, 738), (832, 782), (850, 740), (772, 700)], GOLD, 1.5, rough=2, closed_curve=False)
    p.line([(746, 738), (832, 782), (850, 740), (772, 700), (746, 738)], 2.8, smooth_line=False)
    p.wash([(780, 700), (842, 732), (985, 470), (962, 455)], NAVY, 1.7, rough=2, closed_curve=False)
    p.gouache([(820, 700), (900, 565), (962, 474)], 6, (200, 208, 220), .6, dry=.4)
    p.text("you're allowed to.", 405, 752, 78, NOTE, NAVY, 1.5, tilt=2)


def s6(p):
    prompt(p, 5, ["What would I", "call it?"])
    x0, y0, x1, y1 = 215, 450, 865, 925
    p.wash([(x0 + 10, y1 + 6), (x1 + 8, y1 + 6), (x1 + 30, y1 + 44), (x0 + 40, y1 + 40)], BLUE, .8, rough=8, soft=9, edge=0)
    p.wash([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], GOLD, 1.0, rough=4, closed_curve=False, bloom=1)
    p.panel(x0 + 44, y0 + 44, x1 - 44, y1 - 44, (250, 245, 236))
    # one soft abstract mark inside: the painting is still being decided
    p.stroke([(330, 800), (470, 735), (600, 780), (755, 700)], 96, NAVY, .95, dry=.4)
    p.stroke([(320, 650), (480, 610), (640, 655), (745, 595)], 70, BLUSH, 1.4, dry=.34)
    a = np.linspace(0, 2 * np.pi, 11)[:-1]
    p.wash(np.c_[640 + 34 * np.cos(a), 565 + 34 * np.sin(a)], GOLD, 1.2, rough=3)
    for i, q in enumerate(((0, 0), (44, 44))):
        d = q[0]
        r = [(x0 + d, y0 + d), (x1 - d, y0 + d + 2), (x1 - d + 1, y1 - d), (x0 + d - 1, y1 - d), (x0 + d, y0 + d)]
        for u, v in zip(r, r[1:]):
            p.line([u, v], 3.4 - i, wobble=1.8)
    for u, v in (((x0, y0), (x0 + 44, y0 + 44)), ((x1, y0), (x1 - 44, y0 + 44)), ((x0, y1), (x0 + 44, y1 - 44)),
                 ((x1, y1), (x1 - 44, y1 - 44))):
        p.line([u, v], 2)
    # gallery label to fill in
    r = [(300, 1002), (780, 998), (784, 1190), (297, 1194), (300, 1002)]
    p.wash([(312, 1014), (795, 1010), (799, 1204), (310, 1206)], BLUE, .5, rough=5, soft=6, edge=0, closed_curve=False)
    p.panel(302, 1002, 780, 1190, (252, 248, 241))
    for u, v in zip(r, r[1:]):
        p.line([u, v], 2.6, wobble=1.4)
    p.text("title:", 335, 1082, 56, NOTE, NAVY, 1.4, anchor="l")
    p.line([(440, 1086), (742, 1082)], 1.8, NAVY, 1.1)
    p.text("ink on an ordinary year, 2026", 540, 1156, 42, NOTE, NAVY, 1.3)


def s7(p):
    p.text("Now write it down.", W / 2, 230, 86, bold=1.1)
    p.stroke([(300, 292), (540, 282), (800, 292)], 16, ROSE, 1.05, dry=.5)
    p.text("one line for each is plenty", W / 2, 372, 62, NOTE, NAVY, 1.5)
    # open journal
    p.wash([(150, 1035), (540, 1075), (940, 1030), (965, 1085), (560, 1130), (130, 1090)], NAVY, .75, rough=9, soft=7, edge=.1)
    L = [(150, 610), (340, 572), (540, 625), (540, 1070), (340, 1015), (138, 1045)]
    R = [(540, 625), (740, 572), (930, 610), (944, 1045), (740, 1015), (540, 1070)]
    for pg in (L, R):
        c = np.vstack([curve(pg[:3]), curve(pg[3:])])
        p.wash(c, SAND, .42, rough=2, closed_curve=False, bloom=.9)
    p.wash([(516, 640), (540, 645), (564, 640), (564, 1045), (540, 1052), (516, 1045)], BLUE, .6, rough=2, soft=11, edge=0)
    for pg in (L, R):
        p.line(pg[:3], 3.2)
        p.line(pg[3:], 3.2)
        p.line([pg[0], pg[5]], 3.2)
        p.line([pg[2], pg[3]], 2.6)
    for k in range(6):
        y = 706 + k * 58
        p.line([(590, y + 8), (740, y - 8), (895, y + 8)], 1.5, BLUE, 1.2, wobble=.6)
    # small study on the left page
    p.wash([(200, 690), (330, 655), (475, 690), (478, 850), (330, 835), (200, 860)], BLUSH, 1.15, rough=10, bloom=1)
    p.wash([(195, 800), (290, 755), (380, 800), (480, 765), (482, 900), (330, 890), (195, 915)], NAVY, 1.0, rough=8, bloom=1)
    a = np.linspace(0, 2 * np.pi, 10)[:-1]
    p.wash(np.c_[400 + 20 * np.cos(a), 720 + 20 * np.sin(a)], GOLD, 1.3, rough=2)
    p.text("this year", 335, 970, 50, NOTE, NAVY, 1.4, tilt=2)
    p.text("mostly blue,", 612, 696, 52, NOTE, NAVY, 1.5, anchor="l", tilt=0)
    p.text("gold at the edges", 612, 754, 52, NOTE, NAVY, 1.5, anchor="l")
    # pen resting on the page
    p.wash([(792, 985), (815, 1000), (985, 800), (958, 780)], NAVY, 1.8, rough=2, closed_curve=False)
    p.wash([(792, 985), (815, 1000), (770, 1026)], GOLD, 1.7, rough=1, closed_curve=False)
    p.line([(792, 985), (770, 1026), (815, 1000), (792, 985)], 2.4, smooth_line=False)
    p.gouache([(822, 966), (890, 885), (955, 806)], 5, (205, 212, 224), .7, dry=.3)
    p.splatter(170, 520, (45, 25), 8, NAVY, 1, 7)
    p.splatter(930, 505, (40, 22), 7, ROSE, 1.1, 6)
    p.text("save this for a quiet evening", W / 2, 1196, 58, NOTE, NAVY, 1.5)


for i in ONLY:
    sheet = Sheet(40 + i)
    globals()[f"s{i}"](sheet)
    thread(sheet, i)
    sheet.save(os.path.join(OUT, f"slide_{i}.jpg"))
