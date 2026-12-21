"""Find the ranking rows (cards) in each screenshot and give every row its rank.

usage:  python3 rows.py day.json
day.json (see the example in the repository):
  {"tab": "stage" | "total" | "cross",
   "screens": [ {"file": "shots/01.png", "first_rank": 1}, {"file": "shots/02.png", "first_rank": 7}, ... ],
   "ranks": [1, 2, ..., 100, 200]            # every rank the report must show, in order
   "out": "work/day3_rows.json"}

first_rank = the FIRST rank whose card is fully visible at the top of that screenshot (read the number
on the card). Put the screenshots in scroll order. The last screenshot may also show the extra
positions at the bottom (200, 500, ...): they take the next ranks of "ranks" in order.
Prints the ranks that are missing (must be none) and writes [{"rank", "file", "top"}].

Zones (tested on iPhone 1170 x 2532; other sizes are scaled by width):
  card background colour (252,241,230) read at x = 1090; card height ~185 px, row pitch 219 px;
  the list starts below y = 835 on the Stage tab and below y = 560 on Total / Cross-Kingdom.
  Change them in kit.json -> "rows" if your screenshots differ.
"""
import json, sys
import numpy as np
from PIL import Image

DEF = {'bg': [252, 241, 230], 'x': 1090, 'card_min': 178, 'card_max': 192, 'pitch': 219,
       'list_top': {'stage': 835, 'total': 560, 'cross': 560}, 'list_bottom': 2213, 'base_width': 1170}


def zones(kit=None):
    z = dict(DEF)
    if kit and kit.get('rows'):
        z.update(kit['rows'])
    return z


def cards(path, z):
    im = Image.open(path).convert('RGB')
    s = im.width / z['base_width']
    a = np.asarray(im).astype(int)
    col = a[:, int(z['x'] * s), :]
    m = np.abs(col - np.array(z['bg'])).sum(1) < 12
    runs, y, H = [], 0, len(m)
    while y < H:
        if m[y]:
            s0 = y
            while y < H and m[y]:
                y += 1
            runs.append((s0, y))
        else:
            y += 1
    return runs, s


def tops(path, tab, z):
    runs, s = cards(path, z)
    full = [a for a, b in runs if z['card_min'] * s <= b - a <= z['card_max'] * s]
    if not full:
        return []
    P = z['pitch'] * s
    t = full[0]
    while t - P >= z['list_top'][tab] * s:
        t -= P
    out, y = [], t
    while y + 150 * s <= z['list_bottom'] * s:
        out.append(int(round(y)))
        y += P
    return out


def build(cfg, kit=None):
    z = zones(kit)
    tab, ranks = cfg['tab'], cfg['ranks']
    got = {}
    for sc in cfg['screens']:
        T = tops(sc['file'], tab, z)
        i0 = ranks.index(sc['first_rank'])
        for j, t in enumerate(T):
            if i0 + j >= len(ranks):
                break
            r = ranks[i0 + j]
            full = t + 185 <= z['list_bottom']
            if r not in got or (full and not got[r][2]):
                got[r] = (sc['file'], t, full)
    miss = [r for r in ranks if r not in got]
    rows = [{'rank': r, 'file': got[r][0], 'top': got[r][1]} for r in ranks if r in got]
    return rows, miss


if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1]))
    kit = json.load(open(cfg['kit'])) if cfg.get('kit') else None
    rows, miss = build(cfg, kit)
    json.dump(rows, open(cfg['out'], 'w'), indent=1)
    print('rows', len(rows), '· missing', miss or 'none')
    sys.exit(1 if miss else 0)
