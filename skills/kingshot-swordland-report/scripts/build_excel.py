"""Swordland Excel of one battle day (one or two legions), built from history/battle_YYYY-MM-DD.json files.

usage:  python3 build_excel.py kit/history/battle_2026-12-06.json "Swordland_Showdown_Battle_Report_December_6_2026.xlsx" \\
               --config kit/config/alliance.json --names kit/config/names.json [--no-names-sheet] [--rewards rewards.json]
then:   python3 recalc.py --font Arial "<file>.xlsx"

Every other battle_*.json in the same folder with an EARLIER date is the history, Showdown and Summit League together:
the previous battle of each legion is compared player by player, the Power Ranking with the last one saved, and the
Participation sheet has one column per battle and legion. Nothing is copied from old Excels: to fix something, correct
the battle file and build again.

battle file (full example: ../data/battle.example.json):
{"date": "2026-12-06", "event": "showdown",                "summit" = Summit League; then also "season": "Season 2"
 "ranking_date": "2026-12-04",                             day of the Combatants screenshots
 "legions": {"1": {
   "tier": "Master", "round": "Qualifier Round 1",         round: only the Summit League
   "mail_time": "2026-12-06 16:00:00",
   "rival": {"kingdom": 1234, "tag": "XYZ", "name": "Rivals"},
   "members": [21, 28],                                    players on the field, yours and theirs (n/30)
   "points": [222365, 288324],                             the two totals the game shows
   "ours":   {"control": 89605, "gathering": 55296, "loot": 77464, "ko": 21486760, "shrine": "00:03:14"},
   "theirs": {...},
   "mvps": [["control", "In-game name", 31090], ...],      control, gathering, loot, ko
   "sieges": 5,                                            Sieges by Mercenaries
   "mvp": ["ABC", "In-game name", 4834840],                MVP screen: tag, name, points
   "ranking": [["In-game name", points], ...],             Personal Relic Points of the mail, also the ones with 0
   "signups": [["R4", "In-game name", 7319, "Join"], ...], written by "combatants.py save"
   "note": "optional line shown under the result"}, "2": {...}},
 "power_ranking": [["R4", "In-game name", 7820], ...],     every member, written by "combatants.py save"
 "visitors": [["In-game name", 894], ...],                 accounts that are not counted
 "notes": {"Player": "comment"}}                           optional: comments of the Power Ranking (also of who left)
An old battle without all the data can be just {"date": ..., "legions": {"1": {"scores": {"Player": points}}}}.

The script stops if control + gathering + loot is not the total of the game, the ranking is not in order, a player is
twice or an MVP is not in the ranking.

rewards.json (optional sheet): {"note": "...", "tables": [{"title": "...", "columns": ["Place", "Gems", ...], "rows": [["1", 100, ...], ...]}]}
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
ap.add_argument('--rewards'); ap.add_argument('--no-names-sheet', action='store_true'); ARG = ap.parse_args()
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
OWN, OWNK = CFG['tag'], f"#{CFG['kingdom']}"; OWNT = f'[{OWN}]'; OWNF = f"{OWNT}{CFG['name']}"
EVN = {'showdown': 'Swordland Showdown', 'summit': 'Swordland Summit League'}
CAT = [('control', 'Control Rewards'), ('gathering', 'Gathering Rewards'), ('loot', 'Loot Rewards'), ('ko', 'KO Rewards')]
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(); RKS = ('R5', 'R4', 'R3', 'R2', 'R1')
SG, SGP = '+#,##0;-#,##0;0', '+0.0%;-0.0%;0.0%'
GREEN, RED = Font(color='00804D', bold=True), Font(color='C00000', bold=True)
def stop(m): raise SystemExit('STOP: ' + m)
def load(path):
    b = json.load(open(path, encoding='utf-8')); b['d'] = date.fromisoformat(b['date']); return b
BAT = load(ARG.battle); D0 = BAT['d']; EV = EVN[BAT['event']]; SUMMIT = BAT['event'] == 'summit'
PAST = sorted((x for x in map(load, glob.glob(os.path.join(os.path.dirname(os.path.abspath(ARG.battle)), 'battle_*.json'))) if x['d'] < D0), key=lambda x: x['d'])
def short(d): return f'{d.day} {MON[d.month - 1]}' + ('' if d.year == D0.year else f' {d.year}')
CUR = short(D0); DATE = f'{D0:%A}, {D0:%B} {D0.day}, {D0.year}'; LEGS = sorted(BAT['legions'])
def scores(g):                                         # Player -> points in one legion, only who scored
    if 'scores' in g: return {hab(k): v for k, v in g['scores'].items() if v}
    r = {}
    for n, v in g['ranking']:
        if hab(n) in r: stop(f'{hab(n)} appears twice in one legion (two in-game names of the same Player?)')
        r[hab(n)] = v
    return {k: v for k, v in r.items() if v}
def tot3(o): return o['control'] + o['gathering'] + o['loot']
def secs(t): h, m, s = map(int, t.split(':')); return h * 3600 + m * 60 + s
VIS = {hab(n) for n, _ in BAT.get('visitors', [])}
for k in LEGS:
    g = BAT['legions'][k]
    for who, side, p in (('yours', 'ours', 0), ('theirs', 'theirs', 1)):
        if tot3(g[side]) != g['points'][p]: stop(f'Legion {k}, {who}: control + gathering + loot = {tot3(g[side]):,} but the game shows {g["points"][p]:,}')
    v = [x[1] for x in g['ranking']]
    if v != sorted(v, reverse=True): stop(f'Legion {k}: the ranking is not in descending order (misread number?)')
    names = {x[0] for x in g['ranking']}; scores(g)
    for c, n, _ in g['mvps']:
        if n not in names: stop(f'Legion {k}: the {c} MVP, {n}, is not in the ranking')
    if g['mvp'][0] == OWN and [g['mvp'][1], g['mvp'][2]] not in [list(x) for x in g['ranking']]: stop(f'Legion {k}: the MVP of the battle does not match the ranking')
    su = {hab(x[1]) for x in g.get('signups', [])}; rk = {hab(n) for n in names}
    if len(su) != len(g.get('signups', [])): stop(f'Legion {k}: a player is twice in the sign-up list')
    if su and su != rk: print(f'! Legion {k}: only in the sign-up list {sorted(su - rk)}; only in the mail {sorted(rk - su)} (somebody changed name?)')
    n = sum(1 for x in v if x)
    if n != g['members'][0]: print(f"! Legion {k}: {n} players scored and {g['members'][0]} were on the field (possible: someone entered and did not score)")
def last(k): return next((b for b in reversed(PAST) if k in b['legions']), None)      # previous battle of the same legion
PCOLS, HIST, PSIGN = [], {}, {}                        # every past battle and legion
for b in PAST:
    for k in sorted(b['legions']):
        g = b['legions'][k]; vis = {hab(n) for n, _ in b.get('visitors', [])}
        for n, v in scores(g).items():
            if n not in vis: HIST.setdefault(n, {})[len(PCOLS)] = v
        for x in g.get('signups', []): PSIGN.setdefault(hab(x[1]), {})[len(PCOLS)] = x[3]
        PCOLS.append(f"{short(b['d'])} (L{k})")
NP = len(PCOLS); LL = ['L' + k for k in LEGS]; two = len(LL) == 2; nl = len(LL)
wb = Workbook(); wb.remove(wb.active); INFO = {}

def head2(tag): return {'L1': 'L2', 'L2': 'L1'}[tag]

for L in LL:
    n = L[1]; g = BAT['legions'][n]; rk = [(hab(x), x, v) for x, v in g['ranking']]; PB = last(n); PV = scores(PB['legions'][n]) if PB else {}; PREV = short(PB['d']) if PB else 'previous'
    pg = PB['legions'][n] if PB else {}; riv = g['rival']; RIVF = f"[{riv['tag']}]{riv['name']}"; RIVK = f"#{str(riv['kingdom']).lstrip('#')}"
    # ------------------------------------------------ Battle sheet
    wbt = wb.create_sheet(f'{L} Battle')
    title(wbt, f'🗡️ {EV.upper()} — BATTLE REPORT (LEGION {n})', f"Date: {DATE} · Tier: {g['tier']}" + (f" · {BAT.get('season', '')} · {g.get('round', '')}" if SUMMIT else '') + f" · Source: battle mail of {g.get('mail_time', '—')} (server time) and result screens.")
    wbt['A4'] = f'=IF(E9>E10,"✅  RESULT: VICTORY — ",IF(E9<E10,"❌  RESULT: DEFEAT — ","RESULT: DRAW — "))&"{OWNF} ({OWNK})"'; wbt['A4'].font = fnt(size=13, bold=True, color=NAVY)
    wbt['A5'] = '=IF(E9>=E10,"We beat ","We lost to ")&B10&" ("&C10&") by "&TEXT(ABS(E9-E10),"#,##0")&" points. We held the Swordshrine for "&F9&"; they held it for "&F10&"."'; wbt['A5'].font = fnt(bold=True)
    if g.get('note'): wbt['A6'] = g['note']; wbt['A6'].font = fnt(italic=True, color='595959')
    band(wbt, 7, 'Alliance Comparison', 9); hdr(wbt, 8, 1, ['Result', 'Alliance (Tag)', 'Kingdom', 'On the field', 'Total Points', 'Swordshrine control', '% of all points'])
    for i, (nm, kd, m, o) in enumerate(((OWNF, OWNK, g['members'][0], g['ours']), (RIVF, RIVK, g['members'][1], g['theirs']))):
        r = 9 + i; f = None if i else F_OUR; q = 15 + i
        put(wbt, r, 1, f'=IF(E{r}>E{19 - r},"✅ Victory",IF(E{r}<E{19 - r},"❌ Defeat","Draw"))', fill=f); put(wbt, r, 2, nm, inp=True, fill=f); put(wbt, r, 3, kd, inp=True, fill=f, align='center')
        put(wbt, r, 4, m, inp=True, fill=f, align='center'); put(wbt, r, 5, f'=E{q}', NUM, fill=f); put(wbt, r, 6, f'=G{q}', fill=f, align='center'); put(wbt, r, 7, f'=E{r}/SUM($E$9:$E$10)', PCT, fill=f)
        put(wbt, q, 1, nm, inp=True, fill=f)
        for c, key in ((2, 'control'), (3, 'gathering'), (4, 'loot'), (6, 'ko')): put(wbt, q, c, o[key], NUM, inp=True, fill=f)
        put(wbt, q, 5, f'=SUM(B{q}:D{q})', NUM, fill=f); put(wbt, q, 7, o['shrine'], inp=True, fill=f, align='center')
    band(wbt, 13, 'Points by Category', 9); hdr(wbt, 14, 1, ['Alliance (Tag)', 'Control Rewards', 'Gathering Rewards', 'Loot Rewards', 'Total Points', 'KO Rewards*', 'Swordshrine control*'])
    put(wbt, 17, 1, 'Difference (ours − theirs)', bold=True)
    for c in 'BCDEF': put(wbt, 17, ' BCDEF'.index(c) + 1, f'={c}15-{c}16', SG, bold=True)
    wbt['A18'] = '*Shown apart by the game: not part of Total Points (Control + Gathering + Loot).'; wbt['A18'].font = fnt(italic=True, size=9, color='595959')
    band(wbt, 20, f'MVPs — {OWNF} only', 9); hdr(wbt, 21, 1, ['Category', 'Our total', 'MVP (Player)', 'In-game name', 'MVP value', '% of our total']); mv = {c: (a, v) for c, a, v in g['mvps']}
    for i, (key, lab) in enumerate(CAT):
        r = 22 + i; a, v = mv.get(key, (None, None)); put(wbt, r, 1, lab); put(wbt, r, 2, f"={'BCDF'[i]}15", NUM); put(wbt, r, 3, hab(a) if a else '—', inp=True); put(wbt, r, 4, a or '—', inp=True); put(wbt, r, 5, v, NUM, inp=True); put(wbt, r, 6, f'=IF(N(B{r})=0,"",E{r}/B{r})', PCT)
    put(wbt, 26, 1, 'Sieges by Mercenaries'); put(wbt, 26, 2, g['sieges'], NUM, inp=True)
    bt, bn, bv = g['mvp']; wbt['A27'] = f'🏆 MVP of the battle (both alliances): [{bt}]{hab(bn) if bt == OWN else bn}, {bv:,} Personal Relic Points.'; wbt['A27'].font = fnt(bold=True)
    # players sheet first rows, needed by the comparison
    p0, p1 = 6, 5 + len(rk); rb = p1 + 4; g0 = rb + 2; sg = sorted(g.get('signups', []), key=lambda x: (RKS.index(x[0]), -x[2])); g1 = g0 + max(1, len(sg)) - 1
    band(wbt, 29, f'Battle Comparison vs previous battle ({PREV}, Legion {n})', 9); hdr(wbt, 30, 1, ['Metric', PREV, CUR, 'Change', 'Change %'])
    po = pg.get('ours'); q = lambda key: po[key] if po else None; PSU = [hab(x[1]) for x in pg.get('signups', [])]
    if PB: wbt['A29'] = f"Battle Comparison vs previous battle ({PREV}, Legion {n}" + (f", {EVN[PB['event']]}" if PB.get('event') else '') + (f", {pg['tier']} tier" if pg.get('tier') else '') + ')'
    comp = [('Result', ('Victory' if pg['points'][0] > pg['points'][1] else 'Defeat') if 'points' in pg else None, '=MID(A9,3,20)', 't'), ('Opponent', f"[{pg['rival']['tag']}]{pg['rival']['name']}" if 'rival' in pg else None, '=B10', 't'),
            ('Total Points', tot3(po) if po else None, '=E15', ''), ('Lead (+) / gap (−)', pg['points'][0] - pg['points'][1] if 'points' in pg else None, '=E17', 'np')]
    comp += [(lab, q(key), f"={'BCDF'[i]}15", '') for i, (key, lab) in enumerate(CAT)]
    comp += [('Swordshrine control', secs(po['shrine']) / 86400 if po else None, '=TIMEVALUE(G15)', 's'), ('Sieges by Mercenaries', pg.get('sieges'), '=B26', ''),
             ('Players who scored', len(PV) if PB else None, f"=COUNTIF('{L} Players'!$D${p0}:$D${p1},\">0\")", ''), ('Average points / player', sum(PV.values()) / len(PV) if PV else None, f"='{L} Players'!D{p1 + 2}", ''),
             ('Registered Join + Substitute', len(PSU) or None, f"=COUNTA('{L} Players'!$B${g0}:$B${g1})", ''), ('Registered but did not score', len([x for x in PSU if x not in PV]) if PSU else None, f"=COUNTIF('{L} Players'!$G${g0}:$G${g1},\"❌*\")", '')]
    for i, (m, a, c, kind) in enumerate(comp):
        r = 31 + i; fm = {'t': None, 's': '[h]:mm:ss'}.get(kind, NUM); put(wbt, r, 1, m); put(wbt, r, 2, a, fm, inp=True, align='right'); put(wbt, r, 3, c, fm, align='right')
        if kind == 't': put(wbt, r, 4, None); put(wbt, r, 5, None); continue
        put(wbt, r, 4, f'=IF(ISNUMBER(B{r}),IF(C{r}<B{r},"-","+")&TEXT(ABS(C{r}-B{r}),"[h]:mm:ss"),"")' if kind == 's' else f'=IF(ISNUMBER(B{r}),C{r}-B{r},"")', SG, align='right'); put(wbt, r, 5, None if kind == 'np' else f'=IF(N(B{r})=0,"",C{r}/B{r}-1)', SGP)
    e = 31 + len(comp) + 1; band(wbt, e, 'Charts', 9)
    ch = BarChart(); ch.type = 'col'; ch.title = 'Points by category'; ch.style = 10; ch.height = 7.5; ch.width = 18; ch.y_axis.scaling.min = 0
    for r, col in ((15, 'E8A33D'), (16, NAVY)): ch.add_data(Reference(wbt, min_col=1, max_col=4, min_row=r), from_rows=True, titles_from_data=True); ch.series[-1].graphicalProperties.solidFill = col
    ch.set_categories(Reference(wbt, min_col=2, max_col=4, min_row=14)); ch.legend.position = 'b'; wbt.add_chart(ch, f'A{e + 1}')
    widths(wbt, {'A': 34, 'B': 26, 'C': 26, 'D': 22, 'E': 16, 'F': 20, 'G': 22}); wbt.freeze_panes = 'A4'

    # ------------------------------------------------ Players sheet
    wp = wb.create_sheet(f'{L} Players'); title(wp, f'🎖️ Players — {OWNF} (Legion {n})', f'{DATE} · Player = habitual name; "In-game name" is the name shown during this battle.')
    band(wp, 4, 'Personal Relic Points'); hdr(wp, 5, 1, ['Rank', 'Player', 'In-game name', 'Points', f'% of {OWNT} total', 'vs. average'])
    for i, (h, ing, v) in enumerate(rk):
        r = p0 + i; put(wp, r, 1, MEDAL.get(i + 1, str(i + 1)) if v else '—', align='center'); put(wp, r, 2, h, inp=True); put(wp, r, 3, ing, inp=True); put(wp, r, 4, v, NUM, inp=True)
        put(wp, r, 5, f'=D{r}/SUM($D${p0}:$D${p1})', PCT); put(wp, r, 6, f'=IF(D{r}=0,"",D{r}/$D${p1 + 2})', '0.00"x"')
    PR = f'$B${p0}:$B${p1}'; PD = f'$D${p0}:$D${p1}'
    put(wp, p1 + 1, 2, 'Total', bold=True); put(wp, p1 + 1, 3, f'=COUNTIF({PD},">0")&" players scored"', bold=True); put(wp, p1 + 1, 4, f'=SUM({PD})', NUM, bold=True); put(wp, p1 + 1, 5, f'=SUM(E{p0}:E{p1})', PCT, bold=True)
    put(wp, p1 + 2, 2, 'Average (who scored)', bold=True); put(wp, p1 + 2, 4, f'=IFERROR(AVERAGEIF({PD},">0"),0)', NUM, bold=True)
    band(wp, rb, 'Registered Combatants (Join / Substitute) — alliance rank R5 → R1, by power'); hdr(wp, rb + 1, 1, ['#', 'Player', 'Sign-up name', 'Alliance rank', 'Sign-up Power', 'Requested Role', 'Scored?', 'Points', 'Pts per 1K power'])
    for i, (rr, nm, pw, role) in enumerate(sg):
        r = g0 + i; K = lk(f'B{r}', hab(nm)); put(wp, r, 1, i + 1, align='center'); put(wp, r, 2, hab(nm), inp=True); put(wp, r, 3, nm, inp=True); put(wp, r, 4, rr, inp=True, align='center'); put(wp, r, 5, pw, NUM, inp=True); put(wp, r, 6, role, inp=True)
        put(wp, r, 7, f'=IF(H{r}>0,"✅ Yes","❌ No — 0 points")'); put(wp, r, 8, f'=IFERROR(INDEX({PD},MATCH({K},{PR},0)),0)', NUM); put(wp, r, 9, f'=IF(H{r}=0,"",H{r}/(E{r}/1000))', NUM)
    wp.conditional_formatting.add(f'G{g0}:G{g1}', FormulaRule(formula=[f'LEFT($G{g0},1)="❌"'], font=RED))
    put(wp, g1 + 1, 1, f'=COUNTA(B{g0}:B{g1})&" members signed up ("&COUNTIF(F{g0}:F{g1},"Join")&" Join + "&COUNTIF(F{g0}:F{g1},"Substitute")&" Substitute): "&COUNTIF(G{g0}:G{g1},"✅*")&" scored and "&COUNTIF(G{g0}:G{g1},"❌*")&" did not."').border = Border()
    if SUMMIT: wp.cell(g1 + 2, 1, '0 points is not always an absence: up to 50 can sign up but only 30 fit on the field.').font = fnt(italic=True, color='595959')
    other = head2(L); oend = 5 + len(BAT['legions'][other[1]]['ranking']) if other in LL else 0
    prev = {q_: (v, i + 1) for i, (q_, v) in enumerate(sorted(PV.items(), key=lambda x: -x[1]))}; cur = [h for h, _, v in rk if v]; names = cur + [k for k in prev if k not in cur]
    cb = g1 + 4; band(wp, cb, f'Player Comparison vs previous battle ({PREV}, Legion {n})'); hdr(wp, cb + 1, 1, ['#', 'Player', f'{PREV} points', f'{PREV} pos.', f'{CUR} points', f'{CUR} pos.', 'Δ Points', 'Δ %', 'Δ Pos. (+ = up)', 'Status'])
    c0 = cb + 2; c1 = c0 + max(1, len(names)) - 1
    for i, nm in enumerate(names):
        r = c0 + i; K = lk(f'B{r}', nm); put(wp, r, 1, i + 1, align='center'); put(wp, r, 2, nm, inp=True); a = prev.get(nm, (None, None)); put(wp, r, 3, a[0], NUM, inp=True); put(wp, r, 4, a[1], inp=True, align='center')
        put(wp, r, 5, f'=IFERROR(IF(INDEX({PD},MATCH({K},{PR},0))>0,INDEX({PD},MATCH({K},{PR},0)),""),"")', NUM); put(wp, r, 6, f'=IF(ISNUMBER(E{r}),MATCH({K},{PR},0),"")', align='center')
        put(wp, r, 7, f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(E{r})),E{r}-C{r},"")', SG); put(wp, r, 8, f'=IF(ISNUMBER(G{r}),G{r}/C{r},"")', SGP); put(wp, r, 9, f'=IF(AND(ISNUMBER(D{r}),ISNUMBER(F{r})),D{r}-F{r},"")', '+0;-0;0', align='center')
        ab = f'IF(COUNTIFS(\'{other} Players\'!$B$6:$B${oend},{K},\'{other} Players\'!$D$6:$D${oend},">0")>0,"Played in Legion {other[1]}","Did not score")' if oend else '"Did not score"'
        put(wp, r, 10, f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(E{r})),IF(E{r}>C{r},"▲ Up",IF(E{r}<C{r},"▼ Down","= Same")),IF(ISNUMBER(E{r}),"{"New" if PB else "—"}",{ab}))')
    for s, f in (('▲', GREEN), ('▼', RED)): wp.conditional_formatting.add(f'J{c0}:J{c1}', FormulaRule(formula=[f'LEFT($J{c0},1)="{s}"'], font=f))
    band(wp, c1 + 2, 'Chart')
    if cur: bar(wp, f'A{c1 + 3}', f'Personal Relic Points — {OWNT}', Reference(wp, min_col=2, min_row=p0, max_row=p0 + len(cur) - 1), Reference(wp, min_col=4, min_row=p0, max_row=p0 + len(cur) - 1), horiz=True, h=max(8, len(cur) * 0.55))
    widths(wp, {'A': 7, 'B': 22, 'C': 22, 'D': 14, 'E': 17, 'F': 14, 'G': 19, 'H': 14, 'I': 15, 'J': 18}); wp.freeze_panes = 'A4'
    INFO[L] = dict(p0=p0, p1=p1, g0=g0, g1=g1, c0=c0, c1=c1, prev=PREV if PB else None, top=min(3, len(cur)))

# ---------------------------------------------------------------- Power Ranking (compared with the last one saved)
PWR = [(rk, n, p) for rk, n, p in BAT.get('power_ranking', [])]
if PWR:
    ps = wb.create_sheet('Power Ranking'); RD = short(date.fromisoformat(BAT.get('ranking_date', BAT['date']))); pb = next((b for b in reversed(PAST) if b.get('power_ranking')), None)
    PBD = short(date.fromisoformat(pb.get('ranking_date', pb['date']))) if pb else 'previous'; old = {hab(n): (i + 1, rk, n, p) for i, (rk, n, p) in enumerate(sorted(pb['power_ranking'], key=lambda x: -x[2]))} if pb else {}
    PWR.sort(key=lambda x: -x[2]); NOTE = {hab(k): v for k, v in BAT.get('notes', {}).items()}
    if len({hab(n) for _, n, _ in PWR}) != len(PWR): stop('Power Ranking: a player is twice')
    title(ps, f'💪 Power Ranking — {OWNF}', f'Every member by the power shown in the Combatants list of {RD}' + (f', compared with {PBD}.' if pb else '.')); w0 = 5; w1 = w0 + len(PWR) - 1
    hdr(ps, 4, 1, ['Rank', 'Player', 'In-game name', 'Alliance rank', f'{PBD} power', f'{RD} power', 'Difference', 'Difference %', f'{PBD} rank', 'Δ Rank (+ = up)', 'Status', 'Comment'])
    for i, (rk, n, p) in enumerate(PWR):
        r = w0 + i; h = hab(n); o = old.get(h); put(ps, r, 1, f'=RANK(F{r},$F${w0}:$F${w1})', align='center'); put(ps, r, 2, h, inp=True); put(ps, r, 3, n, inp=True); put(ps, r, 4, rk, inp=True, align='center')
        put(ps, r, 5, o[3] if o else None, NUM, inp=True); put(ps, r, 6, p, NUM, inp=True); put(ps, r, 7, f'=IF(ISNUMBER(E{r}),F{r}-E{r},"")', SG); put(ps, r, 8, f'=IF(N(E{r})=0,"",G{r}/E{r})', SGP)
        put(ps, r, 9, o[0] if o else None, inp=True, align='center'); put(ps, r, 10, f'=IF(ISNUMBER(I{r}),I{r}-A{r},"")', '+0;-0;0', align='center')
        put(ps, r, 11, f'=IF(ISNUMBER(E{r}),IF(G{r}>0,"▲ Up",IF(G{r}<0,"▼ Down","= Same")),"{"New" if pb else "—"}")'); cm = []
        if o and o[2] != n: cm.append(f'Name before: {o[2]}')
        if o and o[1] != rk: cm.append(f'{o[1]} → {rk}')
        if NOTE.get(h): cm.append(NOTE[h])
        put(ps, r, 12, '; '.join(cm) or None, inp=True)
    for s, f in (('▲', GREEN), ('▼', RED)): ps.conditional_formatting.add(f'K{w0}:K{w1}', FormulaRule(formula=[f'LEFT($K{w0},1)="{s}"'], font=f))
    put(ps, w1 + 1, 2, 'Total', bold=True); put(ps, w1 + 1, 3, f'=COUNT(F{w0}:F{w1})&" members"', bold=True)
    for c in (5, 6): put(ps, w1 + 1, c, f'=SUM({CL(c)}{w0}:{CL(c)}{w1})', NUM, bold=True)
    r = w1 + 3; now = {hab(n) for _, n, _ in PWR}; gone = [x for x in old.items() if x[0] not in now and x[0] not in VIS]
    if gone:
        band(ps, r, 'Not in the list any more', 12); hdr(ps, r + 1, 1, [f'{PBD} rank', 'Player', 'In-game name', 'Alliance rank', f'{PBD} power', None, None, None, None, None, None, 'Comment'])
        for i, (h, o) in enumerate(gone):
            for c, v, f in ((1, o[0], None), (2, h, None), (3, o[2], None), (4, o[1], None), (5, o[3], NUM), (12, NOTE.get(h), None)): put(ps, r + 2 + i, c, v, f, inp=True, align='center' if c in (1, 4) else None)
        r += 3 + len(gone)
    if BAT.get('visitors'):
        band(ps, r, 'Visitors (not counted)', 12); hdr(ps, r + 1, 2, ['Player', 'In-game name', None, None, f'{RD} power', None, None, None, None, None, 'Comment'])
        for i, (n, p) in enumerate(BAT['visitors']): put(ps, r + 2 + i, 2, hab(n), inp=True); put(ps, r + 2 + i, 3, n, inp=True); put(ps, r + 2 + i, 6, p, NUM, inp=True); put(ps, r + 2 + i, 12, NOTE.get(hab(n)), inp=True)
    widths(ps, {'A': 8, 'B': 22, 'C': 22, 'D': 12, 'E': 14, 'F': 14, 'G': 12, 'H': 13, 'I': 12, 'J': 15, 'K': 12, 'L': 46}); ps.freeze_panes = 'C5'

# ---------------------------------------------------------------- Participation
wpa = wb.create_sheet('Participation', len(LL) * 2); cols = PCOLS + [f'{CUR} ({L})' for L in LL]; NC = len(cols); LC = CL(2 + NC)
title(wpa, '📅 Participation History — Swordland', f'Personal Relic Points per battle, Showdown and Summit League (blank = did not score; red = signed up and did not score). The {CUR} columns are pulled from the Players sheets.')
hdr(wpa, 4, 1, ['#', 'Player'] + cols + ['Battles played', 'Times signed up', 'Signed up, 0 points', 'Total points', 'Avg points', 'Last battle'])
val = {n: dict(v) for n, v in HIST.items()}; sig = {n: dict(v) for n, v in PSIGN.items()}
for q_, L in enumerate(LL):
    g = BAT['legions'][L[1]]
    for n, v in scores(g).items(): val.setdefault(n, {})[NP + q_] = v
    for x in g.get('signups', []): sig.setdefault(hab(x[1]), {})[NP + q_] = x[3]
allp = sorted(({*val, *sig}) - VIS, key=lambda n: (-len(val.get(n, {})), -sum(val.get(n, {}).values()), n.lower())); K0 = 3 + NC; lastr = 4 + len(allp)
for i, nm in enumerate(allp):
    r = 5 + i; K = lk(f'$B{r}', nm); put(wpa, r, 1, i + 1, align='center'); put(wpa, r, 2, nm, inp=True); sg = sig.get(nm, {}); vv = val.get(nm, {})
    for j in range(NC):
        if j < NP: c = put(wpa, r, 3 + j, vv.get(j), NUM, inp=True)
        else:
            L = LL[j - NP]; I = INFO[L]; a, b = f"'{L} Players'!$D${I['p0']}:$D${I['p1']}", f"'{L} Players'!$B${I['p0']}:$B${I['p1']}"; c = put(wpa, r, 3 + j, f'=IFERROR(IF(INDEX({a},MATCH({K},{b},0))>0,INDEX({a},MATCH({K},{b},0)),""),"")', NUM)
        if j in sg and j not in vv: c.fill = PatternFill('solid', fgColor='F8D7D7')
    A, T = CL(K0), CL(K0 + 3); put(wpa, r, K0, f'=COUNT(C{r}:{LC}{r})', align='center'); put(wpa, r, K0 + 1, len(sg), inp=True, align='center'); put(wpa, r, K0 + 2, len([j for j in sg if j not in vv]), inp=True, align='center')
    put(wpa, r, K0 + 3, f'=SUM(C{r}:{LC}{r})', NUM); put(wpa, r, K0 + 4, f'=IF({A}{r}=0,"",{T}{r}/{A}{r})', NUM); f = '"—"'
    for c in range(3, 3 + NC): f = f'IF(ISNUMBER({CL(c)}{r}),${CL(c)}$4,{f})'
    put(wpa, r, K0 + 5, '=' + f)
put(wpa, lastr + 1, 2, 'Players who scored', bold=True)
for c in range(3, 3 + NC): put(wpa, lastr + 1, c, f'=COUNT({CL(c)}5:{CL(c)}{lastr})', bold=True, align='center')
for c, fm in ((K0, None), (K0 + 1, None), (K0 + 2, None), (K0 + 3, NUM)): put(wpa, lastr + 1, c, f'=SUM({CL(c)}5:{CL(c)}{lastr})', fm, bold=True)
band(wpa, lastr + 3, 'Chart', K0 + 5); ch = BarChart(); ch.type = 'col'; ch.title = 'Players who scored per battle'; ch.style = 10; ch.legend = None; ch.height = 7.5; ch.width = 20; ch.y_axis.scaling.min = 0
ch.add_data(Reference(wpa, min_col=3, max_col=2 + NC, min_row=lastr + 1), from_rows=True, titles_from_data=False); ch.set_categories(Reference(wpa, min_col=3, max_col=2 + NC, min_row=4)); ch.series[0].graphicalProperties.solidFill = NAVY; wpa.add_chart(ch, f'A{lastr + 4}')
widths(wpa, {'A': 6, 'B': 22, **{CL(c): 12 for c in range(3, 3 + NC)}, CL(K0): 11, CL(K0 + 1): 11, CL(K0 + 2): 12, CL(K0 + 3): 14, CL(K0 + 4): 13, CL(K0 + 5): 14}); wpa.freeze_panes = 'C5'

# ---------------------------------------------------------------- Overview
ov = wb.create_sheet('Overview', 0)
title(ov, f'🗡️ {EV} — Battle Report · {OWNF}', f"{'Both legions' if two else 'Legion ' + LEGS[0]} of the {CUR} {D0.year} battle{', compared with the previous one' if PAST else ''}.")
hdr(ov, 4, 1, ['Metric'] + [f'Legion {k}' for k in LEGS] + (['Both legions'] if two else []))
def rg(L, col, a, z): return f"'{L} Players'!${col}${INFO[L][a]}:${col}${INFO[L][z]}"
B = lambda L, c: f"='{L} Battle'!{c}"; G = lambda L: BAT['legions'][L[1]]
rows = [('Date', lambda L: DATE, None, 0), ('Tier' + (' and round' if SUMMIT else ''), lambda L: G(L)['tier'] + (f" · {G(L).get('round', '')}" if SUMMIT else ''), None, 0), ('Result', lambda L: B(L, 'A9'), None, 0), ('Opponent', lambda L: B(L, 'B10') + f"&\" (\"&'{L} Battle'!C10&\")\"", None, 0),
        (f'{OWNT} total points', lambda L: B(L, 'E9'), NUM, 1), ('Opponent points', lambda L: B(L, 'E10'), NUM, 1), ('Lead (+) / gap (−)', lambda L: B(L, 'E17'), SG, 1), ('Control Rewards', lambda L: B(L, 'B15'), NUM, 1), ('Gathering Rewards', lambda L: B(L, 'C15'), NUM, 1),
        ('Loot Rewards', lambda L: B(L, 'D15'), NUM, 1), ('KO Rewards', lambda L: B(L, 'F15'), NUM, 1), ('Swordshrine control', lambda L: B(L, 'G15'), None, 0), ('Sieges by Mercenaries', lambda L: B(L, 'B26'), NUM, 1),
        ('Players who scored', lambda L: f"=COUNTIF({rg(L, 'D', 'p0', 'p1')},\">0\")", NUM, 1), ('Registered Join + Substitute', lambda L: f"=COUNTA({rg(L, 'B', 'g0', 'g1')})", NUM, 1), ('Registered but did not score', lambda L: f"=COUNTIF({rg(L, 'G', 'g0', 'g1')},\"❌*\")", NUM, 1),
        ('Average points / player', lambda L: f"='{L} Players'!D{INFO[L]['p1'] + 2}", NUM, 0)]
for i, (m, fn, fmt, both) in enumerate(rows):
    r = 5 + i; put(ov, r, 1, m, bold=True)
    for j, L in enumerate(LL): put(ov, r, 2 + j, fn(L), fmt, inp=i < 2, align='right')
    if two: put(ov, r, 4, f'=B{r}+C{r}' if both else '—', fmt, align='right')
r = 6 + len(rows)
for L in LL:
    I = INFO[L]; band(ov, r, f'Legion {L[1]} — Top 3 by points', 4); hdr(ov, r + 1, 1, ['Player', 'Points', f'% of {OWNT}'])
    for i in range(I['top']):
        q_ = I['p0'] + i; put(ov, r + 2 + i, 1, f"='{L} Players'!A{q_}&\"  \"&'{L} Players'!B{q_}"); put(ov, r + 2 + i, 2, f"='{L} Players'!D{q_}", NUM); put(ov, r + 2 + i, 3, f"='{L} Players'!E{q_}", PCT)
    r += 6
    if not I['prev']: continue
    band(ov, r, f"Legion {L[1]} — Movers vs previous battle ({I['prev']})", 4); hdr(ov, r + 1, 2, ['Player', 'Δ Points']); a, b, c = (rg(L, x, 'c0', 'c1') for x in 'GBJ')
    for q_, (m, fx) in enumerate((('Biggest improvement', 'MAX'), ('Biggest drop', 'MIN'))):
        put(ov, r + 2 + q_, 1, m, bold=True); put(ov, r + 2 + q_, 2, f'=IF(COUNT({a})=0,"—",INDEX({b},MATCH({fx}({a}),{a},0)))', align='right'); put(ov, r + 2 + q_, 3, f'=IF(COUNT({a})=0,"",{fx}({a}))', SG)
    put(ov, r + 4, 1, 'Players new in this legion', bold=True); put(ov, r + 4, 2, f'=COUNTIF({c},"New")'); put(ov, r + 5, 1, 'Players who scored before and not now', bold=True); put(ov, r + 5, 2, f'=COUNTIF({c},"Did not score")'); r += 7
if PWR:
    band(ov, r, f'Power Ranking ({RD})', 4); X = lambda c: f"'Power Ranking'!${c}${w0}:${c}${w1}"
    pr = [('Members', f'=COUNT({X("F")})', NUM), ('Total power', f'=SUM({X("F")})', NUM), ('Strongest member', f'=INDEX({X("B")},1)', None)]
    if pb: pr += [(f'Biggest rise since {PBD}', f'=IF(COUNT({X("G")})=0,"—",INDEX({X("B")},MATCH(MAX({X("G")}),{X("G")},0))&" ("&TEXT(MAX({X("G")}),"+#,##0;-#,##0")&")")', None), (f'New since {PBD} / no longer listed', f'=COUNTIF({X("K")},"New")&" / {len(gone)}"', None)]
    for i, (m, f, fm) in enumerate(pr): put(ov, r + 1 + i, 1, m, bold=True); put(ov, r + 1 + i, 2, f, fm, align='right')
    r += 2 + len(pr)
band(ov, r, 'Tabs', 4); tb = ' / '.join(LL)
for i, (a, b) in enumerate([(f'{tb} Battle', 'Result, points by category, MVPs, comparison with the previous battle'), (f'{tb} Players', 'Personal Relic Points, sign-ups and who scored, player-by-player comparison'), ('Participation', 'Points per battle for every member')]
                           + ([('Power Ranking', 'Every member by power, and the change since the last one')] if PWR else []) + ([('Rewards', 'What each place, tier or bracket gives')] if ARG.rewards else []) + ([] if ARG.no_names_sheet else [('Names', 'In-game name of each Player in this battle')])):
    ov.cell(r + 1 + i, 1, a).font = fnt(bold=True); ov.cell(r + 1 + i, 2, b).font = fnt()
widths(ov, {'A': 38, 'B': 32, 'C': 32, 'D': 18})

# ---------------------------------------------------------------- Rewards (optional: only with --rewards)
RWD = json.load(open(ARG.rewards, encoding='utf-8')) if ARG.rewards else None
if RWD:
    wr = wb.create_sheet('Rewards'); nc = max(len(t['columns']) for t in RWD['tables']); title(wr, '🎁 Rewards', RWD.get('note', '')); r = 4
    for t in RWD['tables']:
        band(wr, r, t['title'], nc); hdr(wr, r + 1, 1, t['columns']); r += 2
        for x in t['rows']:
            if len(x) != len(t['columns']): stop(f'rewards, "{t["title"]}": the row {x} does not have {len(t["columns"])} values')
            for c, v in enumerate(x, 1): put(wr, r, c, '—' if v is None else v, NUM if isinstance(v, (int, float)) else None, inp=True, align='center' if c > 1 else None)
            r += 1
        r += 1
    widths(wr, {'A': 16, 'B': 22, **{CL(c): 17 for c in range(3, nc + 1)}}); wr.freeze_panes = 'A4'
    wr.page_setup.orientation = 'landscape'; wr.page_setup.fitToWidth = 1; wr.page_setup.fitToHeight = 0; wr.sheet_properties.pageSetUpPr.fitToPage = True

# ---------------------------------------------------------------- Names (left out when the alliance keeps the Player Names list)
if not ARG.no_names_sheet:
    wn = wb.create_sheet('Names'); title(wn, 'Names — who is who', 'Player = the name used in every report. In-game names change often: these are the ones of this battle.')
    hdr(wn, 4, 1, ['Player', 'In the ranking', 'In the sign-up list']); a, b = {}, {}
    for L in LL:
        for n, _ in G(L)['ranking']: a.setdefault(hab(n), []).append(f'{n} ({L})')
        for x in G(L).get('signups', []): b.setdefault(hab(x[1]), []).append(f'{x[1]} ({L})')
    for i, n in enumerate(sorted({*a, *b}, key=str.lower)):
        put(wn, 5 + i, 1, n, inp=True); put(wn, 5 + i, 2, ', '.join(a.get(n, [])) or '—', inp=True); put(wn, 5 + i, 3, ', '.join(b.get(n, [])) or '—', inp=True)
    widths(wn, {'A': 24, 'B': 34, 'C': 34})

for ws in wb.worksheets: ws.sheet_view.showGridLines = False
wb.properties.creator = wb.properties.lastModifiedBy = CREDIT; wb.properties.description = ABOUT; wb.properties.keywords = 'kingshot-reports'
wb.save(ARG.out); print('saved', ARG.out, '| sheets', wb.sheetnames, '| past battles', len(PAST))
