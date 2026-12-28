"""Merit Squad / Merit Alliance screenshots -> one long list each, no repeated or missing cards.

usage:  python3 merit_lists.py screens.json        (writes list_squad.png and list_alliance.png + *_check.png)

screens.json (one per legion):
  "dir": folder of the screenshots (optional),
  "squad":    [["a.png", 1], ["b.png", 5], ...]     screenshot, rank of its FIRST WHOLE card (read it by eye)
  "alliance": [["k.png", 1], ...]
The first screenshot of each list must be scrolled to the very top (rank 1).

Why the ranks: cards look alike every ~219 px, so matching by similarity alone can jump a whole card and
repeat or lose a strip. The offset comes from the ranks and the card pitch; similarity only refines it +-3 px.
Measured on iPhone 1170 x 2532.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw

VY0, VY1 = 834, 1784                       # visible part of the list
GAP = np.array([255, 248, 243])            # colour between cards
PITCH = 219.4


def load(cfg, name):
    im = Image.open(os.path.join(cfg.get('dir', ''), name)).convert('RGB')
    if im.size != (1170, 2532):
        raise SystemExit(f'{name}: {im.size[0]} x {im.size[1]}. run fit_screen.py on it first (SKILL.md, "Other phones")')
    return np.array(im)


def gaps(v): return (np.abs(v[:, 445:1050].astype(int) - GAP).max(2) <= 5).all(1)


def tops(v):
    p = gaps(v); return [y for y in range(1, len(p)) if p[y - 1] and not p[y]]


def stitch(cfg, items):
    v = [load(cfg, f)[VY0:VY1] for f, _ in items]; first = [r for _, r in items]; H = len(v[0])
    if first[0] != 1: raise SystemExit('the first screenshot must show rank 1')
    top = [-2] + [tops(x)[0] for x in v[1:]]; out = v[0]
    for i in range(1, len(v)):
        a, b = v[i - 1], v[i]
        d = d0 = round(top[i - 1] + PITCH * (first[i] - first[i - 1]) - top[i]); df = None
        if d0 <= 0: raise SystemExit(f'{items[i][0]}: it does not go further down than the one before (check its first rank)')
        if H - d0 >= 12:
            df, d = min((float(np.abs(a[x:, 445:1130].astype(int) - b[:H - x, 445:1130]).mean()), x)
                        for x in range(d0 - 3, min(d0 + 4, H - 8)))
        ov = H - d
        if ov > 0:                          # cut in a gap between cards when there is one
            ga = gaps(a)[d:] & gaps(b)[:ov]; ga = np.convolve(ga, np.ones(7), 'same') >= 6.5     # inside the gap, not at its edge
            sc = np.abs(a[d:, 60:1110].astype(int) - b[:ov, 60:1110]).mean((1, 2)) + np.where(ga, 0, 12) + np.abs(np.arange(ov) - ov // 2) * .005
            c = int(np.argmin(sc)); out = np.concatenate([out[:len(out) - (ov - c)], b[c:]], 0)
        else:
            if -ov > 25: raise SystemExit(f'cards missing between {items[i-1][0]} and {items[i][0]}: ask for one more screenshot')
            out = np.concatenate([out, np.repeat(a[-1:], -ov, 0), b], 0)
        print(f'  {items[i][0]}: offset {d}, overlap {ov}, difference {df and round(df, 2)}' + ('   <-- CHECK THIS JOIN' if df and df > 4 else ''))
    return out


def unhighlight(lst):
    """The game shows your own card in green: recolour it like the others (nobody stands out)."""
    r, g, b = (lst[:, :, k].astype(int) for k in range(3))
    green = (g - r > 12) & (g > 200); rows = np.where(green[:, 100:1050].sum(1) > 300)[0]
    if len(rows) == 0: return lst
    y0, y1 = rows.min(), rows.max()
    sgn = 1 if y1 + 420 < len(lst) else -1   # reference card: the one below, or above when yours is the last
    best = sgn * min(range(217, 224), key=lambda p: np.abs(lst[y1 + 12:y1 + 190, 1055:1085].astype(int) - lst[y1 + 12 + p:y1 + 190 + p, 1055:1085].astype(int)).mean() if sgn > 0 else abs(p - 219))
    out = lst.copy(); loose = (g - r > 4) & (g > 150); loose[:, :60] = False; loose[:, 1100:] = False
    edge = np.zeros_like(loose); edge[:, :115] = True; edge[:, 1055:] = True
    band = np.zeros(loose.shape[0], bool); band[:y0 + 8] = True; band[y1 - 12:] = True
    loose &= edge | band[:, None]
    for y in range(max(0, y0 - 10), min(len(lst), y1 + 10)):
        m = green[y] | loose[y]
        if not m.any(): continue
        col = np.median(lst[y + best, 1055:1085].astype(int), axis=0); out[y, m] = col.astype(np.uint8)
        t = (g[y] - r[y] > 3) & (g[y] < 225) & ~m; t[:60] = False; t[1100:] = False; t[255:430] = False
        if t.any():                          # green letters and icons -> the normal dark brown
            k = np.clip((col[1] - g[y][t]) / (col[1] - 120.0), 0, 1)[:, None]
            out[y, t] = (col + (np.array([85, 59, 53.0]) - col) * k).astype(np.uint8)
    return out


def card_tops(lst):
    t = [0]
    for y in tops(lst):
        if y - t[-1] > 100: t.append(y)
    return t


def check_sheet(lst, out, per=20):
    t = card_tops(lst); im = Image.fromarray(lst); cols = -(-len(t) // per)
    s = Image.new('RGB', (cols * 580, per * 108), 'white'); d = ImageDraw.Draw(s)
    for i, y in enumerate(t):
        x, yy = (i // per) * 580, (i % per) * 108
        s.paste(im.crop((40, max(0, y - 4), 1130, y + 208)).resize((545, 106)), (x + 30, yy)); d.text((x + 4, yy + 45), str(i + 1), fill=(200, 0, 0))
    s.save(out); return len(t)


if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1]))
    for name in ('squad', 'alliance'):
        if not cfg.get(name): continue
        print(name); lst = unhighlight(stitch(cfg, cfg[name])); Image.fromarray(lst).save(f'list_{name}.png')
        n = check_sheet(lst, f'list_{name}_check.png'); sp = sorted(set(np.diff(card_tops(lst)[1:]).tolist()))
        print(f'  {n} cards, spacing {sp}' + ('' if all(215 <= x <= 223 for x in sp) else '   <-- WRONG SPACING, check the first ranks'))
        print(f'  look at list_{name}_check.png: the red number must be the rank of each card')
