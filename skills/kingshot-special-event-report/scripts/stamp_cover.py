"""stamp_cover.py - finishes a cover: 1170 px wide, date on the parchment and, if you want, your alliance's logo on top.

usage:  python3 stamp_cover.py cover_in.png cover_out.jpg "November 28, 2026" [logo.png] [--sky N[:R]]

The date is centred on the empty parchment scroll at the bottom of the picture (found by its colour) and gets smaller if needed.
logo.png  your own logo, with transparent background. Not the logo of the game.
--sky N:R there is no room for the logo: adds N rows of sky on top, stretched from the first R clean rows (default 50).
Always look at the result.
"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SKY = 0; SR = 50
if "--sky" in sys.argv:
    i = sys.argv.index("--sky"); v = sys.argv[i + 1].split(":"); SKY = int(v[0]); SR = int(v[1]) if len(v) > 1 else 50; del sys.argv[i:i + 2]
SRC, OUT, DATE = sys.argv[1:4]; LOGO = sys.argv[4] if len(sys.argv) > 4 else None
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
im = Image.open(SRC).convert("RGB")
if SKY:
    o = np.array(im); st = im.crop((0, 0, im.width, SR)).filter(ImageFilter.MedianFilter(15)).filter(ImageFilter.GaussianBlur(2))
    st = np.array(st.resize((im.width, SR + SKY), Image.BICUBIC)).astype(float)
    k = np.clip((np.arange(SR) - SR * .1) / (SR * .7), 0, 1)[:, None, None]      # blend stretched sky -> original rows
    st[SKY:] = st[SKY:] * (1 - k) + o[:SR] * k
    rng = np.random.default_rng(7); L = Image.new("L", (im.width, SKY), 0); dd = ImageDraw.Draw(L)
    for _ in range(max(6, im.width * SKY // 9000)):                              # a few soft stars
        x, y, r = rng.integers(10, im.width - 10), rng.integers(6, max(7, SKY - 6)), rng.choice([1, 1, 2, 3]); dd.ellipse((x - r, y - r, x + r, y + r), fill=230)
    m = np.array(L.filter(ImageFilter.GaussianBlur(.8))).astype(float)[..., None] / 255
    st[:SKY] = st[:SKY] * (1 - m) + 255 * m
    im = Image.fromarray(np.concatenate([st.clip(0, 255).astype("uint8"), o[SR:]]))
if LOGO:   # logo ~30% of width, 10 px from top, soft shadow
    lg = Image.open(LOGO).convert("RGBA"); w = int(im.width * 0.30)
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    x = (im.width - w) // 2; y = max(10, int((SKY + SR - lg.height) * .42)) if SKY else 10
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); a = lg.split()[3].point(lambda v: v * 0.55)
    sh.paste(Image.new("RGBA", lg.size, (40, 20, 5, 255)), (x + 4, y + 6), a)
    im = Image.alpha_composite(im.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(6)))
    im.alpha_composite(lg, (x, y)); im = im.convert("RGB")
W = 1170; im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
a = np.array(im).astype(int)
def parchment_box(a):
    H, W, _ = a.shape; cx = W // 2
    rows = [y for y in range(int(H * 0.75), H) if a[y, cx, 0] > 215 and a[y, cx, 1] > 130 and a[y, cx, 2] > 40 and a[y, cx, 0] - a[y, cx, 2] > 55]
    if not rows: return int(W * .2), int(W * .8), int(H * .89)
    runs, st = [], rows[0]
    for p, q in zip(rows, rows[1:] + [10**9]):
        if q - p > 6: runs.append((st, p)); st = q
    y0, y1 = max(runs, key=lambda r: r[1] - r[0]); xs0, xs1 = [], []
    for y in range(y0, y1 + 1, 3):
        r = a[y]; ok = (r[:, 0] > 210) & (r[:, 1] > 125) & (r[:, 2] > 40) & (r[:, 0] - r[:, 2] > 55)
        ok = np.convolve(ok.astype(float), np.ones(25) / 25, mode="same") > 0.5
        L = cx
        while L > 0 and ok[L - 1]: L -= 1
        R = cx
        while R < W - 1 and ok[R + 1]: R += 1
        xs0.append(L); xs1.append(R)
    return int(np.median(xs0)), int(np.median(xs1)), (y0 + y1) // 2
x0, x1, yc = parchment_box(a)
size = 64
while True:
    f = ImageFont.truetype(FONT, size); bb = f.getbbox(DATE)
    if bb[2] - bb[0] <= (x1 - x0) * 0.92 or size <= 30: break
    size -= 2
tw, th = bb[2] - bb[0], bb[3] - bb[1]; tx = (x0 + x1) // 2 - tw // 2 - bb[0]; ty = yc - th // 2 - bb[1]
mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).text((tx, ty), DATE, font=f, fill=255)
outline = mask.filter(ImageFilter.MaxFilter(7)); shadow = outline.filter(ImageFilter.GaussianBlur(5))
g = np.zeros((im.height, W, 3)); t = np.clip((np.arange(im.height) - (ty + bb[1])) / max(th, 1), 0, 1)[:, None]
top, mid, bot = np.array([255, 236, 150.]), np.array([240, 160, 40.]), np.array([150, 80, 10.])
col = np.where(t < .5, top + (mid - top) * (t / .5), mid + (bot - mid) * ((t - .5) / .5)); g[:] = col[:, None, :]
base = im.convert("RGBA")
base.alpha_composite(Image.composite(Image.new("RGBA", im.size, (30, 15, 5, 160)), Image.new("RGBA", im.size, (0, 0, 0, 0)), shadow))
base.alpha_composite(Image.composite(Image.new("RGBA", im.size, (70, 35, 10, 255)), Image.new("RGBA", im.size, (0, 0, 0, 0)), outline))
gold = Image.fromarray(g.astype("uint8")).convert("RGBA"); base.paste(gold, (0, 0), mask)
base.convert("RGB").save(OUT); print("stamped", (x0, x1, yc), "font", size)
