"""Stitch the screenshots of the weekly Tech Contribution mail (Top 25) into ONE continuous strip.

usage:  python3 mail_stitch.py strip.png shot1.png shot2.png ...      (in SCROLL order, No. 1 first)
        python3 mail_stitch.py --zones 290,2300,1210,1365 strip.png shot1.png ...

Screenshots are scaled to 1170 px wide. Tested with iPhone 1170 x 2532. The scroll between two
screenshots is measured with cv2.matchTemplate inside the scrolling zone (top..bottom).

--zones top,bottom,arrow_top,arrow_bottom  (pixels of the 1170-wide screenshot)
  top / bottom   first and last row of the part of the screen that scrolls (below the "Mail" bar,
                 above the "Delete" button). Default 290,2300 for a 2532-high screenshot; other
                 heights are scaled in proportion (check the strip, and save better values in kit.json).
  arrow_top / arrow_bottom   the mail viewer draws two fixed arrows (previous / next mail) at mid
                 height, over the list. For every row of the strip the script takes the screenshot in
                 which no arrow falls on it; only if there is none, the arrow is painted out (inpaint)
                 and the rows are printed so you can check them by eye. If they fall on the edge of a
                 "No. 4-10" / "No. 11-25" band, its sides are copied from the other band.
Prints the confidence and scroll of every join; a WARNING means the order is wrong or a join must
be checked by eye. Also writes <strip>_small.png (390 px wide) to look at the whole strip.
"""
import cv2, numpy as np, sys

args = sys.argv[1:]
zones = None
if args and args[0] == '--zones':
    zones = [int(v) for v in args[1].split(',')]; args = args[2:]
out_path, paths = args[0], args[1:]
ims = []
for p in paths:
    im = cv2.imread(p)
    assert im is not None, f'cannot read {p}'
    if im.shape[1] != 1170:
        im = cv2.resize(im, (1170, round(im.shape[0] * 1170 / im.shape[1])), interpolation=cv2.INTER_CUBIC)
    ims.append(im)
H = ims[0].shape[0]
assert all(i.shape[0] == H for i in ims), 'all the screenshots must have the same size'
k_ = H / 2532
if zones is None:
    zones = [round(290 * k_), round(2300 * k_), round(1210 * k_), round(1365 * k_)]
    if H != 2532: print(f'WARNING: untested screenshot height {H}; zones scaled to {zones}: check the strip')
top, bot, A0, A1 = zones
S = [0]                                   # global offset of every screenshot
span = bot - top
for k in range(1, len(ims)):
    a, b = ims[k-1], ims[k]; best = (-1, 0)
    for y0 in range(top + int(span * 0.60), bot - 50, 60):
        t = a[y0:y0+100, 150:1000]
        res = cv2.matchTemplate(b[top:bot, 150:1000], t, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        if mx > best[0]: best = (mx, y0 - (loc[1] + top))
    S.append(S[-1] + best[1]); print('join', k, 'confidence %.3f' % best[0], 'scroll', best[1])
    if best[0] < 0.9: print('  WARNING: low confidence, check this join by eye (repeated panels give false matches)')
    if best[1] <= 0: print('  WARNING: scroll <= 0: the screenshots are not in scroll order')
lo, hi = top, bot
G0 = lo + 15; G1 = S[-1] + hi - 15
def inp(im):
    m = np.zeros(im.shape[:2], np.uint8); m[A0+12:A1-13, 6:112] = 255; m[A0+12:A1-13, 1080:1162] = 255
    return cv2.inpaint(im, m, 6, cv2.INPAINT_TELEA)
INP = {}; fb = []
out = np.zeros((G1 - G0, 1170, 3), np.uint8)
for gy in range(G0, G1):
    best = None; bm = -1
    for k in range(len(ims)):                       # 1) the screenshot where this row is furthest from the edges, no arrow
        ly = gy - S[k]
        if lo + 15 <= ly <= hi - 15 and not (A0 <= ly <= A1):
            m = min(ly - lo, hi - ly)
            if m > bm: bm = m; best = k
    fall = False
    if best is None:                                 # 2) any screenshot without an arrow on this row
        for k in range(len(ims)):
            ly = gy - S[k]
            if lo <= ly <= hi - 5 and not (A0 + 15 <= ly <= A1 - 15): best = k; break
    if best is None:                                 # 3) last resort: paint the arrow out
        for k in range(len(ims)):
            ly = gy - S[k]
            if lo <= ly <= hi - 5: best = k; fall = True; break
    assert best is not None, gy
    if fall:
        fb.append(gy)
        if best not in INP: INP[best] = inp(ims[best])
        out[gy - G0] = INP[best][gy - S[best]]
    else: out[gy - G0] = ims[best][gy - S[best]]
# 4) painted rows on the edge of a "No. 4-10" / "No. 11-25" band: copy both sides from the other band, which is identical.
#    Player rows are not touched: fix them with "patches" in week.json (see run_week.py).
BAND = np.array([152, 180, 205])                 # beige of the band (BGR) at x = 1000
groups = np.split(np.array(fb), np.flatnonzero(np.diff(fb) > 1) + 1) if fb else []
bad = np.zeros(len(out), bool)
for g in groups: bad[g - G0] = True
for g in groups:
    a, b = g[0] - G0, g[-1] - G0
    print('  inpainted group: strip rows', a, b)
    a0, b0 = max(0, a - 70), min(len(out), b + 8)
    T = out[a0:b0, 960:1060]
    if (np.abs(T[:, 40].astype(int) - BAND).sum(1) < 30).sum() < 40: continue        # not a band
    d = cv2.matchTemplate(out[:, 960:1060], T, cv2.TM_SQDIFF)[:, 0] / T.size
    for y in range(len(d)):
        if bad[y:y + len(T)].any(): d[y] = 1e9
    y = int(d.argmin())
    if d[y] > 25: print('  WARNING: no clean band to copy from, check it by eye'); continue
    src = y + (a - a0); n = b - a + 1
    for x0, x1 in ((0, 125), (1065, 1170)): out[a:b + 1, x0:x1] = out[src:src + n, x0:x1]
    print('  band sides copied from strip row', src, 'error %.1f' % d[y])
print('inpainted rows:', (fb[0], fb[-1], len(fb)) if fb else 'none')
cv2.imwrite(out_path, out); print(out_path, out.shape)
cv2.imwrite(out_path.replace('.png', '_small.png'), cv2.resize(out, (390, out.shape[0] * 390 // 1170)))
