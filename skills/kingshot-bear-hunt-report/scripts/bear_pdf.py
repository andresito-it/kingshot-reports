"""Bear Hunt PDF (one per bear): cover with the date + the ranking page, in ONE command.

usage:  python3 bear_pdf.py bN.json

bN.json example (Bear 2):
{
  "trap": 2,                                  # 1, 2, 3 or "mega" (Mega Bear: page_mega_* / cover_mega_*)
  "date": "2026-11-30",                       # date from the in-game mail
  "kit": "/home/claude/kit",                  # folder where your kit was downloaded
  "mail": "/mnt/user-data/uploads/mail.png",  # screenshot of the Bear Hunt mail (Rallies / Total Alliance Damage)
  "shots": [                                  # Damage Ranking screenshots, in order
    ["/mnt/user-data/uploads/rank1.png", 1, 5],   # file, first rank, last rank taken from it
    # optional 4th value: rank of the first COMPLETE row seen in that screenshot, when it is
    # lower than the first rank taken (overlap), e.g. [file, 14, 17, 13]. The row cut off at the
    # top of the list does NOT count: if the screenshot shows half of 10 and then 11-15, it is 11.
    ["/mnt/user-data/uploads/rank2.png", 6, 9]
  ],
  "own_green": null,                          # or [shot_index, rank] if the screenshot taker's own row is green
  "outdir": "/mnt/user-data/outputs"          # optional
}
Settings that depend on YOUR cover art (where the date goes) live in <kit>/kit.json:
  {"cover_stamp": {"cx": 592, "cy": 1628, "width": 508}, "file_prefix": "Bear_Hunt_Event"}
  cx/cy/width are pixels on the 1170 x 1755 cover page. No cover in the kit -> a plain cover with the alliance and the date.
  "page" (written by make_template.py): how the art and the Rallies / Total lines of the mail sit on YOUR template.
How each bear is played (Capped / FFA, in the file name) comes from "traps" in <kit>/config/alliance.json.

How it works (no dependence on earlier chats):
- templates/page_trapN_<R>rows.jpg is a clean page 2 (art + Success + Battle Overview + band
  "Trap N Damage Rewards" + header + R EMPTY rows + bottom). Its row area is resized to the new row
  count and every row is filled with the row taken from the screenshots. Keep the template rows empty
  (no names, damage or rank numbers): if a rank were ever missing it shows as an empty row instead of
  an old player. R is only the number of sample rows, not a limit. Only the Rallies/Total lines
  are taken from today's mail. The Trap 3 texts (strips) are already baked into the Trap 3 template.
- Rows: the script finds every rank box (colour (240,218,198) at x=125) in each screenshot,
  keeps only rows fully inside the list, and anchors by the first rank box it sees whose rank is
  known (rank boxes 1-3 are medals, so the first box seen in the top screenshot is rank 4).
- Safety checks: it stops (STOP) if a rank 1..N is missing or repeated in "shots", and it reads the
  rank number of every row 4..N (pytesseract, optional) and prints ATENCION / WARNING if one does not
  match its place, which almost always means a wrong 4th value in "shots".
- Writes cover + page as a 2-page PDF (1170 px wide, resolution 100) and preview PNGs
  (prev_rows.png, prev_top.png, prev_seams.png) that MUST be looked at before delivering.
"""
import sys, json, os, glob, datetime
import numpy as np
from PIL import Image

KIT = None
TRAPS = {'1': 'Capped', '2': 'Capped', '3': 'FFA'}      # used when config/alliance.json has no "traps"
DST_PITCH = 222.83          # row pitch on the page (measured by hand; rows line up like wanted posters, one bounty each)
C1 = 1953.0                  # centre of rank 1 on the page (re-measured on every template, see main)
LIST_TOP, LIST_BOT = 770, 1865   # visible list on a 1170x2532 screenshot (rows clipped outside)

# per screenshot size: row scale x/y, source pitch, source x of page x=75,
# mail map  in = (out - o)/S + i  for the Rallies/Total band
SIZES = {
    (1170, 2532): dict(SX=1.017, SY=1.0152, P=219.4, X0=84.0, S=1.0145, ox=-18.2, ix=0, oy=367.1, iy=0, dy=0),
    (1179, 2556): dict(SX=1.0098, SY=1.0083, P=221.0, X0=84.75, S=1.012, ox=574.5, ix=588, oy=1425, iy=1105, dy=30),
    # 1182 x 2576 (ranking screenshots only; add S/ox/ix/oy/iy to use a mail of this size)
    (1182, 2576): dict(SX=1.004, SY=1.004, P=222.0, X0=84.5, lt=850, lb=1962),
    # 750 x 1334 (small iPhone, ranking screenshots only). bx / bh: column and minimum height used to find the rank boxes.
    (750, 1334): dict(SX=1.583, SY=1.583, P=140.75, X0=53.05, lt=340, lb=1050, bx=80, bh=60),
    # 1320 x 2868 (big iPhone, mail only). oy_rel: page y of the middle of the Rallies and Total lines minus C1;
    # iy: the same point on the mail; ix: centre of the mail; ox: x centre of the Battle Overview box on your template.
    (1320, 2868): dict(S=0.902, ox=585, ix=660, oy_rel=-486.5, iy=1282.25),
    # Android 1080 x 2340 (measured on Mega Bear screenshots). oy_rel: page y of the Rallies line minus C1.
    (1080, 2340): dict(SX=1.101, SY=1.101, P=202.5, X0=76.4, S=1.101, ox=585, ix=540, oy_rel=-514, iy=972, lt=740, lb=1772),
}
# oy values above are for templates with C1 = 1953; other templates are shifted automatically.

def boxes(a, P, x=125, hmin=100):
    """centres of complete rank boxes (non-medal ranks) in a screenshot array
    (x = column inside the rank box left of the digits, hmin = minimum box height; see bx / bh in SIZES)"""
    col = a[:, x].astype(int)
    ok = (abs(col[:, 0]-240) < 6) & (abs(col[:, 1]-218) < 6) & (abs(col[:, 2]-198) < 6)
    out, s = [], None
    for y, v in enumerate(ok):
        if v and s is None: s = y
        if not v and s is not None:
            if y - s > hmin: out.append((s + y - 1) / 2)
            s = None
    return out

def clean_rank_box(page, Ck):
    """paint over light streaks inside the rank box of row centred at Ck (page coords), keeping the digits"""
    a = np.array(page).astype(int); y0, y1, x0, x1 = int(Ck - 63), int(Ck + 64), 104, 232
    box = np.median(a[y0:y1, 110:130].reshape(-1, 3), axis=0)
    reg = a[y0:y1, x0:x1]; reg[np.abs(reg - box).sum(2) < 45] = box
    a[y0:y1, x0:x1] = reg
    return Image.fromarray(a.astype('uint8'))


def medal_card(shot, rank, kit):
    """Make the empty gold / silver / bronze card the own green row is drawn on when it has a medal:
        python3 bear_pdf.py --medal-card SCREENSHOT RANK KIT
    SCREENSHOT: a sharp Damage Ranking screenshot that starts at rank 1, where the row of that RANK (1, 2 or 3)
    is a normal medal row (not the green own row). Writes KIT/templates/medal_cards/card_rank<RANK>.png and the
    text colours in colours.json. Needed once per medal."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from recolor_own_row import make_medal_card
    im = Image.open(shot).convert('RGB'); g = SIZES[im.size]
    c = boxes(np.array(im), g['P'], g.get('bx', 125), g.get('bh', 100))[0] - (4 - rank)*g['P']   # first plain box = rank 4
    h = int(round(DST_PITCH))
    band = im.transform((1170, h), Image.AFFINE, (1/g['SX'], 0, g['X0'] - 75/g['SX'], 0, 1/g['SY'], c - (h/2)/g['SY']), resample=Image.BICUBIC)
    card, nc, dc = make_medal_card(band)
    d = os.path.join(kit, 'templates', 'medal_cards'); os.makedirs(d, exist_ok=True)
    card.save(os.path.join(d, f'card_rank{rank}.png'))
    f = os.path.join(d, 'colours.json'); cols = json.load(open(f)) if os.path.exists(f) else {}
    cols[str(rank)] = {'name': nc, 'damage': dc}; json.dump(cols, open(f, 'w'), indent=1)
    print('medal card', rank, '->', d)


def fix_bottom(band, pb):
    """last row of a screenshot: the part of its bottom hidden under the bottom bar is taken from the previous
    plain row pb (below the texts every plain row is the same). Always the last 16 px; up to 36 px when the
    rows really differ there (some phones hide more). In the extra part the avatar columns get plain card
    colour instead of the other row's avatar."""
    a = np.array(band).astype(int); b = np.array(pb).astype(int); h = a.shape[0]; hb = b.shape[0]
    cols = np.r_[50:240, 450:1120]
    d = np.abs(a[h-36:][:, cols] - b[hb-36:][:, cols]).mean((1, 2))
    bad = np.where(d > 6)[0]
    cut = h - 16 if not len(bad) else min(h - 16, h - 36 + int(bad.min()) - 2)
    o = a.copy(); o[cut:] = b[hb - (h - cut):]
    if cut < h - 16:
        o[cut:h-16, 245:441] = b[hb - (h - cut):hb - 16, 446:447]
    return Image.fromarray(o.astype('uint8'))


def check_ranks(page, N):
    """OCR the rank number of rows 4..N. Prints a warning per screenshot block that reads wrong numbers."""
    try:
        import pytesseract
    except ImportError:
        print('  (rank check skipped: pytesseract not installed)'); return []
    bad = []
    for k in range(4, N + 1):
        Ck = C1 + (k - 1)*DST_PITCH
        a = np.array(page.crop((105, int(Ck - 45), 245, int(Ck + 45)))).astype(int)
        m = (a[..., 2] > 222) & (a[..., 0] > 222)                       # white digits
        b = np.pad(np.where(m, 0, 255).astype('uint8'), 20, constant_values=255)
        im = Image.fromarray(b).resize((b.shape[1]*2, b.shape[0]*2))
        r = pytesseract.image_to_string(im, config='--psm 7 -c tessedit_char_whitelist=0123456789').strip()
        if r and r != str(k) and len(r) == len(str(k)): bad.append((k, r))
    if bad:
        print('ATENCION / WARNING: rank numbers read in the page do not match their place ->',
              ', '.join(f'row {k} shows {r}' for k, r in bad), '-- check the 4th value of each screenshot in "shots".')
    else:
        print('  rank check OK')
    return bad


def kit_settings():
    p = os.path.join(KIT, 'kit.json')
    k = json.load(open(p)) if os.path.exists(p) else {}
    k.setdefault('cover_stamp', {'cx': 592, 'cy': 1628, 'width': 508})
    k.setdefault('file_prefix', 'Bear_Hunt_Event')
    return k


def alliance():
    p = os.path.join(KIT, 'config', 'alliance.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def plain_cover(trap, out):
    """Simple cover for alliances that have not made theirs yet (no game art). Returns cx, cy, width for the date."""
    from PIL import ImageDraw, ImageFont
    W, H = 1170, 1755; F = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; gold = (242, 184, 75); pale = (214, 224, 244)
    g = np.linspace(0, 1, H)[:, None, None]
    im = Image.fromarray((np.array([28, 44, 84]) * (1 - g) + np.array([12, 18, 38]) * g).repeat(W, 1).astype('uint8')); d = ImageDraw.Draw(im)
    d.rounded_rectangle((36, 36, W - 37, H - 37), 28, outline=gold, width=6); d.rounded_rectangle((54, 54, W - 55, H - 55), 20, outline=(120, 92, 44), width=2)
    def line(t, y, size, fill):
        f = ImageFont.truetype(F, size)
        while d.textlength(t, font=f) > W - 200: size -= 2; f = ImageFont.truetype(F, size)
        d.text((W / 2, y), t, font=f, fill=fill, anchor='mm')
    a = alliance(); al = a.get('alliance', {}); mega = tag(trap) == 'mega'; mode = '' if mega else a.get('traps', TRAPS).get(str(trap), '')
    line(f"[{al.get('tag', '')}] {al.get('name', '')}", 420, 62, pale)
    if al.get('kingdom'): line(f"Kingdom #{al['kingdom']}", 510, 40, pale)
    line('MEGA BEAR' if mega else 'BEAR HUNT', 740, 140, gold); line('DAMAGE RANKING', 890, 72, gold)
    d.line((W / 2 - 260, 985, W / 2 + 260, 985), fill=gold, width=3)
    line('Mega Trap · FFA' if mega else f'Bear {trap}' + (f' · {mode}' if mode else ''), 1080, 70, pale)
    im.save(out); return dict(cx=W // 2, cy=1300, width=640)


def stamp_cover(trap, text):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from stamp import stamp
    src = glob.glob(os.path.join(KIT, 'covers', f'cover_{tag(trap)}_*.*'))
    if not src:
        st = plain_cover(trap, '/tmp/_cover_empty.png'); print('no cover for this bear in the kit: plain cover used')
        return stamp('/tmp/_cover_empty.png', text, '/tmp/_cover.png', **st)
    src = src[0]
    c = Image.open(src).convert('RGB').resize((1170, 1755), Image.LANCZOS)
    tmp = '/tmp/_cover_empty.png'; c.save(tmp)
    k = kit_settings(); st = k.get(f'cover_stamp_{tag(trap)}', k['cover_stamp'])   # e.g. cover_stamp_mega
    return stamp(tmp, text, '/tmp/_cover.png', cx=st['cx'], cy=st['cy'], width=st['width'])

def tag(trap):
    """file name tag: trap1 / trap2 / trap3, or mega for the Mega Bear"""
    return 'mega' if str(trap).lower() == 'mega' else f'trap{trap}'


def main(cfg):
    global KIT
    KIT = cfg.get('kit', '/home/claude/kit')
    trap = cfg['trap']; d = datetime.date.fromisoformat(cfg['date'])
    datetxt = f"{d:%B} {d.day}, {d.year}"
    tpl = glob.glob(os.path.join(KIT, 'templates', f'page_{tag(trap)}_*rows.*'))[0]
    NOLD = int(os.path.basename(tpl).rsplit('_', 1)[1].split('rows')[0])
    p = Image.open(tpl).convert('RGB')
    global C1
    C1 = boxes(np.array(p), DST_PITCH)[0] - 3*DST_PITCH     # first plain rank box on the template = rank 4
    SHIFT = C1 - 1953.0
    shots = cfg['shots']; N = shots[-1][2]
    # every rank 1..N must come from exactly one screenshot (a gap would leave an empty row)
    seen = [k for sh in shots for k in range(sh[1], sh[2] + 1)]
    miss = sorted(set(range(1, N + 1)) - set(seen)); dup = sorted({k for k in seen if seen.count(k) > 1})
    if miss or dup:
        sys.exit(f'STOP: ranks missing {miss} / repeated {dup} in "shots". Fix the json before building.')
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
    out = base; clean = base.copy()
    # 2) rows from the screenshots
    bands = {}; log = []
    for si, sh in enumerate(shots):
        f, a_, b_ = sh[:3]; first_full = sh[3] if len(sh) > 3 else a_
        im = Image.open(f).convert('RGB'); g = SIZES[im.size]
        arr = np.array(im)
        lt, lb = g.get('lt', LIST_TOP + g.get('dy', 0)), g.get('lb', LIST_BOT + g.get('dy', 0))
        bx_all = boxes(arr, g['P'], g.get('bx', 125), g.get('bh', 100))
        cs = [c for c in bx_all if c - 0.48*g['P'] > lt and c + 0.48*g['P'] < lb]
        # anchor: in the first screenshot the first box is rank 4 (1-3 are medals);
        # in the others the first COMPLETE row is rank a_
        if a_ == 1:
            c_a = bx_all[0] - 3*g['P']
        else:
            c_a = cs[0] + (a_ - first_full)*g['P']
        own = cfg.get('own_green') if cfg.get('own_green') and cfg['own_green'][0] == si else None
        # a plain neighbour of the own row in this screenshot -> own_plain (any size); recolor only when there is none
        has_nb = bool(own) and any(j >= 4 and max(first_full, a_ if a_ > 3 else 4) <= j <= b_ for j in (own[1]+1, own[1]-1))
        if own and own[1] >= 4 and im.size == (1170, 2532) and not has_nb:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from recolor_own_row import recolor
            im = recolor(im, c_a + (own[1] - a_)*g['P'])
        log.append((os.path.basename(f), a_, b_, round(c_a, 1)))
        for k in range(a_, b_+1):
            csk = c_a + (k - a_)*g['P']; Ck = C1 + (k-1)*DST_PITCH
            y0 = int(round(Ck - DST_PITCH/2)); y1 = int(round(Ck + DST_PITCH/2)); h = y1 - y0
            band = im.transform((1170, h), Image.AFFINE,
                                (1/g['SX'], 0, g['X0'] - 75/g['SX'], 0, 1/g['SY'], csk + (y0-Ck)/g['SY']),
                                resample=Image.BICUBIC)
            if k == a_ and k > 1: band.paste(bands[k-1].crop((0, 0, 1170, 12)), (0, 0))
            # last row of a screenshot: its bottom may sit under the bottom bar (the very last row only when it is really cut)
            if k == b_ and k >= 5 and k-1 in bands and (k < N or csk + 0.5*g['P'] > lb):
                band = fix_bottom(band, bands[k-1])
            plain_done = False
            if own and k == own[1] and own[1] >= 4 and has_nb:
                # own row at rank 4+: rebuild it on a neighbouring plain row of the same screenshot (own_plain)
                nb = [j for j in (k+1, k-1) if j >= 4 and max(first_full, a_ if a_ > 3 else 4) <= j <= b_]
                if nb:
                    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                    from recolor_own_row import own_plain
                    csn = c_a + (nb[0] - a_)*g['P']
                    nband = im.transform((1170, h), Image.AFFINE,
                                         (1/g['SX'], 0, g['X0'] - 75/g['SX'], 0, 1/g['SY'], csn + (y0-Ck)/g['SY']),
                                         resample=Image.BICUBIC)
                    band = own_plain(band, nband); plain_done = True
            mc = os.path.join(KIT, 'templates', 'medal_cards')
            if own and k == own[1] and k <= 3 and os.path.exists(os.path.join(mc, f'card_rank{k}.png')):
                # own row with a medal: drawn on the kit's empty gold / silver / bronze card (real gradient and medal)
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                from recolor_own_row import own_medal
                mcol = json.load(open(os.path.join(mc, 'colours.json')))[str(k)]
                band = own_medal(band, Image.open(os.path.join(mc, f'card_rank{k}.png')), mcol['name'], mcol['damage']); plain_done = True
            if own and k == own[1] and not plain_done and (own[1] <= 3 or im.size != (1170, 2532)):
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                from recolor_own_row import recolor_like
                band = recolor_like(band, clean.crop((0, y0, 1170, y0 + h)))
            bands[k] = band
            out.paste(band.crop((45, 0, 1125, h)), (45, y0))
            if own and k == own[1] and k >= 4 and im.size != (1170, 2532) and not plain_done:
                out = clean_rank_box(out, Ck)          # recolor_like leaves light streaks in the rank box
    # 2a) optional "patch_rows": {"6": "row6.png"}: a finished row band (1170 px wide, page scale) replaces that row,
    #     for a row covered by a game message or an avatar with a glow on the green row (see covered_row.py)
    for r, pf in cfg.get('patch_rows', {}).items():
        yr = int(round(C1 + (int(r)-1)*DST_PITCH - DST_PITCH/2)); pb = Image.open(pf).convert('RGB')
        out.paste(pb.crop((45, 0, 1125, pb.height)), (45, yr))
    #     optional "fix_top": [[row, donor, px]]: the row was cut at the top of the list in every screenshot;
    #     its first px pixels come from a donor plain row (one with the same avatar frame, or with no tall frame)
    for r, dn, px in cfg.get('fix_top', []):
        yr, yd = (int(round(C1 + (k-1)*DST_PITCH - DST_PITCH/2)) for k in (r, dn))
        out.paste(out.crop((45, yd, 1125, yd + px)), (45, yr))
    # 2b) check that the rank number read in each row matches its place (catches a wrong 4th value in "shots")
    warn = check_ranks(out, N)
    # 3) Rallies / Total lines from today's mail
    m = Image.open(cfg['mail']).convert('RGB'); g = SIZES[m.size]; S = g['S']
    x0, x1, ya, yb = 150, 1020, int(1385 + SHIFT), int(1535 + SHIFT)
    oy = C1 + g['oy_rel'] if 'oy_rel' in g else g['oy'] + SHIFT
    pgs = kit_settings().get('page', {}).get(tag(trap))       # written by make_template.py for templates made by it
    if pgs and g['ix'] == 0: g = dict(g, ox=pgs['mail_ox'])
    elif pgs: g = dict(g, ox=585)                             # sizes measured by the centre of the mail
    mb = m.transform((x1-x0, yb-ya), Image.AFFINE,
                     (1/S, 0, (x0-g['ox'])/S + g['ix'], 0, 1/S, (ya-oy)/S + g['iy']), resample=Image.BICUBIC)
    out.paste(mb, (x0, ya))
    if pgs:      # art of today's mail, with its own date, instead of the wiped art of the template
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from make_template import norm_mail, S as MS
        top, h = pgs['art']; mm, _ = norm_mail(cfg['mail'])
        out.paste(mm.transform((1170, int(h*MS)), Image.AFFINE, (1/MS, 0, -pgs['mail_ox']/MS, 0, 1/MS, top), resample=Image.BICUBIC), (0, 0))
    if cfg.get('save_page'): out.save(cfg['save_page'])      # lossless page, the input of covered_row.py
    # 4) cover + PDF
    cover = stamp_cover(trap, datetxt)
    mega = tag(trap) == 'mega'
    mode = '' if mega else alliance().get('traps', TRAPS).get(str(trap), '')
    kind = cfg.get('kind', 'Mega Bear - FFA' if mega else f'Bear {trap}' + (f' - {mode}' if mode else ''))
    prefix = kit_settings().get('mega_file_prefix', 'Mega_Bear_Event') if mega else kit_settings()['file_prefix']
    name = f"{prefix}_{d:%A}_{d:%B}_{d.day:02d}_{d.year} ({kind})"
    od = cfg.get('outdir', '/mnt/user-data/outputs'); os.makedirs(od, exist_ok=True)
    pdf = os.path.join(od, name + '.pdf')
    cover.save(pdf, save_all=True, append_images=[out], resolution=100, title=name.replace('_', ' '),
               author='kingshot-reports by andresito-it', creator='kingshot-reports by andresito-it',
               subject='Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports')
    # small pictures for the page of the kit (kit_page.py)
    ad = os.path.join(KIT, 'assets'); os.makedirs(ad, exist_ok=True)
    cover.convert('RGB').resize((585, round(585*cover.height/cover.width))).save(os.path.join(ad, 'latest_cover.jpg'), quality=85)
    y = max(0, int(C1) - 312); out.crop((0, y, 1170, min(out.height, y + 1500))).resize((585, (min(out.height, y + 1500) - y)//2)).save(os.path.join(ad, 'latest_top.jpg'), quality=85)
    # 5) previews to check
    wd = cfg.get('workdir', '/tmp'); os.makedirs(wd, exist_ok=True); t = int(C1 - DST_PITCH/2)
    half = (N + 1)//2
    pv = Image.new('RGB', (1170, int(half*DST_PITCH/2) + 2), 'white')
    pv.paste(out.crop((0, t, 1170, t + int(half*DST_PITCH))).resize((585, int(half*DST_PITCH/2))), (0, 0))
    pv.paste(out.crop((0, t + int(half*DST_PITCH), 1170, t + int(2*half*DST_PITCH))).resize((585, int(half*DST_PITCH/2))), (585, 0))
    pv.save(os.path.join(wd, 'prev_rows.png'))
    out.crop((0, int(C1) - 703, 1170, int(C1) - 3)).resize((585, 350)).save(os.path.join(wd, 'prev_top.png'))
    seams = [s[1] for s in shots[1:]]
    sm = Image.new('RGB', (1170, 230*((len(seams)+1)//2)), 'white')
    for i, k in enumerate(seams):
        y = int(C1 + (k-1)*DST_PITCH - DST_PITCH/2)
        sm.paste(out.crop((0, y-230, 1170, y+230)).resize((585, 230)), (585*(i % 2), 230*(i//2)))
    sm.save(os.path.join(wd, 'prev_seams.png'))
    print('PDF:', pdf, '| page', out.size, '| rows', N, '| template rows', NOLD)
    for l in log: print('  shot', l)

if __name__ == '__main__':
    if sys.argv[1] == '--medal-card': medal_card(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else: main(json.load(open(sys.argv[1])))
