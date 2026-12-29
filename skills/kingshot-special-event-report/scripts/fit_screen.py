"""Screenshots of any phone -> the size the other scripts measure on (1170 x 2532).

usage:  python3 fit_screen.py outdir shot1.png shot2.png ... [--screen NAME] [--at SEEN:BASE] [--profiles FILE]

The game draws everything in proportion to the WIDTH of the screen, so every screenshot is first scaled to 1170 px wide.
What changes from phone to phone is how high each part is (notch, longer screens). That is solved in one of two ways:
  automatic     when ../data/screens.npz exists, each screenshot is compared with the fixed parts of the known screens:
                it finds which screen it is and how many rows it is moved. --screen forces the screen.
  --at 860:834  by hand, for one kind of screen: a line seen at row 860 of the scaled screenshot must go to row 834
                (the rows of reference are in SKILL.md, "Other phones"). Give only screenshots of that kind of screen.
Writes outdir/<same name>.png and outdir/check.png: every screenshot with a ruler, to look at before going on.

A longer phone shows a few more rows of a list than the scripts read: overlap the screenshots by a whole card.
On a shorter phone (16:9) the bottom bar can cover the end of a list: it is said here, look at it.
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw

W, H = 1170, 2532
COLS = np.linspace(24, 1146, 34).round().astype(int)          # colours are compared on these columns only
HERE = os.path.dirname(os.path.abspath(__file__))


def scaled(path):
    im = Image.open(path).convert('RGB')
    if im.width >= im.height: raise SystemExit(f'{path}: portrait screenshots only')
    return im if im.width == W else im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)


def sample(im):                                                # colour of every row at each column, 9 px wide
    a = np.asarray(im).astype(np.float32); return np.stack([a[:, x - 4:x + 5].mean(1) for x in COLS], 1)


def match(s, ref, use, reach=260):
    """(difference, rows moved): difference 0 = same fixed parts, 1 = nothing in common"""
    rows = np.flatnonzero(use.any(1))[::2]; best = (9., 0)
    def cost(d):
        y = rows[(rows + d >= 0) & (rows + d < len(s))]
        if len(y) < .8 * len(rows): return 9.
        m = use[y]; return float(np.minimum(np.abs(s[y + d] - ref[y]).mean(2), 40)[m].mean() / 40)
    best = min((cost(d), abs(d), d) for d in range(-reach, reach + 1, 3)); d0 = best[2]
    best = min((cost(d), abs(d), d) for d in range(d0 - 3, d0 + 4)); return best[0], best[2]


def place(im, d):
    """row d + y of the scaled screenshot -> row y; missing rows repeat the edge"""
    a = np.asarray(im); return Image.fromarray(a[np.clip(np.arange(H) + d, 0, len(a) - 1)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('outdir'); ap.add_argument('shots', nargs='+'); ap.add_argument('--screen'); ap.add_argument('--at')
    ap.add_argument('--profiles', default=os.path.join(HERE, '..', 'data', 'screens.npz')); a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True)
    P = {}
    if not a.at:
        if os.path.exists(a.profiles):
            z = np.load(a.profiles); P = {n[:-4]: (z[n].astype(np.float32), z[n[:-4] + '.use']) for n in z.files if n.endswith('.ref')}
            if a.screen: P = {a.screen: P[a.screen]}
        else: print('no data/screens.npz in this event: only scaled. Look at check.png and use --at if the rows are not in their place')
    sheet = []
    for f in a.shots:
        native = Image.open(f).size; im = scaled(f); d = 0; note = ''
        if a.at: seen, base = map(int, a.at.split(':')); d = seen - base
        elif native == (W, H): note = ' (already the right size)'
        elif P:
            s = sample(im); r = sorted((*match(s, *P[n]), n) for n in P); c, d, n = r[0]; sure = c < .3 if len(r) == 1 else c < .5 and r[1][0] - c > .15
            note = f' screen: {n}, difference {c:.2f}' + ('' if sure else '   <-- NOT SURE: look at it, or use --at')
        if im.height - d < H - 6: note += f'   <-- {H - im.height + d} rows short at the bottom: look at the end of the list'
        o = place(im, d); name = os.path.splitext(os.path.basename(f))[0] + '.png'; o.save(os.path.join(a.outdir, name))
        print(f'{name}: {native[0]} x {native[1]} -> scaled to {im.height} high, moved {-d:+d} rows{note}')
        t = o.resize((390, 844)); r = ImageDraw.Draw(t)
        for y in range(0, H, 100): r.line((0, y // 3, 14 if y % 500 else 390, y // 3), fill=(255, 0, 255)); r.text((16, y // 3 - 5), str(y), fill=(255, 0, 255))
        sheet.append(t)
    n = min(6, len(sheet)); S = Image.new('RGB', (n * 396, -(-len(sheet) // n) * 850), 'white')
    for i, t in enumerate(sheet): S.paste(t, (i % n * 396, i // n * 850))
    S.save(os.path.join(a.outdir, 'check.png')); print('look at', os.path.join(a.outdir, 'check.png'))


if __name__ == '__main__': main()
