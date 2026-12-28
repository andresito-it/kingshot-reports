"""Cover of one legion's battle PDF: your empty board template + what changes every battle.

usage:  python3 cover.py kit.json cover.json out.png

The template is made ONCE by the user (kits/tri-alliance/covers/README.md): the three-island board with empty
name strips, an empty "Legion" plate and an empty parchment. One per position of YOUR island: left, right, bottom.
This script writes on it: medal, name and points of each alliance, its banner (cut from your own screenshot of
the event screen), "Legion N" and the date.

cover.json:
  {"legion": 1, "date": "November 28, 2026", "board": "event_screen.png" (iPhone 1170 x 2532, after the battle),
   "left":   {"name": "[ABC]Example Alliance", "points": "512,340", "rank": 1, "color": "own"},
   "right":  {"name": "...", "points": "...", "rank": 2, "color": "red"},
   "bottom": {"name": "...", "points": "...", "rank": 3, "color": "purple"}}
color: "own" for your alliance (it also chooses the template), else the colour of the island: yellow, red, purple.
"banner": "file.png" in a slot uses that picture instead of cutting it from "board" (null = no banner).

kit.json -> "cover" (pixels of the finished cover, "width" wide):
  "templates": {"left": "covers/cover_left.png", "right": "...", "bottom": "..."}, "width": 1170,
  "slots": {"left": {"name": [centre_x, y, max_width], "points": [centre_x, y], "banner": [centre_x, top, width]}, ...},
  "legion": [centre_x, y, size], "date": [centre_x, y, width],
  "medals": ["covers/medal1.png", ...], "coin": "covers/coin.png"      optional pictures; without them the script
                                                                        draws plain numbered medals and no coin
"""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = ['/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Bold.ttf', '/usr/share/fonts/truetype/google-fonts/Outfit-Bold.ttf',
         '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
MAIN = next(f for f in FONTS if os.path.exists(f)); FALL = FONTS[-1]
CJK = next((f for f in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') if os.path.exists(f)), FALL)
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
FILL = {'own': (70, 232, 246), 'red': (255, 150, 140), 'purple': (196, 160, 255), 'yellow': (255, 205, 45)}
EDGE = {'own': (8, 70, 92), 'red': (110, 25, 30), 'purple': (52, 26, 100), 'yellow': (110, 70, 0)}
BOX = {'left': (278, 808, 412, 962), 'right': (787, 808, 921, 962), 'bottom': (518, 1170, 652, 1304)}   # banners on the event screen
SS = 4
try:
    from fontTools.ttLib import TTFont
    HAS = set(TTFont(MAIN).getBestCmap())
except Exception:
    HAS = None


def font(ch, size):
    f = MAIN if HAS is None or ord(ch) in HAS or ch == ' ' else CJK if ord(ch) >= 0x2E80 else FALL
    return ImageFont.truetype(f, size)


def text(t, size, fill, edge, stroke, maxw=None):
    z = int(size * SS); st = int(stroke * SS); w = int(sum(font(c, z).getlength(c) for c in t) + st * 2 + 8)
    im = Image.new('RGBA', (w, int(z * 1.6 + st * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = st + 4
    for c in t:
        f = font(c, z); d.text((x, st + z * .1), c, font=f, fill=fill + (255,), stroke_width=st, stroke_fill=edge + (255,)); x += f.getlength(c)
    im = im.crop(im.getbbox()); k = 1 / SS
    if maxw and im.width * k > maxw:         # long names: condense first, then shrink
        c = max(.72, maxw / (im.width * k)); im = im.resize((int(im.width * c), im.height), Image.LANCZOS)
        if im.width * k > maxw: k = maxw / im.width
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def shadow(base, im, x, y, blur=2, op=.5, dy=3):
    a = im.split()[3].point(lambda v: int(v * op)); s = Image.new('RGBA', (im.width + 24, im.height + 24), (0, 0, 0, 0))
    s.paste((0, 0, 0, 255), (12, 12 + dy), a); base.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)), (int(x) - 12, int(y) - 12)); base.alpha_composite(im, (int(x), int(y)))


def medal(rank, h, pics):
    if pics:
        im = Image.open(pics[rank - 1]).convert('RGBA'); return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    c, e = {1: ((250, 190, 45), (150, 90, 10)), 2: ((170, 190, 215), (70, 90, 120)), 3: ((215, 130, 80), (120, 60, 30))}[rank]
    z = h * SS; im = Image.new('RGBA', (z, z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = z // 12
    d.ellipse((0, 0, z - 1, z - 1), fill=e); d.ellipse((w, w, z - 1 - w, z - 1 - w), fill=c)
    d.text((z / 2, z / 2), str(rank), font=ImageFont.truetype(MAIN, int(z * .62)), anchor='mm', fill=(255, 255, 255), stroke_width=w // 2, stroke_fill=e)
    return im.resize((h, h), Image.LANCZOS)


def cut_banner(board, slot):
    g = cv2.imread(board)
    if g is None or g.shape[:2] != (2532, 1170): raise SystemExit('board: not 1170 x 2532, run fit_screen.py on it first (SKILL.md, "Other phones"), or give "banner" files')
    x0, y0, x1, y1 = BOX[slot]; c = g[y0:y1, x0:x1].copy(); h, w = c.shape[:2]; m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    m[:8] = m[:, :6] = m[:, -6:] = cv2.GC_BGD
    m[int(h * .08):int(h * .8), int(w * .1):int(w * .9)] = cv2.GC_PR_FGD; m[int(h * .15):int(h * .7), int(w * .2):int(w * .8)] = cv2.GC_FGD
    cv2.grabCut(c, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
    f = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8); lim = np.zeros_like(f); lim[:, w // 2 - 55:w // 2 + 55] = 1
    f = cv2.morphologyEx(f * lim, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(f * 255, (0, 0), .8)
    im = Image.fromarray(np.dstack([cv2.cvtColor(c, cv2.COLOR_BGR2RGB), a]), 'RGBA'); return im.crop(im.getbbox())


def make(kitfile, cfg, out):
    kit = json.load(open(kitfile))['cover']; root = os.path.dirname(os.path.abspath(kitfile)); P = lambda p: os.path.join(root, p)
    own = next(s for s in BOX if cfg[s]['color'] == 'own'); W = kit.get('width', 1170)
    im = Image.open(P(kit['templates'][own])).convert('RGBA'); im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); u = W / 1170
    pics = [P(p) for p in kit.get('medals') or []]; coin = kit.get('coin')
    for s in BOX:
        d, g = cfg[s], kit['slots'][s]; cx, y, mw = g['name']; md = medal(d['rank'], round(40 * u), pics); gap = round(7 * u)
        nm = text(d['name'], 28 * u, FILL[d['color']], EDGE[d['color']], 1.6, mw - md.width - gap); x = cx - (md.width + gap + nm.width) / 2
        shadow(im, md, x, y - md.height / 2); shadow(im, nm, x + md.width + gap, y - nm.height / 2)
        cx, y = g['points']; pt = text(d['points'], 28 * u, (245, 240, 232), (40, 30, 40), 1.5); x = cx - pt.width / 2
        if coin:
            c = Image.open(P(coin)).convert('RGBA'); h = round(29 * u); c = c.resize((round(c.width * h / c.height), h), Image.LANCZOS)
            x -= (c.width + gap) / 2; shadow(im, c, x, y - h / 2); x += c.width + gap
        shadow(im, pt, x, y - pt.height / 2)
        b = d.get('banner', cfg.get('board'))
        if b:
            b = Image.open(b).convert('RGBA') if d.get('banner') else cut_banner(b, s); cx, top, bw = g['banner']
            b = b.resize((bw, round(b.height * bw / b.width)), Image.LANCZOS); shadow(im, b, cx - bw / 2, top, 3, .45, 4)
    cx, y, z = kit['legion']; t = text(f"Legion {cfg['legion']}", z, (255, 255, 255), (88, 44, 6), 2.2); shadow(im, t, cx - t.width / 2, y - t.height / 2)
    cx, y, w = kit['date']; f = ImageFont.truetype(SERIF, 100); f = ImageFont.truetype(SERIF, int(100 * w / f.getlength(cfg['date'])))
    ImageDraw.Draw(im).text((cx, y), cfg['date'], font=f, anchor='mm', fill=(98, 52, 16))
    im.convert('RGB').save(out); print('cover', out, 'template', kit['templates'][own])


if __name__ == '__main__':
    make(sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3])
