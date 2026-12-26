"""Page 3 of the battle PDF: the battle mail (result, alliances, Stats / MVP) and its Personal Point Ranking.

usage:  python3 mail_page.py screens.json page3.png

screens.json: "mail": ["top.png", "r1.png", "r2.png", ...]   first the top of the mail (date and Stats), then the
ranking from its orange title bar down to the last player. The rewards of the mail are personal: never included.
The '>' arrow, the top bar and the Delete button are removed. Measured on iPhone 1170 x 2532.
"""
import json, sys
import numpy as np
from PIL import Image
from merit_lists import load

TOP, BOT = 280, 2300                       # visible part of the mail


def no_arrow(a, first):
    o = a.copy()
    if not first:                          # mirror of the clean left side of the panel
        a[1228:1340, 1080:1165] = o[1228:1340, 5:90][:, ::-1]; return a
    for y in range(1230, 1334): a[y, 1119:1161] = o[y, 1162]
    for y in range(1230, 1295): a[y, 1086:1119] = o[y, 1895 - np.arange(1086, 1119)]
    for y in range(1295, 1334): a[y, 1086:1131] = o[y, 1170 - np.arange(1086, 1131)]
    return a


def title_top(a):
    c = a[TOP:BOT, 40:340].astype(int).mean(1); m = (np.abs(c - [243, 189, 98]).max(1) < 14); y = np.argmax(m)
    if not m.any(): raise SystemExit('the orange "Personal Point Ranking" bar is not in the first ranking screenshot')
    return TOP + int(y)


def panel_end(a):                          # last row of the ranking panel (its side border stops there)
    bg = a[:, 20].astype(int); b = np.abs(a[:, 40:46].astype(int) - bg[:, None]).max((1, 2)) > 12
    ys = np.where(b[TOP + 40:BOT])[0] + TOP + 40; y = ys[0]
    for q in ys:
        if q - y > 3: break
        y = q
    return min(BOT, int(y) + 48)


def build(cfg, out):
    im = [no_arrow(load(cfg, f), i == 0) for i, f in enumerate(cfg['mail'])]; r = im[1:]
    bg = np.median(im[0][1500:1700, 5:30].reshape(-1, 3), axis=0).astype(np.uint8)
    s = [a[TOP:BOT] for a in r]; t = title_top(r[0]) - 3 - TOP; s[0] = s[0][t:]; s[-1] = s[-1][:panel_end(r[-1]) - TOP]
    res = s[0]
    for i in range(1, len(s)):
        a, b = s[i - 1], s[i]              # text columns only: the avatars move
        df, d = min((np.abs(a[d:d + min(len(a) - d, len(b)):2, 430:1050:2].astype(int) - b[:min(len(a) - d, len(b)):2, 430:1050:2]).mean(), d) for d in range(200, len(a) - 60))
        print(f'  {cfg["mail"][i + 1]}: offset {d}, difference {df:.2f}' + ('   <-- CHECK THIS JOIN' if df > 1.5 else ''))
        ov = len(a) - d; ref = np.median(b[:, 700:900].reshape(-1, 3), axis=0)
        pl = lambda q: np.abs(q[130:1050].astype(int) - ref).max() <= 10
        ys = sorted(range(20, min(ov, len(b)) - 20), key=lambda k: abs(k - ov // 2)); k = next((k for k in ys if pl(a[d + k]) and pl(b[k])), ov // 2)
        res = np.concatenate([res[:len(res) - (ov - k)], b[k:]], 0)
    gap = lambda h: np.full((h, 1170, 3), bg, np.uint8)
    page = np.concatenate([gap(24), im[0][274:BOT], gap(20), res, gap(24)], 0); Image.fromarray(page).save(out); print('page', page.shape[1], 'x', page.shape[0], out)


if __name__ == '__main__':
    build(json.load(open(sys.argv[1])), sys.argv[2])
