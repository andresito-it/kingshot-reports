"""Recolour the screenshot taker's own row (the game shows it in GREEN) to the normal cream colour,
so nobody is highlighted in the PDF. Used by bear_pdf.py when bN.json has "own_green": [shot_index, rank].
Works for ranks 4 and below (ranks 1-3 have medal colours and are never green-recoloured).
"""
import numpy as np
from PIL import Image

SRC = np.array([[200,246,159],[42,104,42],[69,170,42],[105,157,59],[157,206,115],[254,248,243],[177,221,137]], float)
DST = np.array([[252,241,230],[115,79,69],[143,92,38],[206,163,127],[225,193,164],[254,248,243],[240,215,195]], float)
WTS = np.array([40,12,12,10,10,10,6], float)[:, None]
W, *_ = np.linalg.lstsq(np.hstack([SRC, np.ones((7, 1))])*WTS, DST*WTS, rcond=None)   # affine colour map


def recolor(img, cs, avatar_x=(215, 395), x0=45, x1=1125):
    """cs = y centre of the green row in the screenshot. Returns a recoloured copy."""
    a = np.array(img.convert('RGB')).astype(float)
    y0, y1 = int(cs-112), int(cs+112)
    sub = a[y0:y1, x0:x1]; r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    mask = (g > r+1) & (g > b+3)                                   # greenish pixels
    cy = int(cs)-y0
    av = np.zeros(mask.shape, bool); av[cy-70:cy+70, avatar_x[0]:avatar_x[1]] = True
    mask = np.where(av, (g > r+22) & (g > b+45), mask)             # stricter mask on the avatar
    new = np.clip((np.hstack([sub.reshape(-1, 3), np.ones((sub.shape[0]*sub.shape[1], 1))]) @ W).reshape(sub.shape), 0, 255)
    d = np.sqrt(((sub-np.array([200, 246, 159.]))**2).sum(-1))
    new[d < 38] = [251, 243, 232]                                  # light green background -> cream
    sub[mask] = new[mask]; a[y0:y1, x0:x1] = sub
    return Image.fromarray(a.astype('uint8'))


def recolor_like(band, ref):
    """Recolour a green "own" row to look like the same rank on the template (gold / silver / bronze
    medal rows or a plain cream row). Works on any screenshot size: both images are already in page
    coordinates (1170 px wide, same height).
    band: the screenshot row (green), ref: the same row on the clean template."""
    b = np.array(band.convert('RGB')).astype(float); r = np.array(ref.convert('RGB')).astype(float)
    h, w, _ = b.shape
    R, G, B = b[..., 0], b[..., 1], b[..., 2]
    # background of the medal row without the template's own text, column by column (inner part)
    m0, m1 = int(h*0.22), int(h*0.78)
    bg = r.copy(); bg[m0:m1] = np.percentile(r[m0:m1], 85, axis=0, keepdims=True)   # brightest = no text
    # light green background of the screenshot row
    light = (G > 200) & (G - R > 25) & (G - B > 45)
    gcol = np.median(b[light], axis=0) if light.any() else np.array([200, 245, 160.])
    dist = np.sqrt(((b - gcol)**2).sum(-1))
    fg_w = np.clip((dist - 18) / 55, 0, 1)[..., None]               # 0 = background, 1 = content
    # damage text colour of the reference row (darker, saturated pixels on the right half)
    zone = r[int(h*0.5):int(h*0.85), 430:1100].reshape(-1, 3)
    bgz = np.median(zone, axis=0)
    dark = zone[(zone.sum(1) < bgz.sum() - 150) & (zone.max(1) - zone.min(1) > 60)]
    tcol = np.median(dark, axis=0) if len(dark) > 50 else np.array([120, 80, 60.])
    # green text / frame -> reference text colour, keeping its light-dark shading
    greenish = ((G - R > 15) & (G - B > 15))[..., None]
    lum = b.mean(-1, keepdims=True)
    gtxt = b[(G - R > 15) & (G - B > 15) & (dist > 60)]
    ref_l = gtxt.mean() if len(gtxt) else 100.0
    recol = np.clip(tcol * (lum / max(ref_l, 1)), 0, 255)
    fg = np.where(greenish, recol, b)
    out = bg * (1 - fg_w) + fg * fg_w
    # keep the template's own top/bottom card edges
    out[:m0 // 2] = r[:m0 // 2]; out[h - (h - m1) // 2:] = r[h - (h - m1) // 2:]
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


def _avatar_alpha(dist, lo, span):
    """matte of an avatar from its distance to the row background: soft at the outer edge, fully solid inside
    (anything the background cannot reach from the border of the crop, 2 px in from the edge)"""
    from PIL import ImageDraw, ImageFilter
    al = np.clip((dist - lo)/span, 0, 1)
    solid = Image.fromarray(np.pad(((al > 0.5)*255).astype(np.uint8), 1)).copy(); ImageDraw.floodfill(solid, (0, 0), 128)
    inside = Image.fromarray(((np.array(solid) != 128)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))
    return np.where(np.array(inside)[1:-1, 1:-1] > 0, 1.0, al)


def own_plain(green, plain):
    """Green "own" row (rank 4 or lower) -> plain cream row, for any screenshot size.
    green: the own row, plain: a neighbouring plain row of the same screenshot, both as page bands (1170 px wide,
    same height). The card, its edges and the rank box come from the plain row; only the rank digits, the avatar
    (soft matte against the green) and the two text lines (ink lifted from the green, drawn in the plain row's
    own text colours) are taken from the green row. Cleaner than recolor_like, which darkens the text."""
    g = np.array(green.convert('RGB')).astype(float); p = np.array(plain.convert('RGB')).astype(float)
    h = g.shape[0]; s = h/223.0; Y = lambda v: int(round(v*s))
    GBG = np.median(g[Y(20):Y(27), 500:1000].reshape(-1, 3), axis=0)      # green background
    PBG = np.median(p[Y(20):Y(27), 500:1000].reshape(-1, 3), axis=0)      # cream background
    o = p.copy(); o[Y(20):Y(193), 250:1093] = PBG                         # plain card without its content
    # above / below the content area the neighbour's tall avatar frame can show (drips, points): card colour of column 446 there
    for ya, yb in ((0, Y(20)), (Y(193), h)): o[ya:yb, 245:441] = p[ya:yb, 446:447]
    # rank digits: inside of the rank box (same box colour in both rows)
    bx0, by0, bx1, by1 = 97+8, Y(40)+8, 241-8, Y(184)-8
    o[by0:by1, bx0:bx1] = g[by0:by1, bx0:bx1]
    # text lines: ink alpha against the green, drawn with the plain row's text colours
    def ink(a, bg, tc=None, pct=1.5):
        d = a - bg
        if tc is None:
            dist = np.sqrt((d**2).sum(-1)); tc = a[dist >= np.percentile(dist, 100-pct)].mean(0)
        v = tc - bg; return np.clip((d*v).sum(-1)/max((v*v).sum(), 1), 0, 1), tc
    for (ya, yb) in ((Y(50), Y(112)), (Y(116), Y(182))):
        _, tcp = ink(p[ya:yb, 436:1090], PBG)                              # colour of that line on the plain row
        al, _ = ink(g[ya:yb, 436:1090], GBG)
        reg = o[ya:yb, 436:1090]; reg[:] = reg*(1-al[..., None]) + tcp*al[..., None]
    # avatar: soft matte by distance to the green (only inside the card, where the background is flat green),
    # holes inside the avatar filled, colours cleaned of the green fringe
    ax0, ax1, ay0, ay1 = 250, 436, Y(20), Y(203)
    a = g[ay0:ay1, ax0:ax1]; rb = np.repeat(GBG[None, None], ay1-ay0, axis=0)
    rb[Y(188)-ay0:] = np.median(g[Y(188):ay1, 600:1000], axis=1)[:, None, :]      # the green darkens towards the bottom edge
    dist = np.sqrt(((a - rb)**2).sum(-1))
    al = _avatar_alpha(dist, 14, 42)
    fg = np.clip((a - (1-al[..., None])*rb)/np.maximum(al[..., None], 0.25), 0, 255)
    reg = o[ay0:ay1, ax0:ax1]; reg[:] = reg*(1-al[..., None]) + fg*al[..., None]
    return Image.fromarray(np.clip(o, 0, 255).astype('uint8'))


def _colbg(a, s=1.0):
    """background of a card column by column (cards have a left-to-right gradient): median of the rows above the
    texts; under the avatar (columns 238..446) a straight line between both sides, so a glow or a tall frame
    does not leak into it"""
    top = np.median(a[int(round(20*s)):int(round(27*s))], axis=0).copy()
    l = top[234:240].mean(0); r = top[444:450].mean(0)
    t = ((np.arange(238, 446) - 238)/(446 - 238))[:, None]; top[238:446] = l*(1 - t) + r*t
    return top


def make_medal_card(band):
    """empty card of a medal row (rank 1, 2 or 3) from a real row at page scale: the medal and the card stay,
    the avatar and the texts are wiped with the card's own gradient. Returns (card image, name colour, damage colour).
    Run once per medal with a sharp screenshot and keep the result in the kit (templates/medal_cards/)."""
    a = np.array(band.convert('RGB')).astype(float); h = a.shape[0]; s = h/223.0; Y = lambda v: int(round(v*s))
    bg = _colbg(a, s); cols = []
    for (ya, yb) in ((Y(50), Y(112)), (Y(116), Y(182))):
        reg = a[ya:yb, 436:1090]; d = reg - bg[None, 436:1090]; dist = np.sqrt((d**2).sum(-1))
        cols.append([round(float(v), 1) for v in reg[dist >= np.percentile(dist, 98.5)].mean(0)])
    a[Y(20):Y(193), 240:1093] = bg[None, 240:1093]
    # above and below the content area a glow can still show next to the avatar: straight line between both sides, row by row
    t = ((np.arange(238, 446) - 238)/(446 - 238))[None, :, None]
    for ya, yb in ((6, Y(20)), (Y(193), h - 6)):
        l = a[ya:yb, 233:238].mean(1)[:, None, :]; r = a[ya:yb, 446:451].mean(1)[:, None, :]
        a[ya:yb, 238:446] = l*(1 - t) + r*t
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8')), cols[0], cols[1]


def own_medal(green, card, name_rgb, dmg_rgb):
    """Green "own" row at rank 1, 2 or 3 -> real gold / silver / bronze row.
    green: the own row as a page band; card: the empty medal card of that rank (make_medal_card), same size;
    name_rgb / dmg_rgb: text colours of that medal row. The avatar (soft matte against the green) and the two
    text lines (ink lifted from the green) are drawn on the card, which keeps its real gradient and medal."""
    g = np.array(green.convert('RGB')).astype(float)
    o = np.array(card.convert('RGB')).astype(float)
    if o.shape[0] > g.shape[0]: o = o[:g.shape[0]]                          # bands are 222 or 223 px high
    elif o.shape[0] < g.shape[0]: o = np.vstack([o, np.repeat(o[-1:], g.shape[0] - o.shape[0], axis=0)])
    h = g.shape[0]; s = h/223.0; Y = lambda v: int(round(v*s))
    gb = _colbg(g, s)                                                       # the green also has a gradient
    for (ya, yb), tc in (((Y(50), Y(112)), name_rgb), ((Y(116), Y(182)), dmg_rgb)):
        reg_g = g[ya:yb, 436:1090]; bg = gb[None, 436:1090]; d = reg_g - bg
        dist = np.sqrt((d**2).sum(-1)); tg = reg_g[dist >= np.percentile(dist, 98.5)].mean(0)      # ink colour on the green
        v = tg[None, None, :] - bg; al = np.clip((d*v).sum(-1)/np.maximum((v*v).sum(-1), 1), 0, 1)
        al = np.clip((al - 0.06)/0.88, 0, 1)
        reg = o[ya:yb, 436:1090]; reg[:] = reg*(1 - al[..., None]) + np.asarray(tc, float)*al[..., None]
    ax0, ax1, ay0, ay1 = 244, 434, Y(20), Y(203)                           # stops before the text (x 436)
    a = g[ay0:ay1, ax0:ax1]; bg = gb[None, ax0:ax1]; dist = np.sqrt(((a - bg)**2).sum(-1))
    al = _avatar_alpha(dist, 30, 36)                                        # tight: no green hairline around light frames
    fg = np.clip((a - (1 - al[..., None])*bg)/np.maximum(al[..., None], 0.5), 0, 255)
    reg = o[ay0:ay1, ax0:ax1]; reg[:] = reg*(1 - al[..., None]) + fg*al[..., None]
    return Image.fromarray(np.clip(o, 0, 255).astype('uint8'))
