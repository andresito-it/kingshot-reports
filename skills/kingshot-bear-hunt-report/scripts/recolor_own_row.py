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
