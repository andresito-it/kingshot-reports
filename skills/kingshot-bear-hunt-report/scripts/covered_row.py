"""Rebuild ranking rows that a screenshot does not show clean, and give them to bear_pdf.py as "patch_rows".

usage:  python3 covered_row.py covered.json          (needs: pip install opencv-python-headless)

Two cases (step by step: references/covered_row.md):
- "rows":  a game message ("Troops have returned to the city.") covers the avatar, the damage or the rank number.
           The name line must be readable. Name = the row itself (if the message's see-through band lies on it, the band
           is taken off and the top of the letters comes from the same letters in other rows); damage = real digits of other rows, placed with the
           font's own spacing; rank box = the same number on another page; avatar = the mail's top 10 (scaled).
- "glow":  the screenshot taker's own GREEN row has an avatar frame with a glow. The glow mixed with the green leaves
           a halo on the card, so the avatar is taken from the mail, where it glows on a light background.
           Ranks 1 to 3 need "card": the kit's empty medal card of that rank.

covered.json:
{
  "page": "w3/page.png",                        # bear_pdf.py run once with "save_page" (the rows are still wrong)
  "mail": "mail_top10.png",                     # mail screenshot with the top 10 (complete avatars)
  "mail_ref": {"rank": 8, "cx": 306, "cy": 2198, "pitch": 235.85},  # a clean row, NOT covered in the ranking, with a
                                                # plain white avatar frame: centre of its avatar in the mail, row pitch
  "digits": [["w3/page.png", {"7": "5,482,910,376"}],          # rows with clean damage, on this page and on
             ["w1/page.png", {"9": "10,482,735,961"}]],        # another page of the day; 6 or more rows is plenty
  "rows": [{"rank": 6, "damage": "6,120,894,375", "plain": 8, "rank_box": ["w1/page.png", 6], "out": "w3/row6.png"}],
  "glow": [{"rank": 4, "out": "w3/row4.png"},
           {"rank": 3, "card": "kit/templates/medal_cards/card_rank3.png", "out": "w3/row3.png"}]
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
        s.im = cv2.imread(f); c = B.boxes(s.im[..., ::-1], P)[0]                 # first clean rank box: rank 4, or lower if the message covers 4
        medal = lambda y: (lambda q: q[2] - q[0] > 50)(np.median(s.im[int(y-P/2)+22:int(y-P/2)+28, 900:1000].reshape(-1, 3), 0).astype(int))
        for _ in range(3):
            if medal(c - P): break
            c -= P
        s.c1 = c - 3*P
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


def name_line(pg, src, plain, bg, rows):
    """name line of a covered row, rows 44 to 111 of the band. Clean: as it is. With the message's see-through band on it:
    1) the band is a fixed gain and offset per pixel row, measured against a clean row where both show only card and rank box;
    2) the white letters of the message stay on the top of the name: there every letter takes its top from the same letter in
       another row, found by the part of it that the message leaves clear."""
    Ya, Yb = 44, 112; side = np.r_[100:116, 250:258, 1040:1085]; flat = np.r_[250:258, 1040:1085]
    o = src.astype(float); q = plain.astype(float)
    off = np.abs(np.median(o[:, flat], 1) - bg).max(1) > 2.5
    if not off[Ya:Yb].any(): return src[Ya:Yb, X0:1090]
    if not off[Ya:100].any(): return np.vstack([src[Ya:100, X0:1090], np.broadcast_to(bg, (Yb-100, 1090-X0, 3))])
    for y in np.flatnonzero(off[:Yb]):
        X, Z = q[y, side], o[y, side]; w = np.ones(len(side))
        for _ in range(12):
            mx, mz = (w[:, None]*X).sum(0)/w.sum(), (w[:, None]*Z).sum(0)/w.sum()
            k = (w[:, None]*(X-mx)*(Z-mz)).sum()/max((w[:, None]*(X-mx)**2).sum(), 1e-6)
            w = 1/(1 + (np.abs((X-mx)*k + mz - Z).max(1)/2)**2)
        k = float(np.clip(k, .35, 1.05)); o[y] = (o[y] - mz)/k + mx
        o[y, X0:1090] += bg - np.median(o[y, flat], 0)                                # what is left of a bright edge line
    lum = lambda a: bg.mean() - a.mean(-1)                                           # ink: positive, white message: negative
    white = (lum(o[Ya:Yb, X0:1090]) < -4).sum(1) > 25; edge = np.flatnonzero(white)
    cut = Ya + (edge[edge < 45].max() + 3 if (edge < 45).any() else 0)                # first row without message letters
    out = np.tile(bg, (Yb-Ya, 1090-X0, 1)).astype(float); low = o[cut:Yb, X0:1090].copy()
    low[np.abs(lum(low)) < 9] = bg; low[lum(low) < 0] = bg; out[cut-Ya:] = low
    if cut <= Ya + 4: return np.clip(out, 0, 255)
    lib = []
    for k in rows:
        L = pg.band(k).astype(float)[:, X0-16:1106]; l = lum(L); l[:Ya] = l[Yb:] = 0; l[:, :14] = l[:, 640:] = 0; lib.append([L, l])
    n = min(len(l) for _, l in lib); A = np.array([l[:n] for _, l in lib]); pre = int(np.argmax((np.abs(A - np.median(A, 0)).max(1) > 70).mean(0) > .4)) if len(A) > 2 else 0
    for it in lib:                                                                   # pre: end of the alliance tag, the same in every row
        ink_ = (it[1] > 14).astype(np.uint8); lab = cv2.connectedComponents(ink_[:, pre:], connectivity=8)[1]
        left = cv2.connectedComponents(ink_[:, :pre], connectivity=8)[1] if pre else ink_[:, :0]
        it.append(np.hstack([np.where(left > 0, left + 10000, 0), lab]))
    own = np.clip(lum(o[:, X0-16:1106]), 0, None); own[:, :14] = own[:, 640:] = 0
    on = (own[cut:cut+18] > 22).any(0); e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); miss = []
    for a, b in zip(e[::2] - 1, e[1::2] + 1):                                         # columns of o[:, X0-16:]
        t = own[cut:cut+18, a:b].astype(np.float32); best = (9e9,); a0, b0 = max(a-14, 0), b+14
        for L, l, lab in lib:
            T = np.sqrt(np.clip(cv2.matchTemplate(l[cut:cut+18].astype(np.float32), t, cv2.TM_SQDIFF)[0], 0, None)/t.size)
            for x in np.flatnonzero(T < 16):
                d = x - a
                if a0+d < 0 or b0+d > l.shape[1]: continue
                ids = np.unique(lab[cut:cut+18, x:x+b-a]); ids = ids[ids > 0]          # the whole letter: its top can be wider (T)
                mk = cv2.dilate(np.isin(lab[Ya:cut, a0+d:b0+d], ids).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
                if x >= pre - 2: mk[:, :max(pre - a0 - d, 0)] = False
                u, v = own[Ya:cut, a0:b0], l[Ya:cut, a0+d:b0+d]*mk                     # dark ink not explained counts more than ink hidden by the message
                diff = T[x] + np.clip(u - v, 0, None).mean() + .15*np.clip(v - u, 0, None).mean()
                if diff < best[0]: best = (diff, L[Ya:cut, a0+d:b0+d], mk, a0, b0)
        top = np.zeros((cut-Ya, own.shape[1], 3)); use = np.zeros(top.shape[:2], bool)
        if len(best) > 1: top[:, best[3]:best[4]] = best[1]; use[:, best[3]:best[4]] = best[2]
        else:                                                                         # not in any other row: keep its own ink
            top = o[Ya:cut, X0-16:1106]; use[:, a:b] = lum(top[:, a:b]) > 25
            if use[:-5, a:b].any(): miss.append((int(a+X0-16), int(b+X0-16)))
        u = use[:, 16:-16]; out[:cut-Ya][u] = np.minimum(out[:cut-Ya][u], top[:, 16:-16][u])
    print('  name: message band removed,', len(e)//2 - len(miss), 'letters completed from other rows' + (f'; LOOK at x {miss}: no match, own pixels kept' if miss else ''))
    return np.clip(out, 0, 255)


def covered(pg, mail, sources, sol, lib, r):
    n = len(CHARS); src = pg.band(r['rank']); o, bg = clean_card(pg.band(r['plain'])); h = min(len(src), len(o)); src, o = src[:h], o[:h]
    bp, bk = r['rank_box']; o[36:188, 95:243] = Page(bp).band(bk)[36:188, 95:243]
    o[44:112, X0:1090] = name_line(pg, src, pg.band(r['plain']), bg, [int(k) for k in sources[0][1]] + r.get('letters', []))
    b, t, bx = next((pg.band(int(k)), t, digit_boxes(pg.band(int(k)), t)) for k, t in sources[0][1].items() if digit_boxes(pg.band(int(k)), t))
    first = bx[0][0]; o[Y0:Y1, X0:X0+first-3] = b[Y0:Y1, X0:X0+first-3]          # "Damage Points:"
    x = first - sol[n + CHARS.index(t[0])]
    for c in r['damage']:
        if c not in lib: sys.exit(f'STOP: no clean "{c}" in "digits". Add a row that has it.')
        _, d, (a, z) = lib[c]; at = int(round(x + sol[n + CHARS.index(c)])); w = d[Y0:Y1, X0+a-1:X0+z+1].astype(float) - ink(d)[1]
        s = o[Y0:Y1, X0+at-1:X0+at-1+w.shape[1]]; s[:] = np.clip(s + w, 0, 255); x += sol[CHARS.index(c)]
    print('  rank', r['rank'], 'damage ends at x =', X0 + at + z - a, '(compare with the covered row, if its last digits show)')
    m = mail.ratio(r['rank'])[:h]; line = np.flatnonzero(np.median(m[18:34, 262:420], (1, 2)) < .95)        # the mail's separator line
    t = 21 + line.max() if len(line) else 30; o[t:190, 264:416] = np.clip(m[t:190, 264:416]*bg, 0, 255); return o


def glow(pg, mail, r):
    b = pg.band(r['rank']); h = len(b); m = mail.ratio(r['rank'])[:h]
    al = np.zeros((h, 1170), np.float32); al[35:194, 247:432] = 1; al = cv2.GaussianBlur(al, (0, 0), 2)[..., None]   # between the mail's separator lines
    if r.get('card'):                                                            # gold / silver / bronze: empty card of the kit
        card = cv2.imread(r['card']).astype(float); card = np.vstack([card, card[-1:]])[:h]
        m[80:156, :258] = (m[72:80, :258].mean(0) + m[156:164, :258].mean(0))/2     # the mail's medal reaches into the glow
        solid = (m.min(2) < .62).astype(np.uint8); solid[:, :255] = solid[:, 425:] = 0                                # frame and portrait
        cs = max(cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
        f = cv2.GaussianBlur(cv2.drawContours(np.zeros((h, 1170), np.float32), [cs], -1, 1, -1), (0, 0), 1.5)[..., None]
        new = card*m*(1 - f) + mail.bg*m*f                                       # the glow tints the card, the avatar keeps its colours
        y, x = np.mgrid[:h, :1170]; ramp = np.clip(np.minimum.reduce([(y-31)/12, (194-y)/10, (x-246)/10, (435-x)/8]), 0, 1).astype(np.float32)
        al = np.maximum(ramp[..., None], f)                                       # the glow fades out before the mail's lines
    else: card = clean_card(b)[0].astype(float); new = card*m                     # its own card, already cream
    b[:, 245:436] = np.clip(card*(1 - al) + new*al, 0, 255)[:, 245:436]; return b


def main(c):
    pg = Page(c['page']); mail = Mail(c['mail'], c['mail_ref'], pg)
    if c.get('rows'):
        sources = [(Page(f), rows) for f, rows in c['digits']]; sol, lib = font(sources)
        for r in c['rows']: cv2.imwrite(r['out'], covered(pg, mail, sources, sol, lib, r)); print('  ->', r['out'])
    for r in c.get('glow', []): cv2.imwrite(r['out'], glow(pg, mail, r)); print('  ->', r['out'])


if __name__ == '__main__': main(json.load(open(sys.argv[1])))
