#!/usr/bin/env python3
"""ranking_page.py - Contribution Ranking screenshots -> one clean image for the 3rd page of the PDF.

    python3 ranking_page.py shot1.png shot2.png [shot3.png ...] --out CR_S8.png [--keep-own-row]

Any number of screenshots (1170x2532) of the same ranking, in any order. The script
  - puts them in scroll order and joins them without visible cuts; a row that was being pressed in one
    screenshot, or a notification drawn over the list, is taken from any other screenshot that shows the
    same rows clean (two different rows pressed in two screenshots are both fixed). If no other screenshot
    shows them clean, the image is still saved but the script ends with "! NOT CLEAN" and exit code 3,
  - removes the black bar, the back arrow, the "!" button and the sticky own-row footer, centres the title
    and closes the panel,
  - repaints the user's own row (green in the game) like any other row, unless --keep-own-row.
Check the result: ranks in order with no gaps or repeats (the script prints what it did).
"""
import sys, argparse, itertools
import numpy as np
from PIL import Image

T, BT = 360, 2215            # list area of a screenshot (rows)
CREAM = np.array([252, 241, 230]); BOXC = np.array([240, 218, 199]); INK = np.array([96, 72, 64.])
PITCH = 220                  # distance between two rows of the ranking
PANEL = np.array([222, 203, 183])   # the panel behind the rows


def shift(A, B, lo=40):
    """B is scrolled d rows further than A: B[y] == A[y+d]. Returns (error, d)."""
    Ai, Bi = A.astype(int), B.astype(int)
    return min((np.abs(Bi[T:BT - d:2, 40:1130:3] - Ai[T + d:BT:2, 40:1130:3]).mean(), d) for d in range(lo, BT - T - 100))


def order(ims):
    """Scroll order: the chain of screenshots whose consecutive overlaps match best."""
    if len(ims) == 1: return [0], []
    n = len(ims); S = {(i, j): shift(ims[i], ims[j]) for i in range(n) for j in range(n) if i != j}
    best = None
    for perm in itertools.permutations(range(n)):
        e = sum(S[a, b][0] for a, b in zip(perm, perm[1:]))
        if best is None or e < best[0]: best = (e, perm)
    perm = best[1]
    return list(perm), [S[a, b] for a, b in zip(perm, perm[1:])]


def seam(A, B, d, lo):
    """Row of A where to cut (B continues from there): a plain row where both screenshots agree."""
    Ai, Bi = A.astype(int), B.astype(int)
    ys = np.arange(max(T + d + 4, lo), BT)
    best = None
    for y in ys:
        df = np.abs(Ai[y, 40:1130] - Bi[y - d, 40:1130]).mean()
        s = df * 3 + Ai[y, 40:1130].std(axis=0).mean()
        if best is None or s < best[0]: best = (s, y)
    return int(best[1])


def runs(mask, least):
    out = []; st = None
    for k, b in enumerate(np.append(mask, False)):
        if b and st is None: st = k
        if not b and st is not None:
            if k - st >= least: out.append((st, k - 1))
            st = None
    return out


UNRESOLVED = []


def stitch(ims):
    """Joins the screenshots on one canvas. Every screenshot keeps its place on it (canvas row = its row + off),
    so a part that is wrong in one screenshot (a row that was being pressed, a notification drawn over the
    list) can be taken from any other screenshot that shows the same rows."""
    perm, sh = order(ims); ims = [ims[i] for i in perm]; n = len(ims)
    off = [0]
    for e, d in sh: off.append(off[-1] + d)
    B = ims[-1]; Bi = B.astype(int)
    end = next(yy for yy in range(2216, 2300) if Bi[yy, 600].min() >= 245) - 2    # top of the sticky own-row footer
    lim = [BT] * (n - 1) + [end]                                                  # last usable row of each screenshot
    H = end + off[-1]; canvas = np.zeros((H, 1170, 3), np.uint8); src = np.full(H, -1)
    start = 0
    for i, (e, d) in enumerate(sh):
        y = seam(ims[i], ims[i + 1], d, start - off[i] + 20)
        print(f'  screenshots {perm[i]+1} -> {perm[i+1]+1}: shift {d}, match error {e:.2f}' + ('  (! poor match: check the join)' if e > 8 else ''))
        canvas[start:y + off[i]] = ims[i][start - off[i]:y]; src[start:y + off[i]] = i; start = y + off[i]
    canvas[start:H] = B[start - off[-1]:end]; src[start:H] = n - 1
    # --- parts that are wrong in one screenshot
    bad = []                                                                     # (screenshot, canvas row from, to, what)
    for i, im in enumerate(ims):                                                 # 1) something drawn over the list: the side
        I = im.astype(int)                                                       #    margins of the panel are not plain
        m = (np.abs(I[T:lim[i], 30:46] - PANEL).max(axis=(1, 2)) > 4) & (np.abs(I[T:lim[i], 1126:1146] - PANEL).max(axis=(1, 2)) > 4)
        for a, b in runs(m, 25): bad.append((i, T + a + off[i] - 14, T + b + off[i] + 14, 'a notification over the list'))
    for i in range(n):                                                           # 2) a row pressed in one screenshot: it is
        for j in range(i + 1, n):                                                #    darker than in the other one
            c0, c1 = max(T + off[i], T + off[j]) + 2, min(lim[i] + off[i], lim[j] + off[j]) - 2
            if c1 - c0 < 80: continue
            Pi = ims[i][c0 - off[i]:c1 - off[i], 430:1120].astype(int); Pj = ims[j][c0 - off[j]:c1 - off[j], 430:1120].astype(int)   # not the avatars: they are animated
            for a, b in runs(np.abs(Pi - Pj).mean(axis=(1, 2)) > 6, 60):
                if any(k in (i, j) and x0 <= c0 + b and x1 >= c0 + a for k, x0, x1, w in bad if w.startswith('a notif')): continue
                dark = i if Pi[a:b + 1].mean() < Pj[a:b + 1].mean() else j
                bad.append((dark, c0 + a - 6, c0 + b + 6, 'a pressed row'))
    for i, c0, c1, what in bad:
        c0, c1 = max(c0, 0), min(c1, H)
        if not (src[c0:c1] == i).any(): continue
        ok = [j for j in range(n) if j != i and T + off[j] <= c0 and c1 <= lim[j] + off[j]
              and not any(k == j and x0 < c1 and x1 > c0 for k, x0, x1, w in bad)]
        if ok:
            j = ok[0]; canvas[c0:c1] = ims[j][c0 - off[j]:c1 - off[j]]; src[c0:c1] = j
            print(f'  {what} in screenshot {perm[i]+1} (rows {c0 - off[i]}-{c1 - off[i]}): taken from screenshot {perm[j]+1} instead')
        else:
            UNRESOLVED.append(f'{what} in screenshot {perm[i]+1} (its rows {c0 - off[i]}-{c1 - off[i]}) and no other screenshot shows those rows clean')
            print('  ! ' + UNRESOLVED[-1])
    # the screen background behind the panel is a top-to-bottom gradient that does not scroll: on the canvas it
    # would show a step at every join, so the two side strips get one smooth gradient over the whole list
    G = B[:, 8].astype(np.float32)
    for c in range(T, H):
        y = c - off[src[c]]; g_old = ims[src[c]][y, 8].astype(np.float32)
        g_new = G[int(round(T + (c - T) * (end - 1 - T) / max(H - 1 - T, 1)))]
        for sl in (slice(0, 26), slice(1144, 1170)):
            px = canvas[c, sl].astype(np.float32)
            w = np.clip(1 - np.abs(px - g_old).max(1) / 60, 0, 1)[:, None]
            canvas[c, sl] = np.clip(px + (g_new - g_old) * w, 0, 255).astype(np.uint8)
    body = canvas
    row = B[end - 1].copy(); pb = np.abs(Bi[end - 1] - [222, 203, 183]).max(1) < 4; xs = np.where(pb)[0]
    row[xs.min():xs.max() + 1] = [222, 203, 183]
    R = np.vstack([body, np.repeat(row[None], 16, 0), np.repeat(B[2455:2456], 26, 0)])
    # title bar: remove the back arrow and "!" and centre the title
    top, BE = 100, 228; med = np.median(R[top:BE, 700:760], axis=1)
    nb = np.abs(R[top:BE].astype(int) - med[:, None, :]).max(2) > 30; nb[:, :150] = False; nb[:, 1060:] = False
    xs = np.where(nb.any(0))[0]; t0, t1 = xs.min(), xs.max() + 1; rows = np.where(nb[:, t0:t1].any(1))[0]
    title = R[top + rows.min() - 3:top + rows.max() + 4, t0 - 3:t1 + 3].copy()
    R[top:BE] = med[:, None, :].astype(np.uint8)
    x0 = (1170 - title.shape[1]) // 2; R[top + rows.min() - 3:top + rows.max() + 4, x0:x0 + title.shape[1]] = title
    return R[top - 2:]


def own_row(R):
    """Repaint the green own row with the colours of a normal row. Returns True when a row was changed."""
    A = R.astype(np.float32)
    sat = A[..., 1] - (A[..., 0] + A[..., 2]) / 2
    G = (A[..., 1] - A[..., 0] > 15) & (A[..., 1] - A[..., 2] > 15)
    rows = np.where(G[:, 420:1100].mean(1) > 0.6)[0]
    if len(rows) < 100: return False
    y0 = rows.min() - 14; y1 = min(rows.max() + 26, rows.min() + PITCH - 6)   # the card with its border and shadow, never
    best = None                                                    # as far as the next card (the row above, used as model, would bring its own green edge)
    for k in (1, -1, 2, -2, 3, -3, 4, -4):                         # a normal (cream) row = model, as near as possible
        ty = y0 + k * PITCH
        if ty < 240 or ty + (y1 - y0) > len(A) - 40: continue
        mid = A[ty + (y1 - y0) // 2, 1085:1105].mean(0)
        if np.abs(mid - CREAM).max() >= 10: continue
        glow = np.abs(A[ty + 50:ty + 170, 205:211] - np.median(A[ty + 50:ty + 170, 1080:1104], axis=1)[:, None]).max()   # a frame that shines over the rank box
        if best is None or (glow < 12 and best[0] >= 12): best = (glow, ty)
    if best: ty = best[1]
    else:
        print('  ! own row: no normal row next to it to copy the colours from; left as it is'); return False
    seg = A[y0:y1].copy(); tpl = A[ty:ty + (y1 - y0)].copy(); out = tpl.copy(); h = y1 - y0
    ssat = sat[y0:y1]; yy, xx = np.mgrid[0:h, 0:1170]
    card = np.median(tpl[:, 1080:1104], axis=1)                    # the model's card colour, row by row
    g_card = np.median(seg[:, 1080:1104], axis=1)                  # the own row's green, row by row
    out[:, 212:1080] = card[:, None, :]                            # wipe the model's avatar and texts
    hc = rows.max() + 26 - y0                                      # height of a card with its shadow
    inner = (yy > 28) & (yy < hc - 40)
    # avatar: everything that is not the green background, starting from the outside
    az = inner & (xx >= 214) & (xx < 408)
    bg = (np.abs(seg - g_card[:, None, :]).max(2) < 34) & az
    import cv2
    ff = np.zeros((h + 2, 1170 + 2), np.uint8); seed = bg.astype(np.uint8).copy()
    lab_n, lab = cv2.connectedComponents(seed, connectivity=4)
    edge_labels = set(np.unique(lab[az & ((xx == 214) | (xx == 407) | (yy == 29) | (yy == hc - 41))])) - {0}
    outside = np.isin(lab, list(edge_labels))
    av = az & ~outside
    a = np.clip(1 - ssat / np.maximum(g_card[:, 1] - (g_card[:, 0] + g_card[:, 2]) / 2, 1)[:, None], 0, 1)[..., None]
    fringe = cv2.dilate(outside.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & av
    out[av] = seg[av]
    out[fringe] = (seg + (1 - a) * (card - g_card)[:, None, :])[fringe]
    # name and contribution: same strokes, brown ink on the card colour
    tz = inner & (xx >= 408) & (xx < 1080)
    lum = seg.mean(2); bgl = g_card.mean(1)[:, None]
    t = np.clip((lum - 40) / np.maximum(bgl - 40, 1), 0, 1)[..., None]
    col = INK + (card[:, None, :] - INK) * t
    out[tz] = col[tz]
    # rank box: the model's box without its number, plus the own number
    bz = (yy > 40) & (yy < hc - 52) & (xx >= 96) & (xx < 204)
    tb = np.abs(tpl - BOXC).max(2) > 12
    out[bz & tb & (np.abs(tpl - card[:, None, :]).max(2) > 12)] = BOXC
    gbox = np.median(seg[hc // 2 - 50:hc // 2 + 40, 100:112].reshape(-1, 3), axis=0); sb = gbox[1] - (gbox[0] + gbox[2]) / 2
    ab = np.clip(1 - ssat / max(sb, 1), 0, 1)[..., None]
    digit = bz & (np.abs(seg - gbox).max(2) > 30) & (np.abs(seg - g_card[:, None, :]).max(2) > 30)
    digit = cv2.dilate(digit.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & bz
    out[digit] = (seg + (1 - ab) * (BOXC - gbox))[digit]
    out[:, :26] = seg[:, :26]; out[:, 1144:] = seg[:, 1144:]        # the side strips stay as they were (screen background)
    R[y0:y1] = np.clip(out, 0, 255).astype(np.uint8)
    Q = R[y0:y1].astype(np.float32); left = int(((Q[..., 1] - Q[..., 0] > 15) & (Q[..., 1] - Q[..., 2] > 15) & ~av).sum())
    print(f'  own row repainted (rows {y0}-{y1}); green pixels left outside the avatar: {left}')
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('shots', nargs='+'); ap.add_argument('--out', required=True)
    ap.add_argument('--keep-own-row', action='store_true', help='leave the own row green')
    a = ap.parse_args()
    ims = [np.asarray(Image.open(f).convert('RGB')) for f in a.shots]
    for f, im in zip(a.shots, ims):
        if im.shape[:2] != (2532, 1170): raise SystemExit(f'{f}: expected a 1170x2532 screenshot, got {im.shape[1]}x{im.shape[0]}: run fit_screen.py on it first (SKILL.md, "Other phones")')
    R = stitch(ims).copy()
    if not a.keep_own_row: own_row(R)
    Image.fromarray(R).save(a.out); print('->', a.out, R.shape[1], 'x', R.shape[0])
    if UNRESOLVED:
        print('! NOT CLEAN: ' + '; '.join(UNRESOLVED) + '. Ask for another photo of those rows (or fix them by hand) before using this image.')
        raise SystemExit(3)


if __name__ == '__main__':
    main()
