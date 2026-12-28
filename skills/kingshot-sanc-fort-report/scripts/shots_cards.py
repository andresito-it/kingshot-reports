#!/usr/bin/env python3
"""shots_cards.py - garrison / rally image of one building from SCREENSHOTS (1170x2532), cards cut tab to tab.

Use it when the garrison or rally came as screenshots, or when video_cards.py fails on a recording (then take still
frames with ffmpeg, scale=1170:2532, and set "brown": [72, 52, 28], the title-bar colour of a recording).

    python3 shots_cards.py tabs  garrison|rally SHOT.png [SHOT.png ...]      # tops of the teal tab of each card
    python3 shots_cards.py build plan.json                                   # -> the image + a small preview

plan.json  {"kind": "garrison" | "rally", "out": "S7_G.png",
            "header": "shotA.png",              first screenshot, list not scrolled (rally: when the rally left)
            "brown": [83, 59, 28],              optional
            "cards": [["shotA.png", 697, 1364], ["shotA.png", 1364, 2029], ..., ["shotH.png", 1797, null, 1]]}
  A card = [screenshot, top of its tab, top of the NEXT card's tab]. For the last card of the list (or one whose
  next tab is not on screen) give null and, as 4th value, its number of troop icon rows (1 = one or two troop
  types, 2 = three or four, the usual card and the default, 3 = five or six).
  Every card must be complete in its screenshot: the list is visible from row 672 to 2252 (garrison) and from 1005
  to 2437 (rally; only to 2228 when the rally screen shows the Disband button, i.e. the captain's own screen).
  A card that is complete in no screenshot is given in pieces, raw rows of each screenshot from top to bottom:
      {"pieces": [["shotC.png", 1540, 2220], ["shotD.png", 1310, 1402]]}
  The first piece starts 15 rows above the card's tab, the last one ends 15 rows above the next tab. Same card, same
  row: a troop icon at row y in one screenshot and y' in the other gives the shift between them.

What it also does: clean header (video_cards.header_*), the closing of the list (drawn, no template needed) and - rally
only - the page background beside the list in one colour (it changes with the scroll and would show as bands).
After it: rally_fix.py --arrived / --no-kick as usual, then look at the preview and at the full image.
"""
import os, sys, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_cards as vc
TEAL = np.array([96, 189, 171]); X = {'garrison': 1095, 'rally': 1070}
PITCH = {'garrison': 182, 'rally': 165}; LAST2 = {'garrison': 635, 'rally': 597}   # last card, 2 icon rows: tab top -> end


def load(p):
    im = cv2.imread(p)
    if im is None: raise SystemExit(f'{p}: cannot be read')
    if im.shape[:2] != (2532, 1170): raise SystemExit(f'{p}: expected 1170x2532, got {im.shape[1]}x{im.shape[0]}: run fit_screen.py on it first (SKILL.md, "Other phones")')
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)


def tabs(kind, path):
    im = load(path).astype(int); m = np.abs(im[:, X[kind]] - TEAL).max(1) < 40; runs = []; s = None
    for y, v in enumerate(list(m) + [False]):
        if v and s is None: s = y
        if not v and s is not None:
            if y - s > 20: runs.append((s, y))
            s = None
    return [a for i, (a, b) in enumerate(runs) if i == 0 or a - runs[i - 1][1] > 60]   # the arrow splits a tab in two


def rally_tail(panel, bg, h=27, below=20, r=24, x0=30, x1=1140, k=8):
    """Bottom of the rally list: the panel with its two rounded corners, then the page background."""
    m = np.zeros(((h + 40) * k, 1170 * k), np.uint8); R = r * k; a, b, e = x0 * k, x1 * k, (h + 40) * k
    cv2.rectangle(m, (a, 0), (b - 1, e - R), 255, -1); cv2.rectangle(m, (a + R, 0), (b - 1 - R, e - 1), 255, -1)
    cv2.circle(m, (a + R, e - R), R, 255, -1); cv2.circle(m, (b - 1 - R, e - R), R, 255, -1)
    al = cv2.resize(m, (1170, h + 40), interpolation=cv2.INTER_AREA)[40:, :, None] / 255.
    top = al * np.asarray(panel, float) + (1 - al) * np.asarray(bg, float)
    return np.vstack([top, np.tile(np.asarray(bg, float), (below, 1170, 1))]).round().astype(np.uint8)


def build(plan):
    vc.BROWN = tuple(plan.get('brown', (83, 59, 28))); kind = plan['kind']; cache = {}
    def L(p):
        if p not in cache: cache[p] = load(p)
        return cache[p]
    cards = []
    for c in plan['cards']:
        if isinstance(c, dict):
            cards.append(np.vstack([L(f)[a:b] for f, a, b in c['pieces']])); continue
        f, t, n = c[0], c[1], c[2]
        end = n - 15 if n else t + LAST2[kind] - PITCH[kind] * (2 - (c[3] if len(c) > 3 else 2))
        cards.append(L(f)[t - 15:end])
    first = plan['cards'][0]; first = first['pieces'][0][1] if isinstance(first, dict) else first[1] - 15
    if kind == 'garrison':
        out = np.vstack([vc.header_garrison(L(plan['header']), first)] + cards + [np.full((28, 1170, 3), vc.BROWN, np.uint8)])
    else:
        H = vc.header_rally(L(plan['header'])[:first]); h0 = len(H); body = np.vstack(cards).astype(int)
        bg = H[-1, 10].astype(int); pan = np.median(H[-6:, 60:200].reshape(-1, 3), axis=0)
        for xs in (slice(0, 30), slice(1141, 1170)):
            reg = body[:, xs]; reg[np.abs(reg - pan).max(2) > 60] = bg
        body[:, 30] = (0.8 * pan + 0.2 * bg).astype(int); body[:, 1140] = (0.2 * pan + 0.8 * bg).astype(int)
        out = np.vstack([H, body.astype(np.uint8), rally_tail(pan, bg)])
    cv2.imwrite(plan['out'], cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
    cv2.imwrite(plan['out'].rsplit('.', 1)[0] + '_preview.jpg', cv2.resize(cv2.cvtColor(out, cv2.COLOR_RGB2BGR), None, fx=.3, fy=.3, interpolation=cv2.INTER_AREA))
    print('->', plan['out'], out.shape[1], 'x', out.shape[0], f'({len(cards)} cards)')


if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[1] == 'tabs':
        for p in sys.argv[3:]: print(p, tabs(sys.argv[2], p))
    elif len(sys.argv) == 3 and sys.argv[1] == 'build': build(json.load(open(sys.argv[2])))
    else: sys.exit(__doc__)
