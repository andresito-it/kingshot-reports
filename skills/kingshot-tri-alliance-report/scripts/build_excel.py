"""Tri-Alliance Clash Excel of one battle day (one or two legions), built from history/battle_YYYY-MM-DD.json files.

usage:  python3 build_excel.py kit/history/battle_2026-11-28.json "Tri-Alliance_Clash_Battle_Report_November_28_2026.xlsx" \\
               --config kit/config/alliance.json --names kit/config/names.json [--no-names-sheet]
then:   python3 recalc.py --font Arial "<file>.xlsx"

Every other battle_*.json in the same folder with an EARLIER date is the history: the previous battle of each legion
is compared player by player and the Participation sheet has one column per battle and legion. Nothing is copied from
old Excels: to fix something, correct the battle file and build again.

battle file (full example: ../data/battle.example.json):
{"date": "2026-11-28",
 "legions": {"1": {
   "mail_time": "2026-11-28 16:00:01",
   "alliances": [                                     rows in the game's order. If a rival has your same tag, even with other
                                                      capitals, write the rival's as "ABC (2)" here and in "squad"
     {"kingdom": 1234, "tag": "ABC", "name": "Example", "members": 28, "points": 512340, "rate": 7800,
      "buildings": {"temple": [0, 0], "garrisons": [1, 1800], "hq": [1, 1800], "ruins": [12, 3420], "pillars": [13, 780]}}, ...],
                                                      buildings: [occupied, points per minute]; "rate" = the total the game shows
   "stats": [["Total Energy Used", 51.6, "In-game name", 3.4], ...],     metric, alliance total, MVP, MVP value (Energy in M)
   "squad": [["ABC", "In-game name", kills, deaths, assists, merit], ...],   every card of Merit Squad, in rank order
   "signups": [["R4", "In-game name", 537821243, "Join"], ...],          Join / Substitute only
   "note": "optional line shown in the Merit sheet"}, "2": {...}}}
An old battle without all the data can be just {"date": ..., "legions": {"1": {"scores": {"Player": points}}}}.

The script stops if the building rates do not add up, merit is not in order, a player appears twice or a tag is unknown.
"""
import argparse, glob, json, os
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as CL

ap = argparse.ArgumentParser()
ap.add_argument('battle'); ap.add_argument('out'); ap.add_argument('--config', required=True); ap.add_argument('--names')
ap.add_argument('--no-names-sheet', action='store_true'); ARG = ap.parse_args()
CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
NAVY = '1F3864'
F_HDR = PatternFill('solid', fgColor=NAVY)
F_BAND = PatternFill('solid', fgColor='E7E6E6')
F_OUR = PatternFill('solid', fgColor='E8A33D')
F_HL = PatternFill('solid', fgColor='FBE3B5')
thin = Side(style='thin', color='BFBFBF')
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
BLUE = '0000FF'
NUM = '#,##0'
PCT = '0.0%'

def fnt(**k):
    k.setdefault('name', 'Arial'); k.setdefault('size', 10)
    return Font(**k)

def title(ws, t, sub):
    ws['A1'] = t; ws['A1'].font = fnt(size=14, bold=True, color=NAVY)
    ws['A2'] = sub; ws['A2'].font = fnt(italic=True, color='595959')

def band(ws, r, text, ncol=10):
    for c in range(1, ncol + 1):
        ws.cell(r, c).fill = F_BAND
    ws.cell(r, 1, text).font = fnt(bold=True, color=NAVY, size=11)

def hdr(ws, r, c0, labels):
    for i, l in enumerate(labels):
        if l is None: continue
        c = ws.cell(r, c0 + i, l)
        c.fill = F_HDR; c.font = fnt(bold=True, color='FFFFFF')
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        c.border = BOX

def put(ws, r, c, v, fmt=None, inp=False, bold=False, fill=None, align=None):
    cell = ws.cell(r, c, v)
    if inp and isinstance(v, str): cell.data_type = 's'            # a name can start with '='
    cell.font = fnt(color=BLUE if inp else '000000', bold=bold)
    cell.border = BOX
    if fmt: cell.number_format = fmt
    if fill: cell.fill = fill
    if align: cell.alignment = Alignment(horizontal=align)
    return cell

def lk(ref, name):
    """Cell reference for MATCH / COUNTIF: a name with ~ * ? must be escaped or Excel reads it as a wildcard."""
    return f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE({ref},"~","~~"),"*","~*"),"?","~?")' if set(str(name)) & set('~*?') else ref

def widths(ws, d):
    for k, v in d.items(): ws.column_dimensions[k].width = v

def bar(ws, anchor, ttl, cats, vals, horiz=False, h=7.5, w=15):
    ch = BarChart(); ch.type = 'bar' if horiz else 'col'
    ch.title = ttl; ch.style = 10; ch.legend = None
    ch.add_data(vals, titles_from_data=False); ch.set_categories(cats)
    ch.height = h; ch.width = w; ch.y_axis.scaling.min = 0
    ch.series[0].graphicalProperties.solidFill = NAVY
    if horiz: ch.y_axis.majorGridlines = None; ch.x_axis.scaling.orientation = 'maxMin'
    ws.add_chart(ch, anchor)

MEDAL = {1: '🥇 1', 2: '🥈 2', 3: '🥉 3'}

# ---------------------------------------------------------------- data
CFG = json.load(open(ARG.config, encoding='utf-8'))['alliance']
HAB = json.load(open(ARG.names, encoding='utf-8')).get('players', {}) if ARG.names else {}
def hab(n): return HAB.get(n, n)
OWN, OWNK = CFG['tag'], f"#{CFG['kingdom']}"
OWNT = f'[{OWN}]'; OWNF = f"{OWNT}{CFG['name']}"
B5K = ['temple', 'garrisons', 'hq', 'ruins', 'pillars']
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def stop(m): raise SystemExit('STOP: ' + m)
def load(path):
    b = json.load(open(path, encoding='utf-8')); b['d'] = date.fromisoformat(b['date']); return b
BAT = load(ARG.battle); D0 = BAT['d']
PAST = sorted((x for x in map(load, glob.glob(os.path.join(os.path.dirname(os.path.abspath(ARG.battle)), 'battle_*.json'))) if x['d'] < D0), key=lambda x: x['d'])
def short(d): return f'{d.day} {MON[d.month - 1]}' + ('' if d.year == D0.year else f' {d.year}')
CUR = short(D0); DATE = f'{D0:%A}, {D0:%B} {D0.day}, {D0.year}'
LEGS = sorted(BAT['legions'])                          # '1' and/or '2'
def scores(g):                                         # Player -> points of your alliance in one legion
    if 'scores' in g: return {hab(k): v for k, v in g['scores'].items()}
    r = {}
    for t, n, *_k, m in g['squad']:
        if t == OWN:
            if hab(n) in r: stop(f'{hab(n)} appears twice in one legion (two in-game names of the same Player?)')
            r[hab(n)] = m
    return r
SQ, SIGN, LEG = {}, {}, {}
for k in LEGS:
    g = BAT['legions'][k]; L = 'L' + k; tags = [a['tag'] for a in g['alliances']]; own = OWN
    if len({t.lower() for t in tags}) != len(tags): stop(f'Legion {k}: two alliances with the same tag; write the rival one as "{OWN} (2)" in "alliances" and "squad"')
    if len(tags) != 3 or own not in tags: stop(f'Legion {k}: 3 alliances needed, one of them [{own}]')
    for a in g['alliances']:
        t = sum(a['buildings'][b][1] for b in B5K)
        if a.get('rate') is not None and t != a['rate']: stop(f"Legion {k} [{a['tag']}]: the buildings add up to {t}/min but the game shows {a['rate']}/min")
    m = [x[5] for x in g['squad']]
    if m != sorted(m, reverse=True): stop(f'Legion {k}: merit is not in descending order (misread number?)')
    for x in g['squad']:
        if x[0] not in tags: stop(f'Legion {k}: tag [{x[0]}] of {x[1]} is not one of the three alliances')
    for a in g['alliances']:
        n = sum(x[0] == a['tag'] for x in g['squad'])
        if n != a['members']: print(f"! Legion {k} [{a['tag']}]: {n} players in Merit Squad, {a['members']} members in Point Details (a card missing, or a player shown without tag?)")
    scores(g)
    SQ[L] = [[i + 1, *x] for i, x in enumerate(g['squad'])]
    SIGN[L] = sorted((tuple(x) for x in g.get('signups', [])), key=lambda x: (x[0], x[2]), reverse=True)
    LEG[L] = dict(n=int(k), own=own, mail=g.get('mail_time', '—'), note=g.get('note'), ours=tags.index(own),
        rows=[(f"#{str(a['kingdom']).lstrip('#')}", f"[{a['tag'].removesuffix(' (2)')}]{a['name']}", a['tag'], a['members'], a['points']) for a in g['alliances']],
        occ=[[a['buildings'][b][0] for b in B5K] for a in g['alliances']], ppm=[[a['buildings'][b][1] for b in B5K] for a in g['alliances']],
        stats=[(q, t, hab(n) if n else '—', v, n or '—') for q, t, n, v in g['stats']])
def last(k): return next((b for b in reversed(PAST) if k in b['legions']), None)      # previous battle of the same legion
def summary(b, k):
    g = b['legions'][k]; sc = scores(g); r = dict(name=short(b['d']), list=sorted(sc.items(), key=lambda x: -x[1]), players=len(sc), avg=sum(sc.values()) / max(1, len(sc)))
    if 'alliances' in g:
        a = next(x for x in g['alliances'] if x['tag'] == OWN); p = sorted((x['points'] for x in g['alliances']), reverse=True); su = {hab(x[1]) for x in g.get('signups', [])}
        r.update(place=p.index(a['points']) + 1, total=a['points'], lead=a['points'] - (p[1] if a['points'] == p[0] else p[0]), reg=len(su), noshow=len(su - set(sc)),
                 occ=[a['buildings'][x][0] for x in B5K], stats={x[0]: x[1] for x in g['stats']})
    return r
for k in LEGS:
    b = last(k); LEG['L' + k]['prev'] = summary(b, k) if b else None

# ---------------------------------------------------------------- history columns: every past battle and legion
PCOLS, HIST = [], {}
for b in PAST:
    for k in sorted(b['legions']):
        for n, v in scores(b['legions'][k]).items(): HIST.setdefault(n, {})[len(PCOLS)] = v
        PCOLS.append(f"{short(b['d'])} (L{k})")
NP = len(PCOLS)

wb = Workbook(); wb.remove(wb.active)
INFO = {}

for L in LEG:
    D = LEG[L]; n = D['n']; sq = SQ[L]
    ourtag = D['own']; PRV = D['prev']; PREV = PRV['name'] if PRV else 'previous'
    al = [x for x in sq if x[1] == ourtag]  # alliance list
    # ------------------------------------------------ Merit sheet
    ws = wb.create_sheet(f'{L} Merit')
    title(ws, f'🎖️ Personal Merit Ranking — Legion {n} (all alliances)',
          f'{DATE} · Squad = all 3 alliances of the legion; Alliance = {OWNF} only. Merit = Personal Point Ranking points.')
    if D['note']:
        ws['A3'] = D['note']; ws['A3'].font = fnt(italic=True, color='595959')
    band(ws, 4, 'Alliance Weight in Merit')
    hdr(ws, 5, 1, ['Tag', 'Alliance', None, 'Players', 'Total Merit', '% of total', 'Avg / player', 'Best player', 'Kills', 'Deaths'])
    ws['C5'].fill = F_HDR; ws.merge_cells('B5:C5')
    s0, s1 = 13, 13 + len(sq) - 1
    rng = lambda c: f'${c}${s0}:${c}${s1}'
    for i, row in enumerate(D['rows']):
        r = 6 + i; tag = row[2]
        fill = F_OUR if tag == ourtag else None
        put(ws, r, 1, tag, fill=fill, inp=True, align='center'); put(ws, r, 2, row[1], fill=fill, inp=True); put(ws, r, 3, None, fill=fill); ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        put(ws, r, 4, f'=COUNTIF({rng("B")},A{r})', fill=fill)
        put(ws, r, 5, f'=SUMIF({rng("B")},A{r},{rng("H")})', NUM, fill=fill)
        put(ws, r, 6, f'=E{r}/$E$9', PCT, fill=fill)
        put(ws, r, 7, f'=E{r}/D{r}', NUM, fill=fill)
        put(ws, r, 8, f'=_xlfn.MAXIFS({rng("H")},{rng("B")},A{r})', NUM, fill=fill)
        put(ws, r, 9, f'=SUMIF({rng("B")},A{r},{rng("E")})', NUM, fill=fill)
        put(ws, r, 10, f'=SUMIF({rng("B")},A{r},{rng("F")})', NUM, fill=fill)
    put(ws, 9, 2, 'All alliances', bold=True); put(ws, 9, 1, None); put(ws, 9, 3, None); ws.merge_cells('B9:C9')
    put(ws, 9, 4, '=SUM(D6:D8)', bold=True); put(ws, 9, 5, '=SUM(E6:E8)', NUM, bold=True); put(ws, 9, 6, '=SUM(F6:F8)', PCT, bold=True)
    put(ws, 9, 7, '=E9/D9', NUM, bold=True); put(ws, 9, 8, '=MAX(H6:H8)', NUM, bold=True)
    put(ws, 9, 9, '=SUM(I6:I8)', NUM, bold=True); put(ws, 9, 10, '=SUM(J6:J8)', NUM, bold=True)
    ourMeritRow = 6 + [x[2] for x in D['rows']].index(ourtag)
    band(ws, 11, 'Personal Merit Ranking — Squad (all alliances in the legion)')
    hdr(ws, 12, 1, ['Rank', 'Tag', 'Player', 'In-game name', 'Kills', 'Deaths', 'Assists', 'Merit', '% of alliance merit', 'Rank in alliance'])
    for i, x in enumerate(sq):
        r = s0 + i
        put(ws, r, 1, MEDAL.get(x[0], str(x[0])), align='center')
        put(ws, r, 2, x[1], inp=True, align='center')
        put(ws, r, 3, hab(x[2]) if x[1] == ourtag else x[2], inp=True)
        put(ws, r, 4, x[2], inp=True)
        for j in range(3): put(ws, r, 5 + j, x[3 + j], NUM, inp=True)
        put(ws, r, 8, x[6], NUM, inp=True)
        put(ws, r, 9, f'=H{r}/SUMIF({rng("B")},B{r},{rng("H")})', PCT)
        put(ws, r, 10, f'=COUNTIFS({rng("B")},B{r},{rng("H")},">"&H{r})+1', align='center')
    ws.conditional_formatting.add(f'A{s0}:J{s1}', FormulaRule(formula=[f'$B{s0}="{ourtag}"'], fill=F_HL))
    a_b = s1 + 2
    band(ws, a_b, f'Personal Merit Ranking — Alliance ({OWNF} only)')
    hdr(ws, a_b + 1, 1, ['Rank', None, 'Player', 'In-game name', 'Kills', 'Deaths', 'Assists', 'Merit', f'% of {OWNT} merit', 'Rank in squad'])
    a0 = a_b + 2; a1 = a0 + len(al) - 1
    for i, x in enumerate(al):
        r = a0 + i
        put(ws, r, 1, MEDAL.get(i + 1, str(i + 1)), align='center')
        put(ws, r, 3, hab(x[2]), inp=True); put(ws, r, 4, x[2], inp=True)
        for j in range(3): put(ws, r, 5 + j, x[3 + j], NUM, inp=True)
        put(ws, r, 8, x[6], NUM, inp=True)
        put(ws, r, 9, f'=H{r}/SUM($H${a0}:$H${a1})', PCT)
        put(ws, r, 10, f'=IFERROR(MATCH({lk(f"D{r}", x[2])},$D${s0}:$D${s1},0),"")', align='center')
    tr = a1 + 1
    put(ws, tr, 3, f'Total {OWNT}', bold=True); put(ws, tr, 4, f'=COUNT(H{a0}:H{a1})&" players"', bold=True)
    for c in 'EFGH': put(ws, tr, ' EFGH'.index(c) + 4, f'=SUM({c}{a0}:{c}{a1})', NUM, bold=True)
    put(ws, tr, 9, f'=SUM(I{a0}:I{a1})', PCT, bold=True)
    cr = tr + 3
    band(ws, cr - 1, 'Charts')
    bar(ws, f'A{cr}', 'Total Merit by alliance', Reference(ws, min_col=2, min_row=6, max_row=8), Reference(ws, min_col=5, min_row=6, max_row=8))
    bar(ws, f'A{cr+16}', f'{OWNT} merit by player', Reference(ws, min_col=3, min_row=a0, max_row=a1), Reference(ws, min_col=8, min_row=a0, max_row=a1), horiz=True, h=max(8, len(al) * 0.5))
    widths(ws, {'A': 7, 'B': 9, 'C': 22, 'D': 24, 'E': 11, 'F': 10, 'G': 10, 'H': 13, 'I': 14, 'J': 13})
    ws.freeze_panes = 'A4'
    MER = dict(s0=s0, s1=s1, a0=a0, a1=a1, tr=tr, ourMeritRow=ourMeritRow)

    # ------------------------------------------------ Players sheet
    wp = wb.create_sheet(f'{L} Players')
    title(wp, f'🎖️ Players — {OWNF} (Legion {n})',
          f'{DATE} · Player = habitual name; "In-game name" is the name shown during this battle.')
    band(wp, 4, 'Personal Point Ranking')
    hdr(wp, 5, 1, ['Rank', 'Player', 'In-game name', 'Points', f'% of {OWNT} total', 'vs. average'])
    p0 = 6; p1 = p0 + len(al) - 1
    for i, x in enumerate(al):
        r = p0 + i
        put(wp, r, 1, MEDAL.get(i + 1, str(i + 1)), align='center')
        put(wp, r, 2, hab(x[2]), inp=True); put(wp, r, 3, x[2], inp=True); put(wp, r, 4, x[6], NUM, inp=True)
        put(wp, r, 5, f'=D{r}/SUM($D${p0}:$D${p1})', PCT); put(wp, r, 6, f'=D{r}/AVERAGE($D${p0}:$D${p1})', '0.00"x"')
    put(wp, p1 + 1, 2, 'Total', bold=True); put(wp, p1 + 1, 3, f'=COUNT(D{p0}:D{p1})&" players scored"', bold=True)
    put(wp, p1 + 1, 4, f'=SUM(D{p0}:D{p1})', NUM, bold=True); put(wp, p1 + 1, 5, f'=SUM(E{p0}:E{p1})', PCT, bold=True)
    put(wp, p1 + 2, 2, 'Average / Median', bold=True); put(wp, p1 + 2, 4, f'=AVERAGE(D{p0}:D{p1})', NUM, bold=True); put(wp, p1 + 2, 5, f'=MEDIAN(D{p0}:D{p1})', NUM, bold=True)
    PR = f'$B${p0}:$B${p1}'; PD = f'$D${p0}:$D${p1}'
    rb = p1 + 4
    band(wp, rb, 'Registered Combatants (Join / Substitute sign-ups) — current alliance rank R5 → R1, by power')
    hdr(wp, rb + 1, 1, ['#', 'Player', 'Sign-up name', 'Current Rank', 'Sign-up Power', 'Requested Role', 'Participated?', 'Points', 'Pts per 1M power'])
    g0 = rb + 2; sg = SIGN[L]; g1 = g0 + max(1, len(sg)) - 1
    for i, (rk, nm, pw, role) in enumerate(sg):
        r = g0 + i; K = lk(f'B{r}', hab(nm))
        put(wp, r, 1, i + 1, align='center'); put(wp, r, 2, hab(nm), inp=True); put(wp, r, 3, nm, inp=True)
        put(wp, r, 4, rk, inp=True, align='center'); put(wp, r, 5, pw, NUM, inp=True); put(wp, r, 6, role, inp=True)
        put(wp, r, 7, f'=IF(COUNTIF({PR},{K})>0,"✅ Yes","❌ No — did not show")')
        put(wp, r, 8, f'=IFERROR(INDEX({PD},MATCH({K},{PR},0)),0)', NUM)
        put(wp, r, 9, f'=IF(H{r}=0,"",H{r}/(E{r}/1000000))', NUM)
    put(wp, g1 + 1, 1, f'=COUNTA(B{g0}:B{g1})&" members signed up ("&COUNTIF(F{g0}:F{g1},"Join")&" Join + "&COUNTIF(F{g0}:F{g1},"Substitute")&" Substitute) — "&COUNTIF(G{g0}:G{g1},"✅*")&" appear in the Personal Point Ranking and "&COUNTIF(G{g0}:G{g1},"❌*")&" did not show. Players who scored without a sign-up: "&(COUNT(D{p0}:D{p1})-COUNTIF(G{g0}:G{g1},"✅*"))&"."').border = Border()
    # comparison
    other = {'L1': 'L2', 'L2': 'L1'}[L]
    prev = {q: (v, i + 1) for i, (q, v) in enumerate(PRV['list'])} if PRV else {}
    oend = 5 + sum(x[1] == OWN for x in SQ[other]) if other in SQ else 0
    cur = [hab(x[2]) for x in al]
    names = cur + [k for k in prev if k not in cur]
    cb = g1 + 3
    band(wp, cb, f'Player Comparison vs previous battle ({PREV}, Legion {n})')
    hdr(wp, cb + 1, 1, ['#', 'Player', f'{PREV} points', f'{PREV} pos.', f'{CUR} points', f'{CUR} pos.', 'Δ Points', 'Δ %', 'Δ Pos. (+ = up)', 'Status'])
    c0 = cb + 2; c1 = c0 + len(names) - 1
    for i, nm in enumerate(names):
        r = c0 + i; K = lk(f'B{r}', nm)
        put(wp, r, 1, i + 1, align='center'); put(wp, r, 2, nm, inp=True)
        if nm in prev: put(wp, r, 3, prev[nm][0], NUM, inp=True); put(wp, r, 4, prev[nm][1], inp=True, align='center')
        else: put(wp, r, 3, None); put(wp, r, 4, None)
        put(wp, r, 5, f'=IFERROR(INDEX({PD},MATCH({K},{PR},0)),"")', NUM)
        put(wp, r, 6, f'=IFERROR(MATCH({K},{PR},0),"")', align='center')
        put(wp, r, 7, f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(E{r})),E{r}-C{r},"")', '+#,##0;-#,##0;0')
        put(wp, r, 8, f'=IF(ISNUMBER(G{r}),G{r}/C{r},"")', '+0.0%;-0.0%;0.0%')
        put(wp, r, 9, f'=IF(AND(ISNUMBER(D{r}),ISNUMBER(F{r})),D{r}-F{r},"")', '+0;-0;0', align='center')
        absent = f'IF(COUNTIF(\'{other} Players\'!$B$6:$B${oend},{K})>0,"Played in Legion {3-n}","Did not play")' if oend else '"Did not play"'
        put(wp, r, 10, f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(E{r})),IF(E{r}>C{r},"▲ Up",IF(E{r}<C{r},"▼ Down","= Same")),IF(ISNUMBER(E{r}),"{'New' if PRV else '—'}",{absent}))')
    wp.conditional_formatting.add(f'J{c0}:J{c1}', FormulaRule(formula=[f'LEFT($J{c0},1)="▲"'], font=Font(color='00804D', bold=True)))
    wp.conditional_formatting.add(f'J{c0}:J{c1}', FormulaRule(formula=[f'LEFT($J{c0},1)="▼"'], font=Font(color='C00000', bold=True)))
    chr_ = c1 + 3
    band(wp, chr_ - 1, 'Chart')
    bar(wp, f'A{chr_}', f'Personal Point Ranking — {OWNT}', Reference(wp, min_col=2, min_row=p0, max_row=p1), Reference(wp, min_col=4, min_row=p0, max_row=p1), horiz=True, h=max(8, len(al) * 0.5))
    widths(wp, {'A': 7, 'B': 22, 'C': 22, 'D': 14, 'E': 17, 'F': 14, 'G': 22, 'H': 14, 'I': 15, 'J': 18})
    wp.freeze_panes = 'A4'
    PL = dict(p0=p0, p1=p1, g0=g0, g1=g1, c0=c0, c1=c1)

    # ------------------------------------------------ Battle sheet
    wbt = wb.create_sheet(f'{L} Battle', index=len(wb.sheetnames) - 2)
    title(wbt, f'🏆 TRI-ALLIANCE CLASH — BATTLE REPORT (LEGION {n})',
          f'Date: {DATE} · Source: in-game mail of {D["mail"]} (server time) and Point Details screen.')
    o = 9 + D['ours']; A = f'B{o}'; E = f'E{o}'; G = f'G{o}'
    RK = '$B$9:$B$11'; NM = '$A$9:$A$11'
    wbt['A4'] = f'=CHOOSE({A},"🥇","🥈","🥉")&"  RESULT: "&CHOOSE({A},"1ST","2ND","3RD")&" PLACE — {OWNF} ({OWNK})"'
    wbt['A4'].font = fnt(size=13, bold=True, color=NAVY)
    wbt['A5'] = (f'=IF({A}=1,"Congratulations, {OWN}! We finished "&TEXT({E}-LARGE($E$9:$E$11,2),"#,##0")&" points ahead of 2nd place ("&INDEX({NM},MATCH(2,{RK},0))&") and "&TEXT({E}-MIN($E$9:$E$11),"#,##0")&" ahead of 3rd place, with "&TEXT({G},"0.0%")&" of the legion points.",'
                 f'"We finished "&CHOOSE({A},"1st","2nd","3rd")&" with "&TEXT({E},"#,##0")&" points ("&TEXT({G},"0.0%")&" of the legion points): "&TEXT(MAX($E$9:$E$11)-{E},"#,##0")&" points behind 1st place ("&INDEX({NM},MATCH(1,{RK},0))&")"&IF({A}=3," and "&TEXT(LARGE($E$9:$E$11,2)-{E},"#,##0")&" behind 2nd place ("&INDEX({NM},MATCH(2,{RK},0))&")","")&IF({A}=2,", and "&TEXT({E}-MIN($E$9:$E$11),"#,##0")&" ahead of 3rd place ("&INDEX({NM},MATCH(3,{RK},0))&")","")&".")')
    wbt['A5'].font = fnt(bold=True)
    band(wbt, 7, 'Legion Comparison', 9)
    hdr(wbt, 8, 1, ['Alliance (Tag)', 'Rank', 'Kingdom', 'Members', 'Total Points', 'Rate (pts/min)', '% of total', 'Gap to 1st', 'Lead over next'])
    for i, (k, nm, tag, mem, pts) in enumerate(D['rows']):
        r = 9 + i; fill = F_OUR if tag == ourtag else None
        put(wbt, r, 1, nm, inp=True, fill=fill)
        put(wbt, r, 2, f'=RANK(E{r},$E$9:$E$11)', fill=fill, align='center'); put(wbt, r, 3, k, inp=True, fill=fill, align='center')
        put(wbt, r, 4, mem, inp=True, fill=fill); put(wbt, r, 5, pts, NUM, inp=True, fill=fill)
        put(wbt, r, 6, f'=G{21+i}', NUM, fill=fill); put(wbt, r, 7, f'=E{r}/$E$12', PCT, fill=fill)
        put(wbt, r, 8, f'=E{r}-MAX($E$9:$E$11)', NUM, fill=fill); put(wbt, r, 9, f'=IF(B{r}=3,"",E{r}-LARGE($E$9:$E$11,B{r}+1))', NUM, fill=fill)
    put(wbt, 12, 1, 'Combined total (3 alliances)', bold=True); put(wbt, 12, 4, '=SUM(D9:D11)', bold=True); put(wbt, 12, 5, '=SUM(E9:E11)', NUM, bold=True)
    band(wbt, 14, 'Occupied Buildings & Points per Minute', 9)
    B5 = ['Temple', 'Garrisons', 'HQ', 'Ruins', 'Pillars']
    hdr(wbt, 15, 1, ['Occupied buildings'] + B5 + ['Total'])
    hdr(wbt, 20, 1, ['Points per minute'] + B5 + ['Total /min'])
    hdr(wbt, 25, 1, ['Points/min per building'] + B5)
    for i, row in enumerate(D['rows']):
        fill = F_OUR if row[2] == ourtag else None
        for base, data in ((16, D['occ']), (21, D['ppm'])):
            r = base + i; put(wbt, r, 1, row[1], fill=fill)
            for j in range(5): put(wbt, r, 2 + j, data[i][j], NUM, inp=True, fill=fill)
            put(wbt, r, 7, f'=SUM(B{r}:F{r})', NUM, fill=fill)
        r = 26 + i; put(wbt, r, 1, row[1], fill=fill)
        for j in range(5):
            c = CL(2 + j); put(wbt, r, 2 + j, f'=IFERROR({c}{21+i}/{c}{16+i},"")', NUM, fill=fill)
    band(wbt, 30, f'Battlefield Stats & MVPs — {OWNF} only', 9)
    hdr(wbt, 31, 1, ['Metric', 'Total', 'MVP (habitual name)', 'MVP Value', 'In-game name'])
    for i, (m, tot, mh, mv, mi) in enumerate(D['stats']):
        r = 32 + i; ef = '#,##0.0"M"' if 'Energy' in m else NUM
        put(wbt, r, 1, m); put(wbt, r, 2, tot, ef, inp=True)
        put(wbt, r, 3, mh, inp=True); put(wbt, r, 4, mv, ef, inp=True); put(wbt, r, 5, mi, inp=True)
    band(wbt, 41, 'Merit Podium — Top 3 of the legion (all alliances)', 9)
    hdr(wbt, 42, 1, ['Player', 'Rank', 'Tag', 'Kills', 'Deaths', 'Assists', 'Merit'])
    for i in range(3):
        r = 43 + i; m = 13 + i
        for col, src in ((1, 'C'), (2, 'A'), (3, 'B'), (4, 'E'), (5, 'F'), (6, 'G'), (7, 'H')):
            put(wbt, r, col, f"='{L} Merit'!{src}{m}", NUM if src in 'EFGH' else None, align='center' if col in (2, 3) else None)
    a0 = MER['a0']
    wbt['A46'] = (f'="🏆 Merit MVP of the battlefield: ["&\'{L} Merit\'!B13&"]"&\'{L} Merit\'!C13&" with "&TEXT(\'{L} Merit\'!H13,"#,##0")&" merit. Best {OWNT} player: "&\'{L} Merit\'!C{a0}&" ("&TEXT(\'{L} Merit\'!H{a0},"#,##0")&")."')
    wbt['A46'].font = fnt(bold=True)
    band(wbt, 48, f'Battle Comparison vs previous battle ({PREV}, Legion {n})', 9)
    hdr(wbt, 49, 1, ['Metric', PREV, CUR, 'Change', 'Change %'])
    P = PRV or {}; p0, p1, g0, g1 = PL['p0'], PL['p1'], PL['g0'], PL['g1']
    comp = [('Placement (places gained)', P.get('place'), f'={A}', 'pl'),
            (f'{OWNT} Total Points', P.get('total'), f'={E}', ''),
            ('Lead (+) / gap (−) vs best rival', P.get('lead'), f'={E}-IF({A}=1,LARGE($E$9:$E$11,2),MAX($E$9:$E$11))', 'np'),
            ('Players who scored', P.get('players'), f"=COUNT('{L} Players'!$D${p0}:$D${p1})", ''),
            ('Average points / player', P.get('avg'), f"='{L} Players'!D{p1+2}", ''),
            ('Registered Join + Substitute', P.get('reg'), f"=COUNTA('{L} Players'!$B${g0}:$B${g1})", ''),
            ('Registered but did not show', P.get('noshow'), f'=COUNTIF(\'{L} Players\'!$G${g0}:$G${g1},"❌*")', '')]
    ourOcc = 16 + D['ours']
    for j, nmb in enumerate(['Temple of Tides', 'Garrisons', 'Headquarters', 'Ruins', 'Pillars']):
        comp.append((f'Occupied: {nmb}', (P.get('occ') or [None] * 5)[j], f'={CL(2+j)}{ourOcc}', ''))
    for j, (m, *_r) in enumerate(D['stats']):
        comp.append((f'Stat: {m}', P.get('stats', {}).get(m), f'=B{32+j}', ''))
    for i, (m, pv, cv, kind) in enumerate(comp):
        r = 50 + i
        fmt = '#,##0.0' if 'Energy' in m else NUM
        put(wbt, r, 1, m); put(wbt, r, 2, pv, fmt, inp=True); put(wbt, r, 3, cv, fmt)
        if kind == 'pl': put(wbt, r, 4, f'=IF(ISNUMBER(B{r}),B{r}-C{r},"")', '+0;-0;0'); put(wbt, r, 5, None)
        elif kind == 'np': put(wbt, r, 4, f'=IF(ISNUMBER(B{r}),C{r}-B{r},"")', '+#,##0;-#,##0;0'); put(wbt, r, 5, None)
        else:
            put(wbt, r, 4, f'=IF(ISNUMBER(B{r}),C{r}-B{r},"")', '+#,##0.0;-#,##0.0;0' if 'Energy' in m else '+#,##0;-#,##0;0')
            put(wbt, r, 5, f'=IF(N(B{r})=0,"",D{r}/ABS(B{r}))', '+0.0%;-0.0%;0.0%')
    band(wbt, 71, 'Charts', 9)
    bar(wbt, 'A72', 'Total points by alliance', Reference(wbt, min_col=1, min_row=9, max_row=11), Reference(wbt, min_col=5, min_row=9, max_row=11))
    bar(wbt, 'A88', 'Points per minute by alliance', Reference(wbt, min_col=1, min_row=21, max_row=23), Reference(wbt, min_col=7, min_row=21, max_row=23))
    widths(wbt, {'A': 36, 'B': 12, 'C': 22, 'D': 12, 'E': 18, 'F': 15, 'G': 13, 'H': 14, 'I': 15})
    wbt.freeze_panes = 'A4'
    INFO[L] = dict(MER=MER, PL=PL, o=o, ours=D['ours'])

# order sheets
wb._sheets = [wb[f'{L} {x}'] for L in LEG for x in ('Battle', 'Players', 'Merit')]

# ---------------------------------------------------------------- Overview
ov = wb.create_sheet('Overview', 0)
LL = list(LEG); two = len(LL) == 2; nl = len(LL)
title(ov, f'🏆 Tri-Alliance Clash — Battle Report · {OWNF}',
      f"{'Both legions' if two else 'Legion ' + LL[0][1]} of the {CUR} {D0.year} battle{', compared with the previous one' if PAST else ''}.")
hdr(ov, 4, 1, ['Metric'] + [f'Legion {L[1]}' for L in LL] + (['Both legions'] if two else []))
bt = lambda L, c: f"='{L} Battle'!{c}{INFO[L]['o']}"
def rg(L, col, a, z): return f"'{L} Players'!${col}${INFO[L]['PL'][a]}:${col}${INFO[L]['PL'][z]}"
rows = [('Date', lambda L: DATE, None, 0), ('Placement', lambda L: bt(L, 'B'), None, 0), (f'{OWNT} total points', lambda L: bt(L, 'E'), NUM, 1),
        ('Lead (+) / gap (−) vs best rival', lambda L: f"='{L} Battle'!E{INFO[L]['o']}-IF('{L} Battle'!B{INFO[L]['o']}=1,LARGE('{L} Battle'!$E$9:$E$11,2),MAX('{L} Battle'!$E$9:$E$11))", '+#,##0;-#,##0;0', 0),
        (f'{OWNT} share of all points', lambda L: bt(L, 'G'), PCT, 0), (f'{OWNT} members in the legion', lambda L: bt(L, 'D'), NUM, 1),
        ('Players who scored', lambda L: f"=COUNT({rg(L, 'D', 'p0', 'p1')})", NUM, 1), ('Registered Join + Substitute', lambda L: f"=COUNTA({rg(L, 'B', 'g0', 'g1')})", NUM, 1),
        ('Registered but did not show', lambda L: f"=COUNTIF({rg(L, 'G', 'g0', 'g1')},\"❌*\")", NUM, 1), ('Average points / player', lambda L: f"='{L} Players'!D{INFO[L]['PL']['p1'] + 2}", NUM, 0),
        (f'{OWNT} merit total', lambda L: f"='{L} Merit'!E{INFO[L]['MER']['ourMeritRow']}", NUM, 1), (f'{OWNT} share of squad merit', lambda L: f"='{L} Merit'!F{INFO[L]['MER']['ourMeritRow']}", PCT, 0)]
for i, (m, fn, fmt, both) in enumerate(rows):
    r = 5 + i; put(ov, r, 1, m, bold=True)
    for j, L in enumerate(LL): put(ov, r, 2 + j, fn(L), fmt, inp=(i == 0), align='left' if i == 0 else 'right')
    if two: put(ov, r, 4, f'=B{r}+C{r}' if both else '—', fmt, align='right')
r = 6 + len(rows)
for L in LL:
    n, pl, pv = LEG[L]['n'], INFO[L]['PL'], LEG[L]['prev']
    band(ov, r, f'Legion {n} — Top 3 by points', 4); hdr(ov, r + 1, 1, ['Player', 'Points', f'% of {OWNT}'])
    for i in range(3):
        rr = pl['p0'] + i
        put(ov, r + 2 + i, 1, f"='{L} Players'!A{rr}&\"  \"&'{L} Players'!B{rr}"); put(ov, r + 2 + i, 2, f"='{L} Players'!D{rr}", NUM); put(ov, r + 2 + i, 3, f"='{L} Players'!E{rr}", PCT)
    r += 6
    if not pv: continue
    band(ov, r, f"Legion {n} — Movers vs previous battle ({pv['name']})", 4); hdr(ov, r + 1, 2, ['Player', 'Δ Points'])
    G, B, J = (rg(L, c, 'c0', 'c1') for c in 'GBJ')
    for q, (m, fx) in enumerate((('Biggest improvement', 'MAX'), ('Biggest drop', 'MIN'))):
        put(ov, r + 2 + q, 1, m, bold=True); put(ov, r + 2 + q, 2, f'=IF(COUNT({G})=0,"—",INDEX({B},MATCH({fx}({G}),{G},0)))'); put(ov, r + 2 + q, 3, f'=IF(COUNT({G})=0,"",{fx}({G}))', '+#,##0;-#,##0;0')
    put(ov, r + 4, 1, 'Players new in this legion', bold=True); put(ov, r + 4, 2, f'=COUNTIF({J},"New")')
    put(ov, r + 5, 1, 'Players who skipped this battle', bold=True); put(ov, r + 5, 2, f'=COUNTIF({J},"Did not play")')
    r += 7
band(ov, r, 'Tabs', 4); tb = ' / '.join(LL)
for i, (a, b) in enumerate([(f'{tb} Battle', 'Result, buildings, points per minute, MVPs, merit podium, comparison with the previous battle'),
                            (f'{tb} Players', 'Personal Point Ranking, sign-ups and who showed, player-by-player comparison'),
                            (f'{tb} Merit', 'Alliance weight, Merit Squad (kills / deaths / assists) and Merit Alliance, charts'),
                            ('Participation', 'Points per battle for every member')] + ([] if ARG.no_names_sheet else [('Names', 'In-game name of each Player in this battle')])):
    ov.cell(r + 1 + i, 1, a).font = fnt(bold=True); ov.cell(r + 1 + i, 2, b).font = fnt()
widths(ov, {'A': 38, 'B': 28, 'C': 28, 'D': 18})

# ---------------------------------------------------------------- Participation
wpa = wb.create_sheet('Participation')
title(wpa, '📅 Participation History — Tri-Alliance Clash',
      f'Points per battle for every {OWNT} member who has played (blank = did not play). The {CUR} columns are pulled from the Players sheets.')
cols = PCOLS + [f'{CUR} ({L})' for L in LL]; NC = len(cols); LC = CL(2 + NC)      # LC = last battle column
hdr(wpa, 4, 1, ['#', 'Player'] + cols + ['Battles played', 'Total points', 'Avg points', 'Last battle'] + [f'{CUR} {L} sign-up' for L in LL])
now = {}
for q, L in enumerate(LL):
    for n, v in scores(BAT['legions'][L[1]]).items(): now.setdefault(n, {})[NP + q] = v
signed = {hab(x[1]) for L in SIGN for x in SIGN[L]}
allp = list(dict.fromkeys(list(HIST) + list(now) + sorted(signed)))
val = {n: {**HIST.get(n, {}), **now.get(n, {})} for n in allp}
allp.sort(key=lambda n: (-len(val[n]), -sum(val[n].values())))
KB, KT, KA, KL, KS = (3 + NC + q for q in range(5))
for i, nm in enumerate(allp):
    r = 5 + i; K = lk(f'$B{r}', nm)
    put(wpa, r, 1, i + 1, align='center'); put(wpa, r, 2, nm, inp=True)
    for j in range(NP): put(wpa, r, 3 + j, val[nm].get(j), NUM, inp=True)
    for j, L in ((3 + NP + q, x) for q, x in enumerate(LL)):
        pl = INFO[L]['PL']
        put(wpa, r, j, f"=IFERROR(INDEX('{L} Players'!$D${pl['p0']}:$D${pl['p1']},MATCH({K},'{L} Players'!$B${pl['p0']}:$B${pl['p1']},0)),\"\")", NUM)
    b, t = CL(KB), CL(KT)
    put(wpa, r, KB, f'=COUNT(C{r}:{LC}{r})', align='center'); put(wpa, r, KT, f'=SUM(C{r}:{LC}{r})', NUM); put(wpa, r, KA, f'=IF({b}{r}=0,"",{t}{r}/{b}{r})', NUM)
    f = '"—"'
    for c in range(3, 3 + NC): f = f'IF(ISNUMBER({CL(c)}{r}),${CL(c)}$4,{f})'
    put(wpa, r, KL, '=' + f)
    for j, L in ((KS + q, x) for q, x in enumerate(LL)):
        pl = INFO[L]['PL']
        put(wpa, r, j, f"=IFERROR(INDEX('{L} Players'!$G${pl['g0']}:$G${pl['g1']},MATCH({K},'{L} Players'!$B${pl['g0']}:$B${pl['g1']},0)),\"\")")
last = 5 + len(allp) - 1
put(wpa, last + 1, 2, 'Players', bold=True)
for c in range(3, 3 + NC): put(wpa, last + 1, c, f'=COUNT({CL(c)}5:{CL(c)}{last})', bold=True, align='center')
for c, fm in ((KB, None), (KT, NUM)): put(wpa, last + 1, c, f'=SUM({CL(c)}5:{CL(c)}{last})', fm, bold=True)
band(wpa, last + 3, 'Chart', KS + nl - 1)
ch = BarChart(); ch.type = 'col'; ch.title = 'Players who scored per battle'; ch.style = 10; ch.legend = None
ch.add_data(Reference(wpa, min_col=3, max_col=2 + NC, min_row=last + 1), from_rows=True, titles_from_data=False)
ch.set_categories(Reference(wpa, min_col=3, max_col=2 + NC, min_row=4)); ch.height = 7.5; ch.width = 20
ch.series[0].graphicalProperties.solidFill = NAVY
wpa.add_chart(ch, f'A{last+4}')
widths(wpa, {'A': 6, 'B': 22, **{CL(c): 12 for c in range(3, 3 + NC)}, CL(KB): 11, CL(KT): 14, CL(KA): 13, CL(KL): 14, **{CL(KS + q): 23 for q in range(nl)}})
wpa.freeze_panes = 'C5'

# ---------------------------------------------------------------- Names (left out when the alliance keeps the Player Names list)
if not ARG.no_names_sheet:
    wn = wb.create_sheet('Names'); title(wn, 'Names — who is who', 'Player = the name used in every report. In-game names change often: these are the ones of this battle.')
    hdr(wn, 4, 1, ['Player', 'In the ranking', 'In the sign-up list']); rk, su = {}, {}
    for L in LL:
        for x in SQ[L]:
            if x[1] == OWN: rk.setdefault(hab(x[2]), []).append(f'{x[2]} ({L})')
        for x in SIGN[L]: su.setdefault(hab(x[1]), []).append(f'{x[1]} ({L})')
    for i, n in enumerate(sorted({*rk, *su}, key=str.lower)):
        put(wn, 5 + i, 1, n, inp=True); put(wn, 5 + i, 2, ', '.join(rk.get(n, [])) or '—', inp=True); put(wn, 5 + i, 3, ', '.join(su.get(n, [])) or '—', inp=True)
    widths(wn, {'A': 24, 'B': 34, 'C': 34})

for ws in wb.worksheets:
    ws.sheet_view.showGridLines = False
wb.properties.creator = wb.properties.lastModifiedBy = CREDIT; wb.properties.description = ABOUT; wb.properties.keywords = 'kingshot-reports'
wb.save(ARG.out); print('saved', ARG.out, '| sheets', wb.sheetnames, '| past battles', len(PAST))
