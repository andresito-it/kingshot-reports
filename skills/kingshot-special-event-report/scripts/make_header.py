"""make_header.py - the title bar of the event for the PDF, from the user's own screenshot: no back arrow, title centred.

usage:  python3 make_header.py <screenshot.png> <out.png> [--rows 96,252] [--box 0,470] [--period auto]

--rows: the bunting rows of the screenshot (it changes a little with the event: 96..252 or 98..246 on 1170 x 2532).
--box:  x range that holds the back arrow + title (it is repainted with the bunting one period to the right).
--title: x range of the white title text inside the box (default 150,470).
The scallop period is measured automatically (autocorrelation); the white title is lifted with an alpha mask
and pasted centred. Look at the result: if bits of the old title remain, widen --box."""
import argparse, numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, gaussian_filter
ap = argparse.ArgumentParser(); ap.add_argument("shot"); ap.add_argument("out")
ap.add_argument("--rows", default="96,252"); ap.add_argument("--box", default="0,470"); ap.add_argument("--period", default="auto"); ap.add_argument("--title", default="150,470")
A = ap.parse_args(); y0, y1 = map(int, A.rows.split(",")); x0, x1 = map(int, A.box.split(",")); t0, t1 = map(int, A.title.split(","))
B = np.array(Image.open(A.shot).convert("RGB"))[y0:y1].astype(float); H, W, _ = B.shape
if A.period == "auto":   # shift that best repeats the bunting right of the box (decorations ignored by median)
    seg = B[int(H * 0.5):, x1:x1 + 200]
    errs = {p: np.median(np.abs(seg - B[int(H * 0.5):, x1 + p:x1 + p + 200])) for p in range(250, min(560, W - x1 - 200))}
    P = min(errs, key=errs.get)
else: P = int(A.period)
clean = B.copy()
src = x0 + P
if src + (x1 - x0) > W: raise SystemExit("box too wide for the measured period")
clean[:, x0:x1] = B[:, src:src + (x1 - x0)]
if x0 + 2 * P + 60 <= W: clean[:, x0:x0 + 60] = B[:, x0 + 2 * P:x0 + 2 * P + 60]
# title: near-white pixels inside --title (the back arrow sits left of it) -> alpha with the dark outline
alpha = np.clip((B[:, t0:t1].min(2) - 200) / 55, 0, 1)
if alpha.max() > 0.5:
    m = binary_dilation(alpha > 0.3, iterations=4)
    a2 = gaussian_filter(m.astype(float), 0.8)
    cs = np.where(a2.max(0) > 0.05)[0]; c0, c1 = cs[0], cs[-1] + 1
    piece, pa = B[:, t0 + c0:t0 + c1], a2[:, c0:c1, None]
    tx = (W - (c1 - c0)) // 2
    clean[:, tx:tx + c1 - c0] = piece * pa + clean[:, tx:tx + c1 - c0] * (1 - pa)
Image.fromarray(clean.clip(0, 255).astype("uint8")).save(A.out); print("saved", A.out, "period", P)
