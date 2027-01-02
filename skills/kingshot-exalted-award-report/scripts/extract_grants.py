"""Step 1. "List of Grants" screenshots -> every grant, without the repeats of the overlap.

usage:  python3 extract_grants.py shot1.png shot2.png ...        (any order; run it in a work folder)

Writes:
  blocks.pkl         every grant read (screenshot, rows of its two lines, name, chest, time, repeat of)
  sheet.png          check sheet: number, chest G/K/S, screenshot, time, name. Repeats in grey with "= n". LOOK AT IT.
  battle_draft.json  draft of battle.json: grants without repeats, oldest first, as [number, "TAG", "name"] read by OCR.
                     The OCR only helps: check every tag and name against sheet.png.
Chest by its colour: G = General's Commendation (gold), K = Knight's Award (blue), S = Soldier's Commendation (brown).

It says so when
  - two screenshots in a row share no grant ("NO OVERLAP"): something may be missing between them, ask for that part;
  - the same player got the same award twice at different times: both are kept.
Screenshots are put in order by the times they show (newest first, as in the game). Without OCR (tesseract) the order
given is kept: give them from top to bottom.

Measured on 1170 x 2532: panel background RGB 235,232,223; date bar RGB 222,213,197 at column 145; text in columns
265-1035, rows 690-1965. Another size: fit_screen.py first.
"""
import sys, os, re, json, pickle
import numpy as np
from PIL import Image, ImageDraw
BG = np.array([235, 232, 223]); BAR = np.array([222, 213, 197])


def bands(a):                                     # rows: 'B' date bar, 'T' line of text
    bar = np.abs(a[:, 145] - BAR).sum(1) < 12; reg = a[:, 265:1035]
    ink = ((np.abs(reg - BG).sum(2) > 120) & (np.abs(reg - BAR).sum(2) > 120)).sum(1); res = []; cur = None
    for y in range(690, 1965):
        t = 'B' if bar[y] else 'T' if ink[y] > 2 else '.'
        if cur and cur[0] == t: cur[2] = y
        else:
            if cur: res.append(tuple(cur))
            cur = [t, y, y]
    res.append(tuple(cur)); return [r for r in res if r[0] != '.']


def chest(c):
    r, g, b = c
    return 'K' if b > r else 'G' if r - b > 60 and g > 150 else 'S'


def ocr(im):
    try:
        import pytesseract
        return pytesseract.image_to_string(im.resize((im.width * 2, im.height * 2), Image.LANCZOS), config='--psm 7').strip()
    except Exception: return ''


def read(path):
    pil = Image.open(path).convert('RGB')
    if pil.size != (1170, 2532): raise SystemExit(f'{path}: {pil.size[0]} x {pil.size[1]}, run fit_screen.py on it first (SKILL.md, "Other phones")')
    a = np.array(pil).astype(int); bs = bands(a); out = []
    # grant cut at the top: its first line is hidden but its name is whole -> give it a made-up first line (cut=True)
    lone = len(bs) > 1 and bs[0][0] == 'T' and bs[1][0] == 'B' and bs[0][1] > 711 and bs[0][2] - bs[0][1] > 25
    if lone: bs.insert(0, ('T', bs[0][1] - 1, bs[0][1] - 1))
    for i in range(len(bs) - 1):
        l1, l2 = bs[i], bs[i + 1]
        if not (l1[0] == l2[0] == 'T' and l1[1] > 700 and l2[2] < 1945 and l2[1] - l1[2] < 20): continue
        reg = a[l2[1] - 4:l2[2] + 5]; R, G, B = reg[..., 0], reg[..., 1], reg[..., 2]
        org = (R > 190) & (G > 90) & (G < 185) & (B < 140) & (R - B > 80); xs = np.where(org.any(0))[0]; xs = xs[xs > 265]
        if not len(xs): continue
        far = np.where((np.abs(reg[:, :1040] - BG).sum(2) > 40).any(0))[0]; far = far[far > 265]   # thin ornaments are not orange
        x1 = int(far.max()) if len(far) and far.max() - xs.max() < 80 else int(xs.max()); when = ''
        if i > 0 and bs[i - 1][0] == 'B':
            m = re.search(r'(\d{4})\D(\d{2})\D(\d{2})\s*(\d{2})\D(\d{2})\D(\d{2})', ocr(pil.crop((265, bs[i - 1][1] + 4, 1035, bs[i - 1][2] - 3))))
            if m: when = '%s-%s-%s %s:%s:%s' % m.groups()
        icon = a[l1[1]:l2[2], 160:240].reshape(-1, 3).mean(0)
        out.append(dict(f=path, l1=l1, l2=l2, x0=int(xs.min()), x1=x1, chest=chest(icon), when=when, dup=None, cut=lone and i == 0))
    if not out: print(f'WARNING: no grant found in {os.path.basename(path)}')
    return out


def crop(b): return Image.open(b['f']).convert('RGB').crop((b['x0'] - 3, b['l2'][1] - 4, b['x1'] + 4, b['l2'][2] + 5))


def same(p, q):
    if abs(p.width - q.width) > 2 or abs(p.height - q.height) > 2: return False
    w, h = min(p.width, q.width), min(p.height, q.height); g = lambda c: np.array(c.crop((0, 0, w, h))).astype(int)
    return np.abs(g(p) - g(q)).mean() < 6


def main(shots):
    S = [s for s in (read(p) for p in shots) if s]
    if not S: raise SystemExit('no grants found: are these "List of Grants" screenshots?')
    t = lambda s: [b['when'] for b in s if b['when']]
    if all(t(s) for s in S): S.sort(key=lambda s: (max(t(s)), min(t(s))), reverse=True)
    else: print('NOTE: some times could not be read: screenshots kept in the order given (it must be top to bottom)')
    print('order:', ', '.join(os.path.basename(s[0]['f']) for s in S))
    blocks = [b for s in S for b in s]; C = [crop(b) for b in blocks]
    for j, b in enumerate(blocks):
        for i in range(j):
            o = blocks[i]
            if o['dup'] is None and o['f'] != b['f'] and o['chest'] == b['chest'] and same(C[i], C[j]):
                if o['when'] and b['when'] and o['when'] != b['when']: print(f'NOTE: {i} and {j} look the same with different times ({o["when"]} / {b["when"]}): both kept, check them'); continue
                b['dup'] = i; break
    k = 0
    for n, s in enumerate(S):
        if n and not any(b['dup'] is not None for b in s):
            print(f'NO OVERLAP between {os.path.basename(S[n - 1][0]["f"])} and {os.path.basename(s[0]["f"])}: a grant may be missing between {k - 1} and {k}')
        k += len(s)
    pickle.dump(blocks, open('blocks.pkl', 'wb'))
    sh = Image.new('RGB', (1080, sum(c.height + 8 for c in C) + 10), 'white'); d = ImageDraw.Draw(sh); y = 0
    for k, (b, c) in enumerate(zip(blocks, C)):
        rep = b['dup'] is not None; sh.paste(c, (320, y))
        d.text((5, y + 10), f"{k:>3} {b['chest']} {os.path.basename(b['f'])[:14]} {b['when'][5:]}" + (f"  = {b['dup']}" if rep else ''), fill='gray' if rep else 'black'); y += c.height + 8
    sh.save('sheet.png'); G = {'G': [], 'K': [], 'S': []}; W = []
    for k in range(len(blocks) - 1, -1, -1):
        b = blocks[k]
        if b['dup'] is not None: continue
        s = ocr(C[k]); m = re.match(r'\s*[\[\(\|]{0,2}\s*([A-Za-z0-9]{3})\s*[\]\)\|]\s*(.*)', s)
        G[b['chest']].append([k, m.group(1) if m else '', (m.group(2) if m else s).strip()]); W += [b['when']] if b['when'] else []
    json.dump({'castle_battle': '', 'king': '', 'first_grant': min(W)[:10] if W else '', 'last_grant': max(W)[:10] if W else '', 'grants': G},
              open('battle_draft.json', 'w'), ensure_ascii=False, indent=1)
    print(len(blocks), 'read,', sum(map(len, G.values())), 'grants without repeats:', {a: len(v) for a, v in G.items()}, '| from', min(W)[:10] if W else '?', 'to', max(W)[:10] if W else '?')


if __name__ == '__main__': main(sys.argv[1:])
