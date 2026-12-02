"""Bear Hunt PDF (one per bear): cover with the date + the ranking page, in ONE command.

usage:  python3 bear_pdf.py bN.json

bN.json example (Bear 2):
{
  "trap": 2,
  "date": "2026-11-30",                       # date from the in-game mail
  "kit": "/home/claude/kit",                  # folder where your kit was downloaded
  "mail": "/mnt/user-data/uploads/mail.png",  # screenshot of the Bear Hunt mail (Rallies / Total Alliance Damage)
  "shots": [                                  # Damage Ranking screenshots, in order
    ["/mnt/user-data/uploads/rank1.png", 1, 5],   # file, first rank, last rank taken from it
    # optional 4th value: rank of the first COMPLETE row seen in that screenshot, when it is
    # lower than the first rank taken (overlap), e.g. [file, 14, 17, 13]
    ["/mnt/user-data/uploads/rank2.png", 6, 9]
  ],
  "own_green": null,                          # or [shot_index, rank] if the screenshot taker's own row is green
  "outdir": "/mnt/user-data/outputs"          # optional
}
Settings that depend on YOUR cover art (where the date goes) live in <kit>/kit.json:
  {"cover_stamp": {"cx": 592, "cy": 1628, "width": 508}, "file_prefix": "Bear_Hunt_Event"}
  cx/cy/width are pixels on the 1170 x 1755 cover page.

How it works (no dependence on earlier chats):
- templates/page_trapN_<R>rows.png is a clean page 2 (art + Success + Battle Overview + band
  "Trap N Damage Rewards" + header + R rows + bottom). Its row area is resized to the new row count
  and every row is replaced by the row taken from the screenshots. Only the Rallies/Total lines
  are taken from today's mail. The Trap 3 texts (strips) are already baked into the Trap 3 template.
- Rows: the script finds every rank box (colour (240,218,198) at x=125) in each screenshot,
  keeps only rows fully inside the list, and anchors by the first rank box it sees whose rank is
  known (rank boxes 1-3 are medals, so the first box seen in the top screenshot is rank 4).
- Writes cover + page as a 2-page PDF (1170 px wide, resolution 100) and preview PNGs
  (prev_rows.png, prev_top.png, prev_seams.png) that MUST be looked at before delivering.
"""
import sys, json, os, glob, datetime
import numpy as np
from PIL import Image

KIT = None
DST_PITCH = 222.83          # row pitch on the page (measured by hand; rows line up like wanted posters, one bounty each)
C1 = 1953.0                  # centre of rank 1 on the page
LIST_TOP, LIST_BOT = 770, 1865   # visible list on a 1170x2532 screenshot (rows clipped outside)

# per screenshot size: row scale x/y, source pitch, source x of page x=75,
# mail map  in = (out - o)/S + i  for the Rallies/Total band
SIZES = {
    (1170, 2532): dict(SX=1.017, SY=1.0152, P=219.4, X0=84.0, S=1.0145, ox=-18.2, ix=0, oy=367.1, iy=0, dy=0),
    (1179, 2556): dict(SX=1.0098, SY=1.0083, P=221.0, X0=84.75, S=1.012, ox=574.5, ix=588, oy=1425, iy=1105, dy=30),
}

def boxes(a, P):
    """centres of complete rank boxes (non-medal ranks) in a screenshot array"""
    col = a[:, 125].astype(int)
    ok = (abs(col[:, 0]-240) < 6) & (abs(col[:, 1]-218) < 6) & (abs(col[:, 2]-198) < 6)
    out, s = [], None
    for y, v in enumerate(ok):
        if v and s is None: s = y
        if not v and s is not None:
            if y - s > 120: out.append((s + y - 1) / 2)
            s = None
    return out

def kit_settings():
    p = os.path.join(KIT, 'kit.json')
    k = json.load(open(p)) if os.path.exists(p) else {}
    k.setdefault('cover_stamp', {'cx': 592, 'cy': 1628, 'width': 508})
    k.setdefault('file_prefix', 'Bear_Hunt_Event')
    return k


def stamp_cover(trap, text):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from stamp import stamp
    src = glob.glob(os.path.join(KIT, 'covers', f'cover_trap{trap}_*.png'))[0]
    c = Image.open(src).convert('RGB').resize((1170, 1755), Image.LANCZOS)
    tmp = '/tmp/_cover_empty.png'; c.save(tmp)
    st = kit_settings()['cover_stamp']
    return stamp(tmp, text, '/tmp/_cover.png', cx=st['cx'], cy=st['cy'], width=st['width'])

def main(cfg):
    global KIT
    KIT = cfg.get('kit', '/home/claude/kit')
    trap = cfg['trap']; d = datetime.date.fromisoformat(cfg['date'])
    datetxt = f"{d:%B} {d.day}, {d.year}"
    tpl = glob.glob(os.path.join(KIT, 'templates', f'page_trap{trap}_*rows.*'))[0]
    NOLD = int(os.path.basename(tpl).rsplit('_', 1)[1].split('rows')[0])
    p = Image.open(tpl).convert('RGB')
    shots = cfg['shots']; N = shots[-1][2]
    Yk = lambda k: int(round(C1 + (k-1)*DST_PITCH + DST_PITCH/2))   # bottom edge of row k
    # 1) resize the row area of the template to N rows
    if N <= NOLD:
        base = Image.new('RGB', (1170, p.height - (Yk(NOLD) - Yk(N))))
        base.paste(p.crop((0, 0, 1170, Yk(N))), (0, 0))
        base.paste(p.crop((0, Yk(NOLD), 1170, p.height)), (0, Yk(N)))
    else:
        ex = N - NOLD; Yo, Yp = Yk(NOLD), Yk(NOLD-1)
        base = Image.new('RGB', (1170, p.height + ex*(Yo-Yp)))
        base.paste(p.crop((0, 0, 1170, Yo)), (0, 0))
        for i in range(ex): base.paste(p.crop((0, Yp, 1170, Yo)), (0, Yo + i*(Yo-Yp)))
        base.paste(p.crop((0, Yo, 1170, p.height)), (0, Yo + ex*(Yo-Yp)))
    out = base
    # 2) rows from the screenshots
    bands = {}; log = []
    for si, sh in enumerate(shots):
        f, a_, b_ = sh[:3]; first_full = sh[3] if len(sh) > 3 else a_
        im = Image.open(f).convert('RGB'); g = SIZES[im.size]
        arr = np.array(im)
        cs = [c for c in boxes(arr, g['P']) if c - 105 > LIST_TOP + g['dy'] and c + 105 < LIST_BOT + g['dy']]
        bx_all = boxes(arr, g['P'])
        # anchor: in the first screenshot the first box is rank 4 (1-3 are medals);
        # in the others the first COMPLETE row is rank a_
        if a_ == 1:
            c_a = bx_all[0] - 3*g['P']
        else:
            c_a = cs[0] + (a_ - first_full)*g['P']
        if cfg.get('own_green') and cfg['own_green'][0] == si:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from recolor_own_row import recolor
            im = recolor(im, c_a + (cfg['own_green'][1] - a_)*g['P'])
        log.append((os.path.basename(f), a_, b_, round(c_a, 1)))
        for k in range(a_, b_+1):
            csk = c_a + (k - a_)*g['P']; Ck = C1 + (k-1)*DST_PITCH
            y0 = int(round(Ck - DST_PITCH/2)); y1 = int(round(Ck + DST_PITCH/2)); h = y1 - y0
            band = im.transform((1170, h), Image.AFFINE,
                                (1/g['SX'], 0, g['X0'] - 75/g['SX'], 0, 1/g['SY'], csk + (y0-Ck)/g['SY']),
                                resample=Image.BICUBIC)
            if k == a_ and k > 1: band.paste(bands[k-1].crop((0, 0, 1170, 12)), (0, 0))
            bands[k] = band
            out.paste(band.crop((45, 0, 1125, h)), (45, y0))
    # 3) Rallies / Total lines from today's mail
    m = Image.open(cfg['mail']).convert('RGB'); g = SIZES[m.size]; S = g['S']
    x0, x1, ya, yb = 150, 1020, 1385, 1535
    mb = m.transform((x1-x0, yb-ya), Image.AFFINE,
                     (1/S, 0, (x0-g['ox'])/S + g['ix'], 0, 1/S, (ya-g['oy'])/S + g['iy']), resample=Image.BICUBIC)
    out.paste(mb, (x0, ya))
    # 4) cover + PDF
    cover = stamp_cover(trap, datetxt)
    kind = cfg.get('kind', {1: 'Bear 1 - Capped', 2: 'Bear 2 - Capped', 3: 'Bear 3 - FFA'}[trap])
    name = f"{kit_settings()['file_prefix']}_{d:%A}_{d:%B}_{d.day:02d}_{d.year} ({kind})"
    od = cfg.get('outdir', '/mnt/user-data/outputs'); os.makedirs(od, exist_ok=True)
    pdf = os.path.join(od, name + '.pdf')
    cover.save(pdf, save_all=True, append_images=[out], resolution=100, title=name.replace('_', ' '),
               author='kingshot-reports by andresito-it', creator='kingshot-reports by andresito-it',
               subject='Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports')
    # 5) previews to check
    wd = cfg.get('workdir', '/tmp'); t = int(C1 - DST_PITCH/2)
    half = (N + 1)//2
    pv = Image.new('RGB', (1170, int(half*DST_PITCH/2) + 2), 'white')
    pv.paste(out.crop((0, t, 1170, t + int(half*DST_PITCH))).resize((585, int(half*DST_PITCH/2))), (0, 0))
    pv.paste(out.crop((0, t + int(half*DST_PITCH), 1170, t + int(2*half*DST_PITCH))).resize((585, int(half*DST_PITCH/2))), (585, 0))
    pv.save(os.path.join(wd, 'prev_rows.png'))
    out.crop((0, 1250, 1170, 1950)).resize((585, 350)).save(os.path.join(wd, 'prev_top.png'))
    seams = [s[1] for s in shots[1:]]
    sm = Image.new('RGB', (1170, 230*((len(seams)+1)//2)), 'white')
    for i, k in enumerate(seams):
        y = int(C1 + (k-1)*DST_PITCH - DST_PITCH/2)
        sm.paste(out.crop((0, y-230, 1170, y+230)).resize((585, 230)), (585*(i % 2), 230*(i//2)))
    sm.save(os.path.join(wd, 'prev_seams.png'))
    print('PDF:', pdf, '| page', out.size, '| rows', N, '| template rows', NOLD)
    for l in log: print('  shot', l)

if __name__ == '__main__':
    main(json.load(open(sys.argv[1])))
