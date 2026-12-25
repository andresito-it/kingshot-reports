#!/usr/bin/env python3
"""rally_fix.py - last touches on a finished rally image (X_R.png from video_cards.py or stitched by hand).

    python3 rally_fix.py S7_R.png --arrived --out S7_R.png
    python3 rally_fix.py S7_R.png --no-kick --garrison S7_G.png [other garrison images of the day ...] --out S7_R.png

  --arrived   Every card shows "Arrived". Rule: what decides who arrived is the battle report,
              not the status on the card, so a card that still shows a countdown when the recording was
              made (often the rally leader's own card) gets the "Arrived" of another card. Cards of players
              who are NOT in the battle report are removed before this, with video_cards.py --drop.
  --no-kick   Removes the red "-" (kick) button that every joiner's card has when the rally was recorded
              from the captain's account. The corner of the avatar that the button hides is taken from the
              same player's card in a garrison image (same building, or any other of the day: the frames
              are animated, the best fitting one is used), scaled to the rally card.
Both can be used in one call. The script prints what it changed; look at the result at full size.
"""
import argparse
import numpy as np, cv2
from PIL import Image

TEAL = np.array([96, 189, 171])


def tabs(A, x):
    """(top, bottom) of every teal expand tab in column x."""
    m = np.abs(A[:, x].astype(int) - TEAL).max(1) < 40       # the shade changes a little between screenshots
    runs = []; st = None
    for y, b in enumerate(np.append(m, False)):
        if b and st is None: st = y
        if not b and st is not None:
            if y - st >= 5: runs.append([st, y - 1])
            st = None
    out = []
    for r in runs:                                   # the white arrow splits a tab in two runs
        if out and r[0] - out[-1][1] <= 40: out[-1][1] = r[1]
        else: out.append(r)
    return [(a, b) for a, b in out if b - a >= 150]


def arrived(R):
    tb = tabs(R, 1080)
    if len(tb) < 2: print('  --arrived: fewer than two cards, nothing to compare'); return 0
    box = [R[a + 62:a + 166, 790:1040].astype(int) for a, b in tb]        # countdown (upper line) or "Arrived" (lower line)
    med = np.median(np.stack(box), axis=0)
    err = [np.abs(b - med).mean() for b in box]
    ref = int(np.argmin(err)); n = 0
    if sorted(err)[len(err) // 2] > 3:
        print('  ! --arrived: the cards do not agree on a status (fewer than half show "Arrived"); nothing changed'); return 0
    for k, ((a, b), e) in enumerate(zip(tb, err)):
        if e > 3:
            R[a + 62:a + 166, 790:1040] = box[ref].astype(np.uint8); n += 1
            print(f'  card {k+1}: status replaced with "Arrived" (copied from card {ref+1})')
    if not n: print('  --arrived: every card already shows "Arrived"')
    return n


def isbg(p):
    """Background of a garrison card (light panel and the darker diagonal band behind the slot number)."""
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    return (r >= 208) & (r <= 246) & (g >= 178) & (g <= 236) & (b >= 150) & (b <= 230) & (r >= g) & (g >= b) & (r - b <= 62)


def no_kick(R, garrisons):
    tb = tabs(R, 1080); G = [(g, tabs(g, 1110)) for g in garrisons]; n = 0
    for k, (a, b) in enumerate(tb):
        y0, y1, x0, x1 = a - 6, a + 80, 60, 144
        blk = R[y0:y1, x0:x1].astype(int)
        red = ((blk[..., 0] > 190) & (blk[..., 1] < 140) & (blk[..., 2] < 110)).astype(np.uint8)
        cnt, lab, st, _ = cv2.connectedComponentsWithStats(red)
        if cnt < 2: continue
        j = 1 + int(np.argmax(st[1:, 4])); bx, by, bw, bh, area = st[j]
        if not (40 <= bw <= 62 and 40 <= bh <= 62 and area > 1200): continue          # no kick button on this card
        mask = np.zeros(blk.shape[:2], np.uint8)
        cv2.rectangle(mask, (int(bx - 6), int(by - 10)), (int(bx + bw + 5), int(by + bh + 6)), 255, -1)
        m = mask > 0; ring = (cv2.dilate(mask, np.ones((15, 15), np.uint8)) > 0) & ~m
        cream = np.median(R[a + 75:a + 110, 68:86].reshape(-1, 3), axis=0)
        tpl = R[a + 60:a + 160, 140:250]; best = None
        for gi, (g, gt) in enumerate(G):
            for slot, (ga, gb) in enumerate(gt):
                src = g[max(ga - 40, 0):ga + 240, 20:320]; bs = None
                for s in np.arange(1.03, 1.13, 0.01):
                    gs = cv2.resize(src, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
                    if gs.shape[0] < tpl.shape[0] or gs.shape[1] < tpl.shape[1]: continue
                    _, v, _, loc = cv2.minMaxLoc(cv2.matchTemplate(gs, tpl, cv2.TM_CCOEFF_NORMED))
                    if bs is None or v > bs[0]: bs = (v, s, loc)
                if bs is None or bs[0] < 0.6: continue                                 # not this player's avatar
                v, s, (lx, ly) = bs; gs = cv2.resize(src, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
                gx0, gy0 = x0 - 140 + lx, y0 - (a + 60) + ly
                for dy in range(-9, 10):                                               # animated frames move a few px
                    for dx in range(-6, 7):
                        if gx0 + dx < 0 or gy0 + dy < 0: continue
                        gp = gs[gy0 + dy:gy0 + dy + blk.shape[0], gx0 + dx:gx0 + dx + blk.shape[1]].astype(int)
                        if gp.shape != blk.shape: continue
                        bg = isbg(gp); bg[:, :84 - x0] = True
                        cand = np.where(bg[..., None], cream[None, None, :], gp)
                        e = np.abs(cand - blk)[ring].mean() + 0.15 * (abs(dx) + abs(dy)) + 40 * (1 - v)
                        if best is None or e < best[0]: best = (e, cand, gi, slot, v)
        if best is None:
            print(f'  ! card {k+1}: kick button found but no garrison card has this avatar; left as it is'); continue
        e, cand, gi, slot, v = best
        alpha = np.clip(cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 1.6) * 1.6, 0, 1)[..., None]; alpha[m] = 1
        R[y0:y1, x0:x1] = (blk * (1 - alpha) + cand * alpha).round().astype(np.uint8); n += 1
        print(f'  card {k+1}: kick button removed (avatar corner from garrison image {gi+1}, slot {slot+1}, match {v:.2f})')
    if not n: print('  --no-kick: no kick button found')
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('rally'); ap.add_argument('--out', required=True)
    ap.add_argument('--arrived', action='store_true'); ap.add_argument('--no-kick', action='store_true')
    ap.add_argument('--garrison', nargs='*', default=[], help='garrison image(s) with the same players (for --no-kick)')
    a = ap.parse_args()
    R = np.asarray(Image.open(a.rally).convert('RGB')).copy()
    if a.no_kick:
        if not a.garrison: raise SystemExit('--no-kick needs --garrison X_G.png (the same players without the button)')
        no_kick(R, [np.asarray(Image.open(g).convert('RGB')) for g in a.garrison])
    if a.arrived: arrived(R)
    Image.fromarray(R).save(a.out); print('->', a.out)


if __name__ == '__main__':
    main()
