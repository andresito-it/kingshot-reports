"""cards.py - finds the ranking cards of one screenshot (1170 x 2532) and measures the look of the event.

usage:  python3 cards.py <folder of screenshots>      prints the panel colour, the end of the list and every card

Every special event has its own colours. The panel is seen at the right of the cards (column x = 1135), so its colour and
the row where the user's own bar covers the list are measured on each set of screenshots: nothing to configure.
"""
import glob, os, sys
import numpy as np
from PIL import Image

W, H = 1170, 2532
TOPS = {'stage': 878, 'total': 636, 'side': 740}      # first row of the list: Stage tab, Total tab, side rankings


def shots(folder):
    fs = sorted(f for f in glob.glob(os.path.abspath(folder) + '/*') if f.lower().endswith(('.png', '.jpg', '.jpeg')) and os.path.basename(f)[0] != '_' and os.path.basename(f) != 'check.png')
    for f in fs:
        if Image.open(f).size != (W, H): raise SystemExit(f'{f} is {Image.open(f).size}, not {W} x {H}: run fit_screen.py first (SKILL.md, "Other phones")')
    return fs


def measure(files):
    """(panel colour, last row of the list, height of a whole card)"""
    cols = np.concatenate([np.asarray(Image.open(f).convert('RGB'))[1000:2100, 1135] for f in files[:6]])
    v, n = np.unique(cols, axis=0, return_counts=True); bg = v[n.argmax()].astype(int); ends = []
    for f in files:
        c = np.asarray(Image.open(f).convert('RGB'))[:, 1135].astype(int); ok = np.abs(c - bg).max(1) <= 6
        y = 1900
        while y < H and ok[y:y + 3].any(): y += 1
        ends.append(y)
    bottom = int(np.median(ends)) - 10          # the white edge of the own bar is round: 10 rows higher in the middle
    hs = [h for f in files for s, h in runs(f, bg, 640, bottom) if s > 900 and s + h < bottom - 12 and 185 <= h <= 215]
    return tuple(int(x) for x in bg), bottom, (int(np.percentile(hs, 10)) - 1 if hs else 200)


def runs(path, bg, top, bottom, x=1100, tol=3):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int); isbg = np.abs(a[:, x] - np.array(bg)).max(1) <= tol; out = []; y = top
    while y < bottom:
        if not isbg[y]:
            s = y
            while y < bottom and not isbg[y]: y += 1
            if y - s > 40: out.append((s, y - s))
        y += 1
    return out


if __name__ == '__main__':
    fs = shots(sys.argv[1]); bg, bottom, h = measure(fs); print('panel', bg, '| list ends at', bottom, '| whole card', h)
    for f in fs: print(os.path.basename(f), runs(f, bg, 640, bottom))
