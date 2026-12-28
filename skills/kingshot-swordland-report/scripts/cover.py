"""Cover of one legion's battle PDF: your empty template + what changes every battle.

usage:  python3 cover.py kit.json cover.json out.png

The template is made ONCE by the user (kits/swordland/covers/README.md): title, blue and red VS panel, a plate and a
parchment, all EMPTY. This script writes on it the rank shield, the two banners with their kingdom, the names, the squad
powers, "Legion N", the date and, in the Summit League, the season and the round.

cover.json:
  {"event": "showdown",  or "summit"
   "legion": 1, "date": "December 27, 2026", "tier": "Master",
   "screen": "main.png",                 main screen of that legion (iPhone 1170 x 2532) with the VS panel and the rank
                                         shield: banners, kingdoms and shield are cut from it
   "left":  {"name": "[ABC]Example Alliance", "power": "57,841"},      left and right as on the screen
   "right": {"name": "[XYZ]Rivals", "power": "72,759"},
   "season": "Season 2", "round": "Qualifier Round 1"}                 only the Summit League

kit.json -> "cover" (pixels of the finished cover, "width" wide):
  "templates": {"showdown": "covers/cover_showdown.png", "summit": "covers/cover_summit.png"}, "width": 1024,
  "showdown": {"shield": [centre_x, top, width], "left": {"banner": [centre_x, top, height], "name": [centre_x, y, max_width],
               "power": [centre_x, y]}, "right": {...}, "legion": [centre_x, y, size], "date": [centre_x, y, max_width]},
  "front" (optional): [x0, y0, x1, y1], piece of the template that stays in front of the shield, e.g. the middle of a plate
  "summit": the same + "season": [centre_x, y, max_width], "round": [centre_x, y, max_width],
  "shields": {"Master": "covers/shield_master.png"}     optional sharper pictures; without one, the shield of the screen is used
A shield picture is used only for its own tier: never another tier's.
"""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

FONTS = ['/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Bold.ttf', '/usr/share/fonts/truetype/google-fonts/Outfit-Bold.ttf',
         '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
MAIN = next(f for f in FONTS if os.path.exists(f)); FALL = FONTS[-1]
CJK = next((f for f in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') if os.path.exists(f)), FALL)
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; SS = 4
# where things are on the main screen: banner boxes (x0, x1, y0, y1, first row of the kingdom pill, plain columns beside it) and shield box
SCREEN = {'showdown': dict(left=(215, 450, 1405, 1700, 1625, (198, 214), (452, 468)), right=(705, 950, 1405, 1700, 1625, (690, 706), (952, 968)), shield=(700, 1050, 420, 710)),
          'summit': dict(left=(222, 442, 1258, 1552, 1482, (205, 221), (444, 460), (26, 203)), right=(718, 938, 1258, 1552, 1482, (702, 717), (940, 956), (27, 202)), shield=(785, 1050, 425, 650))}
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
    im = Image.new('RGBA', (w, int(z * 1.6 + st * 2)), (0, 0, 0, 0)); x = st + 4
    for pas in (st, 0):                                      # all the outlines first, so no letter covers the one before
        d = ImageDraw.Draw(im); x = st + 4
        for c in t:
            f = font(c, z); d.text((x, st + z * .1), c, font=f, fill=(edge if pas else fill) + (255,), stroke_width=pas, stroke_fill=edge + (255,)); x += f.getlength(c)
    im = im.crop(im.getbbox()); k = 1 / SS
    if maxw and im.width * k > maxw:                         # long names: condense first, then shrink
        c = max(.72, maxw / (im.width * k)); im = im.resize((int(im.width * c), im.height), Image.LANCZOS)
        if im.width * k > maxw: k = maxw / im.width
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def centre(base, im, cx, cy): base.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


def banner(src, box):
    """banner and "#kingdom" pill without the panel behind them"""
    x0, x1, y0, y1, pill, c1, c2 = box[:7]; D = np.asarray(Image.open(src).convert('RGB')).astype(float); reg = D[y0:y1, x0:x1]; h, w = reg.shape[:2]
    bg = np.median(np.concatenate([D[y0:y1, a:b] for a, b in (c1, c2)], 1), 1)[:, None]
    a = np.clip((np.abs(reg - bg).max(2) - 14) / 36, 0, 1); py = pill - y0
    solid = np.vstack([ndimage.binary_fill_holes(ndimage.binary_closing(z > .25, iterations=2)) for z in (a[:py], a[py:])])
    a = ndimage.gaussian_filter(np.maximum(a, solid), .6) * (a > .0); a[a < .02] = 0
    F = np.where(a[..., None] > .05, (reg - (1 - a[..., None]) * bg) / np.maximum(a[..., None], .05), reg).clip(0, 255)
    pm = np.zeros((h, w), bool); pm[py:] = solid[py:]; tx = pm & (reg.mean(2) > 170); sh = pm & ~tx
    F[sh] = (12, 18, 40); a[sh] = .5; F[tx] = reg[tx]; a[tx] = 1
    lab, n = ndimage.label(a > .16); sz = ndimage.sum(a > .16, lab, range(1, n + 1)); keep = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 400])
    a = np.where(ndimage.binary_dilation(keep, iterations=2), a, 0)
    if len(box) > 7: a[:py - 4, :box[7][0]] = 0; a[:py - 4, box[7][1]:] = 0      # glow of the panel beside the banner
    im = Image.fromarray(np.dstack([F, a * 255]).astype(np.uint8), 'RGBA'); return im.crop(im.getbbox())


def shield(src, box):
    x0, x1, y0, y1 = box; c = cv2.imread(src)[y0:y1, x0:x1].copy(); m = np.zeros(c.shape[:2], np.uint8)
    cv2.grabCut(c, m, (12, 10, c.shape[1] - 24, c.shape[0] - 20), np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_RECT)
    m = cv2.morphologyEx(np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = cv2.GaussianBlur(np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8), (3, 3), 0)
    im = Image.fromarray(np.dstack([cv2.cvtColor(c, cv2.COLOR_BGR2RGB), m]), 'RGBA'); return im.crop(im.getbbox())


def gold(base, t, cx, cy, maxw, size):
    """gold serif letters with a dark edge (date)"""
    f = ImageFont.truetype(SERIF, size)
    while f.getlength(t) > maxw: size -= 1; f = ImageFont.truetype(SERIF, size)
    b = f.getbbox(t); W, H = b[2] - b[0] + 40, b[3] - b[1] + 40; at = (20 - b[0], 20 - b[1]); m, o = Image.new('L', (W, H)), Image.new('L', (W, H))
    ImageDraw.Draw(m).text(at, t, font=f, fill=255); ImageDraw.Draw(o).text(at, t, font=f, fill=255, stroke_width=max(2, size // 18))
    y = np.linspace(0, 1, H)[:, None]; g = np.concatenate([np.interp(y, (0, .5, 1), v) for v in ((255, 232, 170), (236, 176, 105), (150, 60, 25))], 1)
    L = Image.new('RGBA', (W, H)); L.paste((40, 20, 5, 150), (0, 0), o.filter(ImageFilter.GaussianBlur(3))); L.paste((75, 40, 12, 255), (0, 0), o)
    L.paste(Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8)), (0, 0), m); centre(base, L, cx, cy)


def make(kitfile, c, out):
    kit = json.load(open(kitfile, encoding='utf-8'))['cover']; root = os.path.dirname(os.path.abspath(kitfile)); ev = c['event']; g = kit[ev]; B = SCREEN[ev]
    im = Image.open(os.path.join(root, kit['templates'][ev])).convert('RGBA'); W = kit.get('width', 1024); im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); u = W / 1024
    if Image.open(c['screen']).size != (1170, 2532): raise SystemExit('"screen" is not 1170 x 2532: run fit_screen.py on it first (SKILL.md, "Other phones")')
    if g.get('shield'):
        own = (kit.get('shields') or {}).get(c.get('tier')); s = Image.open(os.path.join(root, own)).convert('RGBA') if own else shield(c['screen'], B['shield'])
        cx, top, w = g['shield']; s = s.resize((w, round(s.height * w / s.width)), Image.LANCZOS); front = g.get('front') and im.crop(g['front']); im.alpha_composite(s, (round(cx - w / 2), top))
        if front: im.paste(front, tuple(g['front'][:2]))  # the plate under the shield stays in front of its tip
        print('shield:', own or f"cut from the screen (add a sharp one as \"{c.get('tier')}\" in kit.json when you have it)")
    for side, fill, edge in (('left', (205, 240, 255), (12, 38, 80)), ('right', (255, 226, 220), (92, 14, 18))):
        d, p = c[side], g[side]; b = banner(c['screen'], B[side]); cx, top, h = p['banner']; b = b.resize((round(b.width * h / b.height), h), Image.LANCZOS)
        im.alpha_composite(b, (round(cx - b.width / 2), top)); centre(im, text(d['name'], 27 * u, fill, edge, 1.8, p['name'][2]), *p['name'][:2])
        centre(im, text(d['power'], 27 * u, (255, 255, 255), (40, 40, 60), 1.8), *p['power'])
    centre(im, text(f"Legion {c['legion']}", g['legion'][2], (255, 255, 255), (70, 36, 8), 2), *g['legion'][:2])
    for k in ('season', 'round'):
        if c.get(k) and g.get(k): centre(im, text(c[k].upper(), 30 * u, (92, 48, 10), (255, 236, 170), 1, g[k][2]), *g[k][:2])
    gold(im, c['date'], *g['date'], round(80 * u)); im.convert('RGB').save(out); print('cover', out, im.size)


if __name__ == '__main__':
    make(sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8')), sys.argv[3])
