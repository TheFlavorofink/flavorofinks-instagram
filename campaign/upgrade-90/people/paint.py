"""Watercolour painter: turns flat colour + pen lines into a painted picture on white (placed on paper with 'multiply')."""
import functools, os
import cv2, numpy as np
cv2.setNumThreads(1)
INK = np.array((24, 34, 54), 'float32'); PROPS = os.environ.get('PROPS', '/tmp/work/hu/props')
W, H = 1500, 1300

@functools.lru_cache(None)
def noise(seed, *cells):
    """Soft random texture, 0..1, larger than any picture so it can be cropped."""
    r = np.random.default_rng(seed); o = np.zeros((1500, 1800), 'float32')
    for c, w in cells: o += w * cv2.resize(r.random((1500 // c + 3, 1800 // c + 3), 'float32'), (1800, 1500), interpolation=cv2.INTER_CUBIC if c > 3 else cv2.INTER_LINEAR)
    o -= o.min(); return o / o.max()
CLOUD = ((260, 1.), (110, .7), (46, .35)); GRAIN = ((3, 1.), (7, .8)); EDGE = ((90, 1.), (34, .5), (13, .16), (6, .07))

def pigment(col, a, seed, strong=1.):
    """Colour gets clouds, paper grain and a darker rim where the water stopped."""
    h, w = a.shape; r = np.random.default_rng(seed); y, x = int(r.integers(0, 1500 - h + 1)), int(r.integers(0, 1800 - w + 1)); cut = np.s_[y:y+h, x:x+w]
    s = 4; small = cv2.resize(col, (w // s, h // s), interpolation=cv2.INTER_AREA); sa = cv2.resize(a, (w // s, h // s), interpolation=cv2.INTER_AREA)
    e = np.abs(small.astype('float32') - cv2.GaussianBlur(small, (0, 0), 3).astype('float32')).max(2) / 60 + np.abs(sa - cv2.GaussianBlur(sa, (0, 0), 3)) * 1.6
    e = cv2.resize(cv2.GaussianBlur(np.minimum(e, 1), (0, 0), 1.2), (w, h))
    dens = (.52 + 1.0 * noise(1 + seed % 3, *CLOUD)[cut] + .26 * (noise(9, *GRAIN)[cut] - .5) + .5 * e) * strong
    lut = np.log(np.maximum(np.arange(256, dtype='float32'), 6) / 255)
    p = np.exp(lut[col] * dens[..., None]); return 1 - a[..., None] * (1 - p)        # transmission, 0..1

def wobble(col, a, seed, amp=5):
    h, w = a.shape; r = np.random.default_rng(seed); n1, n2 = noise(21, *EDGE)[:h, :w], noise(22, *EDGE)[200:200+h, :w] if h <= 1300 else noise(22, *EDGE)[:h, :w]
    X, Y = np.meshgrid(np.arange(w, dtype='float32'), np.arange(h, dtype='float32')); X += (n1 - .5) * amp * 4 + 3; Y += (n2 - .5) * amp * 4 - 2
    return cv2.remap(col, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), cv2.remap(a, X, Y, cv2.INTER_LINEAR)

def blob(cx, cy, rx, ry, seed, rough=.34, square=2.):
    """A loose wash with an uneven edge."""
    r = np.random.default_rng(seed); oy, ox = int(r.integers(0, 200)), int(r.integers(0, 300)); n = noise(30 + seed % 4, *EDGE)[oy:oy+H, ox:ox+W]
    X, Y = np.meshgrid((np.arange(W, dtype='float32') - cx) / rx, (np.arange(H, dtype='float32') - cy) / ry)
    d = (np.abs(X) ** square + np.abs(Y) ** square) ** (1 / square) + (n - .5) * rough * 2
    return np.clip((1 - d) * min(rx, ry) / 5, 0, 1)

COL = dict(blue=(112, 134, 160), navy=(48, 66, 96), deep=(34, 48, 74), blush=(233, 190, 182), rose=(216, 156, 150), gold=(208, 164, 84), sage=(146, 164, 134), sand=(232, 214, 184), sky=(176, 194, 212), cream=(247, 238, 220), brown=(150, 112, 86))

class Scene:
    def __init__(s, seed): s.T = np.ones((H, W, 3), 'float32'); s.I = np.zeros((H, W), 'float32'); s.seed = seed; s.k = 0
    def _next(s): s.k += 1; return s.seed * 31 + s.k * 7
    def wash(s, c, cx, cy, rx, ry, strong=.8, rough=.3, square=2.6):
        q = s._next(); a = blob(cx, cy, rx, ry, q, rough, square); col = np.empty((H, W, 3), 'uint8'); col[:] = COL[c] if isinstance(c, str) else c; s.T *= pigment(col, a, q, strong)
    def splat(s, c, cx, cy, n=9, spread=70):
        r = np.random.default_rng(s._next()); m = np.zeros((H, W), 'uint8')
        for _ in range(n): cv2.circle(m, (int(cx + r.normal(0, spread)), int(cy + r.normal(0, spread * .7))), int(r.choice((3, 4, 5, 7, 11))), 255, -1, cv2.LINE_AA)
        m = m[..., None] / 255.; s.T *= 1 - m * (1 - np.array(COL[c], 'float32') / 255)
    def put(s, f, x, base, h=None, w=None, solid=True, strong=.9, z=None):
        """Places a drawing: x = centre, base = bottom edge, h = height."""
        c, a, i = f['col'], f['a'], f['ink']; z = z or (h / a.shape[0] if h else w / a.shape[1]); m = cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC
        c, a, i = (cv2.resize(q, None, fx=z, fy=z, interpolation=m) for q in (c, a, i)); fh, fw = a.shape; x0, y0 = int(x - fw / 2), int(base - fh)
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + fw), min(H, y0 + fh)
        C, A, I = np.full((H, W, 3), 255, 'uint8'), np.zeros((H, W), 'float32'), np.zeros((H, W), 'float32'); sl, sr = np.s_[Y0:Y1, X0:X1], np.s_[Y0-y0:Y1-y0, X0-x0:X1-x0]
        C[sl], A[sl], I[sl] = c[sr], a[sr], np.clip(i[sr], 0, 1); q = s._next()
        C2, A2 = wobble(C, A, q); A2 = np.maximum(A2, A * .8); P = pigment(C2, np.clip(A2, 0, 1), q, strong); g = np.clip(A, 0, 1)[..., None]
        s.T = s.T * (1 - g) + g * P + (1 - g) * s.T * (P - 1) * .8; s.I = s.I * (1 - g[..., 0]) + I; return x0, y0, fw, fh
    def ground(s, y, x0=90, x1=1410):
        r = np.random.default_rng(s._next()); X = np.linspace(x0, x1, 60); Y = y + np.cumsum(r.normal(0, .8, 60)); a = np.zeros((H, W), 'uint8'); cv2.polylines(a, [np.stack([X, Y], 1).astype('int32')], False, 255, 5, cv2.LINE_AA); s.I = np.maximum(s.I, a / 255. * (s.T.min(2) > -1))
    def image(s, ink=True):
        t = np.clip(s.T, 0, 1); g = np.clip(s.I, 0, 1)[..., None] * (.9 + .1 * noise(9, *GRAIN)[:H, :W, None])
        return ((t * (1 - g) + g * INK / 255) * 255).astype('uint8') if ink is True else (((1 - g) + g * INK / 255) * 255).astype('uint8')

@functools.lru_cache(None)
def prop(name, flip=False):
    c, i = (cv2.imread(f'{PROPS}/{name}_{k}.png', cv2.IMREAD_UNCHANGED) for k in 'ci'); assert c is not None, name
    ia = i[..., 3].astype('float32') / 255; ink = ia * (1 - i[..., 2].astype('float32') / 255); al = np.maximum(ia, c[..., 3] / 255.).astype('float32')
    k = c[..., 3] > 200; _, lab = cv2.distanceTransformWithLabels((~k).astype('uint8'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.where(k); idx = np.zeros(lab.max() + 1, 'int64')
    if len(ys): idx[lab[ys, xs]] = np.arange(len(ys)); j = idx[lab]; col = c[ys[j], xs[j], 2::-1]
    else: col = np.full(c.shape[:2] + (3,), 255, 'uint8')
    near = cv2.dilate(k.astype('uint8'), np.ones((13, 13), 'uint8')) > 0; al2 = np.where(near, al, 0)     # loose lines (steam, stems) stay unpainted
    ys, xs = np.where(al > .1); s = np.s_[ys.min():ys.max()+1, xs.min():xs.max()+1]; col, al2, ink = np.ascontiguousarray(col[s]), al2[s].astype('float32'), ink[s]
    if flip: col, al2, ink = np.ascontiguousarray(col[:, ::-1]), np.ascontiguousarray(al2[:, ::-1]), np.ascontiguousarray(ink[:, ::-1])
    return dict(col=col, a=al2, ink=ink)
