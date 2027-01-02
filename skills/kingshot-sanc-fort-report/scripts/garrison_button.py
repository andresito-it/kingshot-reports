#!/usr/bin/env python3
"""garrison_button.py - removes the round "..." button from the cards of a finished garrison image.

    python3 garrison_button.py S7_G.png [--out S7_G.png]

The game draws that button on your own card, or on every card when your rank can manage the garrison. The card face
behind it is plain, so each row is repainted from the plain columns at both sides. Cards without it are not touched."""
import sys, cv2, numpy as np
from shots_cards import TEAL, X


def tab_tops(im):
    m = np.abs(im[:, X['garrison']].astype(int) - TEAL).max(1) < 40; runs = []; s = None
    for y, v in enumerate(list(m) + [False]):
        if v and s is None: s = y
        if not v and s is not None:
            if y - s > 20: runs.append((s, y))
            s = None
    return [a for i, (a, b) in enumerate(runs) if i == 0 or a - runs[i - 1][1] > 60]


def clean(im):
    hit = []
    for i, t in enumerate(tab_tops(im)):
        y0, y1, x0, x1 = t + 25, t + 195, 930, 1056
        if y1 > len(im): continue
        r = im[y0:y1, x0:x1].astype(float)
        L = np.median(im[y0:y1, 916:928], 1).astype(float); R = np.median(im[y0:y1, 1056:1062], 1).astype(float)
        w = np.linspace(0, 1, x1 - x0)[None, :, None]; face = L[:, None] * (1 - w) + R[:, None] * w
        if (np.abs(r - face).max(2) > 25).mean() > .08: im[y0:y1, x0:x1] = face.round().astype(np.uint8); hit.append(i + 1)
    return hit


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0].startswith('-'): sys.exit(__doc__)
    out = a[a.index('--out') + 1] if '--out' in a else a[0]
    im = cv2.imread(a[0])
    if im is None or im.shape[1] != 1170: sys.exit(f'{a[0]}: expected an image 1170 wide')
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); hit = clean(im)
    cv2.imwrite(out, cv2.cvtColor(im, cv2.COLOR_RGB2BGR)); print('button removed from card', hit or 'none')
