"""Paper, brush dabs and washes used behind the words."""
import os
import cv2, numpy as np
import paint
from paint import blob, pigment, noise, COL
OUT = os.environ.get('ASSETS', '/tmp/work/hu/assets')
def save(n, a, q=93): cv2.imwrite(f'{OUT}/{n}', a[..., ::-1], [1, q])
def paper(h, w=1080):
    r = np.random.default_rng(4); g = cv2.GaussianBlur(r.random((h, w), 'float32'), (0, 0), 1.6); g = cv2.resize(g, (w, h)); e = (g - np.roll(g, 2, 0)) * 9
    big = cv2.resize(noise(1, *paint.CLOUD), (w, h)); return np.clip(np.array((248, 243, 231), 'float32') + e[..., None] * 6 + (big[..., None] - .5) * 7, 0, 255).astype('uint8')
def wash(c, w, h, seed, strong=.9, rough=.12, square=5):
    a = blob(750, 650, w / 2 * .93, h / 2 * .86, seed, rough * 300 / max(120, min(w, h)) * .55 + .03, square); col = np.empty(a.shape + (3,), 'uint8'); col[:] = COL[c]
    y, x = int(650 - h / 2), int(750 - w / 2); return (pigment(col, a, seed, strong)[y:y+h, x:x+w] * 255).astype('uint8')
def streak(c, w, h, seed):
    """A dry brush stroke."""
    r = np.random.default_rng(seed); rows = cv2.resize(r.random((h // 3 + 2, 14), 'float32'), (w, h), interpolation=cv2.INTER_LINEAR); X = np.linspace(0, 1, w)[None]; Y = np.linspace(-1, 1, h)[:, None]
    m = np.clip((np.minimum(X, 1 - X) * 16 - rows * 1.3) * 3, 0, 1) * np.clip((1 - np.abs(Y + .12 * np.sin(X * 5)) - rows * .35) * 7, 0, 1) * np.clip((rows - .1) * 4, .35, 1); m = cv2.GaussianBlur(m.astype('float32'), (0, 0), .8)[..., None]
    return ((1 - m * (1 - np.array(COL[c], 'float32') / 255)) * 255).astype('uint8')
def full(c, h, w=1080):
    col = np.empty((h, w, 3), 'uint8'); col[:] = COL[c]; a = np.ones((h, w), 'float32'); k = cv2.resize(pigment(np.ascontiguousarray(col[:1300]), a[:1300], 3, .95), (w, h)); return (k * 255).astype('uint8')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for h in (1350, 1920): save(f'paper{h}.jpg', paper(h)); save(f'navy{h}.jpg', full('deep', h))
    for i, c in enumerate(('blush', 'gold', 'blue', 'sage', 'navy', 'sand')):
        save(f'dab_{c}.jpg', streak(c, 190, 92, i + 1)); save(f'line_{c}.jpg', streak(c, 620, 26, i + 9)); save(f'box_{c}.jpg', wash(c, 960, 230, i + 3)); save(f'half_{c}.jpg', wash(c, 1080, 600, i + 5))
