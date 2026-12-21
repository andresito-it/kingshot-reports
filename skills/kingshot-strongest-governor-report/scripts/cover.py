"""Cover of each PDF: the kit's cover template + the title ribbon + kingdoms, kings and date.

usage:  python3 cover.py kit.json week.json <day 1..7 | total | final> out.png

The template is made ONCE by the user (see kits/strongest-governor/covers/README.md): an empty base
picture and then its fixed parts (castles, banners, crown, flags...) placed on it, saved as one
finished template. From then on this script only writes what changes:
  - the title ribbon of that PDF (covers/ribbons/<ribbon>.png, made once per day + total + final),
  - on every banner: kingdom label, "#<kingdom>" and "[TAG]King" with the crown icon,
  - the date (daily PDFs) or two lines (Total / Final) on the scroll at the bottom.
Kings: week.json "kings_start" until the local castle battle, "kings_after" from "kings_change_day" on
(and for Total / Final).

kit.json -> "cover" (pixels of the template):
  "template": "covers/cover_template.png",
  "ribbons": {"1": "covers/ribbons/day1.png", ..., "total": "...", "final": "..."},
  "ribbon": [centre_x, top_y, width],
  "banners": [[cx, label_y, text_width], ...]   one per OTHER kingdom, in the order of week.json "banner_order"
  "own_banner": [cx, label_y, text_width],      your kingdom (bigger text)
  "scroll": [centre_x, y, max_width],  "crown": "covers/crown.png" (optional), "out_width": 1170
"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = ['/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
CJK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
MAIN = next((f for f in FONTS if os.path.exists(f)), FONTS[-1])
try:
    from fontTools.ttLib import TTFont
    _HAS = set(TTFont(MAIN).getBestCmap())
except Exception:
    _HAS = None


def _font_for(ch):
    if ord(ch) >= 0x2E80 and os.path.exists(CJK):
        return CJK
    if _HAS is None or ord(ch) in _HAS:
        return MAIN
    return FONTS[-1]          # DejaVu has most decorated letters (Ξ, Λ, ...)


def segs(t):
    out = []
    for ch in t:
        f = _font_for(ch)
        if out and out[-1][0] == f:
            out[-1][1] += ch
        else:
            out.append([f, ch])
    return out


def width(t, s):
    return sum(ImageFont.truetype(f, s).getlength(x) for f, x in segs(t))


def draw(im, cx, y, t, s, fill=(255, 255, 255), stroke=3, maxw=None):
    while maxw and width(t, s) > maxw and s > 9:
        s -= 1
    d = ImageDraw.Draw(im); x = cx - width(t, s) / 2
    for f, part in segs(t):
        fo = ImageFont.truetype(f, s)
        d.text((x, y), part, font=fo, fill=fill, stroke_width=stroke, stroke_fill=(45, 22, 8)); x += fo.getlength(part)
    return s


def shadow_paste(im, sp, xy, r=4, op=130):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); m = sp.split()[3].point(lambda v: v * op // 255)
    sh.paste((0, 0, 0, 255), (xy[0] + 3, xy[1] + 4), m); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(r))); im.alpha_composite(sp, xy)


def king_line(im, cx, y, tag, king, size, maxw, crown):
    t = f'[{tag}]{king}' if tag else king
    s = size
    while width(t, s) + s * 1.3 > maxw and s > 10:
        s -= 1
    ci = None
    if crown:
        h = int(s * 1.45); ci = crown.resize((round(crown.width * h / crown.height), h), Image.LANCZOS)
    w = width(t, s); tot = w + (ci.width + 4 if ci else 0)
    x0 = cx - tot / 2
    if ci:
        shadow_paste(im, ci, (int(x0), int(y + s * 0.6 - ci.height / 2)), r=2, op=120); x0 += ci.width + 4
    draw(im, x0 + w / 2, y, t, s, stroke=2)


def make(kit, week, which, out):
    root = os.path.dirname(os.path.abspath(kit['_path']))
    P = lambda p: os.path.join(root, p)
    c = kit['cover']
    im = Image.open(P(c['template'])).convert('RGBA')
    crown = Image.open(P(c['crown'])).convert('RGBA') if c.get('crown') else None
    later = which in ('total', 'final') or int(which) >= int(week.get('kings_change_day') or 99)
    kings = {str(k): v for k, v in (week['kings_after'] if later and week.get('kings_after') else week['kings_start']).items()}
    own = str(week['kingdom'])
    for (cx, y, mw), k in zip(c['banners'], week['banner_order']):
        label, tag, king = kings[str(k)]
        draw(im, cx, y, label, 18, fill=(255, 226, 140), stroke=2, maxw=mw)
        draw(im, cx, y + 22, f'#{k}', 31, maxw=mw)
        king_line(im, cx, y + 68, tag, king, 16, mw, crown)
    cx, y, mw = c['own_banner']; label, tag, king = kings[own]
    draw(im, cx, y, label, 26, fill=(255, 226, 140), maxw=mw)
    draw(im, cx, y + 28, f'#{own}', 50, maxw=mw)
    king_line(im, cx, y + 95, tag, king, 22, mw, crown)
    rib = c.get('ribbons', {}).get(str(which))
    if rib and os.path.exists(P(rib)):
        rcx, ry, rw = c['ribbon']; r = Image.open(P(rib)).convert('RGBA'); r = r.resize((rw, round(r.height * rw / r.width)), Image.LANCZOS)
        shadow_paste(im, r, (rcx - rw // 2, ry), r=5, op=120)
    sx, sy, smw = c['scroll']
    if which in ('total', 'final'):
        lines = [(f'KINGDOM #{own} TOTAL RANKING' if which == 'total' else 'CROSS-KINGDOM RANKING', 30), (week['range'], 25)]
    else:
        lines = [(week['days'][int(which) - 1]['date'], 34)]
    d = ImageDraw.Draw(im); y = sy - (22 if len(lines) == 2 else 0)
    for t, s in lines:
        fo = ImageFont.truetype(SERIF, s)
        while fo.getlength(t) > smw:
            s -= 1; fo = ImageFont.truetype(SERIF, s)
        d.text((sx - fo.getlength(t) / 2, y), t, font=fo, fill=(78, 42, 18)); y += s + 12
    im = im.convert('RGB'); ow = c.get('out_width', 1170)
    im.resize((ow, round(im.height * ow / im.width)), Image.LANCZOS).save(out)
    return out


if __name__ == '__main__':
    kp, wp, which, out = sys.argv[1:5]
    kit = json.load(open(kp)); kit['_path'] = kp
    make(kit, json.load(open(wp)), which, out); print('cover', out)
