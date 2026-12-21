"""Strongest Governor · weekly Excel (Summary, Day 1-7, Final Results, Cross-Kingdom Personal, trackers, rewards, notes).

usage:  python3 build_excel.py week.json OUT.xlsx [--config config/alliance.json]
then:   python3 recalc.py OUT.xlsx      (ALWAYS: without it phone previews show empty cards / an empty Summary)

week.json holds everything of the week (see data/week.example.json): days with their rows, threshold,
missions, targets and ranking rewards (asked to the user every day: they depend on the server age),
the Total and Cross-Kingdom rankings, kingdoms and kings, alliance names, week rewards.
"mult" = cap multiplier of the kingdom's item-saving rule (real cap = threshold x mult); leave it out or
null when the kingdom has no such rule: the cap columns, cards and notes are then hidden.
Alliance tag, alliance name, kingdom and optional sister alliance come from config/alliance.json
(or week.json "alliance" block). Tags are case-sensitive (ABC is not Abc).
"""
import sys, json, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import FormulaRule, ColorScaleRule
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList

from openpyxl.formatting.formatting import ConditionalFormattingList as _CFL
_cfadd=_CFL.add
def _safe_add(self, rng, rule):
    try: return _cfadd(self, rng, rule)
    except (TypeError, ValueError): return None
_CFL.add=_safe_add

args = [a for a in sys.argv[1:] if not a.startswith('--')]
WJ = json.load(open(args[0])); OUT = args[1]
cfgp = sys.argv[sys.argv.index('--config') + 1] if '--config' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'config', 'alliance.json')
_C = json.load(open(cfgp)) if os.path.exists(cfgp) else {}
CFG = dict(_C.get('alliance', {})); CFG['sister'] = _C.get('sister_alliance'); CFG['own_display_name'] = _C.get('own_player')
CFG.update(WJ.get('alliance', {}))
TAG = CFG['tag']; AN = CFG.get('name', TAG).upper(); KD = str(CFG.get('kingdom', WJ.get('kingdom')))   # kept as text: '0000' stays '#0000'
SIS = (CFG.get('sister') or {}).get('tag') or '\u0000none'
SISN = (CFG.get('sister') or {}).get('name', '')
OWN = CFG.get('own_display_name') or CFG.get('own_name')
MULT = WJ.get('mult')          # cap multiplier of YOUR kingdom's item-saving rule; null / missing = no cap rule
CAP = bool(MULT)
if not CAP:
    MULT = 10 ** 12               # no rule: a cap nobody reaches, and every cap column / card is hidden below
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII']
DAYS = []
for i, d in enumerate(WJ['days']):
    DAYS.append(dict(n=i + 1, roman=ROM[i], stage=d.get('stage') or 'TBC', date=d.get('date', ''), mult=d.get('mult') or MULT,
                     thr=d.get('threshold'), thr_note=d.get('threshold_note') or ('confirmed (in game)' if d.get('threshold') else 'pending'),
                     data=[tuple(x) for x in d.get('rows', [])], missions=d.get('missions'), mission_note=d.get('mission_note', ''),
                     targets=d.get('targets'), rank_rewards=d.get('ranking_rewards') or WJ.get('stage_ranking_rewards')))
THR = [d['thr'] for d in DAYS]
ALLIANCES = dict(WJ.get('alliances', {})); ALLIANCES.setdefault(TAG, CFG.get('name', TAG)); ALLIANCES.setdefault('—', '(no alliance)')
if SISN: ALLIANCES.setdefault(SIS, SISN)
KINGDOMS = [tuple(x) for x in WJ.get('kings_after_list') or [[k, v[1], v[2]] for k, v in (WJ.get('kings_after') or WJ['kings_start']).items()]]
KINGDOMS = [(str(k), t, n) for k, t, n in KINGDOMS]
KINGDOM_POINTS = {str(k): v for k, v in WJ.get('kingdom_points', {}).items()}
WEEK = dict(title=WJ.get('title', 'STRONGEST GOVERNOR'), dates=WJ.get('dates', ''), range=WJ.get('range', ''))
TOTAL_DATA = [tuple(x) for x in WJ.get('total', [])]
CROSS_ALL = [(x[0], str(x[1])) + tuple(x[2:]) for x in WJ.get('cross', [])]
NK = len(KINGDOMS)

NAVY, NAVY2, GOLD, BLUE, RED = '1B2A41', '2C3E5C', '7A5C00', '2E6BD9', 'C23B4B'
GREY, HEAD, LBLUE, LRED, LGOLD, TXT, MUTED = 'F3F4F6', 'E5E9F0', 'DDE8FB', 'FBE1E4', 'FFF4D6', '111827', '6B7280'
F = lambda **k: Font(name='Arial', **k)
fill = lambda c: PatternFill('solid', fgColor=c)
thin = Side(style='thin', color='D9DCE1')
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT = Alignment(horizontal='left', vertical='center')
RIGHT = Alignment(horizontal='right', vertical='center')
NUM = '#,##0;-#,##0;"—"'
NUMB = '#,##0;-#,##0;""'
PCT = '0.0%'
R0, R100, RX = 16, 115, 117      # day sheets: data rows 16..115 = Top 100, 116..117 extra positions
SUMROW = {d['n']: 11 + d['n'] for d in DAYS}   # Summary day rows 12..18

wb = Workbook()
wb.remove(wb.active)


def banner(ws, title, sub, c1=2, c2=20):
    for r, h in ((1, 37.5), (2, 19.5), (3, 3.75)):
        ws.row_dimensions[r].height = h
    for c in range(c1, c2 + 1):
        ws.cell(1, c).fill = fill(NAVY); ws.cell(2, c).fill = fill(NAVY)
    ws.cell(1, c1, title).font = F(b=True, sz=20, color='FFFFFF')
    ws.cell(2, c1, sub).font = F(sz=10, color='C9D1E0')
    for c in range(c1, c2 + 1):
        ws.cell(3, c).fill = fill('C9A227')


def section(ws, r, c1, c2, text, color=NAVY2):
    ws.row_dimensions[r].height = 19.5
    for c in range(c1, c2 + 1):
        ws.cell(r, c).fill = fill(color)
    ws.cell(r, c1, text).font = F(b=True, sz=10, color='FFFFFF')
    ws.cell(r, c1).alignment = LEFT


def headers(ws, r, c1, names, height=27.75):
    ws.row_dimensions[r].height = height
    for i, n in enumerate(names):
        c = ws.cell(r, c1 + i, n)
        c.font = F(b=True, sz=9, color=NAVY); c.fill = fill(HEAD); c.alignment = CENTER; c.border = BOX


def put(ws, r, c, v, fmt=None, bold=False, color=TXT, align=None, f=None, italic=False, sz=9):
    cell = ws.cell(r, c, v)
    cell.font = F(sz=sz, b=bold, color=color, i=italic)
    cell.border = BOX
    if fmt: cell.number_format = fmt
    cell.alignment = align or (RIGHT if isinstance(v, (int, float)) or (isinstance(v, str) and v.startswith('=')) else LEFT)
    if f: cell.fill = fill(f)
    return cell


def card(ws, r, c, label, value, sub, vcolor=NAVY, fmt=None, width=3):
    for rr in (r, r + 1, r + 2):
        for cc in range(c, c + width):
            ws.cell(rr, cc).fill = fill(GREY)
        ws.merge_cells(start_row=rr, start_column=c, end_row=rr, end_column=c + width - 1)
    ws.cell(r, c, label).font = F(b=True, sz=8, color=MUTED)
    v = ws.cell(r + 1, c, value); v.font = F(b=True, sz=16, color=vcolor); v.alignment = LEFT
    if fmt: v.number_format = fmt
    ws.cell(r + 2, c, sub).font = F(sz=8, color=MUTED)
    ws.row_dimensions[r].height = 15; ws.row_dimensions[r + 1].height = 21; ws.row_dimensions[r + 2].height = 15


def widths(ws, d):
    for k, v in d.items():
        ws.column_dimensions[k].width = v


def page(ws):
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.sheet_view.showGridLines = False


def tags_in_order():
    tot = {}
    for d in DAYS:
        for r, t, n, p in d['data']:
            if r <= 100:
                tot[t] = tot.get(t, 0) + p
    return sorted(tot, key=lambda t: -tot[t])


ALL_TAGS = tags_in_order()

# ------------------------------------------------------------------ Summary (created first, filled later)
S = wb.create_sheet('Summary')

# ------------------------------------------------------------------ Day sheets
for d in DAYS:
    n = d['n']; ws = wb.create_sheet(f'Day {n}'); page(ws)
    q = f"'Day {n}'"
    banner(ws, f"DAY {n} · {d['roman']} · {d['stage'].upper() if d['stage'] != 'TBC' else 'STAGE TBC'}",
           f"{d['date']}  ·  Strongest Governor  ·  Kingdom #§KD§ Personal Ranking (Top 100 + extra positions)", 2, 30)
    widths(ws, {'A': 2, 'B': 7, 'C': 7, 'D': 22, 'E': 14, 'F': 13, 'G': 9, 'H': 9, 'I': 9, 'J': 12, 'K': 12, 'L': 3,
                'M': 5, 'N': 7, 'O': 18, 'P': 8, 'Q': 14, 'R': 8, 'S': 18, 'T': 7, 'U': 12, 'V': 8, 'W': 3,
                'X': 7, 'Y': 9, 'Z': 20, 'AA': 13, 'AB': 9, 'AC': 12, 'AD': 12, 'AE': 2})
    has = bool(d['data'])
    E = f'$E${R0}:$E${R100}'; C = f'$C${R0}:$C${R100}'
    nod = f'COUNT({E})=0'
    sr = SUMROW[n]
    # rule strip
    section(ws, 9, 2, 30, f'KINGDOM-WIDE ITEM-SAVING RULE (for KVK) · real cap = {MULT}× the personal-reward threshold, every day · 1 point over = offender', GOLD)
    for c, (lab, val, fmt, col) in zip((2, 6, 9, 13), (
            ('Reward threshold', f'=Summary!E{sr}', NUM, BLUE), ('Multiplier', f'=Summary!F{sr}', '0.0"×"', BLUE),
            ('Real cap (1 point over = offender)', f'=Summary!G{sr}', NUM, RED), ('Threshold source', f'=Summary!R{sr}', None, MUTED))):
        ws.cell(10, c, lab).font = F(b=True, sz=8, color=MUTED)
        v = ws.cell(11, c, val); v.font = F(b=True, sz=12, color=col); v.alignment = LEFT
        ws.merge_cells(start_row=11, start_column=c, end_row=11, end_column=c + 2)   # room for big numbers
        if fmt: v.number_format = fmt
    LIM = '$I$11'
    # KPI cards
    card(ws, 5, 2, '#1 PLAYER OF THE DAY', f'=IF({nod},"—",D{R0})', f'=IF({nod},"pending",TEXT(E{R0},"#,##0")&" pts · ["&C{R0}&"]")')
    card(ws, 5, 6, 'TOP 100 TOTAL POINTS', f'=IF({nod},"—",SUM({E}))', 'Kingdom #§KD§ · Top 100', BLUE, NUM, 2)
    card(ws, 5, 9, '[§TAG§] PLAYERS IN TOP 100', f'=IF({nod},"—",SUMPRODUCT(--EXACT({C},"§TAG§")))',
         f'=IF({nod},"",TEXT(SUMPRODUCT(--EXACT({C},"§TAG§"),{E}),"#,##0")&" pts")', GOLD, None, 2)
    card(ws, 5, 13, '[§TAG§] SHARE OF TOP 100', f'=IF({nod},"—",SUMPRODUCT(--EXACT({C},"§TAG§"),{E})/SUM({E}))', 'of Top 100 points', GOLD, PCT, 3)
    card(ws, 5, 17, 'PLAYERS OVER THE LIMIT', f'=IF({nod},"—",COUNTIF({E},">"&{LIM}))',
         f'=IF({nod},"","[§TAG§]: "&SUMPRODUCT(--EXACT({C},"§TAG§"),--({E}>{LIM}))'+('' if SIS.startswith('\u0000') else f'&"  ·  [§SIS§]: "&SUMPRODUCT(--EXACT({C},"§SIS§"),--({E}>{LIM}))')+')', RED, None, 3)
    card(ws, 5, 21, '#100 CUT-OFF', f'=IFERROR(INDEX($E${R0}:$E${RX},MATCH(100,$B${R0}:$B${RX},0)),"—")',
         f'=IFERROR("#200: "&TEXT(INDEX($E${R0}:$E${RX},MATCH(200,$B${R0}:$B${RX},0)),"#,##0")&" pts","")', NAVY, NUM, 3)
    # tables
    section(ws, 14, 2, 11, 'PERSONAL RANKING · KINGDOM #§KD§ · TOP 100 (+ extra positions)')
    headers(ws, 15, 2, ['Rank', 'Tag', 'Player', 'Points', 'Gap to #1', 'Rank in\nAlliance', '% of\nTop 100', '% of\nLimit', 'Limit\nStatus', 'Excess over\nLimit'])
    section(ws, 14, 13, 22, 'TOP 100 · POINTS BY ALLIANCE')
    headers(ws, 15, 13, ['#', 'Tag', 'Alliance', 'Players', 'Points', 'Share', 'Best player', 'Best\nrank', 'Avg points', 'Over\nlimit'])
    section(ws, 14, 24, 30, '[§TAG§] §AN§ · MEMBERS IN THE RANKING', GOLD)
    headers(ws, 15, 24, ['§TAG§\nRank', 'Kingdom\nRank', 'Player', 'Points', '% of §TAG§\n(Top 100)', 'Limit\nStatus', 'Excess over\nLimit'])
    ws.freeze_panes = 'A16'
    if not has:
        ws.merge_cells(start_row=R0, start_column=2, end_row=R0 + 2, end_column=30)
        c = ws.cell(R0, 2, f"Pending — Day {n} screenshots not received yet. This sheet fills in automatically once the data is added.")
        c.font = F(i=True, sz=11, color=MUTED); c.fill = fill(GREY); c.alignment = CENTER
        continue
    rows = d['data']
    for i, (rk, tg, nm, pts) in enumerate(rows):
        r = R0 + i
        extra = rk > 100
        col = MUTED if extra else TXT
        put(ws, r, 2, rk, color=col, align=CENTER, bold=rk <= 3,
            f={1: 'FFE08A', 2: 'E3E7EE', 3: 'F3C9A8'}.get(rk))
        put(ws, r, 3, tg, color=col, align=CENTER)
        put(ws, r, 4, nm, color=col, italic=extra)
        put(ws, r, 5, pts, NUM, color=col)
        put(ws, r, 6, f'=E{r}-$E${R0}', NUM, color=col)
        put(ws, r, 7, f'=SUMPRODUCT(--EXACT($C${R0}:$C${RX},C{r}),--($B${R0}:$B${RX}<=B{r}))', align=CENTER, color=col)
        put(ws, r, 8, '—' if extra else f'=E{r}/SUM({E})', PCT, color=col, align=CENTER if extra else None)
        put(ws, r, 9, f'=E{r}/{LIM}', PCT, color=col)
        put(ws, r, 10, f'=IF(E{r}>{LIM},"Over limit","Within")', color=col, align=CENTER)
        put(ws, r, 11, f'=MAX(0,E{r}-{LIM})', NUM, color=col)
    last = R0 + len(rows) - 1
    ws.conditional_formatting.add(f'B{R0}:K{last}', FormulaRule(formula=[f'EXACT($C{R0},"§TAG§")'], fill=fill(LGOLD)))
    ws.conditional_formatting.add(f'J{R0}:K{last}', FormulaRule(formula=[f'$J{R0}="Over limit"'], fill=fill(LRED), font=Font(color=RED, b=True)))
    ws.conditional_formatting.add(f'I{R0}:I{last}', ColorScaleRule(start_type='num', start_value=0, start_color='FFFFFF', mid_type='num', mid_value=1, mid_color='FFF4D6', end_type='num', end_value=2.5, end_color='F4A6B0'))
    # alliance table
    tags = [t for t in ALL_TAGS if any(x[1] == t and x[0] <= 100 for x in rows)]
    tags.sort(key=lambda t: -sum(p for rk, tg, nm, p in rows if tg == t and rk <= 100))
    for i, t in enumerate(tags):
        r = R0 + i
        m = f'--EXACT({C},$N{r})'
        put(ws, r, 13, i + 1, align=CENTER, bold=True, color=GOLD if t == TAG else NAVY)
        put(ws, r, 14, t, align=CENTER, bold=t == TAG)
        put(ws, r, 15, ALLIANCES.get(t, '?'))
        put(ws, r, 16, f'=SUMPRODUCT({m})', align=CENTER)
        put(ws, r, 17, f'=SUMPRODUCT({m},{E})', NUM)
        put(ws, r, 18, f'=Q{r}/SUM({E})', PCT)
        put(ws, r, 19, f'=INDEX($D${R0}:$D${R100},SUMPRODUCT(MATCH(TRUE,EXACT({C},$N{r}),0)))')
        put(ws, r, 20, f'=INDEX($B${R0}:$B${R100},SUMPRODUCT(MATCH(TRUE,EXACT({C},$N{r}),0)))', align=CENTER)
        put(ws, r, 21, f'=Q{r}/P{r}', NUM)
        put(ws, r, 22, f'=SUMPRODUCT({m},--({E}>{LIM}))', align=CENTER)
        if t == TAG:
            for c in range(13, 23): ws.cell(r, c).fill = fill(LGOLD)
    tr = R0 + len(tags)
    put(ws, tr, 13, 'TOTAL TOP 100', bold=True, f=HEAD); ws.merge_cells(start_row=tr, start_column=13, end_row=tr, end_column=15)
    put(ws, tr, 16, f'=SUM(P{R0}:P{tr-1})', bold=True, f=HEAD, align=CENTER)
    put(ws, tr, 17, f'=SUM(Q{R0}:Q{tr-1})', NUM, bold=True, f=HEAD)
    put(ws, tr, 18, f'=SUM(R{R0}:R{tr-1})', PCT, bold=True, f=HEAD)
    for c in (19, 20, 21): put(ws, tr, c, '', f=HEAD)
    put(ws, tr, 22, f'=SUM(V{R0}:V{tr-1})', bold=True, f=HEAD, align=CENTER)
    # sister alliance mini table (config "sister")
    baby = [x for x in rows if x[1] == SIS]
    if baby:
        b0 = tr + 3
        section(ws, b0, 13, 22, '[§SIS§] §SISN§ (sister alliance) · MEMBERS IN TOP 100')
        headers(ws, b0 + 1, 13, ['#', 'Rank', 'Player', '', 'Points', '% of\nLimit', 'Limit status', '', '', ''])
        for i, (rk, tg, nm, p) in enumerate(baby):
            r = b0 + 2 + i
            put(ws, r, 13, i + 1, align=CENTER); put(ws, r, 14, rk, align=CENTER)
            put(ws, r, 15, nm); ws.merge_cells(start_row=r, start_column=15, end_row=r, end_column=16)
            put(ws, r, 17, f'=INDEX($E${R0}:$E${RX},MATCH(N{r},$B${R0}:$B${RX},0))', NUM)
            put(ws, r, 18, f'=Q{r}/{LIM}', PCT)
            put(ws, r, 19, f'=IF(Q{r}>{LIM},"Over limit","Within")', align=CENTER)
        ws.conditional_formatting.add(f'S{b0+2}:S{b0+1+len(baby)}', FormulaRule(formula=[f'$S{b0+2}="Over limit"'], fill=fill(LRED), font=Font(color=RED, b=True)))
    # own alliance members
    one = [x for x in rows if x[1] == TAG]
    one100 = [x for x in one if x[0] <= 100]
    for i, (rk, tg, nm, p) in enumerate(one):
        r = R0 + i
        extra = rk > 100
        col = MUTED if extra else TXT
        put(ws, r, 24, '—' if extra else i + 1, align=CENTER, bold=True, color=GOLD)
        put(ws, r, 25, rk, align=CENTER, color=col)
        put(ws, r, 26, nm, color=col, italic=extra)
        put(ws, r, 27, f'=INDEX($E${R0}:$E${RX},MATCH(Y{r},$B${R0}:$B${RX},0))', NUM, color=col)
        put(ws, r, 28, '—' if extra else f'=AA{r}/SUM($AA${R0}:$AA${R0+len(one100)-1})', PCT, color=col, align=CENTER if extra else None)
        put(ws, r, 29, f'=IF(AA{r}>{LIM},"Over limit","Within")', align=CENTER, color=col)
        put(ws, r, 30, f'=MAX(0,AA{r}-{LIM})', NUM, color=col)
    ol = R0 + len(one) - 1
    ws.conditional_formatting.add(f'AC{R0}:AD{ol}', FormulaRule(formula=[f'$AC{R0}="Over limit"'], fill=fill(LRED), font=Font(color=RED, b=True)))
    r = ol + 1
    put(ws, r, 24, 'TOTAL [§TAG§] TOP 100', bold=True, f=HEAD); ws.merge_cells(start_row=r, start_column=24, end_row=r, end_column=26)
    put(ws, r, 27, f'=SUM(AA{R0}:AA{R0+len(one100)-1})', NUM, bold=True, f=HEAD)
    put(ws, r, 28, f'=SUM(AB{R0}:AB{R0+len(one100)-1})', PCT, bold=True, f=HEAD)
    put(ws, r, 29, f'=COUNTIF(AC{R0}:AC{R0+len(one100)-1},"Over limit")&" over"', bold=True, f=HEAD, align=CENTER)
    put(ws, r, 30, f'=SUM(AD{R0}:AD{ol})', NUM, bold=True, f=HEAD)

# ------------------------------------------------------------------ Summary
ws = S; page(ws)
banner(ws, WEEK['title'], f'Kingshot  ·  {NK} Kingdoms Showdown: ' + ' · '.join(f'#{k}' for k, _, _ in KINGDOMS) + '  ·  Kingdom #§KD§ Personal Ranking  ·  Item-saving rule for KVK', 2, 18)
widths(ws, {'A': 2, 'B': 12, 'C': 18, 'D': 24, 'E': 13, 'F': 9, 'G': 13, 'H': 24, 'I': 13, 'J': 14, 'K': 12, 'L': 12,
            'M': 10, 'N': 13, 'O': 9, 'P': 9, 'Q': 9, 'R': 20, 'S': 13, 'T': 13})
section(ws, 10, 2, 18, 'DAY BY DAY · KINGDOM #§KD§ PERSONAL RANKING (Top 100)')
headers(ws, 11, 2, ['Day', 'Stage', 'Date', 'Reward\nthreshold', 'Limit\n×', 'Point limit', 'Top player of the day', 'Top player\npoints',
                    'Top 100\ntotal', '#100\ncut-off', '#200\ncut-off', '[§TAG§] in\nTop 100', '[§TAG§] points\n(Top 100)', '[§TAG§]\nshare',
                    'Over\nlimit', '[§TAG§]\nover', 'Threshold source'], 30)
for d in DAYS:
    n = d['n']; r = SUMROW[n]; q = f"'Day {n}'"
    E = f'{q}!$E${R0}:$E${R100}'; C = f'{q}!$C${R0}:$C${R100}'; Bx = f'{q}!$B${R0}:$B${RX}'; Ex = f'{q}!$E${R0}:$E${RX}'
    nod = f'COUNT({E})=0'
    put(ws, r, 2, f"Day {n} ({d['roman']})", bold=True)
    put(ws, r, 3, d['stage'], italic=d['stage'] == 'TBC', color=MUTED if d['stage'] == 'TBC' else TXT)
    put(ws, r, 4, d['date'])
    put(ws, r, 5, d['thr'], NUM, color=BLUE, bold=True)
    put(ws, r, 6, d['mult'], '0.0"×"', color=BLUE, bold=True, align=CENTER)
    put(ws, r, 7, f'=IF(E{r}="","",E{r}*F{r})', NUM, bold=True, color=RED)
    put(ws, r, 8, f'=IF({nod},"—",{q}!D{R0}&" ["&{q}!C{R0}&"]")')
    put(ws, r, 9, f'=IF({nod},"—",{q}!E{R0})', NUM)
    put(ws, r, 10, f'=IF({nod},"—",SUM({E}))', NUM)
    put(ws, r, 11, f'=IFERROR(INDEX({Ex},MATCH(100,{Bx},0)),"—")', NUM)
    put(ws, r, 12, f'=IFERROR(INDEX({Ex},MATCH(200,{Bx},0)),"—")', NUM)
    put(ws, r, 13, f'=IF({nod},"—",SUMPRODUCT(--EXACT({C},"§TAG§")))', align=CENTER)
    put(ws, r, 14, f'=IF({nod},"—",SUMPRODUCT(--EXACT({C},"§TAG§"),{E}))', NUM)
    put(ws, r, 15, f'=IF({nod},"—",N{r}/J{r})', PCT)
    put(ws, r, 16, f'=IF(OR({nod},G{r}=""),"—",COUNTIF({E},">"&G{r}))', align=CENTER)
    put(ws, r, 17, f'=IF(OR({nod},G{r}=""),"—",SUMPRODUCT(--EXACT({C},"§TAG§"),--({E}>G{r})))', align=CENTER)
    put(ws, r, 18, d['thr_note'], italic=True, color=MUTED)
r = 19
put(ws, r, 2, 'WEEK', bold=True, f=HEAD)
for c in range(3, 19): put(ws, r, c, '', f=HEAD)
put(ws, r, 9, '=MAX(I12:I18)', NUM, bold=True, f=HEAD)
put(ws, r, 10, '=SUM(J12:J18)', NUM, bold=True, f=HEAD)
put(ws, r, 13, '=SUM(M12:M18)', bold=True, f=HEAD, align=CENTER)
put(ws, r, 14, '=SUM(N12:N18)', NUM, bold=True, f=HEAD)
put(ws, r, 15, '=IFERROR(N19/J19,"—")', PCT, bold=True, f=HEAD)
put(ws, r, 16, '=SUM(P12:P18)', bold=True, f=HEAD, align=CENTER)
put(ws, r, 17, '=SUM(Q12:Q18)', bold=True, f=HEAD, align=CENTER)
ws.cell(20, 2, f'Blue = manual inputs (thresholds come from the game each day). Real cap = threshold × {MULT}, every day: 1 point above it = offender.').font = F(i=True, sz=8, color=MUTED)
ws.conditional_formatting.add('P12:Q18', FormulaRule(formula=['AND(ISNUMBER(P12),P12>0)'], fill=fill(LRED), font=Font(color=RED, b=True)))
# KPI cards
card(ws, 5, 2, 'DAYS RECORDED', '=COUNT(J12:J18)&" / 7"', 'Kingdom #§KD§ ranking', NAVY, None, 2)
card(ws, 5, 4, 'BEST SINGLE-DAY SCORE', '=IFERROR(INDEX(H12:H18,MATCH(I19,I12:I18,0)),"—")', '=IFERROR(TEXT(I19,"#,##0")&" pts · "&INDEX(B12:B18,MATCH(I19,I12:I18,0)),"")', NAVY, None, 2)
card(ws, 5, 7, '[§TAG§] POINTS IN TOP 100', '=N19', '="Week · "&M19&" Top-100 appearances"', GOLD, NUM, 2)
card(ws, 5, 9, '[§TAG§] SHARE OF TOP 100', '=O19', 'of #§KD§ Top 100 points (week)', GOLD, PCT, 2)
card(ws, 5, 11, 'OVER-LIMIT FLAGS', '=P19', '="[§TAG§]: "&Q19&" · week total"', RED, None, 3)
card(ws, 5, 14, 'OVER-LIMIT ·  LATEST DAY', '=IFERROR(LOOKUP(2,1/ISNUMBER(P12:P18),P12:P18),"—")', '=IFERROR("[§TAG§]: "&LOOKUP(2,1/ISNUMBER(Q12:Q18),Q12:Q18),"")', RED, None, 3)
card(ws, 5, 17, 'REAL CAP · EVERY DAY', f'="{MULT}× threshold"', '1 point over = offender', NAVY, None, 2)
# alliance by day
a0 = 23
section(ws, a0, 2, 13, 'TOP 100 POINTS BY ALLIANCE · DAY BY DAY (case-sensitive tags)')
headers(ws, a0 + 1, 2, ['Tag', 'Alliance'] + [f'Day {d["n"]}' for d in DAYS] + ['Week', 'Share', 'Top-100\nappearances'])
for i, t in enumerate(ALL_TAGS):
    r = a0 + 2 + i
    put(ws, r, 2, t, align=CENTER, bold=True, f=LGOLD if t == TAG else None)
    put(ws, r, 3, ALLIANCES.get(t, '?'), f=LGOLD if t == TAG else None)
    for j, d in enumerate(DAYS):
        q = f"'Day {d['n']}'"
        put(ws, r, 4 + j, f'=SUMPRODUCT(--EXACT({q}!$C${R0}:$C${R100},$B{r}),{q}!$E${R0}:$E${R100})', NUM, f=LGOLD if t == TAG else None)
    put(ws, r, 11, f'=SUM(D{r}:J{r})', NUM, bold=True, f=LGOLD if t == TAG else None)
    put(ws, r, 12, f'=IFERROR(K{r}/$J$19,0)', PCT, f=LGOLD if t == TAG else None)
    put(ws, r, 13, '=' + '+'.join(f"SUMPRODUCT(--EXACT('Day {d['n']}'!$C${R0}:$C${R100},$B{r}))" for d in DAYS), align=CENTER, f=LGOLD if t == TAG else None)
aend = a0 + 1 + len(ALL_TAGS)
r = aend + 1
put(ws, r, 2, 'TOTAL', bold=True, f=HEAD); put(ws, r, 3, '', f=HEAD)
for c in range(4, 13):
    put(ws, r, c, f'=SUM({L(c)}{a0+2}:{L(c)}{aend})', PCT if c == 12 else NUM, bold=True, f=HEAD)
put(ws, r, 13, f'=SUM(M{a0+2}:M{aend})', bold=True, f=HEAD, align=CENTER)
# kingdoms table
k0 = a0
section(ws, k0, 15, 20, 'KINGDOMS SHOWDOWN · FINAL RANKING (end of week)', NAVY2)
headers(ws, k0 + 1, 15, ['Rank', 'Kingdom', 'King', '', 'Final points', 'Gap to #1'])
for i, (k, tg, nm) in enumerate(KINGDOMS):
    r = k0 + 2 + i
    fl = LBLUE if k == KD else None
    put(ws, r, 15, f'=IF(T{r}="","—",RANK(T{r},$T${k0+2}:$T${k0+1+len(KINGDOMS)}))' if False else f'=IF(S{r}="","—",RANK(S{r},$S${k0+2}:$S${k0+1+len(KINGDOMS)}))', align=CENTER, f=fl, bold=True)
    put(ws, r, 16, f'#{k}', align=CENTER, f=fl, bold=k == KD, color=BLUE if k == KD else TXT)
    put(ws, r, 17, f'[{tg}]{nm}', f=fl); ws.merge_cells(start_row=r, start_column=17, end_row=r, end_column=18)
    put(ws, r, 19, KINGDOM_POINTS.get(k), NUM, f=fl, color=BLUE)
    put(ws, r, 20, f'=IF(S{r}="","—",S{r}-MAX($S${k0+2}:$S${k0+1+len(KINGDOMS)}))', NUM, f=fl)
ws.cell(k0 + 2 + len(KINGDOMS), 15, 'Final points: from the Cross-Kingdom ranking screenshot at the end of the event.').font = F(i=True, sz=8, color=MUTED)
# charts
c0 = aend + 4
ch = BarChart(); ch.type = 'col'; ch.grouping = 'clustered'; ch.title = 'Top 100 points by alliance · per day'
ch.y_axis.title = 'Points'; ch.y_axis.numFmt = '#,##0'; ch.height = 7.5; ch.width = 17
top6 = min(6, len(ALL_TAGS))
if top6:
  data = Reference(ws, min_col=3, max_col=10, min_row=a0 + 2, max_row=a0 + 1 + top6)
  ch.add_data(data, from_rows=True, titles_from_data=True)
  ch.set_categories(Reference(ws, min_col=4, max_col=10, min_row=a0 + 1))
  ws.add_chart(ch, f'B{c0}')
ch2 = BarChart(); ch2.type = 'col'; ch2.title = 'Players over the point limit · per day'; ch2.height = 7.5; ch2.width = 13
ch2.add_data(Reference(ws, min_col=16, max_col=17, min_row=11, max_row=18), titles_from_data=True)
ch2.set_categories(Reference(ws, min_col=2, min_row=12, max_row=18))
ws.add_chart(ch2, f'J{c0}')
# top 10 week
t0 = c0 + 17
section(ws, t0, 2, 6, 'TOP 10 · WEEK (sum of recorded days)')
headers(ws, t0 + 1, 2, ['#', 'Tag', 'Player', 'Week points', 'Days listed'])
section(ws, t0, 8, 12, '[§TAG§] §AN§ · TOP 10 WEEK', GOLD)
headers(ws, t0 + 1, 8, ['Player', 'Week points', 'Days in\nTop 100', 'Best rank', 'Over-limit\ndays'])
for i in range(10):
    r = t0 + 2 + i; pr = 7 + i
    put(ws, r, 2, i + 1, align=CENTER, bold=True)
    put(ws, r, 3, f"='Player Tracker'!C{pr}", align=CENTER)
    put(ws, r, 4, f"='Player Tracker'!D{pr}")
    put(ws, r, 5, f"='Player Tracker'!T{pr}", NUM)
    put(ws, r, 6, f"='Player Tracker'!S{pr}", align=CENTER)
    put(ws, r, 8, f"='§TAG§ Tracker'!D{pr}")
    put(ws, r, 9, f"='§TAG§ Tracker'!T{pr}", NUM)
    put(ws, r, 10, f"='§TAG§ Tracker'!S{pr}", align=CENTER)
    put(ws, r, 11, f"='§TAG§ Tracker'!V{pr}", align=CENTER)
    put(ws, r, 12, f"='§TAG§ Tracker'!W{pr}", align=CENTER)
ws.freeze_panes = 'A4'


# ------------------------------------------------------------------ Trackers
def tracker(name, title, sub, filt, color):
    ws = wb.create_sheet(name); page(ws)
    banner(ws, title, sub, 2, 23)
    widths(ws, {'A': 2, 'B': 5, 'C': 7, 'D': 22, **{L(c): 11 for c in range(5, 12)}, **{L(c): 6.5 for c in range(12, 19)},
                'S': 8, 'T': 13, 'U': 12, 'V': 8, 'W': 9})
    section(ws, 5, 2, 23, sub.upper(), color)
    headers(ws, 6, 2, ['#', 'Tag', 'Player'] + [f'Day {d["n"]}\npoints' for d in DAYS] + [f'D{d["n"]}\nrank' for d in DAYS] +
            ['Days\nlisted', 'Week points', 'Avg / day\nlisted', 'Best\nrank', 'Days over\nlimit'], 30)
    players = {}
    for d in DAYS:
        for rk, tg, nm, p in d['data']:
            if filt(tg):
                key = (tg, nm)
                players[key] = players.get(key, 0) + p
    keys = sorted(players, key=lambda k: -players[k])
    for i, (tg, nm) in enumerate(keys):
        r = 7 + i
        put(ws, r, 2, i + 1, align=CENTER, bold=True)
        put(ws, r, 3, tg, align=CENTER)
        put(ws, r, 4, nm)
        for j, d in enumerate(DAYS):
            q = f"'Day {d['n']}'"
            m = f'--EXACT({q}!$C${R0}:$C${RX},$C{r}),--EXACT({q}!$D${R0}:$D${RX},$D{r})'
            put(ws, r, 5 + j, f'=SUMPRODUCT({m},{q}!$E${R0}:$E${RX})', NUMB)
            put(ws, r, 12 + j, f'=SUMPRODUCT({m},{q}!$B${R0}:$B${RX})', NUMB, align=CENTER)
        put(ws, r, 19, f'=COUNTIF(E{r}:K{r},">0")', align=CENTER)
        put(ws, r, 20, f'=SUM(E{r}:K{r})', NUM, bold=True)
        put(ws, r, 21, f'=IF(S{r}=0,0,T{r}/S{r})', NUM)
        put(ws, r, 22, f'=IFERROR(SMALL(L{r}:R{r},COUNTIF(L{r}:R{r},0)+1),"—")', align=CENTER)
        put(ws, r, 23, '=' + '+'.join(f'({L(5+j)}{r}>Summary!$G${SUMROW[d["n"]]})' for j, d in enumerate(DAYS)), align=CENTER)
    last = 6 + len(keys)
    ws.conditional_formatting.add(f'W7:W{last}', FormulaRule(formula=['W7>0'], fill=fill(LRED), font=Font(color=RED, b=True)))
    ws.conditional_formatting.add(f'B7:D{last}', FormulaRule(formula=['EXACT($C7,"§TAG§")'], fill=fill(LGOLD)))
    ws.conditional_formatting.add(f'T7:T{last}', ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='9DBBF2'))
    ws.auto_filter.ref = f'B6:W{last}'
    ws.freeze_panes = 'E7'
    return ws


tracker('Player Tracker', 'PLAYER TRACKER · KINGDOM #§KD§', 'All players listed in the #§KD§ ranking (Top 100 + extra positions), sorted by week points', lambda t: True, NAVY2)
tracker('§TAG§ Tracker', '[§TAG§] §AN§ TRACKER', '[§TAG§] members listed in the #§KD§ ranking, sorted by week points', lambda t: t == TAG, GOLD)

# Alliance tracker
ws = wb.create_sheet('Alliance Tracker'); page(ws)
banner(ws, 'ALLIANCE TRACKER · KINGDOM #§KD§', 'Top 100 points per alliance and day (case-sensitive tags: ABC ≠ Abc)', 2, 18)
widths(ws, {'A': 2, 'B': 5, 'C': 7, 'D': 20, **{L(c): 13 for c in range(5, 12)}, 'L': 14, 'M': 9, 'N': 12, 'O': 12, 'P': 10, 'Q': 14, 'R': 10})
section(ws, 5, 2, 18, 'ALLIANCES IN THE #§KD§ TOP 100')
headers(ws, 6, 2, ['#', 'Tag', 'Alliance'] + [f'Day {d["n"]}' for d in DAYS] + ['Week points', 'Share', 'Top-100\nappearances', 'Avg points /\nappearance', 'Over-limit\nflags', 'Best player\n(week)', 'Best player\npoints'], 30)
for i, t in enumerate(ALL_TAGS):
    r = 7 + i
    fl = LGOLD if t == TAG else None
    put(ws, r, 2, i + 1, align=CENTER, bold=True, f=fl); put(ws, r, 3, t, align=CENTER, bold=True, f=fl); put(ws, r, 4, ALLIANCES.get(t, '?'), f=fl)
    for j, d in enumerate(DAYS):
        q = f"'Day {d['n']}'"
        put(ws, r, 5 + j, f'=SUMPRODUCT(--EXACT({q}!$C${R0}:$C${R100},$C{r}),{q}!$E${R0}:$E${R100})', NUM, f=fl)
    put(ws, r, 12, f'=SUM(E{r}:K{r})', NUM, bold=True, f=fl)
    put(ws, r, 13, f'=IFERROR(L{r}/SUM($L$7:$L${6+len(ALL_TAGS)}),0)', PCT, f=fl)
    put(ws, r, 14, '=' + '+'.join(f"SUMPRODUCT(--EXACT('Day {d['n']}'!$C${R0}:$C${R100},$C{r}))" for d in DAYS), align=CENTER, f=fl)
    put(ws, r, 15, f'=IF(N{r}=0,0,L{r}/N{r})', NUM, f=fl)
    put(ws, r, 16, '=' + '+'.join(f"SUMPRODUCT(--EXACT('Day {d['n']}'!$C${R0}:$C${R100},$C{r}),--('Day {d['n']}'!$E${R0}:$E${R100}>Summary!$G${SUMROW[d['n']]}))" for d in DAYS), align=CENTER, f=fl)
    pt = "'Player Tracker'"
    put(ws, r, 17, f'=INDEX({pt}!$D$7:$D$600,SUMPRODUCT(MATCH(TRUE,EXACT({pt}!$C$7:$C$600,$C{r}),0)))', f=fl)
    put(ws, r, 18, f'=INDEX({pt}!$T$7:$T$600,SUMPRODUCT(MATCH(TRUE,EXACT({pt}!$C$7:$C$600,$C{r}),0)))', NUM, f=fl)
last = 6 + len(ALL_TAGS)
ws.conditional_formatting.add(f'P7:P{last}', FormulaRule(formula=['P7>0'], fill=fill(LRED), font=Font(color=RED, b=True)))
ws.freeze_panes = 'E7'

# Final results (end of week)
ws = wb.create_sheet('Final Results'); page(ws)
banner(ws, 'FINAL RESULTS · END OF WEEK', 'Cross-Kingdom rankings (Kingdom points + all governors) and the #§KD§ Total ranking — filled with the final screenshots', 2, 14)
widths(ws, {'A': 2, 'B': 7, 'C': 12, 'D': 24, 'E': 16, 'F': 12, 'G': 3, 'H': 7, 'I': 10, 'J': 7, 'K': 24, 'L': 15, 'M': 10, 'N': 3})
section(ws, 5, 2, 6, 'CROSS-KINGDOM · KINGDOM RANKING')
headers(ws, 6, 2, ['Rank', 'Kingdom', 'King', 'Points', 'Share'])
for i, (k, tg, nm) in enumerate(KINGDOMS):
    r = 7 + i; fl = LBLUE if k == KD else None
    put(ws, r, 2, f'=IF(E{r}="","—",RANK(E{r},$E$7:$E${6+len(KINGDOMS)}))', align=CENTER, f=fl, bold=True)
    put(ws, r, 3, f'#{k}', align=CENTER, f=fl, bold=k == KD)
    put(ws, r, 4, f'[{tg}]{nm}', f=fl)
    put(ws, r, 5, f'=IF(Summary!S{a0+2+i}="","",Summary!S{a0+2+i})', NUM, f=fl)
    put(ws, r, 6, f'=IF(E{r}="","—",E{r}/SUM($E$7:$E${6+len(KINGDOMS)}))', PCT, f=fl)
k1 = 6 + len(KINGDOMS)
ws.cell(k1 + 1, 2, 'Gap #§KD§ to #1:').font = F(b=True, sz=9, color=NAVY)
put(ws, k1 + 1, 5, f'=IFERROR(INDEX(E7:E{k1},MATCH("#§KD§",C7:C{k1},0))-MAX(E7:E{k1}),"—")', NUM, bold=True, color=RED)
ws.cell(k1 + 2, 2, WJ.get('kings_note', 'Kings at the end of the event.')).font = F(i=True, sz=8, color=MUTED)
CP = "'Cross-Kingdom Personal'"
section(ws, 5, 8, 13, 'CROSS-KINGDOM · PERSONAL RANKING · TOP 10 + CUT-OFFS')
headers(ws, 6, 8, ['Rank', 'Kingdom', 'Tag', 'Player', 'Points', 'Alliance'])
picks = [i for i, r in enumerate(CROSS_ALL) if r[0] <= 10] + [i for i, r in enumerate(CROSS_ALL) if r[0] > 100]
for j, i in enumerate(picks):
    r = 7 + j; src = 7 + i; k = CROSS_ALL[i][1]; fl = LBLUE if k == KD else None
    for c, col in ((8, 'B'), (9, 'C'), (10, 'D'), (11, 'E'), (12, 'F')):
        put(ws, r, c, f"={CP}!{col}{src}", NUM if c == 12 else None, align=CENTER if c in (8, 9, 10) else None, f=fl, bold=c == 8)
    put(ws, r, 13, f'=IFERROR(VLOOKUP(J{r},Notes_Tags,2,FALSE),"")' if False else ALLIANCES.get(CROSS_ALL[i][2], ''), f=fl)
rr = 7 + len(picks) + 1
section(ws, rr, 8, 13, '#§KD§ GOVERNORS IN THE CROSS-KINGDOM TOP 100', BLUE)
headers(ws, rr + 1, 8, ['Rank', 'Kingdom', 'Tag', 'Player', 'Points', 'Alliance'])
mine = [i for i, r in enumerate(CROSS_ALL) if r[1] == KD and r[0] <= 100]
for j, i in enumerate(mine):
    r = rr + 2 + j; src = 7 + i
    for c, col in ((8, 'B'), (9, 'C'), (10, 'D'), (11, 'E'), (12, 'F')):
        put(ws, r, c, f"={CP}!{col}{src}", NUM if c == 12 else None, align=CENTER if c in (8, 9, 10) else None, f=LBLUE if CROSS_ALL[i][2] != TAG else LGOLD, bold=c == 8)
    put(ws, r, 13, ALLIANCES.get(CROSS_ALL[i][2], ''), f=LBLUE if CROSS_ALL[i][2] != TAG else LGOLD)
ws.cell(rr + 2 + len(mine), 8, f'{len(mine)} #§KD§ governors in the Cross-Kingdom Top 100 ({sum(1 for i in mine if CROSS_ALL[i][2]==TAG)} of them [§TAG§]).').font = F(i=True, sz=8, color=MUTED)
# Total ranking
t0 = max(16, k1 + 4)
section(ws, t0, 2, 6, 'KINGDOM #§KD§ · TOTAL RANKING (Total tab, whole event)')
headers(ws, t0 + 1, 2, ['Rank', 'Tag', 'Player', 'Week points', 'Days over\nlimit'])
PT = "'Player Tracker'"
for j, (rk, tg, nm, p) in enumerate(TOTAL_DATA):
    r = t0 + 2 + j; extra = rk > 100; col = MUTED if extra else TXT
    fl = LGOLD if tg == TAG and not extra else None
    put(ws, r, 2, rk, align=CENTER, bold=rk <= 3, color=col, f={1: 'FFE08A', 2: 'E3E7EE', 3: 'F3C9A8'}.get(rk, fl))
    put(ws, r, 3, tg, align=CENTER, color=col, f=fl)
    put(ws, r, 4, nm, color=col, italic=extra, f=fl)
    put(ws, r, 5, p, NUM, color=col, f=fl)
    put(ws, r, 6, f'=SUMPRODUCT(--EXACT({PT}!$C$7:$C$600,C{r}),--EXACT({PT}!$D$7:$D$600,D{r}),{PT}!$W$7:$W$600)', align=CENTER, color=col, f=fl)
tl = t0 + 1 + len(TOTAL_DATA)
ws.conditional_formatting.add(f'F{t0+2}:F{tl}', FormulaRule(formula=[f'F{t0+2}>0'], fill=fill(LRED), font=Font(color=RED, b=True)))
ws.cell(tl + 1, 2, 'Days over limit = days in the daily #§KD§ Top 100 above that day\'s real cap (Player Tracker).').font = F(i=True, sz=8, color=MUTED)
ws.freeze_panes = 'A7'

# Cross-Kingdom Personal
ws = wb.create_sheet('Cross-Kingdom Personal'); page(ws)
banner(ws, 'CROSS-KINGDOM · PERSONAL RANKING', f'All governors of the {NK} kingdoms · Top 100 + cut-off positions (150, 300, 500, 1000, 2000) · end of the event', 2, 17)
widths(ws, {'A': 2, 'B': 7, 'C': 10, 'D': 7, 'E': 30, 'F': 14, 'G': 13, 'H': 3, 'I': 10, 'J': 9, 'K': 15, 'L': 10, 'M': 10, 'N': 3, 'O': 7, 'P': 18, 'Q': 9, 'R': 15})
section(ws, 5, 2, 7, 'GOVERNORS · TOP 100 + CUT-OFFS')
headers(ws, 6, 2, ['Rank', 'Kingdom', 'Tag', 'Player', 'Points', 'Gap to #1'])
for j, (rk, k, tg, nm, p) in enumerate(CROSS_ALL):
    r = 7 + j; extra = rk > 100
    fl = (LGOLD if tg == TAG else LBLUE) if k == KD else None
    put(ws, r, 2, rk, align=CENTER, bold=rk <= 3, f={1: 'FFE08A', 2: 'E3E7EE', 3: 'F3C9A8'}.get(rk, fl), color=MUTED if extra else TXT)
    put(ws, r, 3, f'#{k}', align=CENTER, f=fl, bold=k == KD, color=BLUE if k == KD else TXT)
    put(ws, r, 4, tg, align=CENTER, f=fl)
    put(ws, r, 5, nm, f=fl, italic=extra)
    put(ws, r, 6, p, NUM, f=fl)
    put(ws, r, 7, f'=F{r}-$F$7', NUM, f=fl)
last = 6 + len(CROSS_ALL); l100 = 106
section(ws, 5, 9, 13, 'TOP 100 BY KINGDOM', NAVY)
headers(ws, 6, 9, ['Kingdom', 'Governors', 'Points', 'Share', 'Best\nrank'])
KS = sorted(KINGDOMS, key=lambda x: -KINGDOM_POINTS.get(x[0], 0))
for j, (k, tg, nm) in enumerate(KS):
    r = 7 + j; fl = LBLUE if k == KD else None
    put(ws, r, 9, f'#{k}', align=CENTER, bold=True, f=fl, color=BLUE if k == KD else TXT)
    put(ws, r, 10, f'=COUNTIF($C$7:$C${l100},I{r})', align=CENTER, f=fl)
    put(ws, r, 11, f'=SUMIF($C$7:$C${l100},I{r},$F$7:$F${l100})', NUM, f=fl)
    put(ws, r, 12, f'=IFERROR(K{r}/SUM($F$7:$F${l100}),"—")', PCT, f=fl)
    put(ws, r, 13, f'=IFERROR(INDEX($B$7:$B${l100},MATCH(I{r},$C$7:$C${l100},0)),"—")', align=CENTER, f=fl)
r = 7 + len(KS)
put(ws, r, 9, 'TOTAL', bold=True, f=HEAD); put(ws, r, 10, f'=SUM(J7:J{r-1})', bold=True, f=HEAD, align=CENTER)
put(ws, r, 11, f'=SUM(K7:K{r-1})', NUM, bold=True, f=HEAD); put(ws, r, 12, f'=SUM(L7:L{r-1})', PCT, bold=True, f=HEAD); put(ws, r, 13, '', f=HEAD)
section(ws, 5, 15, 18, '#§KD§ IN THE TOP 100 BY ALLIANCE', BLUE)
headers(ws, 6, 15, ['Tag', 'Alliance', 'Governors', 'Points'])
tags = []
for rk, k, tg, nm, p in CROSS_ALL:
    if k == KD and rk <= 100 and tg not in tags: tags.append(tg)
for j, tg in enumerate(tags):
    r = 7 + j; fl = LGOLD if tg == TAG else None
    put(ws, r, 15, tg, align=CENTER, bold=True, f=fl); put(ws, r, 16, ALLIANCES.get(tg, '?'), f=fl)
    put(ws, r, 17, f'=SUMPRODUCT(--($C$7:$C${l100}="#§KD§"),--EXACT($D$7:$D${l100},O{r}))', align=CENTER, f=fl)
    put(ws, r, 18, f'=SUMPRODUCT(--($C$7:$C${l100}="#§KD§"),--EXACT($D$7:$D${l100},O{r}),$F$7:$F${l100})', NUM, f=fl)
ws.cell(8 + len(tags), 15, WJ.get('cross_note', '')).font = F(i=True, sz=8, color=MUTED)
ws.freeze_panes = 'A7'

# ------------------------------------------------------------------ daily points & rewards (inside each Day sheet, columns AG:AK)
# All of it comes from week.json, as the user sent it from the game (Tips, targets and Rewards screens of each stage):
# the actions, points, targets and rewards change with the age of the server, so nothing is fixed here.
MEDAL_F = {1: 'FFE08A', 2: 'E3E7EE', 3: 'F3C9A8'}
B0 = 33   # column AG
def pending(ws, r, text):
    ws.merge_cells(start_row=r, start_column=B0, end_row=r + 1, end_column=B0 + 4)
    c = ws.cell(r, B0, text); c.font = F(i=True, sz=9, color=MUTED); c.fill = fill(GREY); c.alignment = CENTER
for d in DAYS:
    n = d['n']; ws = wb[f'Day {n}']; sr = SUMROW[n]
    widths(ws, {'AF': 3, 'AG': 46, 'AH': 20, 'AI': 18, 'AJ': 18, 'AK': 16})
    for rr in (1, 2, 3):
        for c in range(31, 38):
            ws.cell(rr, c).fill = fill(NAVY if rr < 3 else GOLD)
    r = 14
    section(ws, r, B0, B0 + 4, f'POINTS PER ACTION · STAGE {d["roman"]} · {d["stage"]}')
    headers(ws, r + 1, B0, ['Action', 'Points', 'Points per\n1h speedup', 'Speedup hours\nto real cap', ''])
    ms = d['missions']
    if ms:
        for i, m in enumerate(ms):
            a, p, sp = (list(m) + [False])[:3]
            rr = r + 2 + i
            put(ws, rr, B0, a); put(ws, rr, B0 + 1, p, NUM, bold=True, color=BLUE)
            put(ws, rr, B0 + 2, f'={L(B0+1)}{rr}*60' if sp else '—', NUM if sp else None, align=None if sp else CENTER)
            put(ws, rr, B0 + 3, f'=IF(Summary!G{sr}="","—",Summary!G{sr}/{L(B0+2)}{rr})' if sp else '—', '#,##0.0" h"' if sp else None, align=None if sp else CENTER)
        r = r + 2 + len(ms)
        note = (d['mission_note'] or f'Actions seen in the in-game Tips of Stage {d["roman"]}.') + ' Speedup rows: points per 1 minute.'
        c = ws.cell(r, B0, note); c.font = F(i=True, sz=8, color=MUTED); c.alignment = Alignment(wrap_text=True, vertical='top')
        ws.merge_cells(start_row=r, start_column=B0, end_row=r, end_column=B0 + 4); ws.row_dimensions[r].height = 24
        r += 2
    else:
        pending(ws, r + 2, 'Pending — Tips screen of this stage (missions/points) not received yet.'); r += 5
    section(ws, r, B0, B0 + 4, 'DAILY POINT TARGETS · personal rewards of the day', GOLD)
    headers(ws, r + 1, B0, ['Target', 'Item 1', 'Item 2', 'Item 3', 'Item 4'])
    tg = d['targets']
    if tg:
        for i, row in enumerate(tg):
            rr = r + 2 + i
            put(ws, rr, B0, row[0], '#,##0" pts"', bold=True, align=CENTER, f=LGOLD if i == len(tg) - 1 else None)
            for j, v in enumerate(row[1:5]): put(ws, rr, B0 + 1 + j, v, align=CENTER)
        r = r + 2 + len(tg)
    else:
        rr = r + 2
        put(ws, rr, B0, f'=IF(Summary!E{sr}="","threshold pending",Summary!E{sr})', '#,##0" pts"', bold=True, align=CENTER, f=LGOLD)
        ws.merge_cells(start_row=rr, start_column=B0 + 1, end_row=rr, end_column=B0 + 4)
        put(ws, rr, B0 + 1, 'Last target = reward threshold. Targets of the day pending (screenshot).', italic=True, color=MUTED, align=CENTER)
        r = r + 3
    ws.cell(r, B0, f'Last target = reward threshold (real cap = {d["mult"]}×).').font = F(i=True, sz=8, color=MUTED)
    r += 2
    rw = d['rank_rewards']
    section(ws, r, B0, B0 + 4, f'STAGE {d["roman"]} RANKING REWARDS' + (f' · {rw["title"]}' if rw and rw.get('title') else ''))
    if rw:
        headers(ws, r + 1, B0, (['Rank'] + list(rw['columns']) + ['', '', '', ''])[:5])
        for i, row in enumerate(rw['rows']):
            rr = r + 2 + i
            put(ws, rr, B0, row[0], bold=True, align=CENTER, f=MEDAL_F.get(i + 1))
            for j, v in enumerate(row[1:5]):
                put(ws, rr, B0 + 1 + j, v if v not in (None, '') else '—', NUM if isinstance(v, (int, float)) else None, align=CENTER)
    else:
        pending(ws, r + 1, 'Pending — Rewards screen of this stage not received yet.')

ws = wb.create_sheet('Week Rewards & Info'); page(ws)
banner(ws, 'WEEK REWARDS & INFO', WJ.get('week_rewards_subtitle', 'Whole-event rewards, as shown in the in-game screens'), 2, 7)
widths(ws, {'A': 2, 'B': 22, 'C': 19, 'D': 19, 'E': 19, 'F': 19, 'G': 19})
def rtable(r, title, cols, rows, color=NAVY2, note=None):
    section(ws, r, 2, 1 + len(cols) + 1, title, color)
    headers(ws, r + 1, 2, ['Tier'] + list(cols), 30)
    for i, row in enumerate(rows):
        rr = r + 2 + i
        put(ws, rr, 2, row[0], align=CENTER, bold=True, f=MEDAL_F.get(int(row[0])) if str(row[0]).isdigit() else None)
        for j, v in enumerate(row[1:]):
            put(ws, rr, 3 + j, v if v not in (None, '') else '—', NUM if isinstance(v, (int, float)) else None, align=CENTER)
    end = r + 2 + len(rows)
    if note:
        ws.cell(end, 2, note).font = F(i=True, sz=8, color=MUTED); end += 1
    return end + 1
def infobox(r, title, lines, color=NAVY2, bg=None):
    section(ws, r, 2, 7, title, color)
    for i, t in enumerate(lines):
        rr = r + 1 + i
        ws.merge_cells(start_row=rr, start_column=2, end_row=rr, end_column=7)
        c = ws.cell(rr, 2, t); c.font = F(sz=9, color=TXT); c.alignment = Alignment(wrap_text=True, vertical='center')
        if bg:
            for cc in range(2, 8): ws.cell(rr, cc).fill = fill(bg)
        ws.row_dimensions[rr].height = 16
    return r + 2 + len(lines)
r = 5
COLS = {'gold': GOLD, 'blue': BLUE, 'navy': NAVY}
for t in WJ.get('week_rewards', []):
    r = rtable(r, t['title'], t['columns'], t['rows'], COLS.get(t.get('color'), NAVY2), t.get('note'))
for b in WJ.get('info', []):
    r = infobox(r, b['title'], b['lines'], COLS.get(b.get('color'), NAVY2), LGOLD if b.get('color') == 'gold' else None)
if r == 5:
    infobox(r, 'PENDING', ['Week rewards not received yet: send the Rewards screens of the event (Total ranking, Cross-Kingdom personal and kingdom rankings, milestones).'])
ws.freeze_panes = 'A4'

# Notes
ws = wb.create_sheet('Notes & Sources'); ws.sheet_view.showGridLines = False
banner(ws, 'NOTES & SOURCES', 'How this workbook is built', 2, 4)
widths(ws, {'A': 2, 'B': 28, 'C': 110, 'D': 2})
notes = [
    ('Event', f'Kingshot "Strongest Governor" — 7 stages (I–VII), one per day, {WEEK["dates"]}. {NK} Kingdoms Showdown: ' + ', '.join(f'#{k}' for k, _, _ in KINGDOMS) + '.'),
    ('Kings', 'End of the event: ' + ' · '.join(f'#{k} [{t}]{n}' for k, t, n in KINGDOMS) + '. ' + WJ.get('kings_note', '')),
    ('Daily source', 'Kingdom Personal Ranking → Stage tab, final ranking of each stage (screenshots taken the next morning): Top 100 + extra positions (e.g. #200).'),
    ('Point limit', f'Real cap = {MULT}× the personal-reward threshold (last daily target). "Within" ≤ cap, "Over limit" above it, even by 1 point. Thresholds: ' + ' · '.join(f'Day {i+1} ' + (f'{t:,}' if t else 'pending') for i, t in enumerate(THR)) + '.'),
    ('Tags', 'Case-sensitive (EXACT): [ABC] is not [Abc]. Each day counts the tag shown that day.' + (' ' + WJ['tags_note'] if WJ.get('tags_note') else '')),
    ('Names', 'In-game names kept as shown (incl. decorated / CJK); player names unified with the Player Names list when there is one.' + (f' The user\'s account is shown as "{OWN}".' if OWN else '')),
    ('Ties', 'Equal points keep the game\'s order.'),
    ('Rewards & missions', 'Points per action, daily point targets and stage ranking rewards on each Day sheet (columns AG:AK); whole-week rewards on "Week Rewards & Info". Copied from the in-game screens of this server (they change with the server age).'),
    ('Formulas', 'All totals, shares, cut-offs, limit checks, trackers and the Summary are formulas over the Day sheets.'),
    ('Made with', 'kingshot-reports · https://github.com/andresito-it/kingshot-reports (fan-made, not affiliated with the game).'),
]
for i, (k, v) in enumerate(notes):
    r = 5 + i
    a = ws.cell(r, 2, k); a.font = F(b=True, sz=9, color=NAVY); a.alignment = Alignment(vertical='top')
    b = ws.cell(r, 3, v); b.font = F(sz=9, color=TXT); b.alignment = Alignment(wrap_text=True, vertical='top')
    ws.row_dimensions[r].height = 15 * max(1, len(v) // 120 + 1)

# ------------------------------------------------------------------ Over the Cap (kingdom-wide compliance: who passed the real cap, by alliance)
if CAP:
    ws = wb.create_sheet('Over the Cap'); page(ws)
    banner(ws, 'OVER THE CAP · KINGDOM-WIDE COMPLIANCE', f'Every governor of the daily Top 100 above the real cap (threshold × {MULT}), by alliance and by day · values', 2, 13)
    widths(ws, {'A': 2, 'B': 8, 'C': 22, 'D': 11, 'E': 11, 'F': 14, **{L(c): 7 for c in range(7, 14)}, 'N': 3})
    OV = []   # (day, rank, tag, name, points, cap, excess)
    for d in DAYS:
        if not d['thr']: continue
        cap = d['thr'] * d['mult']
        for rk, tg, nm, p in d['data']:
            if rk <= 100 and p > cap: OV.append((d['n'], rk, tg, nm, p, cap, p - cap))
    def tagfill(t): return LGOLD if t == TAG else None
    # 1 · by alliance
    section(ws, 5, 2, 13, 'BY ALLIANCE · WEEK (who passed the cap, how often and by how much)')
    headers(ws, 6, 2, ['Tag', 'Alliance', 'Players\nover', 'Times\nover', 'Total\nexcess'] + [f'D{d["n"]}' for d in DAYS], 30)
    tags = sorted({o[2] for o in OV}, key=lambda t: (-sum(1 for o in OV if o[2] == t), t))
    for i, t in enumerate(tags):
        r = 7 + i; f_ = tagfill(t); mine = [o for o in OV if o[2] == t]
        put(ws, r, 2, t, align=CENTER, bold=True, f=f_); put(ws, r, 3, ALLIANCES.get(t, '?'), f=f_)
        put(ws, r, 4, len({o[3] for o in mine}), align=CENTER, f=f_); put(ws, r, 5, len(mine), align=CENTER, bold=True, color=RED, f=f_)
        put(ws, r, 6, sum(o[6] for o in mine), NUM, f=f_)
        for j, d in enumerate(DAYS):
            put(ws, r, 7 + j, sum(1 for o in mine if o[0] == d['n']) or '', align=CENTER, f=f_)
    r = 7 + len(tags)
    put(ws, r, 2, 'TOTAL', bold=True, f=HEAD); put(ws, r, 3, '', f=HEAD)
    put(ws, r, 4, len({(o[2], o[3]) for o in OV}), align=CENTER, bold=True, f=HEAD); put(ws, r, 5, len(OV), align=CENTER, bold=True, f=HEAD)
    put(ws, r, 6, sum(o[6] for o in OV), NUM, bold=True, f=HEAD)
    for j, d in enumerate(DAYS): put(ws, r, 7 + j, sum(1 for o in OV if o[0] == d['n']) or '', align=CENTER, bold=True, f=HEAD)
    # 2 · repeat offenders
    r0 = r + 3
    section(ws, r0, 2, 13, 'PLAYERS OVER THE CAP · most days first')
    headers(ws, r0 + 1, 2, ['Tag', 'Player', 'Days\nover', 'Total\nexcess', 'Worst day\n(excess)'] + [f'D{d["n"]}' for d in DAYS], 30)
    pl = {}
    for o in OV: pl.setdefault((o[2], o[3]), []).append(o)
    keys = sorted(pl, key=lambda k: (-len(pl[k]), -sum(o[6] for o in pl[k])))
    for i, k in enumerate(keys):
        r = r0 + 2 + i; f_ = tagfill(k[0]); os_ = pl[k]; w = max(os_, key=lambda o: o[6])
        put(ws, r, 2, k[0], align=CENTER, f=f_); put(ws, r, 3, k[1], f=f_)
        put(ws, r, 4, len(os_), align=CENTER, bold=True, color=RED if len(os_) > 1 else TXT, f=f_)
        put(ws, r, 5, sum(o[6] for o in os_), NUM, f=f_); put(ws, r, 6, f'Day {w[0]} (+{w[6]:,})', align=CENTER, f=f_)
        for j, d in enumerate(DAYS):
            put(ws, r, 7 + j, '●' if any(o[0] == d['n'] for o in os_) else '', align=CENTER, color=RED, f=f_)
    # 3 · day by day
    r1 = r0 + 3 + len(keys) + 1
    section(ws, r1, 2, 8, 'DAY BY DAY · every governor over the cap')
    headers(ws, r1 + 1, 2, ['Day', 'Player', 'Tag', 'Rank', 'Points', 'Real cap', 'Excess'])
    for i, o in enumerate(sorted(OV, key=lambda o: (o[0], o[2] != TAG, o[2], o[1]))):
        r = r1 + 2 + i; f_ = tagfill(o[2])
        put(ws, r, 2, f'Day {o[0]}', align=CENTER, f=f_); put(ws, r, 3, o[3], f=f_); put(ws, r, 4, o[2], align=CENTER, f=f_)
        put(ws, r, 5, o[1], align=CENTER, f=f_); put(ws, r, 6, o[4], NUM, f=f_); put(ws, r, 7, o[5], NUM, f=f_); put(ws, r, 8, o[6], NUM, bold=True, color=RED, f=f_)
    if not OV:
        put(ws, 7, 2, 'Nobody passed the cap this week.', italic=True, color=MUTED)
    ws.cell(r1 + 3 + len(OV), 2, 'Your alliance in gold. Only the daily Top 100 is checked (extra positions such as #200 are below every cap).').font = F(i=True, sz=8, color=MUTED)
    ws.freeze_panes = 'A5'

# ------------------------------------------------------------------ fill in the alliance tokens (§TAG§ ...) everywhere
TOK = {'§TAG§': TAG, '§SIS§': SIS, '§SISN§': SISN.upper(), '§AN§': AN, '§KD§': str(KD)}
def sub(s):
    for k, v in TOK.items(): s = s.replace(k, v)
    return s
for ws in wb.worksheets:
    if '§' in ws.title: ws.title = sub(ws.title)
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and '§' in c.value: c.value = sub(c.value)
    for cf in ws.conditional_formatting:
        for rule in cf.rules:
            rule.formula = [sub(f) for f in (rule.formula or [])]
# ------------------------------------------------------------------ kingdoms without a cap rule: hide every cap column / card
if not CAP:
    def clear(ws, r, c, w=1, h=3):
        for rr in range(r, r + h):
            for cc in range(c, c + w):
                cell = ws.cell(rr, cc)
                if type(cell).__name__ == 'Cell': cell.value = None
                cell.fill = PatternFill()
    HIDE = {'Summary': ['F', 'G', 'P', 'Q'], 'Player Tracker': ['W'], f'{TAG} Tracker': ['W'], 'Alliance Tracker': ['P'], 'Final Results': ['F']}
    for ws in wb.worksheets:
        cols = HIDE.get(ws.title, ['I', 'J', 'K', 'V', 'AC', 'AD'] if ws.title.startswith('Day ') else [])
        for col in cols: ws.column_dimensions[col].hidden = True
        if ws.title.startswith('Day '):
            ws.cell(9, 2).value = 'DAILY PERSONAL-REWARD THRESHOLD (last daily target)'
            clear(ws, 10, 6, 1, 2); clear(ws, 10, 9, 1, 1); clear(ws, 10, 13, 1, 2)
            ws.cell(11, 9).number_format = ';;;'   # the cap cell stays (formulas use it), shown empty
            clear(ws, 5, 17, 3)
            ws.column_dimensions['AJ'].hidden = True       # speedup hours to the cap
            for r in range(14, 140):
                if ws.cell(r, 33).value and 'real cap' in str(ws.cell(r, 33).value): ws.cell(r, 33).value = 'Last target = reward threshold.'
                v = str(ws.cell(r, 19).value or '')
                if v.startswith('=IF(Q') or v == 'Limit status':      # sister-alliance table: % of cap and status
                    for c in (18, 19):
                        if type(ws.cell(r, c)).__name__ == 'Cell': ws.cell(r, c).value = None
        if ws.title == 'Summary':
            clear(ws, 5, 11, 3); clear(ws, 5, 14, 3); clear(ws, 5, 17, 2)
            ws.cell(20, 2).value = 'Blue = manual inputs (thresholds come from the game each day).'
            ws.cell(2, 2).value = ws.cell(2, 2).value.replace('  ·  Item-saving rule for KVK', '')
            ws._charts = [ch for ch in ws._charts if 'limit' not in str(ch.title.tx.rich.p[0].r[0].t if ch.title and ch.title.tx and ch.title.tx.rich else '')][:1]
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith(('Point limit', 'Days over limit')) and ws.title == 'Notes & Sources': pass
    nr = wb['Notes & Sources']
    for r in range(5, 20):
        if nr.cell(r, 2).value == 'Point limit':
            nr.cell(r, 2).value = 'Thresholds'; nr.cell(r, 3).value = 'No point cap rule in this kingdom. Thresholds: ' + ' · '.join(f'Day {i+1} ' + (f'{t:,}' if t else 'pending') for i, t in enumerate(THR)) + '.'
    fr = wb['Final Results']
    for r in range(1, fr.max_row + 1):
        if str(fr.cell(r, 2).value or '').startswith('Days over limit'): fr.cell(r, 2).value = None
TR = f'{TAG} Tracker'
_order = ['Summary'] + [f'Day {d["n"]}' for d in DAYS] + ['Final Results', 'Cross-Kingdom Personal', 'Player Tracker', TR, 'Alliance Tracker', 'Week Rewards & Info', 'Notes & Sources']
if CAP: _order.insert(_order.index('Final Results'), 'Over the Cap')
wb._sheets = [wb[x] for x in _order]
wb.active = 0
CREDIT = 'kingshot-reports by andresito-it'
wb.properties.creator = CREDIT; wb.properties.lastModifiedBy = CREDIT
wb.properties.title = WEEK['title']
wb.properties.description = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
wb.properties.keywords = 'kingshot-reports, andresito-it, Strongest Governor'
wb.save(OUT)
print('saved', OUT)
