"""Page 2 of the battle PDF: Victory / Failed -> the two alliances -> reward table -> MVP, one sheet.

usage:  python3 result_page.py screens.json page2.png

screens.json (paths relative to it): "splash": "x.png"    first screen after the battle: result and both alliances with n/30
                                     "result": "x.png"    the VS panel with the five reward rows
                                     "mvp":    "x.png"    the MVP screen
The n/30 of each alliance is moved under its name in the VS panel. Measured on iPhone 1170 x 2532.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage


def load(base, f):
    im = Image.open(os.path.join(base, f)).convert('RGB')
    if im.size != (1170, 2532): raise SystemExit(f'{f}: {im.size[0]} x {im.size[1]}, run fit_screen.py on it first (SKILL.md, "Other phones")')
    return np.asarray(im).astype(float)


def fade(top, bot, n):
    w = np.linspace(0, 1, n)[:, None, None]; return np.concatenate([top[:-n], top[-n:] * (1 - w) + bot[:n] * w, bot[n:]])


def build(cfg, base, out, m0=560, m1=1660, centres=(273, 897)):
    S, R, M = (load(base, cfg[k]) for k in ('splash', 'result', 'mvp')); ins = 56; cut = 1024 - 622
    tall = M[m0 - 90:m0 - 60].max(2).max() > 110             # tall hero (spear, hat): more room under the table
    r = R[622:2090 + (70 if tall else 0)]; r = np.concatenate([r[:cut], np.repeat(R[1026:1027], ins, 0), r[cut:]])
    for (x0, x1), cx in zip(((60, 560), (620, 1110)), centres):          # "18/30" of each alliance
        reg = S[1430:1480, x0:x1]; a = np.clip((reg.mean(2) - 110) / 60, 0, 1); xs = np.where(a > .3)[1]
        if not len(xs): print('  !! players n/30 not found on the first screen'); continue
        a = a[:, xs.min() - 2:xs.max() + 3]; h, w = a.shape; y = cut + (ins - h) // 2 - 10; x = cx - w // 2; r[y:y + h, x:x + w] = r[y:y + h, x:x + w] * (1 - a[..., None]) + 225 * a[..., None]
    page = fade(S[330:1010], r, 70); H = len(page) - 110; page = fade(page, M[m0:m1], 110)
    # hero parts above the MVP band are pasted solid: fading them leaves half a spear
    y0 = m0 - 150; z = M[y0:m0 + 110]; k = ndimage.binary_closing(z.max(2) > 75, iterations=2); lab, n = ndimage.label(k); ids = np.unique(lab[-3:][lab[-3:] > 0])
    a = ndimage.gaussian_filter(ndimage.binary_fill_holes(np.isin(lab, ids)).astype(float), .8)[..., None]; t = H - (m0 - y0)
    page[t:t + len(z)] = page[t:t + len(z)] * (1 - a) + z * a
    Image.fromarray(page.clip(0, 255).astype(np.uint8)).save(out); print('page', page.shape[1], 'x', page.shape[0], out)


if __name__ == '__main__':
    build(json.load(open(sys.argv[1], encoding='utf-8')), os.path.dirname(os.path.abspath(sys.argv[1])), sys.argv[2])
