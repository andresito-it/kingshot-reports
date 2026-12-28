"""Combatants lists -> sign-up page of each legion (last page of its battle PDF) and the Power Ranking of the alliance.

usage:  python3 combatants.py cards event.json                      1. cuts every card, numbers it and reads it (cards_L<N>.png)
        python3 combatants.py pages event.json outdir               2. after you fill in "cards": L<N>_page.png + Power Ranking PDF
        python3 combatants.py save  event.json battle_<date>.json   3. sign-ups and power ranking -> the battle file

event.json (paths relative to it):
  {"event": "showdown",                      or "summit" (Summit League)
   "date": "2026-12-27",                     battle date shown by the game (server time)
   "ranking_date": "2026-12-25",             day of these screenshots: date of the Power Ranking (default: date)
   "max": [30, 10],                          places for Join and Substitute (Summit League: [30, 20])
   "rank_totals": {"R5": 1, "R4": 11, "R3": 68, "R2": 3, "R1": 15},      the y of the x/y in every rank header
   "visitors": ["In-game name"],             accounts in the alliance that are not counted (farms, guests): listed apart
   "legions": {"1": {"files": ["a.png", ...],            "Legion N Combatants", top to bottom, every rank open
                     "join": 25, "sub": 1, "power": 76157,       the three numbers at the top of that screen
                     "cards": [["In-game name", 7319], ...],     EVERY card in the order of cards_L<N>.png, read by eye;
                                                                 a third value replaces the status read by the script
                     "from_other": [["In-game name", "Join"]]}, "2": {...}}}
from_other = someone signed up in this legion whose card is not in these screenshots: it is taken from the other
legion's list. For the Power Ranking the two lists are joined, so one complete list is enough.
The script stops if Join / Substitute do not match the game, and checks "power" (the sum of the 20 strongest who signed up).
Measured on iPhone 1170 x 2532.
"""
import json, os, re, sys, uuid
from datetime import date
import numpy as np, pytesseract
from PIL import Image, ImageDraw, ImageFont

CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
CARD, MODAL = (222, 213, 198), (235, 232, 223)               # colours of a card and of the window behind
X0, X1 = 55, 1115; RANKS = ('R5', 'R4', 'R3', 'R2', 'R1')
FONT = next(f for f in ('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(f))
EVENT = {'showdown': 'Swordland Showdown', 'summit': 'Swordland Summit League'}


def load(path):
    c = json.load(open(path, encoding='utf-8')); c['base'] = os.path.dirname(os.path.abspath(path)); c['work'] = os.path.join(c['base'], 'work')
    os.makedirs(c['work'], exist_ok=True); c['d'] = date.fromisoformat(c['date']); c['rd'] = date.fromisoformat(c.get('ranking_date', c['date'])); return c


def shot(c, f):
    f = os.path.join(c['base'], f); im = Image.open(f).convert('RGB')
    if im.size != (1170, 2532): raise SystemExit(f'{f}: {im.size[0]} x {im.size[1]}, run fit_screen.py on it first (SKILL.md, "Other phones")')
    return im


# ------------------------------------------------------------------ 1. cut the cards
def runs(px, x, test, y0=850, y1=2090):
    out = []; s = None
    for y in range(y0, y1 + 1):
        ok = y < y1 and test(px[x, y])
        if ok and s is None: s = y
        if not ok and s is not None: out.append((s, y)); s = None
    return out


def is_card(p): return all(abs(a - b) <= 14 for a, b in zip(p, CARD))
def is_head(p): return 170 <= p[0] <= 225 and 120 <= p[1] <= 175 and 70 <= p[2] <= 140


def ocr(im, psm=6, white=None):
    im = im.convert('L'); im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    return pytesseract.image_to_string(im, config=f'--psm {psm}' + (f' -c tessedit_char_whitelist={white}' if white else ''))


def rank_of(im, a):                                          # the "R4" badge at the left of a rank header
    m = re.search(r'R\s*([1-5])', ocr(im.crop((92, a + 8, 182, a + 68)), 7, 'R12345')); return f'R{m[1]}' if m else None


def same(s, t):
    """same text in the two crops, up to 3 px higher or lower"""
    ink = max(1, np.abs(s - np.median(s)).mean())
    return min(np.abs(s[3 + d:len(s) - 3 + d] - t[3:len(t) - 3]).mean() for d in range(-3, 4)) < ink * .2


def cut(c, n):
    """cards and rank headers in order, without the ones repeated in the next screenshot"""
    items = []; seen = []; rank = None
    for f in c['legions'][n]['files']:
        im = shot(c, f); px = im.load()
        ev = [('card', a, b) for a, b in runs(px, 700, is_card) if b - a >= 185 and a > 855 and b < 2085]
        ev += [('head', a, b) for a, b in runs(px, 600, is_head) if 60 <= b - a <= 95 and a > 850 and b < 2085]
        for kind, a, b in sorted(ev, key=lambda e: e[1]):
            # avatars are animated: only the name and the power are compared
            s = np.asarray(im.crop((305 if kind == 'card' else 80, a, 720 if kind == 'card' else 1100, a + (190 if kind == 'card' else 75))).convert('L')).astype(np.int16)
            if any(k == kind and same(s, t) for k, t in seen): continue
            seen.append((kind, s)); it = dict(kind=kind, src=[f, a, b])
            if kind == 'head':
                r = rank_of(im, a)
                if r is None: print(f'  !! rank header not read in {f} at y={a}: write "rank" by hand in work/cards_L{n}.json')
                if r and r == rank: continue
                if rank is None and r and r != 'R5':        # the first header of the screenshots is not R5: the cards above are one rank up
                    for x in items: x['rank'] = RANKS[RANKS.index(r) - 1]
                    if items: print(f'  the first rank header seen is {r}: {len(items)} cards above it saved as {RANKS[RANKS.index(r) - 1]}')
                rank = r or rank; it['rank'] = rank
            else:
                w = np.asarray(im.crop((700, a + 20, 1100, b - 10))).astype(int); green = ((w[45:, :, 1] - w[45:, :, 0] > 60) & (w[45:, :, 1] - w[45:, :, 2] > 30)).sum()
                blue = (w[45:, :, 2] - w[45:, :, 0] > 90).sum()
                it.update(rank=rank, status='Join' if green > 60 else 'Substitute' if blue > 60 else None, ocr=[x for x in ocr(im.crop((305, a + 10, 720, b - 10))).split('\n') if x.strip()][:2])
                if any(x['kind'] == 'card' and len(it['ocr']) == 2 and x['ocr'] == it['ocr'] and x['src'][0] != f for x in items[-3:]): continue
            items.append(it)
    return items


def cmd_cards(c):
    f = ImageFont.truetype(FONT, 17)
    for n in c['legions']:
        items = cut(c, n); json.dump(items, open(f"{c['work']}/cards_L{n}.json", 'w'), ensure_ascii=False, indent=0)
        cards = [x for x in items if x['kind'] == 'card']; H = 82; sh = Image.new('RGB', (1500, -(-len(cards) // 2) * H), 'white'); d = ImageDraw.Draw(sh)
        for i, x in enumerate(cards):
            X, Y = (i % 2) * 750, i // 2 * H; g, a, b = x['src']; sh.paste(shot(c, g).crop((80, a, 1100, b)).resize((410, 78)), (X, Y))
            d.multiline_text((X + 418, Y + 4), f"{i + 1}. {x['rank']} {x['status'] or '-'}\n" + ' | '.join(x['ocr'])[:34], font=f, fill=(0, 0, 0))
        sh.save(f"{c['work']}/cards_L{n}.png"); st = [x['status'] for x in cards]
        print(f"Legion {n}: {len(cards)} cards, Join {st.count('Join')}, Substitute {st.count('Substitute')} (game: {c['legions'][n].get('join')} / {c['legions'][n].get('sub')}) -> work/cards_L{n}.png")


# ------------------------------------------------------------------ cards with their name and power
def one_line_less(card):
    """card without the "Legion N dispatched" line: erase it and centre name and power again (card cut from x = 80)"""
    A = np.asarray(card).astype(int).copy(); T = A[:, 230:620]
    if (np.abs(T - np.array(CARD)).sum(2) > 150)[150:176].sum() < 150: return card
    b = T[12:128].copy(); T[12:180] = CARD; T[37:153] = b; return Image.fromarray(A.astype('uint8'))


def people(c):
    P = {}
    for n, L in c['legions'].items():
        cards = [x for x in json.load(open(f"{c['work']}/cards_L{n}.json")) if x['kind'] == 'card']
        if len(cards) != len(L.get('cards', [])): raise SystemExit(f"Legion {n}: {len(cards)} cards cut, {len(L.get('cards', []))} in \"cards\"")
        P[n] = [dict(name=v[0], power=v[1], rank=x['rank'], status=(v[2] if len(v) > 2 else x['status']), src=x['src']) for x, v in zip(cards, L['cards'])]
    for n, L in c['legions'].items():
        have = {p['name'] for p in P[n]}
        for name, status in L.get('from_other', []):
            o = next((p for m in P if m != n for p in P[m] if p['name'] == name), None)
            if o is None or name in have: raise SystemExit(f'from_other: {name} is not in the other legion\'s list, or it is already in this one')
            P[n].append(dict(o, status=status, moved=True))
        j, s = (sum(p['status'] == t for p in P[n]) for t in ('Join', 'Substitute'))
        if (j, s) != (L['join'], L['sub']): raise SystemExit(f"Legion {n}: Join {j}, Substitute {s}; the game says {L['join']} and {L['sub']}: a card is missing or read wrong")
        top = sum(sorted((p['power'] for p in P[n] if p['status']), reverse=True)[:20])
        if L.get('power') and top != L['power']: print(f"  !! Legion {n}: the 20 strongest add up to {top:,} and the game shows {L['power']:,}: look at the powers again")
    return P


# ------------------------------------------------------------------ 2a. sign-up page
def text(im, xy, t, size, anchor='mm', sw=3):
    ImageDraw.Draw(im).text(xy, t, font=ImageFont.truetype(FONT, size), fill=(255, 255, 255), anchor=anchor, stroke_width=sw, stroke_fill=(94, 62, 38))


def bar(label, W=1060):                                      # block title, drawn here (no game art)
    im = Image.new('RGB', (W * 4, 96 * 4), MODAL); ImageDraw.Draw(im).rounded_rectangle((80, 8, W * 4 - 80, 376), 112, fill=(216, 176, 122))
    im = im.resize((W, 96), Image.LANCZOS); text(im, (W // 2, 48), label, 40); return im


def header(im, a, b, label):
    """rank header of the screenshot with the count of this block, and without the green "you are here" pin"""
    A = np.asarray(im.crop((X0, a - 9, X1, b + 4))).astype(int).copy(); z = A[15:75, 600:800]; g = (z[..., 1] - z[..., 0] > 60).any(0)
    if g.sum() > 8: x = 600 + np.flatnonzero(g); A[:, x.min() - 6:x.max() + 7] = A[:, x.min() - 9:x.min() - 8]
    w = (A[22:78, 725:1010].min(2) > 215).sum(0) > 1; seg = []; s = None      # white pieces: person icon, digits, arrow
    for x, v in enumerate(list(w) + [False]):
        if v and s is None: s = x
        if not v and s is not None: seg.append((s + 725, x + 725)); s = None
    big = [q for q in seg if q[1] - q[0] > 36]; i1 = big[0][1] if big else 787; ar = big[-1][0] if len(big) > 1 else 925
    A[:, i1 + 4:ar - 4] = A[:, 690:691]; o = Image.fromarray(A.astype('uint8')); text(o, (i1 + 10, 49), label, 37, 'lm'); return o


def card_img(c, p):
    f, a, b = p['src']; im = shot(c, f)
    if p.get('moved'):                                       # card of the other legion's list: its own status is not this one
        k = one_line_less(im.crop((80, a, 700, b))); im.paste(k, (80, a)); ImageDraw.Draw(im).rectangle((700, a + 45, 1080, b - 12), fill=CARD)
        d = next(((f2, a2, b2) for n in c['legions'] for q in c['_P'][n] if q['status'] == p['status'] and not q.get('moved') for f2, a2, b2 in [q['src']]), None)
        if d: im.paste(shot(c, d[0]).crop((780, d[1] + 45, 1080, d[1] + 180)), (780, a + 45))
    o = im.crop((X0, a - 10, X1, b + 6)); d = ImageDraw.Draw(o); d.rectangle((0, 0, o.width, 1), fill=MODAL); d.rectangle((0, o.height - 3, o.width, o.height), fill=MODAL); return o


def page(c, n, P):
    heads = {}
    for m in [n] + [x for x in c['legions'] if x != n]:
        for x in json.load(open(f"{c['work']}/cards_L{m}.json")):
            if x['kind'] == 'head': heads.setdefault(x['rank'], x['src'])
    seq = []
    for lab, st, mx in (('Combatants', 'Join', c['max'][0]), ('Substitutes', 'Substitute', c['max'][1])):
        k = sum(p['status'] == st for p in P[n])
        if not k: continue
        seq.append((bar(f'{lab}: {k}/{mx}'), 26 if seq else 0))
        for r in RANKS:
            g = sorted((p for p in P[n] if p['rank'] == r and p['status'] == st), key=lambda p: -p['power'])
            if not g: continue
            if r not in heads: raise SystemExit(f'no {r} header in any screenshot')
            f, a, b = heads[r]; seq.append((header(shot(c, f), a, b, f"{len(g)}/{c['rank_totals'][r]}"), 0)); seq += [(card_img(c, p), 0) for p in g]
    H = 118 + sum(i.height + s for i, s in seq) + 24; o = Image.new('RGB', (1170, H), MODAL); y = 118
    t = f"{EVENT[c['event']]} · Legion {n} · Join / Substitute"; f = ImageFont.truetype(FONT, 34); ImageDraw.Draw(o).text((585, 60), t, font=f, anchor='mm', fill=(98, 64, 38))
    for i, s in seq: y += s; o.paste(i, (X0, y)); y += i.height
    o = o.crop((28, 0, 1142, H)).resize((1170, round(H * 1170 / 1114)), Image.LANCZOS); o.save(f"{c['base']}/L{n}_page.png"); k = -(-o.height // 4)
    sh = Image.new('RGB', (4 * 480, k * 480 // 1170 + 1), 'white')
    for i in range(4): q = o.crop((0, i * k, 1170, min(o.height, i * k + k))); sh.paste(q.resize((470, q.height * 470 // 1170)), (i * 480, 0))
    sh.save(f"{c['work']}/L{n}_preview.png"); print(f'Legion {n}: L{n}_page.png', o.size, f'-> look at work/L{n}_preview.png')


# ------------------------------------------------------------------ 2b. Power Ranking
def ranking(c, P):
    best = {}
    for n in P:                                              # the two lists joined; the card without the "dispatched" line first
        for p in P[n]:
            if p.get('moved'): continue
            q = best.get(p['name'])
            if q is None or (q['status'] is None and p['status']): best[p['name']] = p
    v = set(c.get('visitors', [])); L = sorted(best.values(), key=lambda p: -p['power'])
    return [p for p in L if p['name'] not in v], [p for p in L if p['name'] in v]


def ranking_pdf(c, P, outdir):
    from reportlab.pdfgen import canvas
    mem, vis = ranking(c, P); W = 620; H = 72 + len(mem) * 78 + (70 + len(vis) * 78 if vis else 0)
    out = f"{outdir}/Power_Ranking_{c['rd']:%B}_{c['rd'].day}_{c['rd'].year}.pdf"; k = canvas.Canvas(out, pagesize=(W, H)); gold = (.42, .27, .09)
    k.setTitle(os.path.basename(out)[:-4]); k.setAuthor(CREDIT); k.setCreator(CREDIT); k.setProducer(CREDIT); k.setSubject(ABOUT)
    k.setFillColorRGB(.949, .910, .835); k.rect(0, 0, W, H, fill=1, stroke=0)

    def head(t, top):
        k.setFillColorRGB(.98, .94, .84); k.setStrokeColorRGB(.85, .66, .38); k.setLineWidth(1.5); k.roundRect(10, top - 38, W - 20, 38, 8, fill=1, stroke=1)
        k.setFillColorRGB(*gold); k.setFont('Helvetica-Bold', 15); k.drawCentredString(W / 2, top - 25, t)

    def row(p, y, num):
        f, a, b = p['src']; A = np.asarray(one_line_less(shot(c, f).crop((80, a, 700, a + 195)))).astype(int).copy()
        A[np.abs(A - np.array(MODAL)).sum(2) < 14] = CARD; A[:4] = CARD; t = f'/tmp/{uuid.uuid4().hex}.jpg'; Image.fromarray(A.astype('uint8')).save(t, quality=90)
        k.setFillColorRGB(.871, .835, .776); k.roundRect(10, y, W - 20, 70, 8, fill=1, stroke=0); k.drawImage(t, 58, y + 3, 64 * 620 / 195, 64); os.remove(t)
        if num: k.setFillColorRGB(*gold); k.setFont('Helvetica-Bold', 13); k.drawCentredString(34, y + 30, str(num))
    head('Power Ranking', H - 10); y = H - 60
    for i, p in enumerate(mem): row(p, y - 70, i + 1); y -= 78
    if vis:
        head('Visitors (not counted)', y - 12); y -= 62
        for p in vis: row(p, y - 70, None); y -= 78
    k.showPage(); k.save(); print(out, len(mem), 'members,', len(vis), 'visitors')


def cmd_save(c, P, path):
    """sign-ups and power ranking into the battle file; everything else in it is kept"""
    b = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'date': c['date'], 'event': c['event'], 'legions': {}}
    b['ranking_date'] = c['rd'].isoformat()
    for n in P:
        s = sorted((p for p in P[n] if p['status']), key=lambda p: (RANKS.index(p['rank']), -p['power']))
        b['legions'].setdefault(n, {})['signups'] = [[p['rank'], p['name'], p['power'], p['status']] for p in s]
    mem, vis = ranking(c, P); b['power_ranking'] = [[p['rank'], p['name'], p['power']] for p in mem]; b['visitors'] = [[p['name'], p['power']] for p in vis]
    json.dump(b, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('saved', path)


if __name__ == '__main__':
    cmd, c = sys.argv[1], load(sys.argv[2])
    if cmd == 'cards': cmd_cards(c)
    else:
        P = c['_P'] = people(c)
        if cmd == 'save': cmd_save(c, P, sys.argv[3])
        else:
            os.makedirs(sys.argv[3], exist_ok=True)
            for n in P: page(c, n, P)
            ranking_pdf(c, P, sys.argv[3])
