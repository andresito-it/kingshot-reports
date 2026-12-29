"""check_points.py - second reading of the points: every card against the history file (tesseract).

usage:  python3 check_points.py <folder of screenshots> <history file> [--fix]

For every full card it reads the points and compares them with the rank it was given by detect_cards.py.
  - prints ranks the OCR could not confirm on any card, and cards whose points belong to another rank;
  - --fix moves such cards to the rank whose points they show (closest rank with exactly those points)
    and drops cards it cannot place, then rewrites cands.json.
Ends with 'mismatches N' (ranks never confirmed): look at those cards again on the screenshot. Special rows and cards cut by
the user's own bar always end there. A 5 read as 9 or a lost first digit are the usual slips of the OCR.
It also stops if the points go up at some rank or a name is there twice."""
import sys, os, json, subprocess
from PIL import Image, ImageOps
d, hist = sys.argv[1], sys.argv[2]; FIX = "--fix" in sys.argv
cp = f"{d}/cands.json"; c = json.load(open(cp)); rows = json.load(open(hist))["rows"]
pts = {int(r): p for r, _, p in rows}; byp = {}
for a, b in zip(rows, rows[1:]):
    if b[2] > a[2]: raise SystemExit(f"points go up at rank {b[0]}: {a} -> {b}")
    if b[0] <= a[0]: raise SystemExit(f"ranks out of order: {a} -> {b}")
dup = {n for _, n, _ in rows if [x[1] for x in rows].count(n) > 1}
if dup: raise SystemExit(f"twice in the ranking: {dup}")
for r, p in pts.items(): byp.setdefault(p, []).append(r)
tmp = f"/tmp/_o{os.getpid()}.png"
def read(cd):
    im = Image.open(cd["f"]).convert("L"); t = cd["t"]; res = set()
    for th in (110, 140):
        crop = im.crop((840, t + 60, 1090, t + 145)).resize((500, 170))
        ImageOps.autocontrast(crop).point(lambda v, th=th: 255 if v > th else 0).save(tmp)
        o = subprocess.run(["tesseract", tmp, "-", "--psm", "7", "-c", "tessedit_char_whitelist=0123456789,"], capture_output=True, text=True).stdout.strip().replace(",", "")
        if o.isdigit(): res.add(int(o))
    return res
new = {}; confirmed = set(); moved = 0; dropped = 0
for rk, lst in c.items():
    r = int(rk)
    for cd in lst:
        if cd["ct"] or cd["cb"]: new.setdefault(rk, []).append(cd); continue
        res = read(cd)
        if r in pts and pts[r] in res: confirmed.add(r); new.setdefault(rk, []).append(cd); continue
        cand = [x for p in res for x in byp.get(p, [])]
        if cand:
            to = min(cand, key=lambda x: abs(x - r))
            print(f"card {os.path.basename(cd['f'])} y{cd['t']} given rank {r} shows {sorted(res)} = rank {to}")
            if FIX: new.setdefault(str(to), []).append(cd); confirmed.add(to); moved += 1; continue
        elif r in pts:
            print(f"card {os.path.basename(cd['f'])} y{cd['t']} rank {r}: OCR read {sorted(res)}, expected {pts[r]}")
        new.setdefault(rk, []).append(cd) if not FIX or not cand and r in pts else None
        if FIX and cand == [] and r not in pts: dropped += 1
miss = [r for r in sorted(pts) if r not in confirmed]
for r in miss: print("not confirmed:", r, pts[r])
if FIX: json.dump(new, open(cp, "w")); print(f"fixed: {moved} cards moved, {dropped} dropped")
print("mismatches", len(miss))
