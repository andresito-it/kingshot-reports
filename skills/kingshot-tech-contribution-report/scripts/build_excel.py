"""Rebuild the whole cumulative Weekly Tech Contribution Excel from the kit's history folder.

usage:  python3 build_excel.py --config kit/config/alliance.json --history kit/history \
                --rewards SKILL/data/rewards.json --out Weekly_Alliance_Tech_Contribution_Dec7-13_2026.xlsx
                [--no-names-sheet]
Then run recalc.py on the result (fills in the formula results; must print "errors: none").

history/week_YYYY-MM-DD.json  (YYYY-MM-DD = the MONDAY the week starts; the mail arrives the Monday after)
{
  "start": "2026-12-07",
  "top": [["Storm·Rider", 255240, "Rider"], ["Quill", 227040], ...],
        one row per player of the mail, in the order of the mail:
        [in-game name exactly as shown, points, Player]   Player = the fixed name of that person
        (from the Player Names list or config/names.json); leave it out when it is the same as the in-game name.
  "excluded": "reason",    optional: the week is shown on its own sheet and NOT counted in any statistic
                           (e.g. a week when most members were out of the alliance). Streaks continue across it.
  "notes": "free text"     optional, shown in Weekly Summary
}

Sheets: Latest Ranking, Hall of Fame, Streaks, Charts, Weekly Summary, Rank History, Points History,
Names (optional), and one sheet per excluded week.
"""
import argparse, json, glob, os, datetime as dt
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart import LineChart, Reference, Series
from openpyxl.worksheet.table import Table, TableStyleInfo

p = argparse.ArgumentParser()
p.add_argument('--config'); p.add_argument('--history', required=True); p.add_argument('--rewards', required=True)
p.add_argument('--out', required=True); p.add_argument('--no-names-sheet', action='store_true')
a = p.parse_args()

cfg = json.load(open(a.config, encoding='utf-8')) if a.config and os.path.exists(a.config) else {}
TAG = cfg.get('alliance', {}).get('tag', ''); ANAME = cfg.get('alliance', {}).get('name', '')
RW = json.load(open(a.rewards, encoding='utf-8'))['rewards']
def reward(k):
    for r in RW:
        if r['from'] <= k <= r['to']: return r['gems'], r['coins']
    return 0, 0
TOPN = max(r['to'] for r in RW)

# ------------------------------------------------------------------ history
ab = lambda d: d.strftime('%b')
def label(s):
    e = s + dt.timedelta(days=6)
    return f"{ab(s)} {s.day} – {e.day}" if s.month == e.month else f"{ab(s)} {s.day} – {ab(e)} {e.day}"
ALL = []
for f in sorted(glob.glob(os.path.join(a.history, 'week_*.json'))):
    w = json.load(open(f, encoding='utf-8'))
    s = dt.date.fromisoformat(w['start'])
    rows = [(i + 1, (t[2] if len(t) > 2 and t[2] else t[0]), int(t[1]), t[0]) for i, t in enumerate(w['top'])]
    pl = [r[1] for r in rows]
    assert len(set(pl)) == len(pl), f'{f}: the same Player twice'
    ALL.append({'start': s, 'end': s + dt.timedelta(days=6), 'label': label(s), 'rows': rows,
                'excluded': w.get('excluded'), 'notes': w.get('notes', '')})
assert ALL, 'no week_*.json files in ' + a.history
ALL.sort(key=lambda w: w['start'])
WK = [w for w in ALL if not w['excluded']]; EXC = [w for w in ALL if w['excluded']]
assert WK, 'every week is excluded'
NW = len(WK); weeks = [w['label'] for w in WK]
if len(set(weeks)) != NW:                      # more than a year of history: add the year to the labels
    for w in WK: w['label'] += f", {w['end'].year}"
    weeks = [w['label'] for w in WK]
players = []
for w in WK:
    for _, pl, _, _ in w['rows']:
        if pl not in players: players.append(pl)
R = {q: [None] * NW for q in players}; P = {q: [None] * NW for q in players}
for i, w in enumerate(WK):
    for k, pl, pts, _ in w['rows']: R[pl][i] = k; P[pl][i] = pts
LAST = WK[-1]; first = WK[0]
longd = lambda d: f"{ab(d)} {d.day}, {d.year}"
PERIOD = f"{ab(first['start'])} {first['start'].day}{', ' + str(first['start'].year) if first['start'].year != LAST['end'].year else ''} – {longd(LAST['end'])}"
lastrow = 4 + len(players); nc = NW + 1            # last week column (1-based) in the history sheets

def runs(q, t):
    out = []; s = None
    for i in range(NW):
        ok = R[q][i] is not None and R[q][i] <= t
        if ok and s is None: s = i
        if not ok and s is not None: out.append((s, i - 1)); s = None
    if s is not None: out.append((s, NW - 1))
    return out
longest = lambda q, t: max([e - s + 1 for s, e in runs(q, t)] or [0])
def cur(q, t):
    for s, e in runs(q, t):
        if e == NW - 1: return e - s + 1
    return 0
key = lambda s: s.casefold().lstrip('_')

# ------------------------------------------------------------------ styles
FN = 'Calibri'
HDR = PatternFill('solid', fgColor='4472C4'); GOLD = PatternFill('solid', fgColor='FFD966')
SILV = PatternFill('solid', fgColor='D9D9D9'); BRON = PatternFill('solid', fgColor='F4B183')
GREEN = PatternFill('solid', fgColor='E2EFDA'); thin = Side(style='thin', color='BFBFBF')
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
def medal(k): return GOLD if k == 1 else SILV if k == 2 else BRON if k == 3 else None
def put(ws, r, c, v, fill=None, bold=False, fmt=None, al='center', color=None, size=11, wrap=False):
    x = ws.cell(r, c); x.value = v
    x.font = Font(name=FN, bold=bold, size=size, color=color)
    x.alignment = Alignment(horizontal=al, vertical='center', wrap_text=wrap)
    x.border = BOX
    if fill: x.fill = fill
    if fmt: x.number_format = fmt
    return x
def title(ws, t, sub, ncols):
    x = ws.cell(1, 1); x.value = t; x.font = Font(name=FN, bold=True, size=14)
    y = ws.cell(2, 1); y.value = sub; y.font = Font(name=FN, italic=True, size=10, color='595959')
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max(ncols, 2))
    y.alignment = Alignment(wrap_text=True, vertical='top')
def header(ws, cols, row=4, h=32):
    for i, c in enumerate(cols, 1): put(ws, row, i, c, HDR, True, color='FFFFFF', wrap=True)
    ws.row_dimensions[row].height = h
def widths(ws, d):
    for k, v in d.items(): ws.column_dimensions[k].width = v
def note(ws, r, t, ncols):
    x = ws.cell(r, 1); x.value = t; x.font = Font(name=FN, italic=True, size=10, color='595959')
    x.alignment = Alignment(wrap_text=True, vertical='top')
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncols); ws.row_dimensions[r].height = 30

wb = openpyxl.Workbook()
who = f' · [{TAG}] {ANAME}' if TAG else ''

# ------------------------------------------------------------------ Latest Ranking
SHORT = f", {len(LAST['rows'])} players" if len(LAST['rows']) < TOPN else ''   # small alliances: the mail lists fewer players
lr = wb.active; lr.title = 'Latest Ranking'
title(lr, f"Weekly Alliance Tech Contribution — {LAST['label'].split(',')[0]}, {LAST['end'].year} (Top {TOPN}{SHORT}){who}",
      "Top 25 from the in-game Mail. Changes are measured against each player's previous Top 25 appearance.", 13)
header(lr, ['Rank', 'Player', 'In-game Name', 'Points', 'Reward (Gems)', 'Reward (Coins)', 'Status', 'Compared With',
            'Previous Rank', 'Rank Change', 'Points Change', 'Weeks in Top 25 (to date)', 'Current Top 25 Streak'])
for k, q, pts, ign in LAST['rows']:
    r = 4 + k; seen = [i for i in range(NW - 1) if R[q][i] is not None]; g, c = reward(k)
    if seen:
        j = seen[-1]; gap = NW - 1 - j
        st = 'Continuing' if gap == 1 else f'Returning (last seen {gap} weeks ago)'
        vals = [k, q, ign, pts, g, c, st, weeks[j], R[q][j], R[q][j] - k, pts - P[q][j]]
    else:
        vals = [k, q, ign, pts, g, c, 'New in Top 25', 'First appearance', '—', '—', '—']
    vals += [sum(1 for x in R[q] if x is not None), cur(q, TOPN)]
    for ci, v in enumerate(vals, 1):
        put(lr, r, ci, v, medal(k), bold=(ci <= 2 and k <= 3), al='left' if ci in (2, 3, 7) else 'center',
            fmt='#,##0' if ci in (4, 5, 6) else '+#,##0;-#,##0;0' if ci in (10, 11) and isinstance(v, int) else None)
note(lr, 6 + len(LAST['rows']), 'Rank Change: positive = moved up. Points Change is versus the week shown in "Compared With" '
     "(the player's most recent earlier Top 25 appearance, which may be more than one week ago).", 13)
widths(lr, {'A': 8, 'B': 20, 'C': 22, 'D': 12, 'E': 13, 'F': 13, 'G': 32, 'H': 16, 'I': 13, 'J': 12, 'K': 13, 'L': 14, 'M': 14})
lr.freeze_panes = 'C5'

# ------------------------------------------------------------------ Rank / Points History
RHR = f"'Rank History'!$B$5:${L(nc)}${lastrow}"; PHR = f"'Points History'!$B$5:${L(nc)}${lastrow}"
def hist(name, ttl, isr):
    ws = wb.create_sheet(name)
    title(ws, ttl, 'Blank = not in the Top 25 that week', nc + 1)
    header(ws, ['Player'] + weeks + ['Weeks in Top 25' if isr else 'Total Points'])
    for i, q in enumerate(players):
        r = 5 + i; put(ws, r, 1, q, al='left', bold=True)
        for j in range(NW):
            k = R[q][j]
            put(ws, r, 2 + j, k if isr else P[q][j], medal(k) if k and k <= 3 else GREEN if k and k <= 10 else None,
                fmt=None if isr else '#,##0')
        put(ws, r, nc + 1, f'=COUNT(B{r}:{L(nc)}{r})' if isr else f'=SUM(B{r}:{L(nc)}{r})', bold=True, fmt=None if isr else '#,##0')
    note(ws, lastrow + 2, 'Colours: gold = #1, silver = #2, bronze = #3, green = #4–10.', nc + 1)
    widths(ws, {'A': 22}); 
    for j in range(2, nc + 2): ws.column_dimensions[L(j)].width = 14
    ws.freeze_panes = 'B5'
    return ws

# ------------------------------------------------------------------ Hall of Fame
hf = wb.create_sheet('Hall of Fame')
title(hf, f'Hall of Fame — Top 25 Tech Contribution, {PERIOD}',
      'All players who reached the Top 25 at least once, sorted by weeks at #1, then Top 3, then Top 10, then Top 25. '
      'Gems and coins = rewards of the weekly mail.', 19)
HCOLS = ['Player', 'Weeks in Top 25', 'Weeks at #1', 'Weeks in Top 3', 'Weeks in Top 10', 'Best Rank', 'Average Rank',
         'Total Points', 'Average Points', 'Best Week (Points)', 'Gems Earned', 'Coins Earned', 'Current Top 25 Streak',
         'Longest Top 25 Streak', 'Longest Top 10 Streak', 'Longest Top 3 Streak', 'Longest #1 Streak',
         'Current #1 Streak', 'Current Top 3 Streak']
header(hf, HCOLS, h=45)
def stat(q):
    v = [x for x in R[q] if x is not None]
    return (-sum(1 for x in v if x == 1), -sum(1 for x in v if x <= 3), -sum(1 for x in v if x <= 10), -len(v))
order = sorted(players, key=stat)                    # stable: ties keep the order of first appearance
def earned(kind, r, rr):
    # one COUNTIFS term per reward band, so it follows data/rewards.json
    return '=' + '+'.join(f'{b[kind]}*COUNTIFS({rr},">={b["from"]}",{rr},"<={b["to"]}")' for b in RW)
for i, q in enumerate(order):
    r = 5 + i
    rr = f"INDEX({RHR},MATCH($A{r},'Rank History'!$A$5:$A${lastrow},0),0)"
    pr = f"INDEX({PHR},MATCH($A{r},'Points History'!$A$5:$A${lastrow},0),0)"
    f = [q, f'=COUNT({rr})', f'=COUNTIF({rr},1)', f'=COUNTIF({rr},"<=3")', f'=COUNTIF({rr},"<=10")', f'=MIN({rr})',
         f'=AVERAGE({rr})', f'=SUM({pr})', f'=AVERAGE({pr})', f'=MAX({pr})', earned('gems', r, rr), earned('coins', r, rr),
         cur(q, TOPN), longest(q, TOPN), longest(q, 10), longest(q, 3), longest(q, 1), cur(q, 1), cur(q, 3)]
    for ci, v in enumerate(f, 1):
        put(hf, r, ci, v, al='left' if ci == 1 else 'center', bold=(ci == 1),
            fmt='0.0' if ci == 7 else '#,##0' if ci in (8, 9, 10, 11, 12) else None)
tb = Table(displayName='HallOfFame', ref=f'A4:S{lastrow}')
tb.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2', showRowStripes=True)
hf.add_table(tb)
note(hf, lastrow + 2, 'Streaks = consecutive counted weeks. Weeks that are not counted (see their own sheet) are skipped, so streaks continue across them.', 19)
widths(hf, {'A': 22}); 
for j in range(2, 20): hf.column_dimensions[L(j)].width = 14
hf.freeze_panes = 'B5'

# ------------------------------------------------------------------ Streaks
st = wb.create_sheet('Streaks')
skipped = ('; ' + ', '.join(w['label'] for w in EXC) + (' is' if len(EXC) == 1 else ' are') + ' skipped, so streaks continue across it') if EXC else ''
title(st, 'Streaks', f'Consecutive weeks in a row. Records cover {PERIOD} ({NW} counted weeks{skipped}). '
      '"Active" = still running in the latest week', 7)
st.row_dimensions[2].height = 30
header(st, ['Category', 'Position', 'Player', 'Weeks in a Row', 'From', 'To', 'Status'])
cats = [('#1', 1, 3), ('Top 3', 3, 10), ('Top 10', 10, 10), (f'Top {TOPN}', TOPN, 10)]
cfill = {'#1': GOLD, 'Top 3': BRON, 'Top 10': GREEN}
r = 5
for name, t, n in cats:
    al_ = sorted([(e - s + 1, e, q, s) for q in players for s, e in runs(q, t)], key=lambda x: (-x[0], -x[1], key(x[2])))
    for pos, (ln, e, q, s) in enumerate(al_[:n], 1):
        for cc, v in enumerate([name, pos, q, ln, weeks[s], weeks[e], 'Active' if e == NW - 1 else 'Ended'], 1):
            put(st, r, cc, v, cfill.get(name) if cc == 1 else None, bold=(cc == 1), al='left' if cc == 3 else 'center')
        r += 1
r += 1
x = st.cell(r, 1); x.value = f"Active streaks right now (as of {LAST['label']})"; x.font = Font(name=FN, bold=True, size=12)
r += 1; header(st, ['Category', 'Position', 'Player', 'Weeks in a Row', 'Since'], row=r, h=20); r += 1
for name, t, n in cats:
    al_ = sorted([(NW - s, q, s) for q in players for s, e in runs(q, t) if e == NW - 1], key=lambda x: (-x[0], key(x[1])))
    for pos, (ln, q, s) in enumerate(al_[:n], 1):
        for cc, v in enumerate([name, pos, q, ln, weeks[s]], 1):
            put(st, r, cc, v, cfill.get(name) if cc == 1 else None, bold=(cc == 1), al='left' if cc == 3 else 'center')
        r += 1
widths(st, {'A': 12, 'B': 10, 'C': 22, 'D': 15, 'E': 16, 'F': 16, 'G': 12}); st.freeze_panes = 'A5'

# ------------------------------------------------------------------ Charts
ch = wb.create_sheet('Charts')
title(ch, 'Charts', 'Top 8 of the Hall of Fame (most #1 finishes, then Top 3, then Top 10); gaps = weeks outside the Top 25', 20)

# ------------------------------------------------------------------ Weekly Summary
ws = wb.create_sheet('Weekly Summary')
title(ws, 'Weekly Summary — Top 25 Tech Contribution', 'One row per week (Top 25 only, so every week is comparable)', 13)
header(ws, ['Week', 'Total Top 25 Points', 'Average per Player', '#1 Player', '#1 Points', '#2 Player', '#2 Points',
            'Gap #1 – #2', 'Last Place Points (cut-off)', 'New in Top 25 (vs prev week)', 'Left Top 25 (vs prev week)',
            'Biggest Points Rise / Fall vs prev week (players in both weeks)', 'Notes'], h=45)
fmt_ = lambda n: f"{n:+,}"
for i, w in enumerate(WK):
    r = 5 + i; col = L(2 + i); rng = f"'Points History'!{col}$5:{col}${lastrow}"
    if i == 0: newin = left = move = '—'
    else:
        cu = [q for _, q, _, _ in w['rows']]
        ni = [q for q in cu if R[q][i - 1] is None]
        lf = sorted([q for q in players if R[q][i - 1] is not None and R[q][i] is None], key=key)
        both = [q for q in players if R[q][i - 1] is not None and R[q][i] is not None]
        d = {q: P[q][i] - P[q][i - 1] for q in both}
        newin = f"{len(ni)}: {', '.join(ni)}" if ni else '0'; left = f"{len(lf)}: {', '.join(lf)}" if lf else '0'
        move = f"▲ {max(d, key=d.get)} ({fmt_(max(d.values()))}) / ▼ {min(d, key=d.get)} ({fmt_(min(d.values()))})" if d else '—'
    two = len(w['rows']) > 1
    vals = [w['label'], f'=SUM({rng})', f'=AVERAGE({rng})', w['rows'][0][1], f'=MAX({rng})',
            w['rows'][1][1] if two else '—', f'=LARGE({rng},2)' if two else '—', f'=E{r}-G{r}' if two else '—',
            f'=MIN({rng})', newin, left, move, w['notes']]
    for ci, v in enumerate(vals, 1):
        put(ws, r, ci, v, al='left' if ci in (4, 6, 10, 11, 12, 13) else 'center', bold=(ci == 1),
            fmt='#,##0' if ci in (2, 3, 5, 7, 8, 9) else None, wrap=ci in (10, 11, 12, 13))
if EXC:
    note(ws, 6 + NW, ', '.join(w['label'] for w in EXC) + (' is' if len(EXC) == 1 else ' are') +
         ' not included (see the sheet of that week). "vs prev week" compares with the previous counted week.', 13)
widths(ws, {'A': 16, 'B': 14, 'C': 14, 'D': 18, 'E': 12, 'F': 18, 'G': 12, 'H': 13, 'I': 14, 'J': 45, 'K': 45, 'L': 45, 'M': 40})
ws.freeze_panes = 'B5'

rh = hist('Rank History', 'Rank History — position in the Top 25 each week', True)
ph = hist('Points History', 'Points History — contribution points each week', False)

# charts (after the history sheets exist)
top8 = order[:8]
for src, ttl, anchor, rev in ((rh, 'Rank per week (1 = top)', 'A4', True), (ph, 'Points per week', 'A28', False)):
    c = LineChart(); c.title = ttl; c.height = 11; c.width = 30
    c.y_axis.title = 'Rank' if rev else 'Points'; c.x_axis.title = 'Week'
    c.x_axis.delete = False; c.y_axis.delete = False
    if rev: c.y_axis.scaling.orientation = 'maxMin'; c.y_axis.scaling.min = 1; c.y_axis.scaling.max = TOPN
    else: c.y_axis.number_format = '#,##0'
    for q in top8:
        row = 5 + players.index(q)
        s = Series(Reference(src, min_col=2, max_col=nc, min_row=row), title=q); s.marker.symbol = 'circle'; s.smooth = False
        c.series.append(s)
    c.set_categories(Reference(src, min_col=2, max_col=nc, min_row=4))
    c.display_blanks = 'gap'
    c.x_axis.tickLblPos = 'low'
    ch.add_chart(c, anchor)

# ------------------------------------------------------------------ Names (optional)
if not a.no_names_sheet:
    nm = wb.create_sheet('Names')
    title(nm, 'Names', 'Every in-game name seen in the weekly mail and the Player it belongs to.', 5)
    header(nm, ['Player', 'In-game Name', 'First Seen', 'Last Seen', 'Weeks'])
    seen = {}
    for w in ALL:
        for _, q, _, ign in w['rows']:
            s_ = seen.setdefault((q, ign), [w['label'], w['label'], 0]); s_[1] = w['label']; s_[2] += 1
    for i, ((q, ign), v) in enumerate(sorted(seen.items(), key=lambda kv: (key(kv[0][0]), key(kv[0][1])))):
        for ci, x in enumerate([q, ign, v[0], v[1], v[2]], 1): put(nm, 5 + i, ci, x, al='left' if ci < 3 else 'center')
    widths(nm, {'A': 22, 'B': 24, 'C': 16, 'D': 16, 'E': 9}); nm.freeze_panes = 'A5'

# ------------------------------------------------------------------ excluded weeks
for w in EXC:
    ex = wb.create_sheet((w['label'].replace(' – ', '-') + ' (not counted)')[:31])
    title(ex, f"{w['label'].split(',')[0]}, {w['end'].year} — not counted in the stats", str(w['excluded']), 6)
    ex.row_dimensions[2].height = 45
    header(ex, ['Rank', 'Player', 'In-game Name', 'Points', 'Reward (Gems)', 'Reward (Coins)'])
    for k, q, pts, ign in w['rows']:
        g, c = reward(k)
        for ci, v in enumerate([k, q, ign, pts, g, c], 1):
            put(ex, 4 + k, ci, v, medal(k), al='left' if ci in (2, 3) else 'center', fmt='#,##0' if ci > 3 else None)
    widths(ex, {'A': 8, 'B': 22, 'C': 22, 'D': 12, 'E': 14, 'F': 14})

for s_ in wb:
    s_.sheet_properties.tabColor = 'FFD966' if s_.title == 'Latest Ranking' else '4472C4' if s_.title in ('Hall of Fame', 'Streaks', 'Charts') else '9AA5B1'
wb.active = 0
wb.properties.creator = 'kingshot-reports by andresito-it'
wb.properties.title = f"Weekly Tech Contribution{who} · {LAST['label']}"
wb.properties.description = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
wb.properties.keywords = 'kingshot-reports, andresito-it'
wb.save(a.out)
ni = [q for _, q, _, _ in LAST['rows'] if all(x is None for x in R[q][:-1])]
print('saved', a.out, '| sheets', wb.sheetnames, '| counted weeks', NW, '| players', len(players), '| latest', LAST['label'])
if NW > 1 and ni: print('first time in the Top 25:', ni, '-> if one of them is an old player under a new name, fix the Player in the week file')
