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
