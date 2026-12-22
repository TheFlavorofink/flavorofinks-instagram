"""Prepares the CC0 museum artwork used on each day: trims borders and, for flower plates, whitens the paper."""
import json, os, sys
import numpy as np
from PIL import Image
SRC = os.environ.get('ART_SRC', '/tmp/art')
OUT = os.environ.get('ART_OUT', '/tmp/work/prep')

def prep(a):
    out = f"{OUT}/{a['key']}.jpg"
    if os.path.exists(out) and not a.get('redo'): return out
    im = Image.open(f"{SRC}/{a['id']}.jpg").convert('RGB')
    w, h = im.size
    l, t, r, b = a.get('trim', [3, 3, 3, 3])
    im = im.crop((int(w*l/100), int(h*t/100), int(w*(100-r)/100), int(h*(100-b)/100)))
    if a['kind'] == 'plate':
        x = np.asarray(im)
        small = np.asarray(im.resize((60, 60)))
        edge = np.concatenate([small[:4].reshape(-1, 3), small[-4:].reshape(-1, 3), small[:, :4].reshape(-1, 3), small[:, -4:].reshape(-1, 3)])
        paper = np.median(edge, 0) - 12
        lut = [np.clip(np.arange(256) * 255.0 / p, 0, 255).astype('uint8') for p in paper]
        im = Image.fromarray(np.stack([lut[c][x[..., c]] for c in range(3)], -1))
        g = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * .05), 0, 1)   # soft edge so no box shows
        m = Image.fromarray((np.outer(g(200), g(200)) * 255).astype('uint8')).resize(im.size, Image.BILINEAR)
        im = Image.composite(im, Image.new('RGB', im.size, 'white'), m)
    im.thumbnail((2400, 2400))
    im.save(out, quality=93)
    return out
