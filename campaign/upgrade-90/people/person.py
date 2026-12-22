"""Drawn people in watercolour. The line art is Open Peeps and Open Doodles by Pablo Stanley (CC0); colours and paint are ours.
person('Bun/Calm/Coffee', tone=3, pal=0) -> dict(col, a, ink): flat colour, silhouette and pen lines, cropped to the figure."""
import functools, os
import cv2, numpy as np
RAW = os.environ.get('RAW', '/tmp/work/hu/raw')
C = dict(navy=(66, 86, 120), deep=(44, 60, 88), blue=(146, 166, 190), blush=(238, 202, 194), rose=(220, 164, 158), gold=(216, 178, 106), sage=(158, 175, 146),
         sand=(231, 215, 189), cream=(252, 246, 235), grey=(196, 200, 206), brown=(158, 118, 90), white=(255, 252, 246))
SKIN = [(247, 220, 199), (240, 203, 172), (221, 175, 135), (190, 138, 100), (152, 105, 76), (122, 84, 64)]
HAIR = [(52, 56, 74), (84, 62, 54), (128, 88, 62), (66, 50, 48), (166, 122, 74), (46, 44, 56)]
# clothes: top, second layer, trousers, shoes
PAL = [('navy', 'blush', 'sand', 'rose'), ('blush', 'cream', 'navy', 'gold'), ('sage', 'cream', 'deep', 'sand'), ('gold', 'navy', 'blue', 'cream'), ('blue', 'cream', 'deep', 'blush'),
       ('rose', 'sand', 'navy', 'cream'), ('cream', 'sage', 'navy', 'gold'), ('deep', 'gold', 'sage', 'blush')]
# numbered areas of each body: s skin, a top, b second layer, p trousers, w shoes, o object, k = what the solid ink areas become; the rest is cream
B = dict(
    BlazerBlackTee='s1 a2,3,4,5 kb', ButtonShirt='s1 a2,3 kn', Dress='s1,6,7 ka', ArmsCrossed='s1,8,9,10 ka', Coffee='s1,6 a2 o5 kn', Device='s1,15,19 a10,14 o13 kn', DotJacket='s1,22,30 a3 kb',
    Explaining='s1,7,10 kn', PocketShirt='s1,8,11 ka', PoloSweater='s1 b2 ka', ShirtCoat='s1 a3,11 kn', StripedShirt='s1,13,17 kn', Sweater='s1,31,32 a15,36,5,18,19,20,25,26 kn', SweaterDots='s1 ka',
    Whatever='s1,16,34,33 ka', Shirt='s1,4,5 a3 kn', SportyShirt='s1,5,6 ka', PointingUp='s1,2,3,6 ka', Turtleneck='s1 ka',
    ClosedLegWB='s1,20,19 a8,9,10,13 w26,27,30,31 kp', ClosedLegBW='s1,18,17 b10 p14,15,19,20,21 w22,23,24,25,26 ka', CrossedLegs='s1,6,8,11,12 a2,5 w10,14 kp', HandsBackWB='s1,4,5,8 a3 kp',
    MediumWB='s2,3,4,7,9 a1 w8,10,11 kp', OneLegUpWB='s1,4,5,12,16 a2,6 w10,11,14,17 kp', OneLegUpBW='s1,3,4,9 p5,6 w8,11,14,12,13 ka', WheelChair='s1,4,8 a2,3,11 p10,12 w29,30,31 kn', Bike='s1,8 a2,3,5 b4 kn',
    BlazerPantsWB='s1,8,9,11,12 a2,3,6,7 b5 w13,14,15 kp', CrossedArmsWB='s1,122,123,95 a4,80,97 w124,125,126,127,128 kp', EasingWB='s1,9,10,13,14 a2,3,4,5,7,8,11 b6 w15,16,17 kp', PointingFingerWB='s1,3,4 a2 kp',
    PolkaDots='s1,10,12,24,26 a5 p11 kn', RestingWB='s1,4,7,8,14,15 a2,6 w16,17 kp', RoboDanceWB='s1,55,67,92,93 a3,62 w96,100 kp', ShirtPantsWB='s1,7,8,9,10 a2,3,4,5,6 w12,13 kp',
    WalkingWB='s1,5,6,14,15 a4,7 w8,9,16 kp', WalkingBW='s1,4,5,13,14 p6 w8,15 ka', ShirtPantsBW='s1,10,11,12,13 p8 w15,16 ka')
# doodles: r = what the accent areas become, t = holes that stay see-through
DO = dict(
    ReadingSide='s2,10,250,9 a7 gold8 sage3,4,5 blush72,304 blue24 rs kh', SittingReading='s2,3,5,6,8,14,30 cream4 gold9,10,11,12,13 ra kp', Laying='s6,9,10,2,3,5,7 p4 cream8 ra kh', Meditating='s17,22,23,24,29,30 p28 t25,26 gold3,6,15 ra kh',
    Petting='s10,15,24,106,65,101 p69 rgold kh', Plant='s22,73,85,34 a61,86,88 blush72 rsage kh', Reading='s5,13,14,78,80,8 t4,16 p17,22 rgold kh', Strolling='s2,4,5,6 a3 w7,10 rp kh', Swinging='s2,3,4,6 t29,43 ra kh', Dancing='s2,3,9,17,5 a13,10,15 b4,11 gold19 w25,28 rp kh', Sitting='s2,4,11,23 rp kh')
SEP = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))

BIG = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))

def _solid(ink, k=SEP):
    """Areas of solid ink (hair, dark clothes), without the thin pen lines."""
    m = (ink > 128).astype('uint8'); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    return cv2.erode(m, np.ones((5, 5), 'uint8'))

@functools.lru_cache(None)
def _raw(name):
    im = cv2.imread(f'{RAW}/{name}.png', cv2.IMREAD_UNCHANGED); assert im is not None, name
    a = im[..., 3].astype('float32') / 255; ink = a * (255 - im[..., 2].astype('float32')) / 255 if not name.startswith('doodle') else a * ~((im[..., 2] > 120) & (im[..., 0] < 120))
    return im, a, ink

def _parts(spec):
    out = {}
    for t in spec.split():
        if t[0] == 'k' or t[0] == 'r' and not t[1].isdigit(): out[t[0]] = t[1:]; continue
        k = t.rstrip('0123456789,'); out[k] = [int(x) for x in t[len(k):].split(',')]
    return out

def _paint(name, spec, roles):
    im, a, ink = _raw(name); doodle = name.startswith('doodle'); q = _parts(spec); get = lambda r: roles[r] if r in roles else C[r]
    col = np.empty(im.shape[:2] + (3,), 'uint8'); col[:] = C['cream']
    red = ((im[..., 2] > 120) & (im[..., 0] < 120) & (a > .392)) if doodle else None
    white = (a <= .392).astype('uint8') if doodle else ((im[..., 2] > 150) & (a > .5)).astype('uint8')
    if doodle: white[red] = 0
    _, l = cv2.connectedComponents(white, connectivity=4)
    if doodle: a = ((l != l[2, 2]) | (ink > .4) | red).astype('float32')
    for r, ids in q.items():
        if r in 'kr': continue
        m = np.isin(l, ids)
        if r == 't': a[m] = 0
        else: col[m] = get(r)
    if doodle: col[red] = get(q['r'])
    s = _solid((ink * 255).astype('uint8'), BIG if doodle else SEP) > 0
    if q.get('k'): col[s] = get(q['k']); ink = np.where(s, 0, ink)
    # let the colour run under the pen lines, so no white gap shows
    known = ((white > 0) | s | (red if doodle else False)).astype('uint8'); return _spread(col, known), a, ink

def _spread(col, known):
    _, lab = cv2.distanceTransformWithLabels(1 - known, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(known); idx = np.zeros(lab.max() + 1, 'int64'); idx[lab[ys, xs]] = np.arange(len(ys)); k = idx[lab]
    return col[ys[k], xs[k]]

def _head(hair, tone, hc, pal):
    im, a, ink = _raw('hair_' + hair); white = ((im[..., 2] > 150) & (a > .5)).astype('uint8'); n, l, st, _ = cv2.connectedComponentsWithStats(white, connectivity=4)
    f = l[300:420, 230:330]; face = np.bincount(f[f > 0]).argmax(); acc = {'Turban': pal[0], 'Hijab': 'sand', 'Beanie': pal[0], 'BunFancy': pal[3]}.get(hair, 'grey')
    col = np.empty(im.shape[:2] + (3,), 'uint8'); col[:] = C[acc]; col[l == face] = SKIN[tone]
    if hair in ('CornRows', 'CornRowsFilled'): col[(l != face)] = HAIR[hc]
    s = _solid((ink * 255).astype('uint8')) > 0; col[s] = C[pal[1] if pal[1] != 'cream' else 'rose'] if hair == 'Hijab' else HAIR[hc]
    if hair == 'HatHip': y = np.arange(im.shape[0])[:, None] < 190; col[s & y] = C['brown']
    return _spread(col, ((white > 0) | s).astype('uint8')), a, np.where(s, 0, ink)

def _over(dst, src, y, x, sc=1.):
    c, a, i = src
    if sc != 1: c, a, i = (cv2.resize(z, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) for z in (c, a, i.astype('float32')))
    h, w = a.shape; D, A, I = dst; y, x = int(y), int(x); m = a[..., None]
    D[y:y+h, x:x+w] = (D[y:y+h, x:x+w] * (1 - m) + c * m).astype('uint8'); A[y:y+h, x:x+w] = np.maximum(A[y:y+h, x:x+w], a); I[y:y+h, x:x+w] = I[y:y+h, x:x+w] * (1 - a) + i

@functools.lru_cache(64)
def person(spec, tone=1, hc=0, pal=0, flip=False):
    """spec = Hair/Face/Body[/Beard=..][/Acc=..][/child], or doodle:Name."""
    P = PAL[pal % len(PAL)]; roles = dict(s=SKIN[tone], a=C[P[0]], b=C[P[1]], p=C[P[2]], w=C[P[3]], o=C['gold'] if P[0] != 'gold' else C['blush'], n=C['deep'], h=HAIR[hc])
    if spec.startswith('doodle:'): c, a, i = _paint('doodle_' + spec[7:], DO[spec[7:]], roles)
    else:
        t = spec.split('/'); hair, face, body = t[:3]; child = 'child' in t; opt = dict(x.split('=') for x in t[3:] if '=' in x)
        H, W = 2430, 1650; D = [np.zeros((H + 200, W, 3), 'uint8'), np.zeros((H + 200, W), 'float32'), np.zeros((H + 200, W), 'float32')]; oy = 100
        b = _paint('body_' + body, B[body], roles); sc = .66 if child else 1; nx, ny = 525 + 330, 440      # neck
        _over(D, b, oy + ny * (1 - sc), nx * (1 - sc), sc)
        _over(D, _head(hair, tone, hc, P), oy, 525)
        for k, v in (('face_', face), ('beard_', opt.get('Beard')), ('acc_', opt.get('Acc'))):
            if not v: continue
            im, a, ink = _raw(k + v); col = np.empty(im.shape[:2] + (3,), 'uint8'); col[:] = SKIN[tone] if k == 'face_' else C['white'] if k == 'acc_' else C['grey']; s = _solid((ink * 255).astype('uint8')) > 0
            if k == 'face_': col[cv2.erode(((im[..., 2] > 150) & (a > .5)).astype('uint8'), np.ones((3, 3))) > 0] = C['white']
            if k == 'beard_' and s.any(): col[s] = HAIR[hc] if 'Gray' not in hair else C['grey']; ink = np.where(s, 0, ink)
            _over(D, (col, a, ink), oy, 525)
        c, a, i = D
    ys, xs = np.where(a > .1); sl = np.s_[ys.min():ys.max()+1, xs.min():xs.max()+1]; c, a, i = c[sl], a[sl], np.clip(i[sl], 0, 1).astype('float32')
    if flip: c, a, i = c[:, ::-1], a[:, ::-1], i[:, ::-1]
    return dict(col=np.ascontiguousarray(c), a=np.ascontiguousarray(a), ink=np.ascontiguousarray(i))
