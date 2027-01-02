"""Step 3. The cumulative Excel, always rebuilt from the whole history of the kit.

usage:  python3 build_excel.py --history kit/history --out Exalted_Award_History.xlsx
                [--config kit/config/alliance.json] [--kit kit/kit.json] [--names kit/config/names.json] [--no-names-sheet]

history/battle_YYYY-MM-DD.json, one per reign (date = the castle battle that made this King):
  {"castle_battle": "2026-12-05",
   "king": "[ABC]IronFox",                          his usual name, with the tag
   "grants": {"G": [[7, "ABC", "Lady Ember"]],      [number in blocks.pkl (null in a battle typed by hand), "TAG", "in-game name"],
              "K": [...], "S": [...]},              oldest first. G gold, K blue, S brown
   "header": {...}, "tag_swap": {...}}              optional, only for the PDF

Sheets: Battles · Players (totals + one column per battle) · Alliances · one sheet per battle (newest first) · Names (optional).
"Awards date" is the whole reign: from the castle battle to the next one that changes the King ("reign_days", 14).
--names: {"players": {"in-game name": "Player"}}. One person = one row, whatever name they had. Names compare exactly.
"""
import argparse, glob, json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grants import grouped, window, missing, AWARD, CREDIT, ABOUT
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--history', required=True); p.add_argument('--out', required=True); p.add_argument('--config'); p.add_argument('--kit'); p.add_argument('--names')
p.add_argument('--no-names-sheet', action='store_true'); a = p.parse_args()
rd = lambda f: json.load(open(f, encoding='utf-8')) if f and os.path.exists(f) else {}
KIT = rd(a.kit); AL = rd(a.config).get('alliance', {}); NM = rd(a.names).get('players', {}); who = lambda n: NM.get(n, n)
BT = []
for f in sorted(glob.glob(os.path.join(a.history, 'battle_*.json'))):
    b = rd(f); d0, d1 = window(b, KIT.get('reign_days', 14)); t = d0.isoformat()
    if os.path.basename(f) != f'battle_{t}.json': raise SystemExit(f'{f}: its castle_battle is {t}')
    rows = [(AWARD[x], tag, n) for x in AWARD for tag, v in grouped(b).get(x, []) for _k, n in v]
    if not rows: raise SystemExit(f'{f}: no grants')
    bad = [n for _a, tag, n in rows if not tag or not n]
    if bad: raise SystemExit(f'{f}: tag or name missing: {bad}')
    dup = {(x, who(n)) for x, _t, n in rows if sum(x == q and who(n) == who(m) for q, _u, m in rows) > 1}
    if dup: print(f'CHECK {t}: the same award twice for one person: {sorted(dup)}')
    BT.append(dict(t=t, d=d0, w=f'{d0} – {d1}', king=b.get('king', ''), rows=rows, last=3 + len(rows)))
    if missing(b, KIT): print(f'{t}: not given, or missing in the screenshots: {missing(b, KIT)}')
if not BT: raise SystemExit('no battle_*.json in the history')

F = lambda **k: Font(name='Calibri', **k); fill = lambda c: PatternFill('solid', fgColor=c)
HEAD, ALT, TIT = fill('533B1C'), fill('F3EFE6'), fill('D6BC95'); AWF = dict(zip(AWARD.values(), map(fill, ('FFE699', 'D9E7F7', 'EAD2C0'))))
SHORT = dict(zip(AWARD.values(), ("General's", "Knight's", "Soldier's"))); COL = list(SHORT.values()); AWS = list(AWARD.values())
s = Side(style='thin', color='C9BFAE'); BOX = Border(left=s, right=s, top=s, bottom=s); C = lambda h: Alignment(horizontal=h, vertical='center')
def put(ws, r, c, v, **k):                          # a name that starts with "=" stays text
    x = ws.cell(r, c, v)
    if isinstance(v, str) and v.startswith('=') and not k.get('f'): x.data_type = 's'
    return x
def head(ws, hs, ws_, c0=1):
    for i, (h, w) in enumerate(zip(hs, ws_), c0):
        c = ws.cell(3, i, h); c.font = F(bold=True, color='FFFFFF'); c.fill = HEAD; c.alignment = C('center'); c.border = BOX; ws.column_dimensions[L(i)].width = w
def sheet(ws, title, hs, widths, span=None):
    c = ws.cell(1, 1, title); c.font = F(bold=True, size=14, color='533B1C'); c.fill = TIT; c.alignment = C('center'); ws.row_dimensions[1].height = 26
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=span or len(hs)); head(ws, hs, widths); ws.freeze_panes = 'A4'; ws.sheet_view.showGridLines = False
def look(ws, r, c0, n, left=(), alt=False, bold=False, total=False):
    for i in range(c0, c0 + n):
        c = ws.cell(r, i); c.font = F(bold=bold or total); c.border = BOX; c.alignment = C('left' if i in left else 'center')
        if alt or total: c.fill = TIT if total else ALT
TAG = lambda b, q='': f"MID({q}$D$4:$D${b['last']},2,FIND(\"]\",{q}$D$4:$D${b['last']})-2)"      # tag taken out of "[TAG]name"
Q = lambda b: f"'{b['t']}'!"; plus = lambda g: '=' + '+'.join(map(g, BT)); name = f" · [{AL['tag']}] {AL['name']}" if AL.get('tag') else ''

wb = Workbook(); ws = wb.active; ws.title = 'Battles'
sheet(ws, 'Exalted Award · Castle Battles', ['Castle Battle', 'Awards date', 'King'] + COL + ['Total'], [15, 25, 26, 11, 11, 11, 9])
for i, b in enumerate(BT):
    r = 4 + i; put(ws, r, 1, b['d']).number_format = 'yyyy-mm-dd'; put(ws, r, 2, b['w']); put(ws, r, 3, b['king'])
    for j, x in enumerate(AWS, 4): put(ws, r, j, f'=COUNTIF({Q(b)}$B$4:$B${b["last"]},"{x}")', f=1)
    put(ws, r, 7, f'=SUM(D{r}:F{r})', f=1); look(ws, r, 1, 7, left=(3,), alt=i % 2)

ps = wb.create_sheet('Players'); n = len(BT)
sheet(ps, 'Exalted Award · Players', ['Player', 'Alliance'] + COL + ['Total', 'Battles awarded'] + [b['t'] for b in BT[::-1]], [24, 10, 11, 11, 11, 9, 17] + [13] * n)
al = {who(m): tag for b in BT for _x, tag, m in b['rows']}                                       # last alliance seen
best = {P: min(AWS.index(x) for b in BT for x, _t, m in b['rows'] if who(m) == P) for P in al}
for i, P in enumerate(sorted(al, key=lambda P: (best[P], P.lower(), P))):
    r = 4 + i; put(ps, r, 1, P); put(ps, r, 2, al[P]); ex = lambda b: f'--EXACT({Q(b)}$C$4:$C${b["last"]},$A{r})'
    for j, x in enumerate(AWS, 3): put(ps, r, j, plus(lambda b: f'SUMPRODUCT({ex(b)},--({Q(b)}$B$4:$B${b["last"]}="{x}"))'), f=1)
    put(ps, r, 6, f'=SUM(C{r}:E{r})', f=1); put(ps, r, 7, plus(lambda b: f'(SUMPRODUCT({ex(b)})>0)'), f=1); look(ps, r, 1, 7 + n, left=(1,), alt=i % 2)
    for j, b in enumerate(BT[::-1], 8):
        got = sorted({x for x, _t, m in b['rows'] if who(m) == P}, key=AWS.index)
        if got: put(ps, r, j, ' + '.join(SHORT[x] for x in got)).fill = AWF[got[0]]
ps.auto_filter.ref = f'A3:{L(7 + n)}{3 + len(al)}'; ps.freeze_panes = 'B4'

def by_alliance(w, c0, tags, count, share=False):
    cols = [L(c0 + i) for i in range(6)]; end = 4 + len(tags)
    for i, g in enumerate(tags + ['TOTAL']):
        r = 4 + i; tot = r == end; put(w, r, c0, g)
        for j, x in enumerate(AWS, 1): put(w, r, c0 + j, f'=SUM({cols[j]}4:{cols[j]}{r - 1})' if tot else count(x, f'${cols[0]}{r}'), f=1)
        put(w, r, c0 + 4, f'=SUM({cols[1]}{r}:{cols[3]}{r})', f=1)
        if share: put(w, r, c0 + 5, f'=IFERROR({cols[4]}{r}/${cols[4]}${end},0)', f=1)
        look(w, r, c0, 6 if share else 5, alt=i % 2, total=tot)
        if share: w.cell(r, c0 + 5).number_format = '0.0%'
every = [t for b in BT for _x, t, _m in b['rows']]; rank = lambda v: sorted(dict.fromkeys(v), key=lambda t: -v.count(t))
w = wb.create_sheet('Alliances'); sheet(w, 'Exalted Award · Alliances', ['Alliance'] + COL + ['Total', 'Share'], [12, 11, 11, 11, 9, 10])
by_alliance(w, 1, rank(every), lambda x, c: plus(lambda b: f'SUMPRODUCT(--EXACT({TAG(b, Q(b))},{c}),--({Q(b)}$B$4:$B${b["last"]}="{x}"))'), True)

for b in BT[::-1]:
    w = wb.create_sheet(b['t']); sheet(w, f"Exalted Award · Castle Battle {b['t']} · King {b['king']} · Awards {b['w']}", ['#', 'Award', 'Player', 'In-game name'], [6, 25, 24, 30], span=10)
    for i, (x, tag, m) in enumerate(b['rows'], 1):
        r = 3 + i; put(w, r, 1, i); put(w, r, 2, x); put(w, r, 3, who(m)); put(w, r, 4, f'[{tag}]{m}'); look(w, r, 1, 4, left=(2, 3, 4), alt=i % 2 == 0); w.cell(r, 2).fill = AWF[x]
    w.column_dimensions['E'].width = 4; head(w, ['Alliance'] + COL + ['Total'], [11, 11, 11, 11, 9], 6)
    by_alliance(w, 6, rank([t for _x, t, _m in b['rows']]), lambda x, c: f'=SUMPRODUCT(--EXACT({TAG(b)},{c}),--($B$4:$B${b["last"]}="{x}"))')

if not a.no_names_sheet:
    w = wb.create_sheet('Names'); sheet(w, 'In-game names', ['In-game name', 'Player'], [30, 24])
    for i, m in enumerate(sorted({m for b in BT for _x, _t, m in b['rows']}, key=str.lower)): put(w, 4 + i, 1, m); put(w, 4 + i, 2, who(m)); look(w, 4 + i, 1, 2, left=(1, 2), alt=i % 2)
wb.properties.creator = CREDIT; wb.properties.title = 'Exalted Award History' + name; wb.properties.description = ABOUT; wb.properties.keywords = 'kingshot-reports, andresito-it'
wb.save(a.out); print(a.out, '|', len(BT), 'battles,', sum(len(b['rows']) for b in BT), 'grants,', len(al), 'players | sheets:', wb.sheetnames)
new = sorted({m for _x, _t, m in BT[-1]['rows'] if m not in NM and m not in NM.values()})
if new: print('names of the last battle that are not in the list yet:', ', '.join(new))
