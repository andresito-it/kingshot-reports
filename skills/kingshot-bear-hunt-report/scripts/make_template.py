"""Make the empty page 2 of one trap from ONE mail and ONE ranking screenshot (first-time setup).

usage:  python3 make_template.py TRAP MAIL.png RANKING.png /home/claude/kit [ROWS]

TRAP      1, 2, 3 (the number of the bear in the report) or mega
MAIL      screenshot of the Bear Hunt mail, scrolled to the top
RANKING   Damage Ranking screenshot that starts at rank 1 and shows ranks 1-4 or more
ROWS      sample rows (default 11; not a limit)

Writes templates/page_trapN_<ROWS>rows.jpg, the three empty medal rows (templates/medal_cards/) and, in kit.json,
"page": how the art and the Rallies / Total lines of each day's mail are placed on this template (bear_pdf.py reads it).
If one of the top 3 is the own row (green), its empty row is made with the gradient of that medal.
The date in the art is wiped here; bear_pdf.py puts the art of the day's mail, with its date, on every PDF.
LOOK at the result (prev_template.png in the current folder) before going on.
"""
import sys, os, json, glob
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bear_pdf as B

S, TOP, OX, W, C1, P = 1.0145, 258, -8.5, 1170, 1324, B.DST_PITCH


def norm_mail(path):
    """mail scaled to 1170 px wide and moved so that the "Success" band sits where it does on 1170 x 2532"""
    im = Image.open(path).convert('RGB')
    if im.size == (1170, 2532): return im, 0
    im = im.resize((1170, round(im.height * 1170 / im.width)), Image.LANCZOS); a = np.array(im).astype(int)
    band = np.abs(a[300:1000, [200, 400, 780, 970]] - np.array([200, 175, 147])).max((1, 2)) < 14
    if not band.any(): sys.exit('STOP: the "Success" band was not found on the mail: is it scrolled to the top?')
    dy = 300 + int(np.argmax(band)) - 531
    out = Image.new('RGB', (1170, 2532), im.getpixel((585, max(0, 268 + dy)))); out.paste(im, (0, -dy))
    return out, dy


# colours of the medal rows, left to right (x = 80, 98, 240, 400, 560, 720, 880, 1040, 1090), and of their two lines of text
GX = (80, 98, 240, 400, 560, 720, 880, 1040, 1090)
GRAD = {1: ((251, 235, 152), (251, 235, 149), (248, 227, 106), (247, 219, 85), (245, 212, 76), (243, 205, 73), (241, 197, 72), (239, 191, 71), (236, 184, 68)),
        2: ((181, 231, 251), (181, 231, 251), (176, 225, 251), (169, 217, 251), (162, 208, 250), (154, 199, 250), (146, 191, 250), (139, 183, 249), (132, 173, 241)),
        3: ((246, 219, 205), (246, 218, 205), (242, 212, 196), (236, 202, 184), (230, 192, 170), (224, 181, 156), (217, 170, 143), (213, 163, 133), (209, 156, 124))}
TEXT = {1: ((114.9, 73.1, 20.8), (188.6, 125.0, 41.7)), 2: ((40.1, 76.7, 101.5), (69.4, 148.9, 199.6)), 3: ((111.2, 83.3, 62.4), (191.7, 106.8, 74.2))}


def cards(rank, kit):
    """the three empty medal rows; a green one (own row) is remade from another medal's row + its own medal"""
    d = os.path.join(kit, 'templates', 'medal_cards'); p = lambda r: os.path.join(d, f'card_rank{r}.png')
    for r in (1, 2, 3): B.medal_card(rank, r, kit)
    C = {r: np.array(Image.open(p(r)).convert('RGB')).astype(float) for r in (1, 2, 3)}
    mid = {r: np.median(C[r][90:130, 880:900].reshape(-1, 3), axis=0) for r in C}
    grey = lambda r: mid[r][1] > mid[r][0] + 20 and mid[r][1] > mid[r][2] + 20
    for r in [r for r in C if grey(r)]:
        D = next(q for q in C if not grey(q)); X = np.arange(68, 1102)
        g = lambda q: np.stack([np.interp(X, GX, [c[i] for c in GRAD[q]]) for i in range(3)], -1)
        o = C[D].copy(); clean = np.median(C[D][:, 240:246], axis=1)                       # donor row without its medal
        rel = g(D)[32:172] / g(D)[174]; on = np.abs(clean - g(D)[174]).max(-1) < 60               # rows of the card, not of the panel
        o[:, 100:240] = clean[:, None] * np.where(on[:, None, None], rel[None], 1)
        inside = np.abs(o[:, X] - g(D)[None]).max(-1, keepdims=True) < 90                   # not the panel outside the rounded corners
        o[:, X] = np.where(inside, np.clip(o[:, X] * (g(r) / g(D))[None], 0, 255), o[:, X])
        m = C[r][40:180, 105:232]; bg = np.median(C[r][90:130, 240:260].reshape(-1, 3), axis=0)
        al = np.clip((np.sqrt(((m - bg) ** 2).sum(-1)) - 25) / 45, 0, 1)[..., None]          # its own medal, lifted from the green
        fill = np.maximum.accumulate(al > .9, 1) & np.maximum.accumulate((al > .9)[:, ::-1], 1)[:, ::-1]
        al = np.where(fill, 1, al); o[40:180, 105:232] = o[40:180, 105:232] * (1 - al) + m * al
        Image.fromarray(np.clip(o, 0, 255).astype('uint8')).save(p(r))
        f = os.path.join(d, 'colours.json'); cj = json.load(open(f)); cj[str(r)] = {'name': TEXT[r][0], 'damage': TEXT[r][1]}
        json.dump(cj, open(f, 'w'), indent=1); print(f'medal row {r} was the green own row: remade with its own gradient')


def main(trap, mail, rank, kit, R=11):
    m, dy = norm_mail(mail); rk = Image.open(rank).convert('RGB')
    if rk.size not in B.SIZES or 'P' not in B.SIZES[rk.size]:
        sys.exit(f'STOP: ranking size {rk.size} not measured yet: add it to SIZES in bear_pdf.py (see "Screenshot sizes" in SKILL.md)')
    g = B.SIZES[rk.size]; bx = B.boxes(np.array(rk), g['P'], g.get('bx', 125), g.get('bh', 100))
    if not bx: sys.exit('STOP: no plain rank box found: the ranking screenshot must show rank 4')
    c1 = bx[0] - 3 * g['P']                                     # centre of rank 1 on the screenshot
    def warp(h, top):                                           # h page rows, starting `top` page px from the centre of rank 1
        return rk.transform((W, h), Image.AFFINE, (1/g['SX'], 0, g['X0'] - 75/g['SX'], 0, 1/g['SY'], c1 + top/g['SY']), resample=Image.BICUBIC)
    # the side arrows of the mail viewer cover the lower corners of Battle Overview: taken from the "Success" box (same shape)
    a = np.array(m)
    for x0, x1 in ((0, 150), (1020, 1170)): a[1200:1262, x0:x1] = a[763:825, x0:x1]
    m = Image.fromarray(a); bg = m.getpixel((585, 268))
    bot = int(C1 + (R - 1) * P + P / 2) + 24
    pg = Image.new('RGB', (W, bot + 30), bg)
    pg.paste(m.transform((W, int((1262 - TOP) * S)), Image.AFFINE, (1/S, 0, -OX/S, 0, 1/S, TOP), resample=Image.BICUBIC), (0, 0))
    # panel: band "Trap N Damage Rewards" (without the close button) and table header
    band = warp(105, -448); hd = warp(80, -187); b = np.array(band)
    b[14:97, 1040:1128] = np.median(b[14:97, 1000:1030], axis=1)[:, None]; band = Image.fromarray(b)
    pan = np.array(hd)[:, 600:1000].reshape(-1, 3); pan = tuple(int(v) for v in np.median(pan, axis=0))
    hy = int(C1 - P / 2 - 88); mask = Image.new('L', (W, 105), 0)
    ImageDraw.Draw(mask).rounded_rectangle((30, 1, 1138, 140), 20, fill=255)
    ImageDraw.Draw(pg).rounded_rectangle((30, hy - 30, 1138, bot), 30, fill=pan)
    pg.paste(band, (0, hy - 105), mask); pg.paste(hd.crop((45, 0, 1125, 80)), (45, hy))
    # rows: medal cards + an empty plain row made from rank 4
    cards(rank, kit)
    row = np.array(warp(223, 3 * P - P / 2)).astype(float)
    L, Q = np.median(row[:, 244:249], axis=1)[:, None], np.median(row[:, 1068:1073], axis=1)[:, None]
    t = np.linspace(0, 1, 1070 - 247)[None, :, None]; row[:, 247:1070] = L * (1 - t) + Q * t
    row[70:155, 125:215] = np.median(row[60:160, 108:118].reshape(-1, 3), axis=0); row = Image.fromarray(row.astype('uint8'))
    for k in range(1, R + 1):
        c = row if k > 3 else Image.open(os.path.join(kit, 'templates', 'medal_cards', f'card_rank{k}.png')).convert('RGB')
        pg.paste(c.crop((45, 0, 1125, 223)), (45, round(C1 + (k - 1) * P - P / 2)))
    q = np.array(pg); q[750:912, 140:1030] = q[745, 585]        # Rallies / Total lines
    try:                                                        # date written on the art
        import cv2
        mk = np.zeros(q.shape[:2], 'uint8'); mk[45:100, 665:1115] = 255; q = cv2.inpaint(q, mk, 7, cv2.INPAINT_TELEA)
    except ImportError: print('WARNING: opencv not installed: the date of this mail stays on the template art')
    d = os.path.join(kit, 'templates'); os.makedirs(d, exist_ok=True); tg = B.tag(trap)
    for f in glob.glob(os.path.join(d, f'page_{tg}_*rows.*')): os.remove(f)
    out = os.path.join(d, f'page_{tg}_{R}rows.jpg'); im = Image.fromarray(q); im.save(out, quality=96, subsampling=0)
    im.resize((585, im.height // 2)).save('prev_template.png')
    f = os.path.join(kit, 'kit.json'); k = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    k.setdefault('file_prefix', 'Bear_Hunt_Event')
    k.setdefault('page', {})[tg] = {'mail_ox': OX, 'art': [TOP, 265]}
    json.dump(k, open(f, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    n = B.boxes(np.array(im), P)
    print('template:', out, im.size, '| rank 4 box', 'OK' if n and abs(n[0] - (C1 + 3 * P)) < 3 else f'WARNING: found at {n[:1]}, expected {C1 + 3 * P:.0f}', '| look at prev_template.png')


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 11)
