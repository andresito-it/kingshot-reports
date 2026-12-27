"""Rebuild ranking rows that a screenshot does not show clean, and give them to bear_pdf.py as "patch_rows".

usage:  python3 covered_row.py covered.json          (needs: pip install opencv-python-headless)

Two cases (step by step: references/covered_row.md):
- "rows":  a game message ("Troops have returned to the city.") covers the avatar, the damage or the rank number.
           The name line must be visible. Name = the row itself; damage = real digits of other rows, placed with the
           font's own spacing; rank box = the same number on another page; avatar = the mail's top 10 (scaled).
- "glow":  the screenshot taker's own GREEN row has an avatar frame with a glow. The glow mixed with the green leaves
           a halo on the cream card, so the avatar is taken from the mail, where it glows on a light background.

covered.json:
{
  "page": "w3/page.png",                        # bear_pdf.py run once with "save_page" (the rows are still wrong)
  "mail": "mail_top10.png",                     # mail screenshot with the top 10 (complete avatars)
  "mail_ref": {"rank": 8, "cx": 306, "cy": 2198, "pitch": 235.85},  # a clean row, NOT covered in the ranking, with a
                                                # plain white avatar frame: centre of its avatar in the mail, row pitch
  "digits": [["w3/page.png", {"7": "5,482,910,376"}],          # rows with clean damage, on this page and on
             ["w1/page.png", {"9": "10,482,735,961"}]],        # another page of the day; 6 or more rows is plenty
  "rows": [{"rank": 6, "damage": "6,120,894,375", "plain": 8, "rank_box": ["w1/page.png", 6], "out": "w3/row6.png"}],
  "glow": [{"rank": 4, "out": "w3/row4.png"}]
}
"""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bear_pdf as B

P = B.DST_PITCH
Y0, Y1, X0, X1 = 116, 186, 436, 1092              # damage line inside a band
PREFIX = len('DamagePoints:')                     # glyphs before the first digit
AX = 341                                          # x centre of the avatars on the page
CHARS = '0123456789,'


class Page:
    def __init__(s, f):
        s.im = cv2.imread(f); s.c1 = B.boxes(s.im[..., ::-1], P)[0] - 3*P       # first plain rank box = rank 4
    def span(s, k):
        c = s.c1 + (k - 1)*P; return int(round(c - P/2)), int(round(c + P/2))
    def band(s, k):
        a, b = s.span(k); return s.im[a:b].copy()


def ink(b):
    a = b[Y0:Y1, X0:X1].astype(float); bg = np.median(a.reshape(-1, 3), 0)
    return np.sqrt(((a - bg)**2).sum(-1)), bg


def digit_boxes(b, txt, thr=110):
    """x range of every digit / comma of the damage line; None if two glyphs touch (the row is then skipped)"""
    on = (ink(b)[0] > thr).any(0); e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    s = list(zip(e[::2], e[1::2])); return s[-len(txt):] if len(s) == PREFIX + len(txt) else None


def font(sources):
    """spacing of the damage font (advance and left margin of each character) and the digits themselves"""
    A, V, lib, n = [], [], {}, len(CHARS)
    for si, (pg, rows) in enumerate(sources):
        for k, t in rows.items():
            b = pg.band(int(k)); bx = digit_boxes(b, t)
            if bx is None: print('  row', k, t, 'skipped (glyphs touch)'); continue
            for i, c in enumerate(t):
                lib.setdefault(c, []).append((si, b, bx[i]))
                if i + 1 < len(t):
                    r = np.zeros(2*n); r[CHARS.index(c)] = 1; r[n + CHARS.index(t[i+1])] += 1; r[n + CHARS.index(c)] -= 1
                    A.append(r); V.append(bx[i+1][0] - bx[i][0])
    if not A: sys.exit('STOP: no usable digit rows. Add more rows to "digits".')
    sol = np.linalg.lstsq(np.array(A), np.array(V, float), rcond=None)[0]
    err = np.abs(np.array(A) @ sol - V).max(); print('  digit spacing: largest error %.1f px (2 or more = wrong text in "digits")' % err)
    return sol, {c: min(v, key=lambda t: t[0]) for c, v in lib.items()}         # digits of the first source win


class Mail:
    """the mail's avatars at page scale, on the cream of the ranking rows. Scale and centre are fitted on mail_ref."""
    def __init__(s, f, ref, page):
        s.m = cv2.imread(f); s.ref = ref; s.page = page
        x = int(ref['cx']); y = int(ref['cy']); s.bg = np.median(s.m[y+20:y+45, 1040:1100].reshape(-1, 3), 0)
        s.soft = cv2.GaussianBlur(s.m, (0, 0), .45)
        a, b = page.span(ref['rank']); want = page.im[a+39:b-38, 268:414].astype(float)
        cost = lambda q: np.abs(s._warp(q, ref['rank'])[39:39+want.shape[0], 268:414] - want).mean()
        q = min(((cost((k, x+dx, y+dy)), k, x+dx, y+dy) for k in np.arange(.69, .74, .01) for dx in range(-4, 5, 2) for dy in range(-6, 7, 2)))[1:]
        step = np.array([.004, 1., 1.])
        while step[1] > .05:                                                     # small coordinate search
            best = min(((cost(np.array(q) + d), tuple(np.array(q) + d)) for d in np.vstack([np.zeros(3), np.diag(step), -np.diag(step)])), key=lambda t: t[0])
            if best[1] == tuple(q): step = step/2
            q = best[1]
        s.q = q; print('  mail avatar: scale %.3f, difference with the ranking %.1f (over 15 = wrong mail_ref)' % (q[0], cost(q)))
    def _warp(s, q, row):
        k, mx, my = q; a, b = s.page.span(row); c = s.page.c1 + (row - 1)*P
        M = np.array([[1/k, 0, mx - AX/k], [0, 1/k, my - (s.ref['rank'] - row)*s.ref['pitch'] + (a - c)/k]])
        return cv2.warpAffine(s.soft, M, (1170, b - a), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP).astype(float)
    def ratio(s, row): return np.clip(s._warp(s.q, row)/s.bg, 0, 1.2)


def clean_card(b):
    """a plain row without avatar and texts, also above and below the content (tall frames show there)"""
    bg = np.median(b[20:27, 500:1000].reshape(-1, 3), 0); o = b.copy(); o[20:193, 250:1093] = bg
    o[:20, 245:441] = b[:20, 446:447]; o[193:, 245:441] = b[193:, 446:447]; return o, bg


def covered(pg, mail, sources, sol, lib, r):
    n = len(CHARS); src = pg.band(r['rank']); o, bg = clean_card(pg.band(r['plain'])); h = min(len(src), len(o)); src, o = src[:h], o[:h]
    bp, bk = r['rank_box']; o[36:188, 95:243] = Page(bp).band(bk)[36:188, 95:243]
    o[44:100, X0:1090] = src[44:100, X0:1090]                                    # name line, clear of the message
    b, t, bx = next((pg.band(int(k)), t, digit_boxes(pg.band(int(k)), t)) for k, t in sources[0][1].items() if digit_boxes(pg.band(int(k)), t))
    first = bx[0][0]; o[Y0:Y1, X0:X0+first-3] = b[Y0:Y1, X0:X0+first-3]          # "Damage Points:"
    x = first - sol[n + CHARS.index(t[0])]
    for c in r['damage']:
        if c not in lib: sys.exit(f'STOP: no clean "{c}" in "digits". Add a row that has it.')
        _, d, (a, z) = lib[c]; at = int(round(x + sol[n + CHARS.index(c)])); w = d[Y0:Y1, X0+a-1:X0+z+1].astype(float) - ink(d)[1]
        s = o[Y0:Y1, X0+at-1:X0+at-1+w.shape[1]]; s[:] = np.clip(s + w, 0, 255); x += sol[CHARS.index(c)]
    print('  rank', r['rank'], 'damage ends at x =', X0 + at + z - a, '(compare with the covered row, if its last digits show)')
    o[36:190, 270:412] = np.clip(mail.ratio(r['rank'])[36:190, 270:412]*bg, 0, 255); return o


def glow(pg, mail, r):
    b = pg.band(r['rank']); card = clean_card(b)[0].astype(float); h = len(b)         # its own card, already cream
    al = np.zeros((h, 1170), np.float32); al[35:194, 247:432] = 1; al = cv2.GaussianBlur(al, (0, 0), 2)[..., None]   # between the mail's separator lines
    b[:, 245:436] = np.clip(card*(1 - al) + card*mail.ratio(r['rank'])[:h]*al, 0, 255)[:, 245:436]; return b


def main(c):
    pg = Page(c['page']); mail = Mail(c['mail'], c['mail_ref'], pg)
    if c.get('rows'):
        sources = [(Page(f), rows) for f, rows in c['digits']]; sol, lib = font(sources)
        for r in c['rows']: cv2.imwrite(r['out'], covered(pg, mail, sources, sol, lib, r)); print('  ->', r['out'])
    for r in c.get('glow', []): cv2.imwrite(r['out'], glow(pg, mail, r)); print('  ->', r['out'])


if __name__ == '__main__': main(json.load(open(sys.argv[1])))
