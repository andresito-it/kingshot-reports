"""Helpers to rebuild ranking rows of players who are in the MAIL but no longer in the Damage Ranking.

When does this happen? A player leaves the alliance after the bear and before the screenshots are taken.
The mail still lists the top 10 with everybody and its total is right, but the Damage Ranking panel no
longer shows that player: a row is missing and every row below it shows a rank one too low.
The data (ranks and damage) then comes from the mail, and the PDF page is put together by hand with
these helpers: the missing rows are rebuilt from the mail, and the captured rows get the rank box of
their real rank. Step by step, with a full example: references/missing_from_ranking.md

Everything here works at PAGE scale: the 1170 px wide PDF page. A "band" is one ranking row at page
scale (1170 x ~223 px). Needs OpenCV besides Pillow and NumPy:  pip install opencv-python-headless

What is taken from where
- avatar and damage digits: from the mail (scaled; the mail draws them bigger)
- player name: put together glyph by glyph from REAL ranking rows (same weight and size as the other rows;
  the mail's name is bolder, so scaling it looks wrong), each glyph placed where the mail puts it
- card, rank box, "[TAG]" and "Damage Points:" prefixes: from real ranking rows of the same day

The Mail class and the default scales were measured on iPhone mails 1170 to 1182 px wide. For another
size, measure the same things once on a player who is both in the mail and in the ranking.
"""
import os, sys, glob
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bear_pdf as B

P = B.DST_PITCH                                   # row pitch on the page
BG = np.array([252, 241, 230.])                   # plain row background (page)
MBG = np.array([250, 236, 220.])                  # mail background
BOX = (97, 40, 241, 184)                          # rank box inside a band
NAME_Y = (50, 112); DMG_Y = (116, 182)            # the two text lines inside a band
TX0, TX1 = 436, 1090                              # text columns inside a band
AVATAR_SCALE = 0.7245                             # mail avatar -> page
DIGIT_SCALE = 1.088                               # mail damage digits -> page (mean of 5 players, 1.080-1.095)


def load_tpl(kit, trap):
    """page template of a trap (1, 2, 3 or 'mega') and the y centre of rank 1 on it"""
    t = Image.open(glob.glob(os.path.join(kit, 'templates', f'page_{B.tag(trap)}_*rows.*'))[0]).convert('RGB')
    return t, B.boxes(np.array(t), P)[0] - 3*P


class Shot:
    """one Damage Ranking screenshot. first_box_rank = the rank SHOWN in its first plain rank box
    (4 on the first screenshot, because ranks 1-3 are medals)."""
    def __init__(s, f, first_box_rank):
        s.im = Image.open(f).convert('RGB'); s.g = B.SIZES[s.im.size]
        bx = B.boxes(np.array(s.im), s.g['P'], s.g.get('bx', 125), s.g.get('bh', 100)); s.c0 = bx[0]; s.r0 = first_box_rank

    def band(s, shown_rank):
        """the row that SHOWS that rank, as a page band"""
        g = s.g; cs = s.c0 + (shown_rank - s.r0)*g['P']; h = int(round(P))
        return s.im.transform((1170, h), Image.AFFINE,
                              (1/g['SX'], 0, g['X0'] - 75/g['SX'], 0, 1/g['SY'], cs - (h/2)/g['SY']), resample=Image.BICUBIC)


def alpha_of(crop, bg, tc=None, pct=1.5):
    """ink alpha of a crop over background bg (one colour, or one colour per column for gradient cards).
    Returns (alpha, text colour); pass tc to force the text colour."""
    a = np.array(crop.convert('RGB')).astype(float); bg = np.asarray(bg, float)
    if bg.ndim == 2: bg = bg[None, :, :]
    d = a - bg
    if tc is None:
        dist = np.sqrt((d**2).sum(-1)); th = np.percentile(dist, 100 - pct); tc = a[dist >= th].mean(0)
    v = np.asarray(tc, float) - bg
    return np.clip((d*v).sum(-1)/np.maximum((v*v).sum(-1), 1), 0, 1), np.asarray(tc, float)


def bbox(al, th=0.3):
    ys, xs = np.where(al > th); return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def largest_cc(m):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    return m if n <= 1 else (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)


def put_alpha(out, al, x, y, col):
    """draw ink alpha `al` on the float array `out` at (x, y) (sub-pixel) in colour col (or one colour per column)"""
    xi, yi = int(np.floor(x)), int(np.floor(y)); fx, fy = x - xi, y - yi
    if fx > 0.02 or fy > 0.02:
        al = cv2.warpAffine(al.astype(np.float32), np.float32([[1, 0, fx], [0, 1, fy]]), (al.shape[1] + 1, al.shape[0] + 1), flags=cv2.INTER_LINEAR)
    h, w = al.shape; reg = out[yi:yi+h, xi:xi+w]; a = al[:reg.shape[0], :reg.shape[1], None]; col = np.asarray(col, float)
    if col.ndim == 2: col = col[None, xi:xi+reg.shape[1], :]
    reg[:] = reg*(1 - a) + col*a


def comps(al, th=0.5, SS=4, minarea=6):
    """glyph boxes of a text-line alpha, left to right (dots and accents joined to their letter)"""
    big = cv2.resize(al.astype(np.float32), (al.shape[1]*SS, al.shape[0]*SS), interpolation=cv2.INTER_CUBIC)
    n, lab, st, _ = cv2.connectedComponentsWithStats((big > th).astype(np.uint8), 8); bl = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a < minarea*SS*SS: continue
        bl.append(dict(x0=x/SS, x1=(x+w)/SS, y0=y/SS, y1=(y+h)/SS, ids=[k]))
    bl.sort(key=lambda b: b['x0']); out = []
    for b in bl:
        if out:
            p = out[-1]; ov = min(p['x1'], b['x1']) - max(p['x0'], b['x0']); small = min(p['x1'] - p['x0'], b['x1'] - b['x0'])
            if ov > 0.6*small and (b['y1'] <= p['y0'] + 1 or p['y1'] <= b['y0'] + 1):
                p.update(x0=min(p['x0'], b['x0']), x1=max(p['x1'], b['x1']), y0=min(p['y0'], b['y0']), y1=max(p['y1'], b['y1']), ids=p['ids'] + b['ids']); continue
        out.append(b)
    return out, lab, SS


def first_diff(a1, a2):
    """x where two text-line alphas stop being equal (= end of the shared prefix, e.g. the "[TAG]")"""
    w = min(a1.shape[1], a2.shape[1]); d = np.abs(a1[:, :w] - a2[:, :w]).max(0); x = int(np.where(d > 0.45)[0][0]); c = (a1 > 0.22).any(0)
    while x > 0 and c[x-1]: x -= 1
    return x


def line_alpha(b, yy, bg=BG, tc=None):
    return alpha_of(b.crop((TX0, yy[0], TX1, yy[1])), bg, tc)[0]


def glyphs_of(al_name, th=0.5):
    """glyph list of a name-line alpha that starts after the tag: alpha crop, width, centre, top/bottom rows"""
    c, lab, SS = comps(al_name, th); out = []
    for g in c:
        m = np.isin(lab, g['ids']).astype(np.uint8); m = cv2.dilate(m, np.ones((2*SS+1, 2*SS+1), np.uint8))
        m = cv2.resize(m.astype(np.float32), (al_name.shape[1], al_name.shape[0]), interpolation=cv2.INTER_AREA) > 0.01
        xa = max(0, int(np.floor(g['x0'])) - 2); xb = min(al_name.shape[1], int(np.ceil(g['x1'])) + 2)
        rows = np.where(((al_name*m)[:, xa:xb] > 0.5).any(1))[0]
        out.append(dict(al=(al_name*m)[:, xa:xb], cx=(g['x0'] + g['x1'])/2 - xa, w=g['x1'] - g['x0'], c=(g['x0'] + g['x1'])/2, top=rows[0], bot=rows[-1]))
    return out


def strip_bracket(gl):
    """drop a leading "]" that belongs to the tag (it hangs below the baseline and is narrow)"""
    return gl[1:] if gl and gl[0]['bot'] >= 47 and gl[0]['w'] < 14 else gl


def name_after_tag(b, other):
    """name-line alpha of band b after the tag, and its x on the band. `other` = another band of the same
    screenshot with the same tag: the tag is whatever the two name lines share."""
    a1 = line_alpha(b, NAME_Y); a2 = line_alpha(other, NAME_Y); x = first_diff(a1, a2); return a1[:, x:], TX0 + x


class Mail:
    """the mail's top-10 list. first_rank_center = y of the centre of rank 1's row on the mail screenshot,
    pitch = distance between rows (measure both by hand). text_x / avatar_x = columns of the text and of the
    avatar on the mail (defaults: 1170-1182 px wide iPhone mail)."""
    def __init__(s, f, first_rank_center, pitch, text_x=(425, 1130), avatar_x=(190, 420)):
        s.im = Image.open(f).convert('RGB'); s.c1 = first_rank_center; s.p = pitch; s.tx = text_x; s.ax = avatar_x

    def C(s, n): return s.c1 + s.p*(n - 1)

    def name(s, n):
        c = s.C(n); y0 = int(c - 82); a, _ = alpha_of(s.im.crop((s.tx[0], y0, s.tx[1], int(c - 8))), MBG); return a, s.tx[0], y0 - c

    def centres(s, n, th=0.7):
        """x centres of the glyphs of rank n's name line (tag included), on the mail"""
        a, x0, _ = s.name(n); c, _, _ = comps(a, th=th); return [x0 + (g['x0'] + g['x1'])/2 for g in c]

    def digits(s, n):
        c = s.C(n); y1 = int(c + 2); aD, _ = alpha_of(s.im.crop((s.tx[0], y1, s.tx[1], int(c + 78))), MBG)
        cc = (aD > 0.25).any(0); xs = np.where(cc)[0]; gaps = [(xs[i], xs[i+1]) for i in range(len(xs) - 1) if xs[i+1] - xs[i] >= 9]
        gx = [g for g in gaps if g[0] > 200][0]; sub = aD[:, gx[1]:]; bx = bbox(sub)
        return dict(al=sub[bx[1]:bx[3], bx[0]:bx[2]], x=s.tx[0] + gx[1] + bx[0], y=y1 + bx[1] - c)

    def avatar(s, n):
        c = s.C(n); ax0, ay0 = s.ax[0], int(c - 114); a = np.array(s.im.crop((ax0, ay0, s.ax[1], int(c + 114)))).astype(np.uint8)
        dist = np.sqrt(((a.astype(float) - MBG)**2).sum(-1)); ff = (dist < 14).astype(np.uint8); h, w = ff.shape; mask = np.zeros((h+2, w+2), np.uint8)
        for px in range(0, w, 4):
            for py in (0, h-1):
                if ff[py, px] == 1: cv2.floodFill(ff, mask, (px, py), 2)
        for py in range(0, h, 4):
            for px in (0, w-1):
                if ff[py, px] == 1: cv2.floodFill(ff, mask, (px, py), 2)
        m = (ff != 2).astype(np.uint8); m[:2] = 0; m[-2:] = 0       # the row separators of the mail can touch tall frames
        m = largest_cc(m); ys, xs = np.where(m > 0); bx = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        return dict(img=a[bx[1]:bx[3], bx[0]:bx[2]], m=m[bx[1]:bx[3], bx[0]:bx[2]].astype(float), x=ax0 + bx[0], y=ay0 + bx[1] - c, dist=dist[bx[1]:bx[3], bx[0]:bx[2]])


def cleared(b, bg=None):
    """a band with its avatar and texts wiped (float array). bg: one colour per column for gradient cards (colbg)"""
    a = np.array(b.convert('RGB')).astype(float)
    if bg is None: a[20:193, 250:1093] = BG
    else: a[20:193, 250:1093] = bg[None, 250:1093]
    return a


def colbg(b):
    """background colour of a card, column by column (medal cards have a horizontal gradient)"""
    return np.median(np.array(b.convert('RGB')).astype(float)[20:27], axis=0)


def put_avatar(o, av, centre=(341, 113, 305, -1), scale=AVATAR_SCALE, glow=False):
    """paste a Mail.avatar() on the band array o. centre = (page x, page y, mail x, mail y relative to the row
    centre) of the same point of an avatar seen in both places. glow: frames with a soft glow (matte by
    distance to the mail background)."""
    m0 = av['m']*np.clip((av['dist'] - 5)/20, 0, 1) if glow else av['m']
    w = int(round(av['img'].shape[1]*scale)); h = int(round(av['img'].shape[0]*scale))
    img = cv2.resize(av['img'], (w, h), interpolation=cv2.INTER_AREA).astype(float)
    m = cv2.resize(m0.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); m = m if glow else np.clip((m - 0.35)/0.6, 0, 1)
    cx = centre[0] + scale*(av['x'] + av['img'].shape[1]/2 - centre[2]); cy = centre[1] + scale*(av['y'] + av['img'].shape[0]/2 - centre[3])
    xi, yi = int(round(cx - w/2)), int(round(cy - h/2)); reg = o[yi:yi+h, xi:xi+w]; reg[:] = reg*(1 - m[..., None]) + img*m[..., None]


def put_digits(o, md, col, DX, DY, scale=DIGIT_SCALE):
    """draw a Mail.digits() on the band array o. DX = (page x, mail x), DY = (page y, mail y) of the damage
    digits of a player seen in both places."""
    al = md['al']; r = np.clip(cv2.resize(al.astype(np.float32), (int(round(al.shape[1]*scale)), int(round(al.shape[0]*scale))), interpolation=cv2.INTER_CUBIC), 0, 1)
    put_alpha(o, r, DX[0] + scale*(md['x'] - DX[1]), DY[0] + scale*(md['y'] - DY[1]), col)


def name_line(mail_centres, spec, glyphs, KX):
    """a name line (alpha, TX0..TX1 wide) made of real ranking glyphs.
    mail_centres: Mail.centres(rank) of the name to write; spec: one (word, index) per glyph, saying which
    glyph of which captured word to use; glyphs: {word: glyphs_of(...)}; KX: np.polyfit(mail centres, page
    centres, 1) of a player seen in both places."""
    assert len(mail_centres) == len(spec), (len(mail_centres), len(spec))
    line = np.zeros((NAME_Y[1] - NAME_Y[0], TX1 - TX0), np.float32)
    for c, (w, i) in zip(mail_centres, spec):
        g = glyphs[w][i]; x = np.polyval(KX, c) - TX0 - g['cx']; xi = int(np.floor(x)); fx = x - xi; a = g['al'].astype(np.float32)
        if fx > 0.02: a = cv2.warpAffine(a, np.float32([[1, 0, fx], [0, 1, 0]]), (a.shape[1] + 1, a.shape[0]), flags=cv2.INTER_LINEAR)
        reg = line[:, xi:xi+a.shape[1]]; reg[:] = np.maximum(reg, a)
    return line
