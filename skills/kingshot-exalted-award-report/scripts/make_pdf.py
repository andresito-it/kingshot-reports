"""Step 2. Cover + one long "List of Grants" page -> PDF.

usage:  python3 make_pdf.py battle.json --kit /home/claude/kit        (in the folder of blocks.pkl, made by extract_grants.py)

Writes <prefix>_Honor_Roll_<castle_battle>.pdf and the previews cover.jpg and list.jpg (LOOK AT BOTH).
battle.json: header of build_excel.py. Two optional fields are only for this page:
  "header":   {"S": 28}   grant whose "King ... granted 1 ..." line is used for that award (if the King changed name or tag)
  "tag_swap": {"34": {"donor": 33, "donor_end": 640, "own_end": 621}}   puts the [TAG] of grant 33 on the name of 34, for
              somebody caught with a passing tag (donor_end / own_end = last column of the "]" in each screenshot)
kit.json -> "cover": {"file": "covers/cover_exalted_award.png", "date": [512, 1378], "date_width": 640, "date_size": 62,
              "color": [92, 52, 18]}   in pixels of that picture. Without a cover in the kit: a plain one.
The page is made with pieces of your own screenshots: title bar, chests, letters. No game file is included here.
"""
import sys, os, json, pickle, io, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grants import grouped, window, missing, AWARD, CREDIT, ABOUT
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('battle'); p.add_argument('--kit', default='.'); a = p.parse_args()
rd = lambda f: json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
B = rd(a.battle); KIT = rd(os.path.join(a.kit, 'kit.json')); AL = rd(os.path.join(a.kit, 'config/alliance.json')).get('alliance', {})
GR = grouped(B); blocks = pickle.load(open('blocks.pkl', 'rb'))
BG = (235, 232, 223); PAGE = (83, 59, 28); DARK = (78, 66, 60); GOLD = (196, 150, 62); pics = {}
used = [r[0] for v in B['grants'].values() for r in v]; real = [k for k, b in enumerate(blocks) if b['dup'] is None]
if len(used) != len(set(used)): raise SystemExit('battle.json: a grant number is repeated')
if set(real) - set(used): print('CHECK: read in the screenshots but not in battle.json:', sorted(set(real) - set(used)))


def I(f):
    if f not in pics: pics[f] = Image.open(f).convert('RGB')
    return pics[f]
def orange(c):
    v = np.array(c).astype(int); R, G, Bl = v[..., 0], v[..., 1], v[..., 2]; return (R > 190) & (G > 90) & (G < 185) & (Bl < 140) & (R - Bl > 80)
def bracket(c):                                    # rows of the "[" that starts the name: gives the size of the letters
    m = orange(c); x = np.where(m.any(0))[0].min(); r = np.where(m[:, x:x + 6].any(1))[0]; return int(r.min()), int(r.max())
def raw(k): b = blocks[k]; return I(b['f']).crop((b['x0'] - 3, b['l2'][1] - 4, b['x1'] + 5, b['l2'][2] + 5))
def name(k):
    c = raw(k); s = B.get('tag_swap', {}).get(str(k))
    if not s: return c
    b, dn, dc = blocks[k], blocks[s['donor']], raw(s['donor']); tag = dc.crop((0, 0, s['donor_end'] + 1 - (dn['x0'] - 3), dc.height))
    rest = c.crop((s['own_end'] + 1 - (b['x0'] - 3), 0, c.width, c.height)); o = Image.new('RGB', (tag.width + rest.width, c.height), BG)
    o.paste(rest, (tag.width, 0)); o.paste(tag, (0, bracket(c)[0] - bracket(dc)[0])); return o
size = lambda c: bracket(c)[1] - bracket(c)[0] + 1
SMALL = min(size(name(k)) for k in used)           # the game shrinks long lines: every name goes to the smallest size
def norm(c, ref=None):
    s = SMALL / (ref or size(c)); return c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS) if abs(s - 1) > .01 else c


def header(k):                                     # "King X granted 1 <award> to" without the name, and a colon drawn after it
    b = blocks[k]; y0, y1 = b['l1'][1] - 5, b['l2'][2] + 6; c = I(b['f']).crop((265, y0, 1045, y1)).copy()
    ImageDraw.Draw(c).rectangle((b['x0'] - 3 - 265, b['l2'][1] - y0 - 3, c.width, c.height), fill=BG); v = np.array(c).astype(int)
    d = np.abs(v[b['l2'][1] - y0 - 2:b['l2'][2] - y0 + 3] - np.array(BG)).sum(2) > 90; xe = np.where(d.any(0))[0].max()
    w1 = np.where((np.abs(v[:b['l1'][2] - y0 + 3] - np.array(BG)).sum(2) > 90).any(0))[0].max(); o = c.crop((0, 0, max(w1, xe + 20) + 6, c.height))
    r = np.where(d[:, max(0, xe - 14):xe + 1].any(1))[0] + b['l2'][1] - y0 - 2; dr = ImageDraw.Draw(o); q = max(2, round((r.max() - r.min()) * .13)); x = xe + 4 + q
    for y in (r.min() + q + 1, r.max() - q): dr.ellipse((x - q, y - q, x + q, y + q), fill=DARK)
    return o, size(raw(k))


def page():
    f0 = blocks[0]['f']; PW, PX = 1000, 85; top = 142; cv = Image.new('RGB', (1170, 400 + 80 * len(used) + 900), PAGE); d = ImageDraw.Draw(cv)
    t = I(f0).crop((85, 578, 1085, 680)).copy(); t.paste(t.crop((830, 0, 900, 102)).resize((95, 102)), (905, 0)); cv.paste(t, (PX, 40))   # title bar without its X
    d.rectangle((PX, top, PX + PW, cv.height), fill=BG); y = top + 38
    for i, aw in enumerate(x for x in AWARD if GR.get(x)):
        if i:                                      # gold line with a diamond between awards
            y += 14; cx = PX + PW // 2; d.line((PX + 90, y, cx - 22, y), fill=GOLD, width=3); d.line((cx + 22, y, PX + PW - 90, y), fill=GOLD, width=3)
            d.polygon([(cx, y - 11), (cx + 11, y), (cx, y + 11), (cx - 11, y)], fill=GOLD)
            for x in (cx - 36, cx + 36): d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=GOLD)
            y += 48
        ks = [k for _t, rows in GR[aw] for k, _n in rows]; hk = B.get('header', {}).get(aw, next((k for k in ks if not blocks[k].get('cut')), None))
        if hk is None or blocks[hk].get('cut'): raise SystemExit(f'{AWARD[aw]}: no grant with both lines whole; ask for another screenshot')
        h, ref = header(hk); h = norm(h, ref); b = blocks[hk]; cy = (b['l1'][1] + b['l2'][2]) // 2
        cv.paste(I(b['f']).crop((148, cy - 48, 252, cy + 48)), (PX + 62, y + (min(h.height, 110) - 96) // 2)); tx = PX + 185; cv.paste(h, (tx, y)); y += h.height + 6
        for g, (_t, rows) in enumerate(GR[aw]):
            y += 16 if g else 0
            for k, _n in rows: c = norm(name(k)); cv.paste(c, (tx - 3, y + 8 - bracket(c)[0])); y += SMALL + 12
        y += 24
    bot = y + 50; H = bot + 40; bg = I(f0).crop((0, 95, 1170, 2460)).resize((1170, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
    m = Image.new('L', (1170, H), 0); md = ImageDraw.Draw(m); md.rectangle((PX, 40, PX + PW, bot - 30), fill=255); md.rounded_rectangle((PX, bot - 60, PX + PW, bot), radius=24, fill=255)
    bg.paste(cv.crop((0, 0, 1170, H)), (0, 0), m); return bg


SERIF = [f for f in ('/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf') if os.path.exists(f)]
def font(z):
    f = ImageFont.truetype(SERIF[0], z)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    return f
def write(d, t, x, y, w, z, fill, shade=None):     # centred; shrinks until it fits
    while d.textlength(t, font=font(z)) > w and z > 12: z -= 1
    if shade: d.text((x + 2, y + 3), t, font=font(z), fill=shade, anchor='mm')
    d.text((x, y), t, font=font(z), fill=fill, anchor='mm')


def cover():
    d0, d1 = window(B, KIT.get('reign_days', 14))  # the whole reign, as "Awards date" in the Excel
    t = f'{d0:%B} {d0.day} – {d1.day}, {d1.year}' if (d0.year, d0.month) == (d1.year, d1.month) else \
        f'{d0:%B} {d0.day} – {d1:%B} {d1.day}, {d1.year}' if d0.year == d1.year else f'{d0:%B} {d0.day}, {d0.year} – {d1:%B} {d1.day}, {d1.year}'
    c = KIT.get('cover') or {}; f = os.path.join(a.kit, c.get('file') or 'covers/cover_exalted_award.png')
    if os.path.isfile(f):
        im = Image.open(f).convert('RGB'); x, y = c.get('date', [im.width // 2, round(im.height * .897)])
        write(ImageDraw.Draw(im), t, x, y, c.get('date_width', round(im.width * .625)), c.get('date_size', round(im.width * .06)), tuple(c.get('color', (92, 52, 18))), tuple(c.get('shade', (225, 190, 120))))
    else:
        print('no cover in the kit: plain cover used'); im = Image.new('RGB', (1170, 1755), (31, 47, 85)); d = ImageDraw.Draw(im)
        d.rectangle((40, 40, 1130, 1715), outline=GOLD, width=6); d.rectangle((58, 58, 1112, 1697), outline=GOLD, width=2)
        for s, y, z in (('EXALTED AWARD', 640, 120), ('Honor Roll', 790, 76), (t, 1010, 56), (f"[{AL.get('tag', '')}] {AL.get('name', '')} · Kingdom #{AL.get('kingdom', '')}" if AL else '', 1120, 42)):
            if s: write(d, s, 585, y, 960, z, (243, 227, 189))
    return im.resize((1170, round(im.height * 1170 / im.width)), Image.LANCZOS)


ims = [cover(), page()]; ims[0].save('cover.jpg', quality=92); ims[1].save('list.jpg', quality=92)
out = f"{KIT.get('file_prefix', 'Exalted_Award')}_Honor_Roll_{B['castle_battle']}.pdf"; K = min(585 / 1170, 14300 / max(i.height for i in ims))
c = canvas.Canvas(out); c.setTitle(out[:-4].replace('_', ' ')); c.setAuthor(CREDIT); c.setCreator(CREDIT); c.setProducer(CREDIT); c.setSubject(ABOUT)
for im in ims:
    b = io.BytesIO(); im.save(b, 'JPEG', quality=92, subsampling=0); b.seek(0); c.setPageSize((im.width * K, im.height * K)); c.drawImage(ImageReader(b), 0, 0, im.width * K, im.height * K); c.showPage()
c.save(); print(out, f'{os.path.getsize(out) / 1e6:.1f} MB |', {AWARD[x]: len(B['grants'].get(x, [])) for x in AWARD})
if missing(B, KIT): print('not given yet, or missing in the screenshots:', missing(B, KIT))
