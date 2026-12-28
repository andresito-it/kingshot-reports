"""Alliance Mobilization screenshots -> page2.png (results screen) and page3.png (both rankings as one long page).

usage:  python3 ranking_pages.py screens.json

screens.json:
{
  "dir": "/path/",                                    folder of the screenshots (optional)
  "results": "tally.png",                             the event screen with the trophies (optional)
  "personal": [["a.png", 1], ["b.png", 4], ...],      screenshot, rank of its FIRST WHOLE card (read it by eye)
  "alliance": [["k.png", 1], ["l.png", 4], ...],
  "keep_own_green": false                             true = leave your own personal card green, as the game shows it
}
The first screenshot of each list must be scrolled to the very top (rank 1). Leave duplicates out.

Also writes list_personal.png, list_alliance.png and a check sheet of each (*_check.png): the red number must be
the rank of every card.

Why the ranks: cards look alike every ~219 px, so matching by similarity alone can jump a whole card and repeat or
lose a strip. The offset comes from the ranks and the card pitch; similarity only refines it +-6 px.
Measured on iPhone 1170 x 2532.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw

VY0, VY1 = 1016, 1863                      # part of the screen that scrolls
GAP = np.array([255, 248, 243])            # colour between cards
TAN = (217, 203, 180)
PITCH = 219.4


def load(cfg, name):
    im = Image.open(os.path.join(cfg.get('dir', ''), name)).convert('RGB')
    if im.size != (1170, 2532):
        raise SystemExit(f'{name}: {im.size[0]} x {im.size[1]}. run fit_screen.py on it first (SKILL.md, "Other phones")')
    return np.array(im)


def gaps(v): return (np.abs(v[:, 500:1050].astype(int) - GAP).max(2) <= 5).all(1)


def tops(v):
    p = gaps(v); return [y for y in range(4, len(p)) if p[y - 1] and not p[y]]


def stitch(cfg, items):
    v = [load(cfg, f)[VY0:VY1] for f, _ in items]; first = [r for _, r in items]; H = len(v[0])
    if first[0] != 1: raise SystemExit('the first screenshot must show rank 1')
    t0 = [y for y in tops(v[0]) if y > 100]
    top = [t0[0] - PITCH if t0 else 0] + [tops(x)[0] for x in v[1:]]
    off = [0]
    for i in range(1, len(v)):
        a, b = v[i - 1], v[i]; df = None
        d = d0 = round(top[i - 1] + PITCH * (first[i] - first[i - 1]) - top[i])
        if d0 <= 0: raise SystemExit(f'{items[i][0]}: it does not go further down than the one before (check its first rank)')
        if d0 > H + 20: raise SystemExit(f'cards missing between {items[i-1][0]} and {items[i][0]}: ask for one more screenshot')
        if H - d0 >= 14:
            df, d = min((float(np.abs(a[x + 2:H - 2, 60:1110].astype(int) - b[2:H - x - 2, 60:1110]).mean()), x)
                        for x in range(max(3, d0 - 6), min(d0 + 7, H - 6)))
        off.append(off[-1] + d)
        print(f'  {items[i][0]}: offset {d}, overlap {H - d}' + (f', difference {df:.2f}' if df is not None else '')
              + ('   <-- CHECK THIS JOIN' if df is None or df > 6 else ''))
    out = np.zeros((off[-1] + H, 1170, 3), np.uint8); done = np.zeros(len(out), bool); n = len(v)
    for i, (x, o) in enumerate(zip(v, off)):      # the first and last 2 rows of the list are a gradient: not pasted at the joins
        a, b = (0 if i == 0 else 2), (H if i == n - 1 else H - 2)
        out[o + a:o + b] = x[a:b]; done[o + a:o + b] = True
    for y in np.where(~done)[0]: out[y] = out[y - 1]
    return out


def unhighlight(lst):
    """The game shows your own card in green: recolour it like the others (nobody stands out)."""
    c = lst.astype(int); r, g, b = c[:, :, 0], c[:, :, 1], c[:, :, 2]
    green = (g - r > 12) & (g - b > 25) & (g > 200)                            # g - b leaves the blue card of rank 2 alone
    rows = np.where(green[:, 500:1050].sum(1) > 250)[0]
    if len(rows) == 0: return lst                                              # not in this list, or in the top 3
    y0, y1 = rows.min(), rows.max(); sgn = 1 if y1 + 420 < len(lst) else -1    # reference: the card next to it
    a0, a1 = max(0, y0 - 8), min(len(lst), y1 + 9); out = c.copy()
    bg = np.median(c[y0 + 60:y0 + 90, 1055:1085].reshape(-1, 3), axis=0)
    for y in range(a0, a1):
        ry = min(max(y + sgn * 219, 0), len(lst) - 1); ref = np.median(c[ry, 1055:1085], axis=0)
        own = np.median(c[y, 1055:1085], axis=0)
        near = np.abs(c[y] - own).max(1) <= 10; near[:70] = near[1100:] = False
        near[262:445] &= (g[y] - b[y] > 50)[262:445]                           # around the avatar: only the flat green
        out[y, near] = ref
        ink = np.array([146, 96, 52.0]) if y - y0 > 92 else np.array([116, 79, 71.0])          # missions line / name and points
        dark = 75.0 if y - y0 > 92 else 38.0
        t = (g[y] - r[y] > 4) & (g[y] - b[y] > 4) & ~near; t[:440] = False; t[1100:] = False
        if y0 + 8 < y < y1 - 12:
            pt = t.copy(); pt[:850] = False; t[850:] = False
            for m, k, d in ((t, ink, dark), (pt, np.array([116, 79, 71.0]), 38.0)):
                if m.any():
                    al = np.clip((bg[0] - r[y][m]) / (bg[0] - d), 0, 1)[:, None]; out[y, m] = ref + (k - ref) * al
        else:
            t = (g[y] - r[y] > 4) & (g[y] - b[y] > 4); t[:70] = t[1100:] = False; out[y, t] = ref
    for x0, x1 in ((66, 118), (1050, 1106)):                                   # rounded corners and borders: from the reference card
        out[a0:a1, x0:x1] = c[np.clip(np.arange(a0, a1) + sgn * 219, 0, len(lst) - 1), x0:x1]
    q = np.median(c[y0 + 45 + sgn * 219:y0 + 60 + sgn * 219, 115:130].reshape(-1, 3), axis=0)  # rank badge
    w = np.median(c[y0 + 45:y0 + 60, 115:130].reshape(-1, 3), axis=0); bd = out[y0 + 15:y1 - 15, 100:255]
    m = np.abs(c[y0 + 15:y1 - 15, 100:255] - w).max(2) <= 40; bd[m] = q
    e = (bd[:, :, 1] - bd[:, :, 0] > 3) & (bd[:, :, 1] - bd[:, :, 2] > 3)               # green rim of the number
    lum = bd[:, :, 1][e][:, None]; bd[e] = np.where(lum > 190, q, np.repeat(lum * 0.8, 3, 1))
    e = (np.abs(bd - bd[:, :, 1:2]).max(2) > 3) & (bd[:, :, 1] >= bd[:, :, 0]) & (bd[:, :, 1] >= bd[:, :, 2]); bd[e] = q
    return out.clip(0, 255).astype(np.uint8)


def card_tops(lst):
    t = [0]
    for y in tops(lst):
        if y - t[-1] > 100: t.append(y)
    return t


def check_sheet(lst, out, per=21):
    t = card_tops(lst); im = Image.fromarray(lst); cols = -(-len(t) // per)
    s = Image.new('RGB', (cols * 580, per * 108), 'white'); d = ImageDraw.Draw(s)
    for i, y in enumerate(t):
        x, yy = (i // per) * 580, (i % per) * 108
        s.paste(im.crop((40, max(0, y - 4), 1130, y + 208)).resize((545, 106)), (x + 30, yy)); d.text((x + 4, yy + 45), str(i + 1), fill=(200, 0, 0))
    s.save(out); return len(t)


def long_page(cfg, pers, alli):
    """title and tabs + personal ranking + separator with only the 'Alliance Ranking' tab + alliance ranking."""
    p = load(cfg, cfg['personal'][0][0]); a = load(cfg, cfg['alliance'][0][0]) if alli is not None else None
    parts = [p[330:705], p[908:1016], pers]                                    # without the 'Ranking / View' banner
    clean = VY0 + int(np.where(gaps(p[VY0:VY1]))[0][5]); last = p
    if a is not None:
        band = a[549:705].copy(); tab = a[573:688, 592:1106].copy()
        band[:139, 46:1125] = TAN; x = (1170 - tab.shape[1]) // 2; band[24:139, x:x + tab.shape[1]] = tab
        parts += [np.repeat(p[clean:clean + 1], 17, 0), band, a[908:1016], alli]; last = load(cfg, cfg['alliance'][-1][0])
    parts.append(last[2098:2182])
    return np.concatenate(parts, 0)


if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1], encoding='utf-8')); L = {}
    for name in ('personal', 'alliance'):
        if not cfg.get(name): continue
        print(name); lst = stitch(cfg, cfg[name])
        if name == 'personal' and not cfg.get('keep_own_green'): lst = unhighlight(lst)
        L[name] = lst; Image.fromarray(lst).save(f'list_{name}.png')
        n = check_sheet(lst, f'list_{name}_check.png'); sp = sorted(set(np.diff(card_tops(lst)[1:]).tolist()))
        print(f'  {n} cards, spacing {sp}' + ('' if all(215 <= x <= 223 for x in sp) else '   <-- WRONG SPACING, check the first ranks'))
        print(f'  look at list_{name}_check.png: the red number must be the rank of each card')
    if cfg.get('results'):                                                      # without the empty brown area at the bottom
        b = load(cfg, cfg['results']); Image.fromarray(np.concatenate([b[414:2160], b[2392:2462]], 0)).save('page2.png'); print('page2.png')
    if 'personal' in L:
        Image.fromarray(long_page(cfg, L['personal'], L.get('alliance'))).save('page3.png'); print('page3.png')
