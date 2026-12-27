"""Second reading (OCR) of the personal ranking, to catch a misread digit.

usage:  python3 check_rows.py list_personal.png edition_YYYY-MM-DD.json
Prints every row whose missions or points differ. Look at those rows on the screenshot: the OCR can be the wrong one.
Needs tesseract. It also checks that ranks go from high to low and compares the sum with the alliance total.
"""
import json, re, sys
import pytesseract
from PIL import Image

PITCH = 219.42
im = Image.open(sys.argv[1]).convert('L'); ed = json.load(open(sys.argv[2], encoding='utf-8')); bad = 0
for i, (name, done, total, pts, *_) in enumerate(ed['personal']):
    y = int(i * PITCH)
    a = re.sub(r'\D', '', pytesseract.image_to_string(im.crop((850, y + 5, 1080, y + 195)).resize((690, 570)), config='--psm 6'))
    b = re.findall(r'\d+', pytesseract.image_to_string(im.crop((440, y + 100, 850, y + 165)).resize((1230, 195)), config='--psm 7'))[:2]
    if a != str(pts) or b != [str(done), str(total)]:
        bad += 1; print(f'  look at rank {i + 1} {name}: written {done}/{total} {pts:,} | second reading {"/".join(b)} {a}')
p = [r[3] for r in ed['personal']]
print(f'{len(p)} rows, {bad} to look at')
if p != sorted(p, reverse=True): print('WARNING: points are not from high to low')
d = ed['alliance_points'] - sum(p)
print(f'sum of players {sum(p):,}, alliance total {ed["alliance_points"]:,}, difference {d:,}'
      + (' (somebody left the alliance with points: ask who, or leave "left" empty)' if d > 0 else ' <-- a number is wrong' if d < 0 else ''))
