"""Rebuild the whole Alliance Mobilization Excel from the kit's history folder.

usage:  python3 build_excel.py --history kit/history --out "Alliance_Mobilization_<...>.xlsx" \
                [--config kit/config/alliance.json] [--names names.json] [--rewards kit/data/rewards.json] [--no-names-sheet]
Then run recalc.py on the result (fills in the formula results; must print "errors: none").

history/edition_YYYY-MM-DD.json   (YYYY-MM-DD = the MONDAY the event starts)
{
  "start": "2026-11-23", "end": "2026-11-28",
  "alliance_rank": 5, "alliance_points": 1136173, "league": "Legendary",
  "minimum": 7000,              points every member was asked for; null = your alliance has no minimum
  "max_missions": 69,           most missions one player can do (free + bought)
  "roster": 98,                 members when the event ended; null = not checked (the Excel says "Pending")
  "personal": [["In-game name", 62, 62, 36000, "Player"], ...],
        in the order of the ranking: name exactly as shown, missions done, missions taken, points, Player.
        Player = the fixed name of that person; leave it out when it is the same as the in-game name.
        Old editions without missions: null, null.
  "alliances": [["TAG", "Name", 1234, 1733082, ""], ...],
        in the order of the ranking: tag, name, kingdom, points, arrow: "up", "down" or "".  [] if you do not have it.
  "non_participants": [["Player", "Inactive", "note"], ...],
        status: "Inactive", "Visitor" or "Active – did not participate"
  "visitors": ["Player", ...],  visitors / farm accounts that DID score: they count as participants, never as below minimum
  "left": "Player" or null,     who left the alliance with points, when the players add up to less than the alliance
  "notes": "free text"
}
--names: {"players": {"in-game name or old label": "Player"}}. Old labels of the history are shown under today's Player.
         It stops if two rows of the same edition become one person: they are two accounts, fix the names.
rewards.json: {"note": "...", "columns": [...], "personal": [["1", ...], ...], "alliance": [["1", ...], ...]}  (optional sheet)

Sheets: Summary, Dashboard, Leaderboard, Comparison, Player Tracker, Alliance Ranking, Editions, Rewards, Names.
"""
import argparse, datetime as dt, glob, json, os, statistics
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

p = argparse.ArgumentParser()
p.add_argument('--history', required=True); p.add_argument('--out', required=True); p.add_argument('--config'); p.add_argument('--names')
p.add_argument('--rewards'); p.add_argument('--no-names-sheet', action='store_true')
a = p.parse_args()
read = lambda f: json.load(open(f, encoding='utf-8')) if f and os.path.exists(f) else {}
cfg = read(a.config).get('alliance', {}); TAG, ANAME = cfg.get('tag', ''), cfg.get('name', '')
NM = {k: v for k, v in read(a.names).get('players', {}).items() if k != v}

# ------------------------------------------------------------------ history
ED, renamed = [], {}
def who(n):
    m = NM.get(n, n)
    if m != n: renamed[n] = m
    return m
for f in sorted(glob.glob(os.path.join(a.history, 'edition_*.json'))):
    e = read(f); e['s'], e['e'] = dt.date.fromisoformat(e['start']), dt.date.fromisoformat(e['end']); rows = []
    for i, r in enumerate(e['personal'], 1):
        n, done, total, pts = r[:4]; pl = who(r[4]) if len(r) > 4 and r[4] else who(n)
        assert done is None or done <= total, f'{f}: rank {i} {n}: more missions done than taken'
        rows.append((i, n, pl, done, total, int(pts)))
    pl = [r[2] for r in rows]; dup = sorted({x for x in pl if pl.count(x) > 1})
    if dup: raise SystemExit(f'{f}: twice in the same edition: {dup}. Two accounts need two Player names.')
    if [r[5] for r in rows] != sorted((r[5] for r in rows), reverse=True): raise SystemExit(f'{f}: points are not from high to low')
    e['rows'] = rows; e['sum'] = sum(r[5] for r in rows); e['gap'] = e['alliance_points'] - e['sum']
    if e['gap'] < 0: raise SystemExit(f'{f}: the players add up to {e["sum"]:,}, more than the alliance ({e["alliance_points"]:,}): a number is wrong')
    e['np'] = [(who(x[0]), x[1], x[2] if len(x) > 2 and x[2] else '—') for x in e.get('non_participants', [])]
    e['vis'] = {who(x) for x in e.get('visitors', [])}
    if e['vis'] - set(pl): raise SystemExit(f'{f}: visitors not in the ranking: {e["vis"] - set(pl)} (without points they go in non_participants)')
    both = {x[0] for x in e['np']} & set(pl)
    if both: raise SystemExit(f'{f}: in the ranking and in non_participants: {both}')
    if e.get('roster') and e['np'] and len(rows) + len(e['np']) != e['roster']:
        print(f'WARNING {f}: {len(rows)} participants + {len(e["np"])} non-participants is not the roster ({e["roster"]})')
    ED.append(e)
assert ED, 'no edition_*.json files in ' + a.history
N = len(ED); C = ED[-1]; PV = ED[-2] if N > 1 else None; MIN, MAXM = C.get('minimum'), C.get('max_missions'); NP = len(C['rows'])
ab = lambda d: d.strftime('%b')
short = lambda e: f"{ab(e['s'])} {e['s'].day}–" + (f"{e['e'].day}" if e['s'].month == e['e'].month else f"{ab(e['e'])} {e['e'].day}") + f", {e['e'].year}"
longd = lambda e: f"{e['s']:%B} {e['s'].day:02d}, {e['s'].year} – {e['e']:%B} {e['e'].day:02d}, {e['e'].year}"
PTS, RK = {}, {}
for i, e in enumerate(ED):
    for r in e['rows']: PTS.setdefault(r[2], [None] * N)[i] = r[5]; RK.setdefault(r[2], [None] * N)[i] = r[0]
order = [r[2] for r in C['rows']] + sorted((q for q in PTS if PTS[q][-1] is None), key=lambda q: [-(x or 0) for x in reversed(PTS[q])])

# ------------------------------------------------------------------ styles
fill = lambda c: PatternFill('solid', fgColor=c); FN = 'Calibri'
NAVY, BLUE, RED, CARD = fill('1F4E79'), fill('2F5597'), fill('C00000'), fill('F2F6FC')
GOLD, SILV, BRON, OWN, REL, UP = fill('FFF2CC'), fill('EDEDED'), fill('FBE5D6'), fill('DDEBF7'), fill('FCE4E4'), fill('E2EFDA')
BAND = fill('F7F9FC'); thin = Side(style='thin', color='D0D7E2'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
GRN, RD, BL, GR = '1E7B34', 'C00000', '2F5597', '7F7F7F'
medal = lambda k: {1: GOLD, 2: SILV, 3: BRON}.get(k)
def put(ws, r, c, v, f=None, b=False, fmt=None, al='center', col=None, size=11, wrap=False, box=True):
    x = ws.cell(r, c); x.value = v; x.font = Font(name=FN, bold=b, size=size, color=col)
    if isinstance(v, str) and v[:1] == '=' and len(v) < 2: x.data_type = 's'
    x.alignment = Alignment(horizontal=al, vertical='center', wrap_text=wrap)
    if box: x.border = BOX
    if f: x.fill = f
    if fmt: x.number_format = fmt
    return x
def title(ws, t, sub, n):
    for r, v, f, sz in ((1, t, NAVY, 15), (2, sub, BLUE, 11)):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
        put(ws, r, 1, v, f, r == 1, col='FFFFFF', size=sz, box=False, wrap=r == 2)
    ws.row_dimensions[1].height = 26; ws.row_dimensions[2].height = 20; ws.sheet_view.showGridLines = False
def header(ws, r, cols, f=BLUE, h=32):
    for i, c in enumerate(cols, 1): put(ws, r, i, c, f, True, col='FFFFFF', wrap=True)
    ws.row_dimensions[r].height = h
def note(ws, r, t, n, h=32):
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
    put(ws, r, 1, t, col='595959', size=10, al='left', wrap=True, box=False).font = Font(name=FN, italic=True, size=10, color='595959'); ws.row_dimensions[r].height = h
def widths(ws, w):
    for i, v in enumerate(w, 1): ws.column_dimensions[L(i)].width = v
wb = openpyxl.Workbook(); tagname = f'[{TAG}] {ANAME}'.strip() if TAG else ''
gap_text = lambda e: (f"The players add up to {e['sum']:,}: {e['gap']:,} less than the alliance total ({e['alliance_points']:,}). The difference belongs to "
                      + (f"{who(e['left'])}, who left the alliance during the event." if e.get('left') else 'members who were no longer in the alliance when the ranking closed (names not confirmed).')) if e['gap'] else ''
met = lambda e: sum(1 for r in e['rows'] if e.get('minimum') and r[5] >= e['minimum'])
below = lambda e: sum(1 for r in e['rows'] if e.get('minimum') and r[5] < e['minimum'] and r[2] not in e['vis'])
def status(e, pl, pts):
    if pl in e['vis']: return 'Visitor'
    if not e.get('minimum'): return '—'
    return f"Passed (≥ {e['minimum']:,})" if pts >= e['minimum'] else f"Below minimum (< {e['minimum']:,})"

LB = f'Leaderboard (1-{NP})'; first, last = 5, 4 + NP
# ------------------------------------------------------------------ Summary
ws = wb.active; ws.title = 'Summary'; title(ws, 'ALLIANCE MOBILIZATION REPORT', f'{longd(C)}' + (f' · {tagname}' if tagname else ''), 3)
header(ws, 4, ['Metric', 'Value', ''], h=20); ws.merge_cells('B4:C4'); r = 5
rows = [('Alliance ranking', f"#{C['alliance_rank']}" + (f" – {C['league']} league" if C.get('league') else ''), None), ('Alliance points', C['alliance_points'], '#,##0'),
        ('Members when the event ended', C.get('roster') or 'Pending', None), ('Participants', NP, None)]
if MIN: rows += [(f'Reached the minimum (≥ {MIN:,})', f"=COUNTIF('{LB}'!H{first}:H{last},\"Passed*\")", None), (f'Below the minimum (< {MIN:,})', f"=COUNTIF('{LB}'!H{first}:H{last},\"Below*\")", None)]
if C['vis']: rows += [('Visitors / farm accounts with points', len(C['vis']), None)]
rows += [('Did not participate', C['roster'] - NP if C.get('roster') else 'Pending', None)]
for k, v, fmt in rows:
    put(ws, r, 1, k, b=True, al='left'); put(ws, r, 2, v, fmt=fmt, al='left'); put(ws, r, 3, None); ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3); r += 1
if gap_text(C) or C.get('notes'): note(ws, r, ' '.join(x for x in (gap_text(C), C.get('notes')) if x), 3, 46); r += 1
def block(r, t, items):
    put(ws, r, 1, t, b=True, al='left', size=12, box=False); r += 1; header(ws, r, ['Player', 'Status', 'Notes'], RED, 20)
    for x in items:
        r += 1
        for c, v in enumerate(x, 1): put(ws, r, c, v, al='left')
    return r + 2
r += 1
r = block(r, 'DID NOT PARTICIPATE', C['np'] or [('Pending', 'Pending', 'The member list has not been checked')])
if C['vis']: r = block(r, 'VISITORS / FARM ACCOUNTS WITH POINTS', [(q[2], 'Visitor', f'{q[5]:,} points') for q in C['rows'] if q[2] in C['vis']])
widths(ws, [38, 32, 38])
# ------------------------------------------------------------------ Dashboard
db = wb.create_sheet('Dashboard'); title(db, 'DASHBOARD', longd(C), 10); G = f"'{LB}'!G{first}:G{last}"
cards = [('ALLIANCE POINTS', C['alliance_points'], '#,##0', f"{C['alliance_points'] / PV['alliance_points'] - 1:+.1%} vs previous edition" if PV else 'first edition'),
         ('PARTICIPATION', NP / C['roster'] if C.get('roster') else 'Pending', '0.0%', f"{NP} of {C['roster']} members" if C.get('roster') else f'{NP} participants'),
         ('MET THE MINIMUM' if MIN else 'TOP 10 SHARE', met(C) / NP if MIN else sum(x[5] for x in C['rows'][:10]) / C['sum'], '0.0%', f'{met(C)} players ≥ {MIN:,}' if MIN else 'of all the points'),
         ('AVERAGE POINTS', f'=AVERAGE({G})', '#,##0', f"{(C['sum'] / NP) / (PV['sum'] / len(PV['rows'])) - 1:+.1%} vs previous edition" if PV else 'per participant'),
         ('MEDIAN POINTS', f'=MEDIAN({G})', '#,##0', 'half of the players did more')]
for i, (k, v, fmt, s) in enumerate(cards):
    c = 1 + 2 * i
    for rr, val, sz, b, col in ((4, k, 9, True, '595959'), (5, v, 20, True, '1F4E79'), (6, s, 9, False, GR)):
        put(db, rr, c, val, CARD, b, fmt if rr == 5 else None, col=col, size=sz); put(db, rr, c + 1, None, CARD); db.merge_cells(start_row=rr, start_column=c, end_row=rr, end_column=c + 1)
db.row_dimensions[5].height = 32
put(db, 8, 1, 'EDITION TREND', b=True, al='left', box=False, col=BL, size=12)
header(db, 9, ['Edition', 'Alliance rank', 'Alliance points', 'Δ vs previous', 'Participants', 'Members', 'Participation', 'Minimum', 'Met minimum', '% met minimum'])
for i, e in enumerate(ED):
    r = 10 + i; n = len(e['rows'])
    for c, (v, fmt) in enumerate([(short(e), None), (f"#{e['alliance_rank']}", None), (e['alliance_points'], '#,##0'), (f'=C{r}/C{r-1}-1' if i else None, '+0.0%;-0.0%'), (n, None),
        (e.get('roster') or '—', None), (n / e['roster'] if e.get('roster') else '—', '0.0%'), (e.get('minimum') or '—', '#,##0'), (met(e) if e.get('minimum') else '—', None), (met(e) / n if e.get('minimum') else None, '0.0%')], 1): put(db, r, c, v, fmt=fmt)
ce = 9 + N
def bar(t, ref, cat, anchor, fmt, horizontal=False, pct=False):
    ch = BarChart(); ch.type = 'bar' if horizontal else 'col'; ch.title = t; ch.legend = None; ch.height = 8.5; ch.width = 17; ch.gapWidth = 60
    ch.add_data(ref); ch.set_categories(cat); ch.series[0].graphicalProperties.solidFill = '2F5597'; ch.y_axis.scaling.min = 0
    if pct: ch.y_axis.scaling.max = 1
    ch.y_axis.number_format = fmt; ch.x_axis.delete = False; ch.y_axis.delete = False; ch.y_axis.majorGridlines = None
    if horizontal: ch.x_axis.scaling.orientation = 'maxMin'
    ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True
    for k in ('showSerName', 'showCatName', 'showLegendKey', 'showPercent'): setattr(ch.dataLabels, k, False)
    db.add_chart(ch, anchor)
R0 = ce + 2
bar('Alliance points per edition', Reference(db, min_col=3, min_row=10, max_row=ce), Reference(db, min_col=1, min_row=10, max_row=ce), f'A{R0}', '#,##0')
if any(e.get('minimum') for e in ED): bar('Players who met the minimum', Reference(db, min_col=10, min_row=10, max_row=ce), Reference(db, min_col=1, min_row=10, max_row=ce), f'G{R0}', '0%', pct=True)
widths(db, [22, 13, 15, 13, 13, 11, 14, 12, 13, 14])
# ------------------------------------------------------------------ Leaderboard
lb = wb.create_sheet(LB); title(lb, f'PERSONAL RANKING (1-{NP})', f"Alliance rank #{C['alliance_rank']} · {C['alliance_points']:,} points" + (f' · Minimum {MIN:,}' if MIN else ''), 9)
header(lb, 4, ['Rank', 'Player', 'In-game name', 'Missions done', 'Missions taken', 'Completion', 'Points', 'Status', f'% of the {MAXM} possible missions' if MAXM else '% of possible missions'], h=34)
for k, n, pl, d, t, pts in C['rows']:
    r = 4 + k; f = medal(k) or (BAND if k % 2 else None); s = status(C, pl, pts)
    for c, (v, fmt, al) in enumerate([(k, None, 'center'), (pl, None, 'left'), (n, None, 'left'), (d, None, 'center'), (t, None, 'center'), (f'=D{r}/E{r}' if t else None, '0.0%', 'center'), (pts, '#,##0', 'center'), (s, None, 'center'),
        (f'=D{r}/{MAXM}' if d is not None and MAXM else None, '0.0%', 'center')], 1): put(lb, r, c, v, f, k <= 3 and c < 8, fmt, al, {'P': GRN, 'B': RD, 'V': BL}.get(s[0]) if c == 8 else None)
r = last + 1
for c, (v, fmt) in enumerate([(None, None), ('Total', None), (None, None), (f'=SUM(D{first}:D{last})', '#,##0'), (f'=SUM(E{first}:E{last})', '#,##0'), (f'=IFERROR(D{r}/E{r},"")', '0.0%'), (f'=SUM(G{first}:G{last})', '#,##0'), (None, None),
    (f'=IFERROR(D{r}/({MAXM}*COUNT(D{first}:D{last})),"")' if MAXM else None, '0.0%')], 1): put(lb, r, c, v, OWN, True, fmt, 'left' if c == 2 else 'center')
if gap_text(C): note(lb, r + 2, gap_text(C), 9)
widths(lb, [8, 24, 24, 11, 11, 13, 13, 27, 17]); lb.freeze_panes = 'C5'; lb.auto_filter.ref = f'A4:I{last}'
chart = Reference(lb, min_col=7, min_row=first, max_row=min(last, first + 9)); bar('Top 10 players', chart, Reference(lb, min_col=2, min_row=first, max_row=min(last, first + 9)), f'A{R0 + 18}', '#,##0', True)
# ------------------------------------------------------------------ Comparison
if PV:
    cp = wb.create_sheet('Comparison'); title(cp, 'THIS EDITION AND THE PREVIOUS ONE', f'{longd(C)}   vs   {longd(PV)}', 11)
    header(cp, 4, ['Rank', 'Player', 'Points', 'Previous rank', 'Change', 'Previous points', 'Δ points', 'Δ %', 'Missed missions', '% of the alliance total', 'Points over the minimum'])
    for k, n, pl, d, t, pts in C['rows']:
        r = 4 + k; pr, pp = RK[pl][-2], PTS[pl][-2]; f = medal(k) or (BAND if k % 2 else None)
        ch = ('Returning' if any(x is not None for x in PTS[pl][:-1]) else 'NEW') if pr is None else f'▲ {pr - k}' if pr > k else f'▼ {k - pr}' if pr < k else 'same'
        sg = GRN if pp is not None and pts > pp else RD if pp is not None and pts < pp else None
        for c, (v, fmt, al, col) in enumerate([(k, None, 'center', None), (pl, None, 'left', None), (pts, '#,##0', 'center', None), (pr, None, 'center', None), (ch, None, 'center', {'▲': GRN, '▼': RD, 'N': BL, 'R': BL}.get(ch[0])), (pp, '#,##0', 'center', None),
            (f'=C{r}-F{r}' if pp is not None else None, '+#,##0;-#,##0;0', 'center', sg), (f'=G{r}/F{r}' if pp else None, '+0.0%;-0.0%;0%', 'center', sg), (t - d if t is not None else None, None, 'center', None),
            (f"=C{r}/{C['alliance_points']}", '0.0%', 'center', None), (f'=C{r}-{MIN}' if MIN and pl not in C['vis'] else None, '+#,##0;-#,##0;0', 'center', RD if MIN and pts < MIN else None)], 1): put(cp, r, c, v, f, k <= 3 and c < 4, fmt, al, col)
    note(cp, last + 2, 'NEW = first edition in this history. Returning = played before, but not in the previous edition.', 11, 18)
    widths(cp, [8, 24, 12, 11, 12, 13, 12, 11, 11, 13, 15]); cp.freeze_panes = 'C5'; cp.auto_filter.ref = f'A4:K{last}'
# ------------------------------------------------------------------ Player Tracker
pt = wb.create_sheet('Player Tracker'); hasmin = any(e.get('minimum') for e in ED); extra = ['Editions played', 'Average', 'Best'] + (['Times below the minimum'] if hasmin else []) + ['Trend', 'Status']
W = 1 + N + len(extra) + N; title(pt, 'PLAYER TRACKER', 'One row per person, every edition. Points on the left, ranks on the right.', W)
header(pt, 4, ['Player'] + [short(e) for e in ED] + extra + ['Rank ' + short(e) for e in ED], h=46); z = L(1 + N)
for i, q in enumerate(order):
    r = 5 + i; v = PTS[q]; f = BAND if i % 2 else None; cu, pv = v[-1], v[-2] if N > 1 else None
    low = lambda j: v[j] is not None and ED[j].get('minimum') and v[j] < ED[j]['minimum'] and q not in ED[j]['vis']
    st = 'Not in the latest edition' if cu is None else 'Visitor' if q in C['vis'] else 'Below again' if low(-1) and N > 1 and low(-2) else 'Below minimum' if low(-1) else 'Big drop (−40% or more)' if pv and cu <= pv * .6 else 'OK'
    put(pt, r, 1, q, f, True, al='left')
    for j in range(N): put(pt, r, 2 + j, v[j], f, fmt='#,##0', col=RD if low(j) else None); put(pt, r, W - N + 1 + j, RK[q][j], f)
    tr = '' if cu is None or pv is None else '▲' if cu > pv else '▼' if cu < pv else 'same'
    vals = [(f'=COUNT(B{r}:{z}{r})', None, None), (f'=AVERAGE(B{r}:{z}{r})', '#,##0', None), (f'=MAX(B{r}:{z}{r})', '#,##0', None)] + ([(sum(1 for j in range(N) if low(j)), None, None)] if hasmin else []) + [(tr, None, GRN if tr == '▲' else RD if tr == '▼' else None),
            (st, None, {'O': GRN, 'N': GR, 'V': BL}.get(st[0], RD))]
    for j, (x, fmt, col) in enumerate(vals): put(pt, r, 2 + N + j, x, f, fmt=fmt, col=col)
note(pt, 6 + len(order), 'Red points = below the minimum of that edition. Blank = not in the ranking of that edition.', min(W, 10), 18)
widths(pt, [24] + [13] * N + [10, 11, 11] + ([12] if hasmin else []) + [8, 25] + [11] * N); pt.freeze_panes = 'B5'; pt.auto_filter.ref = f'A4:{L(W)}{4 + len(order)}'
# ------------------------------------------------------------------ Alliance Ranking
if C.get('alliances'):
    ar = wb.create_sheet('Alliance Ranking'); A = C['alliances']; title(ar, 'ALLIANCE RANKING', f"{C.get('league', '')} league · {longd(C)}".lstrip(' ·'), 7)
    header(ar, 4, ['Rank', 'Tag', 'Alliance', 'Kingdom', 'Points', f'Gap with [{TAG}]' if TAG else 'Gap with us', 'Movement']); us = C['alliance_rank']
    for k, (tg, nm, kg, pts, mv) in enumerate(A, 1):
        r = 4 + k; f = OWN if k == us else UP if mv == 'up' else REL if mv == 'down' else BAND if k % 2 else None
        for c, (v, fmt, al) in enumerate([(k, None, 'center'), (tg, '@', 'center'), (nm, None, 'left'), (kg, None, 'center'), (pts, '#,##0', 'center'), (f'=E{r}-$E${4 + us}', '+#,##0;-#,##0;0', 'center'), ({'up': '▲ Promoted', 'down': '▼ Relegated'}.get(mv, 'Stays'), None, 'center')], 1):
            put(ar, r, c, v, f, k == us, fmt, al, {'up': GRN, 'down': RD}.get(mv) if c == 7 else None)
    if us <= len(A) and (TAG and A[us - 1][0] != TAG or A[us - 1][3] != C['alliance_points']): print(f'WARNING: rank {us} of the alliance ranking is {A[us - 1][:2]} with {A[us - 1][3]:,}, not your alliance')
    note(ar, 6 + len(A), 'Movement follows the arrows of the game.', 7, 18); widths(ar, [8, 9, 26, 11, 14, 16, 15]); ar.freeze_panes = 'A5'
# ------------------------------------------------------------------ Editions
es = wb.create_sheet('Editions'); title(es, 'EDITIONS', 'Every event in this history', 9); header(es, 4, ['#', 'Dates', 'Alliance rank', 'Alliance points', 'Members', 'Participants', 'Minimum', 'Max. missions', 'Notes'])
for i, e in enumerate(ED, 1):
    for c, (v, fmt) in enumerate([(i, None), (longd(e), None), (f"#{e['alliance_rank']}", None), (e['alliance_points'], '#,##0'), (e.get('roster') or 'Pending', None), (len(e['rows']), None), (e.get('minimum') or '—', '#,##0'), (e.get('max_missions') or '—', None), (' '.join(x for x in (gap_text(e), e.get('notes')) if x), None)], 1):
        put(es, 4 + i, c, v, fmt=fmt, al='left' if c in (2, 9) else 'center', wrap=c == 9)
    es.row_dimensions[4 + i].height = 46 if e['gap'] or e.get('notes') else 18
widths(es, [6, 42, 10, 14, 11, 12, 11, 11, 70])
# ------------------------------------------------------------------ Rewards (optional)
RW = read(a.rewards)
if RW:
    rw = wb.create_sheet('Rewards'); n = len(RW['columns']) + 1; title(rw, 'REWARDS', RW.get('note', ''), n); r = 4
    for t, key in (('PERSONAL RANKING', 'personal'), ('ALLIANCE RANKING', 'alliance')):
        if not RW.get(key): continue
        put(rw, r, 1, t, b=True, al='left', box=False, size=12, col=BL); header(rw, r + 1, ['Rank'] + RW['columns']); r += 2
        for x in RW[key]:
            for c, v in enumerate(x, 1): put(rw, r, c, v, fmt='#,##0' if c > 1 else '@')
            r += 1
        r += 1
    widths(rw, [12] + [20] * (n - 1))
# ------------------------------------------------------------------ Names (optional)
if not a.no_names_sheet:
    ns = wb.create_sheet('Names'); title(ns, 'NAMES', 'Every in-game name of the rankings and the Player it belongs to', 4); header(ns, 4, ['Player', 'In-game name', 'First seen', 'Last seen']); seen = {}
    for e in ED:
        for x in e['rows']: seen.setdefault((x[2], x[1]), [short(e), None])[1] = short(e)
    for i, ((q, n), (u, w)) in enumerate(sorted(seen.items(), key=lambda t: (t[0][0].casefold(), t[0][1].casefold()))):
        for c, v in enumerate((q, n, u, w), 1): put(ns, 5 + i, c, v, al='left' if c < 3 else 'center')
    widths(ns, [26, 26, 20, 20]); ns.freeze_panes = 'A5'

for s in wb:
    s.sheet_properties.tabColor = '1F4E79' if s.title in ('Summary', 'Dashboard') else '2F5597' if s.title.startswith(('Leader', 'Comp', 'Player')) else '9AA5B1'
    s.page_setup.orientation = 'landscape'; s.page_setup.fitToWidth = 1; s.page_setup.fitToHeight = 0; s.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
wb.properties.creator = 'kingshot-reports by andresito-it'; wb.properties.title = f'Alliance Mobilization {tagname} · {longd(C)}'
wb.properties.description = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'; wb.properties.keywords = 'kingshot-reports, andresito-it'
wb.save(a.out)
print('saved', a.out, '| editions', N, '| participants', NP, '| people in the tracker', len(order))
if MIN: print(f'minimum {MIN:,}: met {met(C)}, below {below(C)}, visitors {len(C["vis"])}')
if gap_text(C): print(gap_text(C))
if renamed: print('shown under the Player of today:', renamed)
if PV:
    new = [x[2] for x in C['rows'] if all(v is None for v in PTS[x[2]][:-1])]; gone = [x[2] for x in PV['rows'] if PTS[x[2]][-1] is None and x[2] not in {y[0] for y in C['np']}]
    if new: print('first time in the ranking:', new, '-> an old player under a new name? Candidates (in the previous edition and not now):', gone)
if not C['np'] or not C.get('roster'): print('PENDING: member list (roster and non_participants)')
