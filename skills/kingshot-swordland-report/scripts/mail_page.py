"""Page 3 of the battle PDF: the battle mail (result, Legion Tally and Personal Relic Points) in one long sheet.

usage:  python3 mail_page.py screens.json page3.png                 also writes page3_cut.png (look at it: nothing of the rewards left)
        python3 mail_page.py --read page3.png draft.json            first reading of the ranking, to check against what you read by eye

screens.json (paths relative to it): "mail": ["m1.png", "m2.png", ...]   the whole mail from top to bottom, each screenshot
sharing some rows with the one before. Removed: the '>' and '<' arrows, the top bar, the Delete button, the "Expires in" line
and the Rewards block (your personal rewards). "mail_cut": [y0, y1] in screens.json forces the rows to cut.
If a finger mark or a coin covers something, take that screenshot again. Measured on iPhone 1170 x 2532.
"""
import json, os, re, sys
import numpy as np
from PIL import Image

TOP, BOT = 245, 2299                                         # visible part of the mail
A0, A1 = 1205, 1355                                          # rows of the side arrows


def load(base, f):
    im = Image.open(os.path.join(base, f)).convert('RGB')
    if im.size != (1170, 2532): raise SystemExit(f'{f}: {im.size[0]} x {im.size[1]}, run fit_screen.py on it first (SKILL.md, "Other phones")')
    return np.asarray(im).astype(np.int16)


def no_arrows(a):
    """both side strips of the arrow rows are copied from another row with the same two colours beside them"""
    a = a.copy()
    for xs, p, q in ((slice(1084, 1170), 1078, 1050), (slice(0, 86), 88, 5)):
        rows = np.r_[1214:max(765, 250):-1, 1346:1795]
        for y in range(1215, 1345):
            d = np.abs(a[rows, p] - a[y, p]).sum(1) + np.abs(a[rows, q] - a[y, q]).sum(1); ok = np.flatnonzero(d <= 8)
            if len(ok): a[y, xs] = a[rows[ok[0]], xs]
            elif xs.start: a[y, xs] = a[y, 0:86][::-1]
    return a


def offset(A, B):
    """how far B is scrolled from A (text columns; the arrow rows are not compared)"""
    ga, gb = A[:, 100:1060].mean(2), B[:, 100:1060].mean(2); tex = gb.std(1) > 12; best = (999, 0)
    for d in range(60, 2000):
        y = np.arange(TOP, BOT - d); y = y[tex[y] & ((y < A0) | (y > A1)) & ((y + d < A0) | (y + d > A1))]
        if len(y) >= 15: best = min(best, (np.abs(ga[y + d] - gb[y]).mean(), d))
    return best


def rewards(m):
    """rows of the Rewards block: from its grey-beige title bar to the tan bar of Legion Tally"""
    col = m[:, 100].astype(int)

    def first(c, y0, y1): return next((y for y in range(y0, min(y1, len(col) - 8)) if np.abs(col[y:y + 8] - c).max() <= 8), None)
    t = first((221, 181, 134), 600, 3000); g = first((205, 181, 153), 600, t) if t else None
    if t is None: print('  !! "Legion Tally" bar not found: look at the page')
    return [g - 10, t - 5] if g else None


def build(cfg, base, out):
    raw = [load(base, f) for f in cfg['mail']]; ims = [no_arrows(a) for a in raw]; at = [0]
    for i in range(1, len(ims)):
        e, d = offset(raw[i - 1], raw[i]); at.append(at[-1] + d); print(f"  {cfg['mail'][i]}: offset {d}, difference {e:.2f}" + ('   <-- CHECK THIS JOIN' if e > 6 else ''))
    page = np.zeros((at[-1] + BOT, 1170, 3), np.uint8)
    for g in range(TOP, len(page)):                          # each row from a screenshot where no arrow covers it, if there is one
        c = [i for i in range(len(ims)) if TOP <= g - at[i] < BOT]; i = next((i for i in c if not A0 <= g - at[i] <= A1), c[0]); page[g] = ims[i][g - at[i]]
    m = page[TOP:]; cut = cfg.get('mail_cut') or rewards(m)
    if cut: m = np.concatenate([m[:cut[0]], m[cut[1]:]])
    m = m[:-100]; Image.fromarray(m).save(out); Image.fromarray(m[600:1500]).save(out[:-4] + '_cut.png')
    print('page', m.shape[1], 'x', m.shape[0], out, '- rewards cut:', cut or 'no rewards block found')


def read(page, out):
    import pytesseract
    im = Image.open(page).convert('L'); t = []
    for y in range(0, im.height, 1500): c = im.crop((380, y, 900, min(im.height, y + 1500))); t += pytesseract.image_to_string(c.resize((c.width * 2, c.height * 2), Image.LANCZOS), config='--psm 6').split('\n')
    t = [x.strip(' |\\/\'‘’`~») ') for x in t if x.strip()]; i = next((k for k, x in enumerate(t) if 'Relic' in x), 0) + 1; r = []
    while i < len(t) - 1:
        v = re.sub(r'\D', '', t[i + 1])
        if re.search(r'[^\W\d_]', t[i]) and (v or re.fullmatch(r"[oO0'@)8]+", t[i + 1].replace(' ', ''))): r.append([t[i], int(v or 0)]); i += 2
        else: i += 1
    json.dump(r, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(len(r), 'players read ->', out, '(a first reading: check every name and number by eye)')


if __name__ == '__main__':
    if sys.argv[1] == '--read': read(sys.argv[2], sys.argv[3])
    else: build(json.load(open(sys.argv[1], encoding='utf-8')), os.path.dirname(os.path.abspath(sys.argv[1])), sys.argv[2])
