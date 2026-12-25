#!/usr/bin/env python3
"""video_cards.py - stitched Garrison / Rally image of a Kingshot Sanctuary or Fortress from a screen recording.

    python3 video_cards.py VIDEO.mp4 --out S8            # every screen found in the video
    python3 video_cards.py VIDEO.mp4 --out S8 --kind rally --t0 0 --t1 24 --drop 12

Writes <out>_G.png (garrison), <out>_R.png (rally) and/or <out>_B.png (Mail > Battle Details: every player card
of the battle report in one image, to read the numbers from), a 1/3 preview of each and <out>_cards.json.
iPhone recording 1170x2532 (other sizes are scaled). The player may scroll up and down and expand cards
while recording: every card is rebuilt row by row from the frames where it is visible.

How it works
  1. ffmpeg -> 10 fps frames; each frame is classified as garrison / rally / other by two fixed pixels.
  2. Cards are found by their teal tab (x=1110 garrison, x=1080 rally). A card is recognised across frames
     by the picture of its name (works with any alphabet); OCR is only used to label the json.
  3. Order = who is above whom in the frames. Height = largest distance to the next card (expanded state).
  4. Each card is composed from the frames that agree with each other (same state: expanded, "Arrived"...),
     newest and stillest first. Rows under the AssistiveTouch button are taken from other frames when
     possible. The button itself is measured on the recording (rows seen both under it and clean, or the
     flat/mirrored parts of the header) and the rows only ever seen under it are inverted with that
     measurement; no clean reference capture is needed. Best place for the button: the bottom corner.
  5. Header cleaned (black bar, back arrow, footer buttons removed, title centred; rally: countdown box
     removed and Captain/Team/Coordinates centred) and everything is stacked.
Check the preview: slot numbers in order, nothing missing; the json lists rows that could not be covered.

A tab cut by the top edge of the list, and a card that is being pressed or is blurred, never become cards of
their own. Finishing touches on the rally image ("Arrived" on every card, the captain's red "-" buttons) are done
afterwards with rally_fix.py. If a recording cannot be read, take still frames and use shots_cards.py.
"""
import sys, os, json, argparse, subprocess, glob, tempfile, shutil
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import assistivetouch as at

W, H = 1170, 2532
TEAL = np.array([96, 189, 171])
BROWN = (72, 52, 28)
KIND = {
    'garrison': dict(tabx=1110, LT=664, LB=2246, gap=(216, 195, 176), body=(189, 166, 148), rest=700, tag='G', tabc=TEAL, tabh=195),
    'rally':    dict(tabx=1080, LT=984, LB=2230, gap=(236, 225, 200), body=(216, 192, 154), rest=1031, tag='R', tabc=TEAL, tabh=195),
    # Mail > Battle Details: the player cards of the battle report (brown tab; the panel colour is also the gap colour)
    'report':   dict(sigh=44, coll=420, cutok=True, tabgap=8, tabx=1036, LT=572, LB=2100, gap=None, body=(227, 212, 193), rest=99999, tag='B', tabc=np.array([151, 116, 96]), tabh=172),
}
CMP = slice(300, 800)        # columns used to compare frames (not under the AssistiveTouch button, not the rally status)
STATUS = (800, 1110, 78, 175) # rally card: x0, x1, first row, last row of the timer / "Arrived" text
HB = 190                      # rally card: rows above this are the same collapsed or expanded (name, heroes, status)


def near(p, c, t=14):
    return np.abs(np.asarray(p, int) - np.asarray(c, int)).max() < t


class Frames:
    def __init__(self, video, t0=None, t1=None, fps=10, keep=None):
        self.dir = keep or tempfile.mkdtemp(prefix='vc_')
        if not glob.glob(self.dir + '/*.jpg'):
            os.makedirs(self.dir, exist_ok=True)
            cmd = ['ffmpeg', '-v', 'error']
            if t0 is not None: cmd += ['-ss', str(t0)]
            if t1 is not None: cmd += ['-to', str(t1)]
            cmd += ['-i', video, '-vf', f'fps={fps},scale={W}:{H}', '-q:v', '2', self.dir + '/%05d.jpg']
            subprocess.run(cmd, check=True)
        self.files = sorted(glob.glob(self.dir + '/*.jpg'))
        self.cache = {}
        g = [cv2.resize(cv2.imread(f, 0), (117, 253)).astype(np.float32) for f in self.files]
        d = [float(np.abs(g[i + 1] - g[i]).mean()) for i in range(len(g) - 1)] + [99.0]
        self.motion = [min(a, b) for a, b in zip(d, [99.0] + d[:-1])]

    def __len__(self): return len(self.files)

    def __getitem__(self, i):
        if i not in self.cache:
            if len(self.cache) > 60: self.cache.clear()
            self.cache[i] = cv2.cvtColor(cv2.imread(self.files[i]), cv2.COLOR_BGR2RGB)
        return self.cache[i]


def classify(A):
    if near(A[160, 1140], BROWN, 18) and near(A[300, 600], (224, 195, 160), 22): return 'garrison'
    if near(A[160, 1140], (87, 68, 51), 18) and near(A[300, 600], (202, 71, 76), 22): return 'rally'
    if near(A[520, 600], (204, 180, 145), 20) and near(A[300, 600], (44, 39, 36), 20) and near(A[2300, 600], (43, 38, 35), 20): return 'report'
    return 'other'


def tabs(A, K):
    """Teal tab runs (top, bottom) fully inside the list area."""
    col = A[K['LT']:K['LB'], K['tabx']].astype(int); m = np.abs(col - K['tabc']).max(1) < 14
    runs = []; st = None
    for i, v in enumerate(m):
        if v and st is None: st = i
        if not v and st is not None:
            if i - st >= 5: runs.append([st + K['LT'], i + K['LT']])
            st = None
    if st is not None: runs.append([st + K['LT'], len(m) + K['LT']])
    out = []
    for a, b in runs:
        if out and a - out[-1][1] <= K.get('tabgap', 40): out[-1][1] = b
        else: out.append([a, b])
    full = [(a, b) for a, b in out if b - a >= K['tabh'] and a > K['LT'] + 2 and b < K['LB'] - 2]
    if K.get('cutok') and out and out[-1][1] >= K['LB'] - 2 and K['LB'] - out[-1][0] >= K.get('sigh', 60) + 14:
        full.append(tuple(out[-1]))                  # tab cut by the bottom of the list, name still readable
    return full


def name_sig(A, t, h=60):
    g = cv2.cvtColor(A[t + 10:t + 10 + h, 290:860], cv2.COLOR_RGB2GRAY)
    m = cv2.resize((g < 150).astype(np.float32), (114, 12), interpolation=cv2.INTER_AREA).ravel()
    m -= m.mean(); n = np.linalg.norm(m)
    return m / n if n > 0 else m


def ocr_name(A, t):
    try:
        import pytesseract
        g = cv2.resize(cv2.cvtColor(A[t + 10:t + 70, 290:860], cv2.COLOR_RGB2GRAY), None, fx=2, fy=2)
        s = pytesseract.image_to_string(g, config='--psm 7').strip()
        s = s.split(']', 1)[1].strip() if ']' in s else s
        w = s.split()
        while len(w) > 1 and len(w[-1]) <= 2: w = w[:-1]         # icon next to the name read as a letter
        return ' '.join(w)
    except Exception:
        return ''


def status_sig(A, s0):
    """Blur-tolerant picture of a rally card's status (timer or Arrived)."""
    x0, x1, r0, r1 = STATUS
    g = cv2.cvtColor(A[s0 + r0:s0 + r1, x0:x1], cv2.COLOR_RGB2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 4); g -= cv2.GaussianBlur(g, (0, 0), 25)
    return cv2.resize(g, ((x1 - x0) // 8, (r1 - r0) // 8), interpolation=cv2.INTER_AREA)


def locate_button(F, idx):
    """AssistiveTouch centre (cy, cx) or None. Temporal median keeps what does not move: the button."""
    pick = idx[::max(1, len(idx) // 15)][:20]
    med = np.median(np.stack([cv2.cvtColor(F[i], cv2.COLOR_RGB2GRAY) for i in pick]), 0).astype(np.uint8)
    best = None
    for x0, x1 in ((0, 260), (W - 260, W)):
        sub = cv2.GaussianBlur(med[:, x0:x1], (5, 5), 1.2)
        c = cv2.HoughCircles(sub, cv2.HOUGH_GRADIENT, dp=1, minDist=60, param1=60, param2=18, minRadius=86, maxRadius=94)
        if c is not None and best is None:
            x, y, r = c[0][0]; best = (int(round(y)), int(round(x)) + x0)
    return best


def header_garrison(A, cut):
    A = A.copy(); Ai = A.astype(int); BR = np.array(BROWN)
    isbr = lambda y: np.abs(Ai[y, 600] - BR).max() <= 10
    top = next(y for y in range(0, 300) if isbr(y)); bend = next(y for y in range(top, 400) if not isbr(y))
    nb = (np.abs(Ai[top + 2:bend - 2] - BR).max(axis=2) > 25); cols = nb.any(axis=0)
    runs = []; st = None
    for x, c in enumerate(cols):
        if c:
            if st is None: st = x
            last = x
        elif st is not None and x - last > 8: runs.append((st, last)); st = None
    if st is not None: runs.append((st, last))
    rr = [r for r in runs[1:] if r[0] < 1000]            # runs[0] = back arrow
    tx0, tx1 = rr[0][0], rr[-1][1]
    rows = np.where(nb[:, tx0:tx1 + 1].any(axis=1))[0]; ty0, ty1 = top + 2 + rows.min(), top + 2 + rows.max()
    title = A[ty0 - 4:ty1 + 5, tx0 - 4:tx1 + 5].copy()
    tb = np.abs(title.astype(int) - Ai[top + 5, 600]).max(2) < 14; title[tb] = Ai[top + 5, 600]
    A[top:bend] = Ai[top + 5, 600]; x0 = (W - title.shape[1]) // 2
    A[ty0 - 4:ty1 + 5, x0:x0 + title.shape[1]] = title
    return A[top:cut]


def header_rally(top_img):
    d = tempfile.mkdtemp(prefix='rh_'); p = d + '/rh.png'
    cv2.imwrite(p, cv2.cvtColor(top_img, cv2.COLOR_RGB2BGR))
    subprocess.run([sys.executable, HERE + '/rally_header_clean.py', p, d + '/rh_c.png'], check=True, capture_output=True)
    subprocess.run([sys.executable, HERE + '/rally_header_center.py', d + '/rh_c.png'], check=True, capture_output=True)
    out = cv2.cvtColor(cv2.imread(d + '/rh_c_h.png'), cv2.COLOR_BGR2RGB); shutil.rmtree(d)
    return out


def fix_static(A, btn_state, kind, log=print):
    """Button over a part of the screen that never scrolls (header). The real colour of many of those pixels
    can be read elsewhere on the same frame: the screen margins are mirrored left/right, the rally Target card
    is symmetric, and plain rows continue beside the button. Those pixels measure the overlay (when the list
    could not) and are restored exactly; the rest (text, building picture) is inverted with the model."""
    cy, cx = btn_state['c']; R = at.RM
    y0 = max(int(cy) - R - 1, 0); y1 = min(int(cy) + R + 2, H); x0 = max(int(cx) - R - 1, 0); x1 = min(int(cx) + R + 2, W)
    Af = A.astype(np.float32); xs = np.arange(x0, x1)
    cands = [Af[y0:y1, np.clip(1171 - xs, 0, W - 1)]]
    if kind == 'rally' and x1 < 420: cands.append(Af[y0:y1, np.clip(423 - xs, 0, W - 1)])
    win = Af[y0:y1, x1 + 10:x1 + 120] if x0 < W // 2 else Af[y0:y1, x0 - 120:x0 - 10]
    med = np.median(win, axis=1); flat = win.std(axis=1).max(axis=1) < 6
    c3 = np.repeat(med[:, None, :], x1 - x0, axis=1); c3[~flat] = -999
    cands.append(c3); C = np.stack(cands)
    rr = np.hypot(*np.mgrid[y0:y1, x0:x1][::-1] - np.array([cx, cy])[:, None, None]) if False else np.hypot(np.mgrid[y0:y1, x0:x1][0] - cy, np.mgrid[y0:y1, x0:x1][1] - cx)
    def pick(inv, thr):
        d = np.abs(C - inv[None].astype(np.float32)).max(axis=3); j = d.argmin(axis=0)
        best = np.take_along_axis(C, j[None, ..., None], axis=0)[0]; return best, d.min(axis=0) < thr
    model = btn_state['model']
    if model is None:
        inv = at.fix(A, cy, cx, None)[y0:y1, x0:x1]
        for thr in (60, 40, 30):
            tr, ok = pick(inv, thr)
            r_ = at.fit_centre([(Af[y0:y1, x0:x1], tr, ok & (rr < R), y0, x0)], cy, cx, search=3 if thr == 60 else 1)
            if not r_: break
            cy, cx, model = r_; inv = at.invert(A, cy, cx, model)[y0:y1, x0:x1]
        if model is not None:
            btn_state['c'] = (cy, cx); btn_state['model'] = model
            log(f"  AssistiveTouch measured on the header: centre ({cy:.1f}, {cx:.1f}), {model['rings']} rings, residual {model['res']:.1f}")
    G = at.fix(A, cy, cx, model); inv = G[y0:y1, x0:x1]
    tr, ok = pick(inv, 30)
    m = cv2.GaussianBlur((ok & (rr < R + 2)).astype(np.float32), (5, 5), 1)[..., None]
    G[y0:y1, x0:x1] = np.clip(inv * (1 - m) + tr * m, 0, 255).astype(np.uint8)
    return G


def build(F, kind, idx, drop=(), button='auto', log=print):
    K = KIND[kind]; LT, LB, tabx = K['LT'], K['LB'], K['tabx']
    idx = [i for i in idx if F.motion[i] <= 2.5]
    if not idx: return None, None
    # ---- AssistiveTouch
    if button == 'auto': btn = locate_button(F, idx)
    elif button in (None, 'none'): btn = None
    else: btn = tuple(int(v) for v in button.split(','))
    log(f'[{kind}] {len(idx)} usable frames; AssistiveTouch: {btn}')
    fixed = {}; bm = dict(c=btn, model=None)           # centre and overlay model, refined on this recording below
    def fx(i):
        if i not in fixed:
            if len(fixed) > 40: fixed.clear()
            fixed[i] = at.fix(F[i], bm['c'][0], bm['c'][1], bm['model'])
        return fixed[i]
    band = (lambda y: abs(y - btn[0]) <= at.R - 2) if btn else (lambda y: False)
    # ---- detect cards, cluster by name picture
    obs = []                                        # (frame, top, bottom, cluster)
    cent = []; cnt = []
    TB = {i: tabs(F[i], K) for i in idx}
    # a card that is partly above the top of the list shows a shorter tab whose "top" is the edge of the list,
    # not the top of the card: its name would be read in the wrong place and become a card of its own
    hs = [b - t for L in TB.values() for t, b in L if t > LT + 80]
    full_h = int(np.median(hs)) if hs and not K.get('cutok') else 0
    cut_top = 0; still = []
    # cards are founded on still frames first: a card that is being pressed, or a blurred frame, gives a
    # different picture of the same name and must not become a card of its own
    for i in sorted(idx, key=lambda i: (F.motion[i] > 0.6, i)):
        A = F[i]
        for t, b in TB[i]:
            if full_h and t <= LT + 40 and b - t < full_h - 5: cut_top += 1; continue
            s = name_sig(A, t, K.get('sigh', 60))
            sims = [float(s @ (c / max(np.linalg.norm(c), 1e-6))) for c in cent]
            k = int(np.argmax(sims)) if sims else -1
            if k < 0 or sims[k] < 0.875:
                cent.append(s.copy()); cnt.append(1); still.append(F.motion[i] <= 0.6); k = len(cent) - 1
            else:
                cent[k] += s; cnt[k] += 1
            obs.append((i, t, b, k))
    obs.sort(key=lambda o: (o[0], o[1]))
    keep = [k for k in range(len(cent)) if cnt[k] >= (2 if still[k] else 4)]
    lost = [k for k in range(len(cent)) if k not in keep and cnt[k] >= 2]
    if lost: log(f'  {len(lost)} name pictures only seen in moving frames ignored (a pressed or blurred card)')
    if cut_top: log(f'  {cut_top} tabs cut by the top of the list ignored (full tab height {full_h})')
    obs = [o for o in obs if o[3] in keep]
    if not obs: return None, None
    # ---- order
    n = len(cent); bef = np.zeros((n, n), int)
    per = {}
    for i, t, b, k in obs: per.setdefault(i, []).append((t, b, k))
    for i, L in per.items():
        L.sort()
        for a in range(len(L)):
            for c in range(a + 1, len(L)): bef[L[a][2], L[c][2]] += 1
    R = bef > bef.T
    for m in keep: R |= R[:, [m]] & R[[m], :]
    order = sorted(keep, key=lambda k: int(R[:, k].sum()))
    pos = {k: j for j, k in enumerate(order)}
    # ---- heights and the gap constant
    def gap_y(A, b):
        if K['gap'] is None: return None
        for y in range(b, LB - 3):
            if all(near(A[y + q, tabx], K['gap'], 12) for q in range(3)): return y
        return None
    Hh = {}; Hall = {}; deltas = []
    for i, L in per.items():
        for (t, b, k), (t2, b2, k2) in zip(L, L[1:]):
            if pos[k2] == pos[k] + 1:
                Hall.setdefault(k, []).append(t2 - t)
                g = gap_y(F[i], b)
                if g is not None: deltas.append((t2 - 15) - g)
    for k, v in Hall.items():                       # expanded height = most frequent value near the maximum
        top = [x for x in v if x >= max(v) - 3]; Hh[k] = max(set(top), key=top.count)
    delta = int(np.median(deltas)) if deltas else 2
    det = {i: {k for _, _, k in L} for i, L in per.items()}
    rowsig = lambda A, y0, y1: cv2.resize(cv2.cvtColor(A[y0:y1, CMP], cv2.COLOR_RGB2GRAY), (60, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32)
    def infer_height(k, k2):
        """Card k was only seen expanded with its end below the screen: align it with the frames where its
        end shows above the next card (k2)."""
        tops = [(i, t) for i, t, b, kk in obs if kk == k and t + 300 < LB and near(F[i][t + 300, tabx], K['body'], 14)]
        ends = [(i, t) for i, t, b, kk in obs if kk == k2 and k not in det[i] and t - 15 - 100 > LT and near(F[i][t - 90, tabx], K['body'], 14)]
        tops.sort(key=lambda o: (F.motion[o[0]] > 0.6, -o[0])); ends.sort(key=lambda o: (F.motion[o[0]] > 0.6, -o[1]))
        best = None
        for ib, tb in tops[:3]:
            sB = tb - 15; nB = LB - 4 - sB; SB = rowsig(F[ib], sB, sB + nB)
            for ia, t2 in ends[:3]:
                e = t2 - 15; L = e - (LT + 4); SA = rowsig(F[ia], LT + 4, e)
                for Hc in range(max(K.get('coll', 330) + 10, nB - 0), nB + L - 60):
                    r0 = max(Hc - L, 0); r1 = min(Hc, nB)
                    if r1 - r0 < 60: continue
                    d = float(np.abs(SA[r0 - (Hc - L):r1 - (Hc - L)] - SB[r0:r1]).mean())
                    if best is None or d < best[0]: best = (d, Hc)
        return best
    for j, k in enumerate(order[:-1]):
        seen_exp = any(kk == k and t + 300 < LB and near(F[i][t + 300, tabx], K['body'], 14) for i, t, b, kk in obs)
        if seen_exp and Hh.get(k, 0) <= K.get('coll', 330):
            r = infer_height(k, order[j + 1])
            if r and r[0] < 6:
                Hh[k] = r[1]; log(f'  card {j+1}: expanded height {r[1]} found by aligning two frames (fit {r[0]:.1f})')
            else:
                log(f'  ! card {j+1}: expanded but its end was never recorded; kept collapsed ({r})')
    for i, L in per.items():                        # the end of a card whose tab is above the screen
        t, b, k = L[0]
        if pos[k] > 0:
            kp = order[pos[k] - 1]
            if kp not in det[i] and Hh.get(kp):
                obs.append((i, t - Hh[kp], t - Hh[kp] + 200, kp))
    last = order[-1]; cand = []
    for i, t, b, k in obs:
        if k == last:
            g = gap_y(F[i], b)
            if g is not None: cand.append(g + delta - 3 - (t - 15))      # stop before the border of whatever follows
    Hh[last] = int(max(cand)) if cand else 300
    if K['gap'] is None:                              # the last card ends where the panel is plain down to its bottom
        cand = []
        for i, t, b, k in obs:
            if k != last or F.motion[i] > 0.6: continue
            A = F[i]; plain = (np.abs(A[t:LB, 100:1000].astype(int) - np.array(K['body'])).max(axis=(1, 2)) < 16)
            ne = np.where(~plain)[0]
            if len(ne) and ne.max() < LB - t - 12: cand.append(int(ne.max()) + 12 + 15)
        if cand: Hh[last] = max(cand)
        else: log('  ! last card: its end was never recorded (scroll to the very bottom)')
    # ---- compose every card
    cards = []; pending = []
    for k in order:
        Hk = Hh.get(k)
        if not Hk:
            log(f'  ! card {pos[k]+1}: never seen together with the next one'); Hk = 300
        O = []
        for i, t, b, kk in obs:
            if kk != k: continue
            ex = None
            if LT < t + 300 < LB: ex = bool(near(F[i][t + 300, tabx], K['body'], 14))
            O.append(dict(i=i, s=t - 15, ex=ex))
        want = Hk > K.get('coll', 330)
        def lim(o):                                  # last garrison card: the list may end a few rows below LB
            if k == last and kind == 'garrison':
                A = F[o['i']]; yb = next((y for y in range(LB - 40, LB + 40) if near(A[y, 600], BROWN, 10)), None)
                if yb: return yb
            return LB - 4
        O.sort(key=lambda o: (0 if o['ex'] == want else 1 if o['ex'] is None else 2, F.motion[o['i']] > 0.6, -o['i']))
        cmpimg = np.zeros((Hk, CMP.stop - CMP.start, 3), np.float32); cf = np.zeros(Hk, bool)
        acc = []; pend = list(O); progress = True
        while pend and progress:
            progress = False; nxt = []
            for o in pend:
                A = F[o['i']]; r = np.arange(Hk); y = o['s'] + r; ok = (y >= LT + 4) & (y < lim(o))
                if not ok.any(): continue
                ov = ok & cf
                still = F.motion[o['i']] <= 0.6
                if not still:
                    if o['ex'] is not None and o['ex'] != want: continue  # blurred frame: only the expanded test
                elif ov.sum() >= 30:
                    ga = np.diff(cmpimg[ov].mean(axis=2), axis=1); gb = np.diff(A[y[ov], CMP].astype(np.float32).mean(axis=2), axis=1)
                    if (np.abs(ga - gb).mean(axis=1) > 4).sum() >= 8: continue   # another state of the card (edges differ; a tap highlight does not count)
                elif cf.any():
                    nxt.append(o); continue                              # no overlap yet: try later
                new = ok & ~cf
                cmpimg[new] = A[y[new], CMP]; cf |= ok; acc.append(o); progress = True
            pend = nxt
        # Rally: the status (timer -> Arrived) changes while recording; the newest one wins, so the top rows of
        # the card only come from frames that show that same status.
        hdrc = []
        if kind == 'rally':
            vis = [o for o in O if o['s'] + STATUS[2] >= LT + 4 and o['s'] + STATUS[3] < LB - 4]
            if vis:
                new = max(vis, key=lambda o: o['i']); ref = status_sig(F[new['i']], new['s'])
                for o in sorted(vis, key=lambda o: (F.motion[o['i']] > 0.6, -o['i'])):
                    d = np.abs(status_sig(F[o['i']], o['s']) - ref)
                    if float(np.sort(d.ravel())[-20:].mean()) < 8: hdrc.append(o)
        src = [(o, 'top') for o in hdrc] + [(o, 'body' if hdrc else 'all') for o in acc]
        # every row takes its best source: 0 = clean, 1 = close to the top/bottom of the list, 2 = under the
        # AssistiveTouch button (repaired), 3 = last rows of the list area (the panel's rounded corners show);
        # +0.5 when the frame was moving. Earlier frames in `acc` win ties.
        out = np.zeros((Hk, W, 3), np.uint8); bq = np.full(Hk, 9.0); r = np.arange(Hk); late = []
        for o, part in src:
            y = o['s'] + r; lm = lim(o); ok = (y >= LT + 4) & (y < lm)
            if part == 'top': ok &= r < HB
            elif part == 'body': ok &= r >= HB
            q = np.where(np.array([band(v) for v in y]), 2, np.where(y >= LB - 24, 3, np.where((y < LT + 40) | (y >= LB - 40), 1, 0))).astype(float)
            if F.motion[o['i']] > 0.6: q += 0.5
            inb = (q >= 2) & (q < 3)
            if (ok & inb).any(): late.append((o, ok & inb, q))
            sel = ok & ~inb & (q < bq)
            if not sel.any(): continue
            out[sel] = F[o['i']][y[sel]]; bq[sel] = q[sel]
        pending.append((len(cards), k, late, out, bq))
        cards.append(out); continue
    # ---- AssistiveTouch: measure the overlay on this recording (rows under the button that are also seen
    # clean in another frame), then fill the rows that were only ever seen under it
    if btn:
        samples = []; y0 = max(btn[0] - 100, 0); y1 = min(btn[0] + 100, H); x0 = max(btn[1] - 100, 0); x1 = min(btn[1] + 100, W)
        byk = {p[1]: p for p in pending}
        for i in sorted({o[0] for o in obs if F.motion[o[0]] <= 0.3}):
            tr = np.zeros((y1 - y0, x1 - x0, 3), np.float32); ok = np.zeros((y1 - y0, x1 - x0), bool)
            for ii, t, b_, k in obs:
                if ii != i or k not in byk: continue
                _, _, _, out, bq = byk[k]; s = t - 15
                ys = np.arange(max(y0, s, LT + 4), min(y1, s + len(out), LB - 4))
                if not len(ys): continue
                good = bq[ys - s] < 1
                # same state as the composed card? (collapsed / expanded, tap highlight): compare beside the button
                cc = slice(x1 + 20, x1 + 320) if x0 < W // 2 else slice(x0 - 320, x0 - 20)
                good &= np.abs(F[i][ys, cc].astype(np.float32) - out[ys - s][:, cc]).mean(axis=(1, 2)) < 4
                tr[ys[good] - y0] = out[ys[good] - s][:, x0:x1]; ok[ys[good] - y0] = True
            if ok.sum() > 3000: samples.append((F[i][y0:y1, x0:x1].astype(np.float32), tr, ok, y0, x0, i))
        if samples:
            pick = samples[::max(len(samples) // 10, 1)][:12]
            for sh, tr, ok, _, _, i in pick:             # a frame in another state than the truth (tap, timer) would spoil the fit
                pass
            r_ = at.fit_centre([p[:5] for p in pick], btn[0], btn[1])
            if r_ and r_[2]['res'] > 8:
                log(f"  ! AssistiveTouch: measurement not reliable (residual {r_[2]['res']:.1f}); standard table used"); r_ = None
            if r_:
                bm['c'] = (r_[0], r_[1]); bm['model'] = r_[2]; r_[2]['dbg'] = os.environ.get('ATDBG')
                log(f"  AssistiveTouch measured on {len(pick)} frames: centre ({r_[0]:.1f}, {r_[1]:.1f}), {r_[2]['rings']} rings, residual {r_[2]['res']:.1f}")
        if bm['model'] is None: log('  AssistiveTouch: not enough clean rows to measure it; standard table used')
    report = []
    for j, k, late, out, bq in pending:
        r = np.arange(len(out))
        for o, sel0, q in late:
            sel = sel0 & (q < bq)
            if sel.any(): out[sel] = fx(o['i'])[o['s'] + r[sel]]; bq[sel] = q[sel]
        Hk = len(out); want = Hk > K.get('coll', 330)
        O = [dict(i=i, s=t - 15) for i, t, b_, kk in obs if kk == k]; acc = O; hdrc = []
        done = bq < 9; nfix = int(((bq >= 2) & (bq < 3)).sum())
        if k == last and (~done).any() and done.any():         # the list ended before the usual gap: trim
            lastrow = int(np.where(done)[0].max())
            if not (~done)[:lastrow].any(): out = out[:lastrow + 1]; done = done[:lastrow + 1]; Hh[k] = Hk = lastrow + 1; cards[j] = out
        miss = int((~done).sum())
        vis = sorted([o for o in O if o['s'] + 15 > LT + 2], key=lambda o: (F.motion[o['i']] > 0.6, -o['i']))
        label = ocr_name(F[vis[0]['i']], vis[0]['s'] + 15) if vis else ''
        report.append(dict(n=pos[k] + 1, name=label, height=int(Hk), expanded=bool(want), 
                           rows_missing=miss, rows_button_repaired=nfix))
        log(f'  {pos[k]+1:>2} {label[:22]:<22} h={Hk:<4} missing={miss} repaired={nfix}')
    dropi = {int(v) for v in drop}
    kept = [c for j, c in enumerate(cards) if j + 1 not in dropi]
    for r in report: r['dropped'] = r['n'] in dropi
    # ---- header and tail
    stills = [i for i in idx if F.motion[i] <= 0.6] or idx
    hi = stills[-1]; Ah = F[hi]
    if btn and btn[0] - at.R < LT + 25: Ah = fix_static(Ah, bm, kind, log)
    first = order[0]
    # first card at its rest position (a pulled-down list sits lower: ignore it)
    cand = [(t, i) for i, t, b, k in obs if k == first and LT < t <= K['rest'] + 2]
    tops = [c for c in cand if F.motion[c[1]] <= 0.6] or cand or [(t, i) for i, t, b, k in obs if k == first and t > LT]
    t0, i0 = max(tops); A0 = F[i0]
    if btn and LT - at.R < btn[0] < t0 - 15 + at.R: A0 = fx(i0)
    top_img = np.vstack([Ah[:LT], A0[LT:t0 - 15]])           # static header + the list's top padding
    if kind == 'garrison':
        head = header_garrison(top_img, len(top_img))
        tail = None
        for i, t, b, k in sorted(obs, key=lambda o: -o[0]):
            if k != last: continue
            A = F[i]; e = t - 15 + Hh[last]
            yb = next((y for y in range(max(e - 5, LT), H - 100) if near(A[y, 600], BROWN, 10)), None)
            if yb is not None and yb < LB + 30 and e <= yb:
                tail = A[e:yb]; break
        parts = [head] + kept + ([tail] if tail is not None and len(tail) else []) + [np.full((28, W, 3), BROWN, np.uint8)]
    elif kind == 'rally':
        head = header_rally(top_img)
        parts = [head] + kept + [F[stills[-1]][2228:2275]]
    else:                                             # report: title bar, what shows above the first card, cards, panel bottom
        parts = [top_img[462:]] + kept + [F[stills[-1]][LB:LB + 14]]
    img = np.vstack(parts)
    if kind == 'report': img = img[:, 28:1142]
    return img, dict(kind=kind, button=[float(x) for x in bm['c']] if btn else None, button_measured=bool(bm['model']), cards=report, header_frame=os.path.basename(F.files[hi]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--out', required=True)
    ap.add_argument('--kind', choices=['garrison', 'rally', 'report', 'both', 'all'], default='all', help='both = garrison + rally; all = also the battle report')
    ap.add_argument('--t0', type=float); ap.add_argument('--t1', type=float)
    ap.add_argument('--drop', default='', help='rally cards to remove (1-based, comma separated): joined but still marching when the rally left')
    ap.add_argument('--button', default='auto', help="AssistiveTouch: auto | none | cy,cx")
    ap.add_argument('--frames', help='keep/reuse the extracted frames in this folder')
    a = ap.parse_args()
    F = Frames(a.video, a.t0, a.t1, keep=a.frames)
    kinds = [classify(F[i]) for i in range(len(F))]
    print({k: kinds.count(k) for k in set(kinds)})
    meta = json.load(open(a.out + '_cards.json')) if os.path.exists(a.out + '_cards.json') else {}   # garrison and rally often come in two videos
    for kind in (['garrison', 'rally', 'report'] if a.kind == 'all' else ['garrison', 'rally'] if a.kind == 'both' else [a.kind]):
        idx = [i for i, k in enumerate(kinds) if k == kind]
        if len(idx) < 3: continue
        img, rep = build(F, kind, idx, drop=[v for v in a.drop.split(',') if v] if kind == 'rally' else (), button=a.button)
        if img is None: continue
        p = f"{a.out}_{KIND[kind]['tag']}.png"
        cv2.imwrite(p, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
        cv2.imwrite(p.replace('.png', '_preview.jpg'), cv2.cvtColor(cv2.resize(img, (W // 3, img.shape[0] // 3)), cv2.COLOR_RGB2BGR))
        rep['file'] = p; rep['size'] = [int(img.shape[1]), int(img.shape[0])]; meta[kind] = rep
        print('->', p, img.shape)
    other = [i for i, k in enumerate(kinds) if k == 'other']
    meta.setdefault('other_frames', {})[os.path.basename(a.video)] = len(other)
    json.dump(meta, open(a.out + '_cards.json', 'w'), indent=1, ensure_ascii=False)
    if not a.frames: shutil.rmtree(F.dir, ignore_errors=True)


if __name__ == '__main__':
    main()
