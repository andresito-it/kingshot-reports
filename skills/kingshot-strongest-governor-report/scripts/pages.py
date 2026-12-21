"""Long ranking pages from the screenshots (one tidy page per PDF page).

usage:
  python3 pages.py stage rows.json out.png        # daily page: Kingdom Personal Ranking -> Stage tab
  python3 pages.py total rows.json out.png        # Kingdom Personal Ranking -> Total tab
  python3 pages.py cross rows.json out.png        # Cross-Kingdom Personal Ranking -> Personal tab
  python3 pages.py kingdom shot.png out.png       # Cross-Kingdom -> Kingdom tab (one screenshot)

rows.json = output of rows.py. Every screenshot is scaled to 1170 px wide first, so all the
coordinates below are on a 1170 x 2532 phone screenshot (iPhone); for other phones check the page
and adjust the crop values in titlebar() / header_*() once.
What it does: keeps the title bar (title centred), the stage label (Stage tab) or the active tab
(Total / Cross / Kingdom), then every ranking card in order, and closes the panel. The user's own
row (the game paints it green) is recoloured like the others, so nobody's row stands out.
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw

W, PITCH, BOT = 1170, 219, 2213
BROWN, PANEL = (99, 79, 56), (239, 230, 207)
_cache = {}


def load(f):
    if f not in _cache:
        im = Image.open(f).convert('RGB')
        s = W / im.width
        if s != 1:
            im = im.resize((W, round(im.height * s)), Image.LANCZOS)
        _cache[f] = (im, s)
    return _cache[f]


# own green row -> cream card colours (affine fit of 4 sample colours)
_src = np.array([[200, 246, 159, 1], [42, 104, 42, 1], [175, 224, 133, 1], [132, 183, 88, 1]], float)
_dst = np.array([[252, 241, 230], [115, 79, 69], [245, 225, 207], [238, 214, 191]], float)
_M = np.linalg.lstsq(_src, _dst, rcond=None)[0]


def degreen(sl):
    a = np.asarray(sl).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (g - r > 25) & (g - b > 40)
    near = (np.abs(a - [200, 246, 159]).sum(-1) < 40) | (np.abs(a - [175, 224, 133]).sum(-1) < 30)
    av = np.zeros_like(m); av[:, 225:400] = True          # avatar column: only near-green pixels
    edge = np.zeros_like(m); edge[:22, :] = True; edge[-30:, :] = True
    m = np.where(av & ~edge, near, m)
    if m.sum() < 5000:
        return sl, False
    flat = a[m]; a[m] = (np.c_[flat, np.ones(len(flat))] @ _M).clip(0, 255)
    return Image.fromarray(a.astype(np.uint8)), True


def titlebar(im, tw):
    """Title bar with the title centred (tw = width of the title text in px)."""
    bar = im.crop((0, 98, W, 232)); ba = np.asarray(bar).copy()
    rowcol = ba[:, 880:900].mean(1).astype(np.uint8)
    txt = bar.crop((150, 0, 150 + tw, 134)); ba[:, 0:150 + tw] = rowcol[:, None, :]
    bar = Image.fromarray(ba); bar.paste(txt, ((W - tw) // 2, 0)); return bar


def strip(color, h):
    return Image.new('RGB', (W, h), color)


def panel_top():
    pt = strip(BROWN, 45); ImageDraw.Draw(pt).rounded_rectangle((18, 0, 1152, 120), radius=36, fill=PANEL, outline=(250, 246, 236), width=3)
    return pt


def panel_end():
    t = strip(BROWN, 40); ImageDraw.Draw(t).rounded_rectangle((18, -80, 1152, 22), radius=36, fill=PANEL, outline=(250, 246, 236), width=3)
    return t


def stack(parts):
    out = Image.new('RGB', (W, sum(p.height for p in parts))); y = 0
    for p in parts:
        out.paste(p, (0, y)); y += p.height
    return out


def header_stage(im, first_top):
    """Title + stage label ("Stage 3: Basic Skills Up"). The stage squares bar (I-VII) is left out."""
    return stack([titlebar(im, 620), strip(BROWN, 40), panel_top(), im.crop((0, 735, W, first_top - 9))])


def header_tab(im, side, tw):
    """Title + only the active tab (side 'L' or 'R'); no Rewards strip."""
    tabs = strip(BROWN, 150)
    tab = im.crop((592, 245, 1132, 382) if side == 'R' else (36, 245, 576, 382))
    tabs.paste(tab, ((W - tab.width) // 2, 148 - tab.height))
    return stack([titlebar(im, tw), tabs, im.crop((0, 380, W, 405))])


def cards(rows):
    out, ref, recol = [], None, []
    for r in rows:
        im, s = load(r['file']); y0 = round(r['top'] * s) - 9; y1 = y0 + PITCH
        if y1 <= BOT:
            c = im.crop((0, y0, W, y1)); ref = c
        else:   # card cut by the own-row bar at the bottom: complete it with the previous card
            part = im.crop((0, y0, W, BOT)); c = Image.new('RGB', (W, PITCH)); c.paste(part, (0, 0))
            c.paste((ref or part).crop((0, part.height, W, PITCH)), (0, part.height))
        c, ch = degreen(c)
        if ch:
            recol.append(r['rank'])
        out.append(c)
    return out, recol


def page(kind, src):
    if kind == 'kingdom':
        im, _ = load(src)
        return stack([header_tab(im, 'R', 765), im.crop((0, 560, W, 2045)), panel_end()]), []
    rows = json.load(open(src))
    im, s = load(rows[0]['file'])
    if kind == 'stage':
        hd = header_stage(im, round(rows[0]['top'] * s))
    elif kind == 'total':
        hd = header_tab(im, 'R', 620)
    else:
        hd = header_tab(im, 'L', 765)
    cs, recol = cards(rows)
    return stack([hd] + cs + [panel_end()]), recol


if __name__ == '__main__':
    kind, src, out = sys.argv[1:4]
    pg, recol = page(kind, src)
    pg.save(out)
    print(kind, pg.size, '· own row recoloured:', recol or 'none')
