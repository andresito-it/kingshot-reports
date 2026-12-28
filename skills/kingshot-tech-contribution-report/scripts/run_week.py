"""The whole week in ONE command: screenshots -> history -> strip -> Excel -> recalc -> PDF.

usage:  python3 run_week.py week.json          (run it from a work folder; outputs go to "outdir")

week.json
{
  "kit":   "/home/claude/kit",                     the user's kit folder (config/, kit.json, covers/, history/)
  "start": "2026-12-07",                           MONDAY of the week (mail date minus 7 days; the mail arrives on Monday)
  "shots": ["a.png", "b.png", ...],                mail screenshots in SCROLL order (No. 1 first), not upload order
  "top":   [["Storm·Rider", 255240], ...],         the names EXACTLY as shown in the game + points, in the order of the mail
  "names": {"Storm·Rider": "Rider", ...},          in-game name -> Player, only for the names that differ from their Player
  "excluded": "reason",                            optional: week shown apart and not counted (see build_excel.py)
  "patches": [{"y": [a, b], "x": [x0, x1], "shot": 2, "src": y}],   optional: repairs player rows covered by an arrow in every
                                                   screenshot. Copies clean pixels into rows a..b of strip.png from row "src" of
                                                   screenshot "shot" (0 = first, 1170 wide) or, without "shot", of the strip itself
  "crop": [450, 57],                               optional: rows cut off the top / bottom of the strip, this week only
  "notes": "text",                                 optional
  "names_sheet": true,                             optional (default true): false = no Names sheet in the Excel
  "outdir": "/mnt/user-data/outputs"               optional
}
It stops with STOP if something does not add up (rows, order of the points, a Player twice), and prints
WARNING for things to look at (points that are not a multiple of the step, a first-timer that may be an old name).
Writes history/week_<start>.json and the kit's page (index.html, assets/, scripts/) in the kit: save the whole kit afterwards.
"""
import json, sys, os, subprocess, datetime as dt, collections
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
W = json.load(open(sys.argv[1], encoding='utf-8'))
def die(m): print('STOP:', m); sys.exit(1)
KIT = W['kit']
kit = json.load(open(os.path.join(KIT, 'kit.json'), encoding='utf-8'))
RWF = os.path.join(KIT, 'data', 'rewards.json')
if not os.path.exists(RWF): RWF = os.path.join(SKILL, 'data', 'rewards.json')
rw = json.load(open(RWF, encoding='utf-8')); TOPN = max(r['to'] for r in rw['rewards']); STEP = rw.get('points_step', 0)
# ---- dates and names
s = dt.date.fromisoformat(W['start']); e = s + dt.timedelta(days=6)
if s.weekday() != 0: die('"start" is not a Monday')
ab = lambda d: d.strftime('%b'); full = lambda d: d.strftime('%B')
stem = f"{kit.get('file_prefix', 'Weekly_Alliance_Tech_Contribution')}_{ab(s)}{s.day}-{'' if s.month == e.month else ab(e)}{e.day}_{e.year}"
if s.year != e.year: cover_text = f"{full(s)} {s.day}, {s.year} - {full(e)} {e.day}, {e.year}"
elif s.month == e.month: cover_text = f"{full(s)} {s.day} - {e.day}, {e.year}"
else: cover_text = f"{full(s)} {s.day} - {full(e)} {e.day}, {e.year}"
print('week:', stem, '|', cover_text)
# ---- checks
top = W['top']; names = W.get('names', {})
if not top: die('no rows')
if len(top) > TOPN: die(f'{len(top)} rows, the mail has {TOPN}')
if len(top) < TOPN: print(f'WARNING: {len(top)} rows; the mail normally lists {TOPN} (fine only if the alliance has fewer members)')
pts = [p for _, p in top]
if any(x < y for x, y in zip(pts, pts[1:])): die('the points do not go from high to low (a misread row, or the order changed)')
for n, p_ in top:
    if STEP and p_ % STEP: print(f'WARNING: {n} {p_} is not a multiple of {STEP}: read it again in the screenshot (a few real totals are not multiples; if it says so, keep it)')
players = [names.get(n, n) for n, _ in top]
dup = [q for q, c in collections.Counter(players).items() if c > 1]
if dup: die(f'the same Player twice this week: {dup}')
for k in names:
    if k not in [n for n, _ in top]: print(f'WARNING: "{k}" is in names but not in top')
# ---- history
hd = os.path.join(KIT, 'history'); os.makedirs(hd, exist_ok=True)
week = {'start': W['start'], 'top': [[n, p_, names[n]] if names.get(n, n) != n else [n, p_] for n, p_ in top]}
for k in ('excluded', 'notes'):
    if W.get(k): week[k] = W[k]
json.dump(week, open(os.path.join(hd, f"week_{W['start']}.json"), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = W.get('outdir', '/mnt/user-data/outputs'); os.makedirs(out, exist_ok=True)
run = lambda *a_: subprocess.run([sys.executable, *a_], check=True)
# ---- 1. strip of the mail
m = kit.get('mail', {})
z = ['--zones', ','.join(str(v) for v in m['zones'])] if m.get('zones') else []
run(os.path.join(HERE, 'mail_stitch.py'), *z, 'strip.png', *W['shots'])
if W.get('patches'):
    import cv2
    strip = cv2.imread('strip.png'); clean = strip.copy()
    for q in W['patches']:
        (a, b), (x0, x1) = q['y'], q['x']; src = clean
        if q.get('shot') is not None:
            src = cv2.imread(W['shots'][q['shot']])
            if src.shape[1] != 1170:
                src = cv2.resize(src, (1170, round(src.shape[0] * 1170 / src.shape[1])), interpolation=cv2.INTER_CUBIC)
        strip[a:b, x0:x1] = src[q['src']:q['src'] + b - a, x0:x1]
    cv2.imwrite('strip.png', strip); print('patches applied:', len(W['patches']))
# ---- 2. Excel
xlsx = os.path.join(out, stem + '.xlsx')
cmd = [os.path.join(HERE, 'build_excel.py'), '--config', os.path.join(KIT, 'config', 'alliance.json'), '--history', hd,
       '--rewards', RWF, '--out', xlsx]
if W.get('names_sheet') is False: cmd.append('--no-names-sheet')
run(*cmd)
r = subprocess.run([sys.executable, os.path.join(HERE, 'recalc.py'), xlsx], capture_output=True, text=True)
print(r.stdout.strip())
if r.returncode: die('recalc found formula errors or a wrong font: do not deliver\n' + r.stderr[-500:])
# ---- 3. PDF
import glob
covers = sorted(glob.glob(os.path.join(KIT, 'covers', 'cover_tech_*')))
crop = W.get('crop') or m.get('crop', [450, 57])
sys.path.insert(0, HERE)
from tech_pdf import make, plain_cover
if covers: cover, cs = covers[0], kit['cover_stamp']
else:
    al = json.load(open(os.path.join(KIT, 'config', 'alliance.json'), encoding='utf-8'))['alliance']
    cover = 'cover_plain.png'; cx, cy, cw = plain_cover(cover, al['tag'], al['name']); cs = {'cx': cx, 'cy': cy, 'width': cw}
    print('no cover in the kit yet: plain cover used')
make(cover, cover_text, 'strip.png', os.path.join(out, stem + '.pdf'), cs['cx'], cs['cy'], cs['width'], crop[0], crop[1],
     title=stem.replace('_', ' '))
# ---- 4. page of the kit, with previews of this week
from PIL import Image
from kit_page import build
as_ = os.path.join(KIT, 'assets'); os.makedirs(as_, exist_ok=True)
for a, b in (('cover_stamped.jpg', 'latest_cover.jpg'), ('page2_top.png', 'latest_top.jpg'), ('page2_bottom.png', 'latest_bottom.jpg')):
    im = Image.open(a).convert('RGB'); im.thumbnail((900, 900)); im.save(os.path.join(as_, b), quality=82)
build(KIT)
print('\nDONE:', stem + '.xlsx', '+', stem + '.pdf', '| look at page2_top.png, page2_bottom.png and any inpainted rows')
