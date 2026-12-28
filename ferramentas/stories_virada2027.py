"""Adapta artes prontas ao formato 1080x1920 estendendo o fundo (a arte não é alterada)."""
import sys
import numpy as np
from PIL import Image
W, H, F = 1080, 1920, 70
def blur1d(r, s):
    k = np.exp(-.5 * (np.arange(-3*s, 3*s+1) / s) ** 2); k /= k.sum()
    p = np.pad(r, ((3*s, 3*s), (0, 0)), mode='reflect' if 3*s < len(r) else 'symmetric')
    return np.stack([np.convolve(p[:, c], k, 'valid') for c in range(3)], 1)
def field(a, rows, n):
    """n linhas a partir da borda: desfoque horizontal cresce com a distancia ate virar cor uniforme."""
    r = a[rows].mean(axis=0)
    lv = [blur1d(r, s) for s in (30, 60, 110, 180, 280)] + [np.repeat(r.mean(0, keepdims=True), W, 0)]
    d = np.clip(np.arange(n) / 420, 0, 1); d = d * d * (3 - 2 * d) * (len(lv) - 1)
    i = np.minimum(d.astype(int), len(lv) - 2); f = (d - i)[:, None, None]
    lv = np.stack(lv)
    return lv[i] * (1 - f) + lv[i + 1] * f
def make(src, dst):
    im = Image.open(src).convert('RGB')
    h = round(im.height * W / im.width)
    a = np.asarray(im.resize((W, h), Image.LANCZOS), float)
    y = (H - h) // 2
    bg = np.empty((H, W, 3)); bg[y:y+h] = a
    n = y + F
    r = np.linspace(0, 1, F); r = (r*r*(3-2*r))[:, None, None]
    t = field(a, slice(0, 12), n)[::-1]
    bg[:y] = t[:y]; bg[y:n] = a[:F] * r + t[y:] * (1 - r)
    m = H - y - h
    b = field(a, slice(-12, None), m + F)
    bg[y+h:] = b[F:]; bg[y+h-F:y+h] = a[-F:] * r[::-1] + b[:F] * (1 - r[::-1])
    bg += np.random.default_rng(1).normal(0, .8, (H, W, 1))
    Image.fromarray(bg.clip(0, 255).astype('uint8')).save(dst, quality=94, subsampling=0)
if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2])
