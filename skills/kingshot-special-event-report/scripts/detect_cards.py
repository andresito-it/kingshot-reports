"""detect_cards.py - gives every ranking card of the screenshots its rank and writes <folder>/cands.json.

usage:  python3 detect_cards.py <folder> --screen stage|total|side [--firsts 1,6,11,...] [--special 200,500] [--max 100]
                                [--top 878] [--bg R,G,B] [--bottom 2212] [--full-h 200]

Copy the screenshots into the folder in scroll order: S01.png, S02.png ... (any size other than 1170 x 2532: fit_screen.py first).
--screen   which list it is (its first row). --top changes it if the list of an event starts somewhere else.
--firsts   the first WHOLE card of each screenshot, read by eye: always exact. Without it the ranks are read from the badges
           (OCR) and from the cards repeated in two screenshots; look at every CHECK line.
--special  positions the game shows after the Top 100. --max: length of the list (a side ranking can have 500).
The panel colour, the end of the list and the height of a card are measured by themselves; the last three options force them.
cands.json: {rank: [{f, t, b, h, ct, cb}]}; ct / cb = the card is cut at the top / bottom of that screenshot.
"""
import sys, os, json, argparse, subprocess, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cards import runs, shots, measure, TOPS
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("dir"); ap.add_argument("--screen", choices=list(TOPS), default="stage")
ap.add_argument("--top", type=int); ap.add_argument("--bottom", type=int); ap.add_argument("--bg"); ap.add_argument("--full-h", type=int)
ap.add_argument("--firsts"); ap.add_argument("--special", default="200,500"); ap.add_argument("--max", type=int, default=100)
A = ap.parse_args(); files = shots(A.dir)
if not files: raise SystemExit("no screenshots in " + A.dir)
BG, BOT, FH = measure(files); TOP = A.top or TOPS[A.screen]
if A.bg: BG = tuple(int(v) for v in A.bg.split(","))
BOT = A.bottom or BOT; FH = A.full_h or FH
print("panel", BG, "| list", TOP, "-", BOT, "| whole card", FH)
def rank_ocr(a, t):
    votes = {}
    for th in (243, 236, 248):
        box = a[t + 50:t + 155, 85:215].astype(int); m = box.min(2) > th
        img = Image.fromarray(np.where(m, 0, 255).astype("uint8")).resize((390, 315))
        img = Image.fromarray(np.pad(np.array(img), 40, constant_values=255)); img.save(f"/tmp/_rk{os.getpid()}.png")
        r = subprocess.run(["tesseract", f"/tmp/_rk{os.getpid()}.png", "-", "--psm", "7", "-c", "tessedit_char_whitelist=0123456789"], capture_output=True, text=True).stdout.strip()
        if r: votes[r] = votes.get(r, 0) + 1
    return max(votes, key=votes.get) if votes else ""
special = [int(x) for x in A.special.split(",") if x]
seq = list(range(1, A.max + 1)) + [s for s in special if s > A.max]
cands = {}
def add(r, f, s, h, ct, cb): cands.setdefault(str(r), []).append(dict(f=f, t=s, b=s + h, h=h, ct=ct, cb=cb))
if A.firsts:
    firsts = [int(x) for x in A.firsts.split(",")]
    assert len(firsts) == len(files), f"{len(firsts)} firsts for {len(files)} screenshots"
    for f, first in zip(files, firsts):
        i = seq.index(first)
        for s, h in runs(f, BG, TOP, BOT):
            e = s + h
            if s <= (TOP + 18 if A.screen == "stage" else TOP + 8) and h < FH - (5 if A.screen == "stage" else 0):
                if i > 0: add(seq[i - 1], f, s, h, True, False)
            elif e >= BOT - 4 and h < FH + 3:
                if i < len(seq): add(seq[i], f, s, h, False, True)
            else:
                add(seq[i], f, s, h, False, False); i += 1
else:
    def sig(a, s):
        g = a[s + 60:s + 145, 380:1090].astype(float).mean(2)[::2, ::2]; return (g - g.mean()) / (g.std() + 1e-6)
    prev = []  # [(rank, sig)] of the previous screenshot
    for f in files:
        a = np.array(Image.open(f).convert("RGB")); rr = runs(f, BG, TOP, BOT)
        full = [(s, h) for s, h in rr if (h >= FH or (h >= 180 and s > TOP + 6)) and s + h <= BOT - 2]
        if not full: continue
        t0 = full[0][0]; idx = [round((s - t0) / 219.6) for s, h in full]
        sigs = [sig(a, s) for s, h in full]
        vis = [(s, h) for s, h in rr if s >= TOP and s + 150 < BOT and h >= 150]   # name+points area visible
        vsig = [(round((s - t0) / 219.6), sig(a, s)) for s, h in vis]
        reads = [rank_ocr(a, s) for s, h in full]
        offs = {}
        for i, rd in zip(idx, reads):
            if rd.isdigit(): offs[int(rd) - i] = offs.get(int(rd) - i, 0) + 1
        prev_max = max([int(k) for k, v in cands.items() if any(not c['ct'] and not c['cb'] for c in v) and int(k) <= A.max] or [0])
        seen_max = max([int(k) for k in cands if int(k) <= A.max] or [0])   # also ranks only seen cut by the own row
        base = None
        for i, sg in vsig:                     # 1) exact overlap with the previous screenshot
            for pr, ps in prev:
                if sg.shape == ps.shape and ((sg - ps) ** 2).mean() < 0.05: base = pr - i; break
            if base is not None: break
        how = "overlap"
        if base is None:                      # 2) no overlap: continue after the previous screenshot
            base = prev_max + 1 if prev_max else (max(offs, key=offs.get) if offs and max(offs.values()) > 1 else 1); how = "next"
        if offs:
            ob = max(offs, key=offs.get)
            if ob != base and offs[ob] > len(full) // 2 and offs[ob] > offs.get(base, 0) and (not prev_max or prev_max - 9 <= ob <= seen_max + 1):
                print("note", os.path.basename(f), f"{how} said base {base}, badges say {ob} -> using badges"); base, how = ob, "badges"
        if offs.get(base, 0) < max(1, len(full) // 2): print("CHECK", os.path.basename(f), how, "base", base, "badge reads", reads)
        for i, (s, h), rd in zip(idx, full, reads):
            r = int(rd) if rd.isdigit() and int(rd) in special and int(rd) > base + i else base + i
            add(r, f, s, h, False, False)
        last = max((int(k) for k, v in cands.items() for c in v if c["f"] == f and not c["ct"] and not c["cb"]), default=0)
        prev = [(base + i, sg) for i, sg in vsig]
        for s, h in rr:
            if (s, h) in full: continue
            k = round((s - t0) / 219.6); r = base + k
            if s > TOP + 6 and h >= 155:            # last card cut by the own row: it may be a special row (200/500)
                rd = rank_ocr(a, s)
                if rd.isdigit() and int(rd) in special and int(rd) > r: r = int(rd)
                elif last in seq[:-1] and last >= A.max: r = seq[seq.index(last) + 1]      # after the Top 100 only special rows follow
            add(r, f, s, h, s <= TOP + 6, s > TOP + 6)
json.dump(cands, open(os.path.join(A.dir, "cands.json"), "w"))
full = {int(r) for r, v in cands.items() if any(not c["ct"] and not c["cb"] for c in v)}
top = max(full) if full else 0
want = [r for r in seq if r <= max(top, A.max)] if A.firsts else list(range(1, top + 1))
want += [s for s in special if str(s) in cands and s not in want]   # special rows seen only partly are reported too
print("ranks found:", len(full), "| never fully visible:", [r for r in want if r not in full and (r <= A.max or r in special)])
