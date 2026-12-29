"""ranking_pdf.py - the PDF: cover (optional) + the whole ranking as one long, clean page.

usage:  python3 ranking_pdf.py job.json

job.json:
  "cands":     "<folder>/cands.json"             from detect_cards.py (after check_points.py)
  "ranks":     [1, 2, ..., 100, 200]             order of the cards on the page, special rows at the end
  "header":    "header.png"                      title bar of the event (make_header.py)
  "band":      {"rows": [778, 870]}              Stage tab: copies the "Stage N: name" band of the first screenshot, or
               {"image": "band_total.png"}       Total tab and side rankings: the band made by title_band.py
  "cover":     "cover.jpg"                       optional: page 1 (stamp_cover.py). Without it the PDF is only the ranking
  "out":       "<name>.pdf"
  "colhdr_rows": [655, 735]                      optional: strip with the column titles (side rankings)
  "page_size": 100                               optional: pages of N ranks, for very long rankings
  "override":  {"41": [["S07.png", 2038, 2222], ["S08.png", 917, 957]]}   optional: a card cut in two screenshots. The rows, from
               top to bottom, must add up to 224 (from 12 rows above the card to 212 below its top)
  "keep_own_green": true                         optional: leave the user's own row green, as the game shows it

A card that is only seen cut by the user's own bar (usually the last special row) is finished by itself with the bottom edge of
the card above. Look at _<name>_preview_top.png and _end.png (in the folder of cands.json), and at the whole page, before delivering.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cards import measure

CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
J = json.load(open(sys.argv[1])); base = os.path.dirname(os.path.abspath(J['cands'])); W, PITCH, UP, DOWN = 1170, 220, 12, 212
cands = json.load(open(J['cands'])); imgs = {}


def load(f):
    f = f if os.path.isabs(f) else os.path.join(base, f)
    if f not in imgs: imgs[f] = np.asarray(Image.open(f).convert('RGB'))
    return imgs[f]


header = np.asarray(Image.open(J['header']).convert('RGB')); first = cands[str(J['ranks'][0])][0]['f']
allf = sorted({c['f'] for v in cands.values() for c in v}); PANEL, BOTTOM, _ = measure([f if os.path.isabs(f) else os.path.join(base, f) for f in allf])
if J.get('panel_bg'): PANEL = tuple(J['panel_bg'])


def degreen(sl, r):
    """the user's own row (green in the game) with the colours of a normal card, whatever the shades of the event are"""
    s = sl.astype(float); edge = s[:, 178:179]; g = np.median(edge[60:160, 0], 0)
    if not (g[1] - g[0] > 25 and g[1] - g[2] > 40): return sl, False
    near = sorted((k for k in R if k > 3 and k != r), key=lambda k: abs(k - r))[:6]                 # the lightest card around (one can be shaded by the finger)
    n = max((card(k).astype(float) for k in near), key=lambda c: c[100, 178].sum()); clean = n[:, 178:179]; out = n.copy()
    far = lambda c, x0, x1: (lambda z, e: np.median(z[e >= np.percentile(e, 98)], 0))(c[60:160, x0:x1].reshape(-1, 3), np.abs(c[60:160, x0:x1] - c[60:160, 178:179]).sum(2).ravel())
    ts, tn = far(s, 380, 1050), far(n, 380, 1050); v = ts - edge                                   # name and points: same letters, new colours
    k = np.clip(((s - edge) * v).sum(2) / (v * v).sum(2), 0, 1)[..., None]; out[14:206, 365:1070] = (clean * (1 - k) + tn * k)[14:206, 365:1070]
    card_like = np.clip(1.5 - np.abs(s - edge).sum(2) / 40, 0, 1)[..., None]                        # 1 = green of the card
    out[:, 190:372] = (s * (1 - card_like) + clean * card_like)[:, 190:372]
    bs, bn = (np.median(c[58:66, 95:135].reshape(-1, 3), 0) for c in (s, n)); w = np.clip(1.2 - np.abs(s - bs).sum(2) / 130, 0, 1)[..., None]
    out[48:174, 52:182] = ((s + (bn - bs) * w) * (1 - card_like) + clean * card_like)[48:174, 52:182]
    return out.clip(0, 255).astype(np.uint8), True


def card(r):
    if str(r) in J.get('override', {}): return np.concatenate([load(f)[a:b, 30:1140] for f, a, b in J['override'][str(r)]])
    cs = cands.get(str(r), []); full = [c for c in cs if not c['ct'] and not c['cb']]
    if full:
        c = max(full, key=lambda c: (c['t'] > 900 and c['b'] < BOTTOM - 12, c['h'])); return load(c['f'])[c['t'] - UP:c['t'] + DOWN, 30:1140]
    for c in sorted((c for c in cs if c['cb'] and not c['ct']), key=lambda c: -c['h']):      # cut by the own bar: borrow the bottom edge
        above = [x for v in cands.values() for x in v if x['f'] == c['f'] and not x['ct'] and not x['cb'] and x['h'] >= 195]
        if c['h'] >= 160 and above:
            q = max(above, key=lambda x: x['t'])['t']; end = BOTTOM - 7; n = end - (c['t'] - UP); print(f'rank {r}: last {UP + DOWN - n} rows borrowed from the card above')
            return np.concatenate([load(c['f'])[c['t'] - UP:end, 30:1140], load(c['f'])[q - UP + n:q + DOWN, 30:1140]])
    raise SystemExit(f'rank {r}: never seen whole. Ask for one more screenshot, or join two with "override"')


def band():
    B = J['band']
    return load(first)[B['rows'][0]:B['rows'][1], 30:1140] if 'rows' in B else np.asarray(Image.open(B['image']).convert('RGB'))


recol = []


def page(ranks):
    bd = band(); hh = header.shape[0]; ptop = hh + 24; y0 = ptop + 20; ch = load(first)[J['colhdr_rows'][0]:J['colhdr_rows'][1], 30:1140] if J.get('colhdr_rows') else None
    y1 = y0 + bd.shape[0] + 6 + (len(ch) + 8 if ch is not None else 0); pbot = y1 + len(ranks) * PITCH + 16; H = pbot + 30
    side = load(first)[1000:1900, 6].astype(float).mean(0); t = np.linspace(0, 1, H)[:, None]           # background: the colour at the side of the panel
    cv = Image.fromarray((side * (.88 + .24 * t))[:, None, :].repeat(W, 1).clip(0, 255).astype('uint8')); d = ImageDraw.Draw(cv)
    d.rounded_rectangle((14, ptop, W - 15, pbot), radius=30, fill=(255, 255, 255)); d.rounded_rectangle((20, ptop + 6, W - 21, pbot - 6), radius=26, fill=PANEL)
    cv = np.array(cv); cv[:hh] = header; cv[y0:y0 + len(bd), 30:1140] = bd
    if ch is not None: cv[y0 + len(bd) + 8:y0 + len(bd) + 8 + len(ch), 30:1140] = ch
    for i, r in enumerate(ranks):
        sl = card(r).copy()
        if len(sl) != UP + DOWN: raise SystemExit(f'rank {r}: the override adds up to {len(sl)} rows, it must be {UP + DOWN}')
        if not J.get('keep_own_green'):
            sl, ch_ = degreen(sl, r)
            if ch_: recol.append(r)
        sl[:UP - 4] = PANEL; sl[UP + 208:] = PANEL; yy = y1 + i * PITCH - UP; cv[yy:yy + UP + DOWN, 30:1140] = sl
    return Image.fromarray(cv)


R = J['ranks']; n = J.get('page_size') or len(R); pages = [page(R[i:i + n]) for i in range(0, len(R), n)]
out = J['out']; stem = os.path.join(base, '_' + os.path.splitext(os.path.basename(out))[0])
pages[0].crop((0, 0, W, 1300)).resize((585, 650)).save(stem + '_preview_top.png'); pages[-1].crop((0, pages[-1].height - 1300, W, pages[-1].height)).resize((585, 650)).save(stem + '_preview_end.png')
if J.get('cover'):
    c = Image.open(J['cover']).convert('RGB'); pages.insert(0, c.resize((W, round(c.height * W / c.width)), Image.LANCZOS))
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=100, title=os.path.splitext(os.path.basename(out))[0], author=CREDIT, creator=CREDIT, producer=CREDIT, subject=ABOUT)
print('saved', out, '| pages', len(pages), '| own row recoloured:', recol or 'none', '| previews', stem + '_preview_*.png')
