"""Page 2 of the battle PDF: Best Legion -> MVP -> Point Details -> Merit Squad -> Merit Alliance, one long sheet.

usage:  python3 result_page.py screens.json page2.png        (run merit_lists.py first, in the same folder)

screens.json also needs:
  "best": "x.png", "mvp": "x.png",
  "points": ["p1.png", "p2.png", ...]   Point Details from top to bottom; each alliance's table must be whole
                                        and open in at least one of them (rows in the game's order)
Left out: rewards panels, the pinned bar with your own row, the Rewards button. Measured on iPhone 1170 x 2532.
"""
import json, sys
import numpy as np
from PIL import Image
from merit_lists import load

BLOCK = 808                                # height of one alliance: header card + open table


def bridge(tail, head):
    t = np.linspace(0, 1, len(tail))[:, None, None]; t = t * t * (3 - 2 * t)
    return (tail * (1 - t) + head * t).astype(np.uint8)


def sides(block, strip, x1=28, x2=1142):    # stretch the blurred background at both sides
    H = len(block); b = block.copy()
    for a, z in ((0, x1), (x2, 1170)):
        b[:, a:z] = np.asarray(Image.fromarray(strip[:, a:z]).resize((z - a, H), Image.BILINEAR))
    return b


def point_blocks(caps, names):
    """Whole, open alliance tables: header card with a saturated right end + table under it."""
    out = []; bg = caps[0][525, 600].astype(int)
    for a, nm in zip(caps, names):
        s = a[:, 1080:1094].astype(int).mean(1); sat = (s.max(1) - s.min(1)) > 40; y = 512
        while y < 2100:
            if not sat[y]: y += 1; continue
            e = y
            while e < 2100 and sat[e:e + 6].any(): e += 1
            top = y
            while top > 511 and np.abs(a[top, 600].astype(int) - bg).max() > 3: top -= 1
            top += 1
            # whole and open: the next coloured card does not start before the table ends
            if 215 <= e - top <= 245 and top >= 513 and top + BLOCK <= 2076 and not sat[e + 8:top + BLOCK - 8].any():
                bl = a[top:top + BLOCK]
                if not any(np.abs(bl[20:210, 420:760].astype(int) - o[20:210, 420:760]).mean() < 4 for o in out): out.append(bl); print(f'  {nm}: table at row {top}')
            y = e + 1
    if len(out) != 3: raise SystemExit(f'{len(out)} whole tables found in Point Details, 3 needed: every alliance must be open and complete in one screenshot')
    return out


def round_corners(mv, bg, x0=54, x1=1116, R=34):
    H = len(mv); yy, xx = np.mgrid[0:R, 0:R]
    lo = (xx + .5 - R) ** 2 + (yy + .5) ** 2 > R * R; ro = (xx + .5) ** 2 + (yy + .5) ** 2 > R * R
    mv[H - R:, x0:x0 + R][lo] = bg[:, x0:x0 + R][lo]; mv[H - R:, x1 - R:x1][ro] = bg[:, x1 - R:x1][ro]
    return mv


def build(cfg, out):
    L = lambda n: load(cfg, n)
    best, mvp = L(cfg['best']), L(cfg['mvp']); pts = [L(p) for p in cfg['points']]
    lists = [np.asarray(Image.open(f'list_{n}.png').convert('RGB')) for n in ('squad', 'alliance')]
    tail = mvp[2165:2295]; join = lambda cap, y: bridge(tail, cap[y - 130:y])
    mv = round_corners(mvp[240:1414].copy(), mvp[2175:2209])       # top 3 only: your own pinned row is cut
    a = pts[0]; gap = np.repeat(a[525:526], 16, 0); bl = point_blocks(pts, cfg['points']); first = 541
    pd = np.concatenate([a[290:first], bl[0], gap, bl[1], gap, bl[2], pts[-1][2063:2102]], 0); pd = sides(pd, a[160:290])
    parts = [best[100:1426], join(mvp, 240), mv, join(a, 290), pd]
    for lst, key in zip(lists, ('squad', 'alliance')):
        f, z = L(cfg[key][0][0]), L(cfg[key][-1][0])
        dlg = sides(np.concatenate([f[290:834], lst, z[1784:1800], z[2008:2050]], 0), f[160:290])
        parts += [join(f, 290), dlg]
    page = np.concatenate(parts, 0); Image.fromarray(page).save(out); print('page', page.shape[1], 'x', page.shape[0], out)


if __name__ == '__main__':
    build(json.load(open(sys.argv[1])), sys.argv[2])
