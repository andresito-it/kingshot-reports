"""Bear Hunt cumulative Excel, rebuilt from scratch from the history folder.

usage:
    python3 build_excel.py --config <kit>/config/alliance.json --history <kit>/history \
                           --tiers <skill>/data/tier_rewards.json --out Bear_Hunt_Event_<...>.xlsx \
                           --names <kit>/config/names.json
    python3 recalc.py Bear_Hunt_Event_<...>.xlsx          # fills in formula results + Calibri check

Why rebuild instead of editing last time's Excel?
    The history files (one JSON per event day) are the single source of truth. Rebuilding
    everything from them means a mistake is fixed by correcting one JSON and running again,
    and nothing depends on an old Excel being uploaded each time.

History file format (history/day_YYYY-MM-DD.json), one per event day:
{
  "date": "2026-11-30",                       # date shown in the in-game mail (not today's date)
  "bears": {
    "1": {"rallies": 123, "mail_total": 202566906466,
          "players": [["In-game name", "Player", 13117805246], ...]},
    "2": {...},
    "3": {"rallies": 60, "mail_total": 65334778356,
          "players": [["In-game name", "Player", 8091971628, "main"],      # 4th value only for Bear 3:
                      ["baby moonbeam", "baby moonbeam", 871705366, "farm"],   # "main" or "farm" alliance
                      ["Visitor", "Visitor", 512000000, "guest:XYZ"]],        # any bear: guest from alliance XYZ
          "excluded": {"player": "Player", "damage": 4211910496,          # optional: listed in the ranking
                       "note": "Left the alliance before the mail."}}    # but NOT counted in the mail total
  },
  "notes": [{"bear": "Bear 1", "type": "Incident", "note": "..."}]          # optional
}
--names (recommended): {"players": {"in-game or old name": "Player"}}. If the history still shows a person under an
old label, that label is replaced by today's Player while building, so one person never gets two rows. It prints
every label it changed; the history files are not touched. If both labels have damage in the same bear, it stops.

A day can contain 1, 2 or 3 bears. Players with 0 damage / unranked are never listed.

Guests: a player from ANOTHER alliance who joins your bear for a day (because they could not do their own)
is listed (they count in the mail total) with 4th value "guest:<their tag>", in any bear. Known guests can
also go in alliance.json -> "guests": {"Player": "XYZ"}. Guest rows are shaded lavender with
"GUEST · XYZ" in Movement and a legend under the table; Data Check and Notes & Incidents get a note by
themselves; guests are left out of Attendance, Absent & New and the main/farm split.
The sum of the listed damage must equal mail_total (minus "excluded"), or the script stops.
"""
import argparse, glob, json, os, datetime
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule, ColorScaleRule, DataBarRule
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.utils import get_column_letter as L

# ---------------------------------------------------------------- style
DARK, MID, MUTED, RED = '4A3728', '7A5C3E', '7A6A5A', 'C0392B'
BAND, GOLD, SILVER, BRONZE = 'F8F1E7', 'F6D365', 'D9DDE3', 'E8C3A0'
GREEN, BLUE = '1E8449', '2E86C1'
LAVENDER, PURPLE = 'EDE4F7', '6B3FA0'
thin = Side(style='thin', color='D8CFC4'); BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name='Calibri', **k)
FILL = lambda c: PatternFill('solid', fgColor=c)
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
FMT_INT, FMT_M, FMT_M1, FMT_PCT, FMT_PCT0 = '#,##0', '#,##0,,"M"', '#,##0.0,,"M"', '0.0%', '0%'
FMT_DAY, FMT_DM = 'ddd mmm dd', 'dd mmm'

LADDER = [("38.4B", 38.4e9), ("19.2B", 19.2e9), ("9.6B", 9.6e9), ("4.8B", 4.8e9), ("2.4B", 2.4e9),
          ("1.2B", 1.2e9), ("635M", 635e6), ("330M", 330e6), ("175M", 175e6), ("90M", 90e6),
          ("47M", 47e6), ("20.5M", 20.5e6), ("8.9M", 8.9e6), ("3.9M", 3.9e6), ("1.7M", 1.7e6),
          ("745K", 745e3), ("325K", 325e3), ("145K", 145e3), ("62.5K", 62.5e3), ("27.5K", 27.5e3),
          ("12K", 12e3), ("8K", 8e3), ("5K", 5e3), ("2.5K", 2.5e3)]


def tier(d):
    for n, v in LADDER:
        if d >= v:
            return n
    return "< 2.5K"


def longd(d): return f"{d:%A}, {d:%B} {d.day}, {d.year}"
def shortd(d): return f"{d:%b} {d.day}"


def title(ws, text, sub=None, width=None):
    ws['A1'] = text; ws['A1'].font = F(sz=16, b=True, color=DARK); ws.row_dimensions[1].height = 22
    if sub:
        ws['A2'] = sub; ws['A2'].font = F(sz=10, color=MUTED)
    ws.sheet_view.showGridLines = False


def header(ws, row, labels, col=1, height=30):
    for i, t in enumerate(labels):
        c = ws.cell(row, col + i, t)
        c.font = F(b=True, color='FFFFFF'); c.fill = FILL(DARK); c.alignment = CENTER
    ws.row_dimensions[row].height = height


def put(ws, r, c, v, fmt=None, bold=False, fill=None, align=None):
    x = ws.cell(r, c, v); x.font = F(b=bold); x.border = BORDER
    if fmt: x.number_format = fmt
    if fill: x.fill = FILL(fill)
    if align: x.alignment = Alignment(horizontal=align, vertical='center')
    return x


def widths(ws, w):
    for k, v in w.items():
        ws.column_dimensions[k].width = v


# ---------------------------------------------------------------- data
def old_labels(names_file):
    """Old label -> today's Player, from names.json. A name that is itself a Player is never replaced."""
    if not names_file:
        return {}
    m = json.load(open(names_file, encoding='utf-8')).get('players', {})
    current = set(m.values())
    return {k: v for k, v in m.items() if k != v and k not in current}


def load(history_dir, renames=None):
    days = []; renames = renames or {}; changed = {}
    for f in sorted(glob.glob(os.path.join(history_dir, 'day_*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        d['_date'] = datetime.date.fromisoformat(d['date'])
        for b, v in d['bears'].items():
            s = sum(int(p[2]) for p in v['players'])
            exc = int(v['excluded']['damage']) if v.get('excluded') else 0
            assert s - exc == int(v['mail_total']), \
                f"{os.path.basename(f)} Bear {b}: players add up to {s - exc:,} but the mail says {int(v['mail_total']):,}"
            for p in v['players']:
                if p[1] in renames:
                    changed[p[1]] = changed.get(p[1], 0) + 1; p[1] = renames[p[1]]
            if v.get('excluded') and v['excluded'].get('player') in renames:
                v['excluded']['player'] = renames[v['excluded']['player']]
            names = [p[1] for p in v['players']]
            assert len(names) == len(set(names)), f"{os.path.basename(f)} Bear {b}: a Player appears twice"
        days.append(d)
    assert days, 'no history files found'
    for old, n in sorted(changed.items()):
        print(f'old label in the history: {old} -> {renames[old]} ({n} results)')
    days.sort(key=lambda d: d['_date'])
    return days


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', required=True); ap.add_argument('--history', required=True)
    ap.add_argument('--no-rewards-sheet', action='store_true', help='leave the Tier Rewards sheet out')
    ap.add_argument('--tiers', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--no-names-sheet', action='store_true', help='leave the Names sheet out (names kept in the Player Names list)')
    ap.add_argument('--names', help='names.json: people under an old label in the history are shown under their Player')
    a = ap.parse_args(); NO_NAMES = a.no_names_sheet
    cfg = json.load(open(a.config, encoding='utf-8'))
    TAG = cfg['alliance']['tag']; ANAME = cfg['alliance']['name']; KD = cfg['alliance'].get('kingdom')
    FARM = cfg.get('farm_alliance') or None
    FTAG = FARM['tag'] if FARM else None
    TRAPS = cfg.get('traps', {"1": "Capped", "2": "Capped", "3": "FFA"})
    MODE = lambda b: f" ({TRAPS[str(b)]})" if TRAPS.get(str(b)) else ''        # empty until the user says Capped or FFA
    GT = lambda b: (cfg.get('game_trap') or {}).get(str(b), b)                 # trap number in the game, when it is not the bear's
    days = load(a.history, old_labels(a.names))

    # per bear: ordered list of (date, bear data)
    EV = {b: [(d['_date'], d['bears'][str(b)]) for d in days if str(b) in d['bears']] for b in (1, 2, 3)}
    BEARS = [b for b in (1, 2, 3) if EV[b]]
    ALL_DATES = [d['_date'] for d in days]
    LATEST = ALL_DATES[-1]
    dmg = {b: {dt: {p[1]: int(p[2]) for p in v['players']} for dt, v in EV[b]} for b in BEARS}
    # guests from other alliances: Player -> their tag (from the history and from alliance.json)
    GUEST = dict(cfg.get('guests') or {})
    for b in BEARS:
        for dt, v in EV[b]:
            for p in v['players']:
                if len(p) > 3 and str(p[3]).startswith('guest'):
                    GUEST[p[1]] = str(p[3]).split(':', 1)[1] if ':' in str(p[3]) else 'guest'
    isg = lambda p: p in GUEST
    side = {}   # latest known main/farm per Player (Bear 3)
    for dt, v in EV.get(3, []):
        for p in v['players']:
            side[p[1]] = (p[3] if len(p) > 3 else 'main')

    wb = Workbook(); wb.remove(wb.active)
    HN = {b: f'Hist Bear {b}' for b in BEARS}
    HIST = {}  # b -> dict(row of player, col of date, last row)

    # ------------------------------------------------ Hist sheets (built first: others refer to them)
    hist_ws = {}
    for b in BEARS:
        ws = Workbook.create_sheet(wb, HN[b]); hist_ws[b] = ws
        dates = [dt for dt, _ in EV[b]]
        players = sorted({p for dt in dates for p in dmg[b][dt]},
                         key=lambda p: (-sum(dmg[b][dt].get(p, 0) for dt in dates), p.lower()))
        extra = 1 if (b == 3 and FARM) else 0
        fc = 2 + extra
        title(ws, f"HISTORY · BEAR {b} · damage per player and event{MODE(b)}",
              "Each row is a player (Player name); each column is an event. Empty = did not take part.")
        labels = ['Player'] + (['Alliance (latest)'] if extra else []) + dates + ['Events', 'Attendance', 'Total', 'Average', 'Best']
        header(ws, 4, labels)
        for i in range(len(dates)):
            ws.cell(4, fc + i).number_format = FMT_DM
        lc = fc + len(dates) - 1; A, Z = L(fc), L(lc)
        rowof = {}
        for i, p in enumerate(players):
            r = 5 + i; rowof[p] = r; band = BAND if i % 2 else None
            put(ws, r, 1, p, fill=band)
            if extra:
                put(ws, r, 2, f"{GUEST[p]} (guest)" if isg(p) else (FTAG if side.get(p) == 'farm' else TAG), fill=band, align='center')
            for j, dt in enumerate(dates):
                v = dmg[b][dt].get(p)
                put(ws, r, fc + j, v, FMT_M, fill=band, align='right')
            n = len(dates)
            put(ws, r, lc + 1, f"=COUNT({A}{r}:{Z}{r})", fill=band, align='right')
            put(ws, r, lc + 2, f"={L(lc + 1)}{r}/{n}", FMT_PCT0, fill=band, align='right')
            put(ws, r, lc + 3, f"=SUM({A}{r}:{Z}{r})", FMT_M, fill=band, align='right')
            put(ws, r, lc + 4, f'=IFERROR(AVERAGE({A}{r}:{Z}{r}),"")', FMT_M, fill=band, align='right')
            put(ws, r, lc + 5, f"=MAX({A}{r}:{Z}{r})", FMT_M, fill=band, align='right')
        last = 4 + len(players)
        ws.conditional_formatting.add(f"{A}5:{Z}{last}", ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='E9B44C'))
        ws.freeze_panes = ws.cell(5, fc)
        widths(ws, {'A': 22, 'B': 11 if extra else 10.5})
        for j in range(len(dates) + 5):
            ws.column_dimensions[L(fc + j)].width = 10.5
        HIST[b] = dict(row=rowof, col={dt: fc + j for j, dt in enumerate(dates)}, last=last, dates=dates)

    def hcol(b, dt):
        c = L(HIST[b]['col'][dt]); return f"'{HN[b]}'!{c}5:{c}{HIST[b]['last']}"

    # ------------------------------------------------ Bear N sheets (latest event of each bear)
    bear_ws = {}
    for b in BEARS:
        ws = wb.create_sheet(f'Bear {b}', BEARS.index(b)); bear_ws[b] = ws
        dt, v = EV[b][-1]; prev = EV[b][-2] if len(EV[b]) > 1 else None
        rows = sorted(v['players'], key=lambda p: -int(p[2]))
        extra = 1 if (b == 3 and FARM) else 0
        dc = 4 + extra                      # damage column
        sub = f"Rallies: {v['rallies']} · " + (f"Compared with the previous event ({shortd(prev[0])})." if prev else "First event in the history: nothing to compare with yet.")
        if v.get('excluded'):
            sub += f" {v['excluded']['player']} is in the ranking but not in the mail total."
        title(ws, f"BEAR {b}{MODE(b).upper()} · TRAP {GT(b)} · {longd(dt)}", sub)
        labels = ['Rank', 'Player', 'Alliance Tag / Name'] + ([f'Alliance ({TAG} / {FTAG})'] if extra else []) + \
                 ['Exact Damage Points', '% of total', 'Cumulative %', 'Previous event damage', 'Δ damage', 'Previous rank', 'Movement', 'Score Tier']
        header(ws, 4, labels, height=34)
        n = len(rows); last = 4 + n; tot = last + 1
        D = L(dc)
        pd = {pp[1]: int(pp[2]) for pp in prev[1]['players']} if prev else {}
        prank = {p: i + 1 for i, p in enumerate(sorted(pd, key=lambda p: -pd[p]))}
        for i, p in enumerate(rows):
            r = 5 + i; pl = p[1]
            medal = {0: GOLD, 1: SILVER, 2: BRONZE}.get(i)
            put(ws, r, 1, i + 1, bold=True, fill=medal, align='center')
            put(ws, r, 2, pl, bold=medal is not None, fill=medal)
            is_farm = b == 3 and FARM and len(p) > 3 and p[3] == 'farm'
            put(ws, r, 3, (f"[{FTAG}]" if is_farm else f"[{TAG}]") + p[0])
            if extra:
                put(ws, r, 4, f"{GUEST[pl]} (guest)" if isg(pl) else (FTAG if is_farm else TAG), align='center')
            put(ws, r, dc, int(p[2]), FMT_INT)
            put(ws, r, dc + 1, f"={D}{r}/{D}${tot}", FMT_PCT)
            put(ws, r, dc + 2, f"=SUM({D}$5:{D}{r})/{D}${tot}", FMT_PCT)
            G, I = L(dc + 3), L(dc + 5)
            put(ws, r, dc + 3, pd.get(pl), FMT_INT)
            put(ws, r, dc + 4, f'=IF({G}{r}="","",{D}{r}-{G}{r})', FMT_INT)
            put(ws, r, dc + 5, prank.get(pl), align='center')
            put(ws, r, dc + 6, f'=IF({G}{r}="","NEW",IF({I}{r}>A{r},"▲ "&({I}{r}-A{r}),IF({I}{r}<A{r},"▼ "&(A{r}-{I}{r}),"=")))', align='center')
            put(ws, r, dc + 7, tier(int(p[2])), align='center')
            if isg(pl):                       # guest row: lavender (medal colour kept on rank/name), GUEST in Movement
                for c in range(3 if medal else 1, dc + 8):
                    ws.cell(r, c).fill = FILL(LAVENDER)
                x = ws.cell(r, dc + 6, f"GUEST · {GUEST[pl]}"); x.font = F(b=True, color=PURPLE)
        for c in range(1, dc + 8):
            x = ws.cell(tot, c); x.fill = FILL(DARK); x.font = F(b=True, color='FFFFFF')
        ws.cell(tot, 1, 'Total Alliance Damage (listed players)')
        ws.merge_cells(start_row=tot, start_column=1, end_row=tot, end_column=dc - 1)
        ws.cell(tot, dc, f"=SUM({D}5:{D}{last})").number_format = FMT_INT
        ws.cell(tot + 2, 1, 'In-game mail total').font = F(sz=10, color=MUTED)
        x = ws.cell(tot + 2, dc, int(v['mail_total'])); x.number_format = FMT_INT; x.font = F(b=True)
        ws.cell(tot + 3, 1, 'Check').font = F(sz=10, color=MUTED)
        if v.get('excluded'):
            X = int(v['excluded']['damage']); who = v['excluded']['player']
            f = f'=IF({D}{tot}-{X}={D}{tot + 2},"✔ Matches the mail once {who} ("&TEXT({X},"#,##0")&") is excluded","✘ Does not match: "&TEXT({D}{tot}-{X}-{D}{tot + 2},"#,##0"))'
        else:
            f = f'=IF({D}{tot}={D}{tot + 2},"✔ Matches the mail","✘ Does not match: "&TEXT({D}{tot}-{D}{tot + 2},"#,##0"))'
        ws.cell(tot + 3, dc, f).font = F(b=True)
        if any(isg(p[1]) for p in rows):
            ws.cell(tot + 5, 1, f"■ Guest from another alliance (shaded row): counted in the mail total, not in [{TAG}] attendance.").font = F(sz=9, color=PURPLE)
        M, H = L(dc + 6), L(dc + 4)
        ws.conditional_formatting.add(f"{M}5:{M}{last}", FormulaRule(formula=[f'LEFT({M}5,1)="▲"'], font=F(color=GREEN, b=True)))
        ws.conditional_formatting.add(f"{M}5:{M}{last}", FormulaRule(formula=[f'LEFT({M}5,1)="▼"'], font=F(color=RED, b=True)))
        ws.conditional_formatting.add(f"{M}5:{M}{last}", FormulaRule(formula=[f'{M}5="NEW"'], font=F(color=BLUE, b=True)))
        ws.conditional_formatting.add(f"{H}5:{H}{last}", FormulaRule(formula=[f'AND(ISNUMBER({H}5),{H}5>0)'], font=F(color=GREEN)))
        ws.conditional_formatting.add(f"{H}5:{H}{last}", FormulaRule(formula=[f'AND(ISNUMBER({H}5),{H}5<0)'], font=F(color=RED)))
        ws.conditional_formatting.add(f"{D}5:{D}{last}", DataBarRule(start_type='num', start_value=0, end_type='max', color='E9B44C'))
        ws.freeze_panes = 'C5'
        widths(ws, {'A': 7, 'B': 22, 'C': 26, **({'D': 14} if extra else {}),
                    D: 18, L(dc + 1): 10, L(dc + 2): 12, L(dc + 3): 18, L(dc + 4): 16, L(dc + 5): 10, L(dc + 6): 11, L(dc + 7): 11})

    # ------------------------------------------------ Executive Summary
    E = wb.create_sheet('Executive Summary', len(BEARS))
    title(E, 'BEAR HUNT · EXECUTIVE SUMMARY',
          f"[{TAG}] {ANAME}" + (f" · Kingdom #{KD}" if KD else "") +
          f" · Events from {shortd(ALL_DATES[0])}, {ALL_DATES[0].year} to {shortd(LATEST)}, {LATEST.year} (latest: {longd(LATEST)}). "
          "Players and damage come from the Hist sheets; rallies from the in-game mails.")
    E['A5'] = 'Date'
    col0 = {}
    for i, b in enumerate(BEARS):
        c = 2 + 5 * i; col0[b] = c
        E.cell(4, c, f"BEAR {b} · Trap {GT(b)}{MODE(b)}")
        E.merge_cells(start_row=4, start_column=c, end_row=4, end_column=c + 4)
        for k in range(5):
            x = E.cell(4, c + k); x.fill = FILL(MID); x.font = F(b=True, color='FFFFFF'); x.alignment = CENTER
    header(E, 5, ['Date'] + ['Players', 'Rallies', 'Total damage', 'Damage / rally', 'Damage / player'] * len(BEARS))
    rall = {b: {dt: v['rallies'] for dt, v in EV[b]} for b in BEARS}
    erow = {}
    for i, dt in enumerate(ALL_DATES):
        r = 6 + i; erow[dt] = r
        put(E, r, 1, dt, FMT_DAY, align='center')
        for b in BEARS:
            c = col0[b]
            for k in range(5):
                put(E, r, c + k, None, align='center')
            if dt in rall[b]:
                rng = hcol(b, dt)
                E.cell(r, c, f"=COUNT({rng})"); E.cell(r, c + 1, rall[b][dt])
                E.cell(r, c + 2, f"=SUM({rng})").number_format = FMT_M
                E.cell(r, c + 3, f"={L(c + 2)}{r}/{L(c + 1)}{r}").number_format = FMT_M1
                E.cell(r, c + 4, f"={L(c + 2)}{r}/{L(c)}{r}").number_format = FMT_M1
    last_main = 5 + len(ALL_DATES)
    r = last_main + 2
    farm_block = None
    if FARM and 3 in BEARS:
        E.cell(r, 1, f"Bear 3 · {TAG} vs {FTAG}").font = F(sz=13, b=True, color=DARK)
        header(E, r + 1, ['Date', f'{TAG} · damage', f'{FTAG} · damage', f'{FTAG} %', f'{TAG} · players', f'{FTAG} · players'])
        for i, (dt, v) in enumerate(EV[3]):
            rr = r + 2 + i
            m = [p for p in v['players'] if (p[3] if len(p) > 3 else 'main') != 'farm' and not isg(p[1])]
            f_ = [p for p in v['players'] if (p[3] if len(p) > 3 else 'main') == 'farm']
            put(E, rr, 1, dt, FMT_DAY, align='center')
            put(E, rr, 2, sum(int(p[2]) for p in m), FMT_M, align='center')
            put(E, rr, 3, sum(int(p[2]) for p in f_), FMT_M, align='center')
            put(E, rr, 4, f"=IFERROR(C{rr}/(B{rr}+C{rr}),0)", FMT_PCT, align='center')
            put(E, rr, 5, len(m), align='center'); put(E, rr, 6, len(f_), align='center')
        farm_block = (r + 2, r + 1 + len(EV[3]))
        r = r + 3 + len(EV[3])
    # notes block
    notes = [(d['_date'], n) for d in days for n in d.get('notes', [])]
    for d in days:                           # automatic guest notes
        for b in BEARS:
            v = d['bears'].get(str(b))
            if not v:
                continue
            for i, p in enumerate(sorted(v['players'], key=lambda p: -int(p[2]))):
                if isg(p[1]):
                    notes.append((d['_date'], {'bear': f'Bear {b}', 'type': 'Guest',
                                  'note': f"{p[1]} ({p[0]}, rank {i + 1}, {int(p[2]):,}) is a guest from the {GUEST[p[1]]} alliance for this event. "
                                          f"Included in the mail total, left out of [{TAG}] attendance."}))
    notes.sort(key=lambda x: x[0])
    E.cell(r, 1, 'Latest notes (full list in "Notes & Incidents")').font = F(sz=13, b=True, color=DARK)
    latest_notes = [n for dt, n in notes if dt == LATEST]
    for i, n in enumerate(latest_notes or [{'bear': '', 'note': 'No incidents in the latest event.'}]):
        E.cell(r + 1 + i, 1, (f"{n['bear']}: " if n.get('bear') else '') + n['note']).font = F(sz=10, color=MUTED)
    r = r + 3 + max(1, len(latest_notes))
    # chart data (dates as text so charts show one point per event, not a calendar axis)
    E.cell(r, 1, 'Chart data · damage in billions').font = F(b=True, color=MUTED)
    fb = bool(farm_block)
    header(E, r + 1, ['Event'] + [f'Bear {b}' for b in BEARS] + ([f'Bear 3 · {TAG}', f'Bear 3 · {FTAG}'] if fb else []), height=18)
    farm_row = {dt: farm_block[0] + i for i, (dt, _) in enumerate(EV[3])} if fb else {}
    for i, dt in enumerate(ALL_DATES):
        rr = r + 2 + i
        put(E, rr, 1, shortd(dt), align='center')
        for j, b in enumerate(BEARS):
            put(E, rr, 2 + j, f"={L(col0[b] + 2)}{erow[dt]}/1E9" if dt in rall[b] else None, '0.0', align='center')
        if fb:
            fr = farm_row.get(dt)
            put(E, rr, 2 + len(BEARS), f"=B{fr}/1E9" if fr else None, '0.0', align='center')
            put(E, rr, 3 + len(BEARS), f"=C{fr}/1E9" if fr else None, '0.0', align='center')
    cd0, cd1 = r + 1, r + 1 + len(ALL_DATES)
    ch = LineChart(); ch.title = 'Total damage per bear (billions)'; ch.height = 7.5; ch.width = 15
    ch.add_data(Reference(E, min_col=2, max_col=1 + len(BEARS), min_row=cd0, max_row=cd1), titles_from_data=True)
    ch.set_categories(Reference(E, min_col=1, min_row=cd0 + 1, max_row=cd1))
    E.add_chart(ch, f"A{cd1 + 3}")
    if fb:
        bc = BarChart(); bc.type = 'col'; bc.grouping = 'stacked'; bc.overlap = 100
        bc.title = f'Bear 3 · {TAG} vs {FTAG} (billions)'; bc.height = 7.5; bc.width = 15
        bc.add_data(Reference(E, min_col=2 + len(BEARS), max_col=3 + len(BEARS), min_row=cd0, max_row=cd1), titles_from_data=True)
        bc.set_categories(Reference(E, min_col=1, min_row=cd0 + 1, max_row=cd1))
        E.add_chart(bc, f"I{cd1 + 3}")
    E.freeze_panes = 'B6'
    widths(E, {'A': 14, **{L(c): 12.5 for c in range(2, 2 + 5 * len(BEARS))}})

    # ------------------------------------------------ Attendance
    AT = wb.create_sheet('Attendance', len(BEARS) + 1)
    title(AT, 'ATTENDANCE · every player, all bears together',
          'How many times each player took part in each bear. "Event days" counts days with at least one bear.')
    header(AT, 4, ['Player'] + [f'Bear {b}' for b in BEARS] + ['Total attendance', 'Event days', 'First seen', 'Last seen',
                   'Total damage', 'Avg damage / attendance', 'Best single result', 'Event days first→last seen',
                   'Attendance % while active', 'Event days first seen→latest', 'Attendance % to date'], height=46)
    people = defaultdict(lambda: dict(n={b: 0 for b in BEARS}, days=set(), tot=0, best=0))
    for b in BEARS:
        for dt in HIST[b]['dates']:
            for p, x in dmg[b][dt].items():
                if isg(p):
                    continue
                q = people[p]; q['n'][b] += 1; q['days'].add(dt); q['tot'] += x; q['best'] = max(q['best'], x)
    order = sorted(people, key=lambda p: (-len(people[p]['days']), -people[p]['tot'], p.lower()))
    nb = len(BEARS)
    for i, p in enumerate(order):
        r = 5 + i; q = people[p]; band = BAND if i % 2 else None
        fs, ls = min(q['days']), max(q['days'])
        tot_att = sum(q['n'].values())
        active = sum(1 for d in ALL_DATES if fs <= d <= ls); since = sum(1 for d in ALL_DATES if d >= fs)
        vals = [p] + [q['n'][b] for b in BEARS] + [tot_att, len(q['days']), fs, ls, q['tot'], q['tot'] / tot_att, q['best'],
                                                  active, len(q['days']) / active, since, len(q['days']) / since]
        fmts = [None] + [None] * nb + [None, None, 'mmm dd', 'mmm dd', FMT_M, FMT_M1, FMT_M, None, FMT_PCT0, None, FMT_PCT0]
        for j, (v, fm) in enumerate(zip(vals, fmts)):
            put(AT, r, 1 + j, v, fm, fill=band, align=None if j == 0 else 'center')
    al = 4 + len(order)
    AT.conditional_formatting.add(f"{L(2 + nb)}5:{L(2 + nb)}{al}", DataBarRule(start_type='num', start_value=0, end_type='max', color='E9B44C'))
    AT.conditional_formatting.add(f"{L(12 + nb)}5:{L(12 + nb)}{al}", ColorScaleRule(start_type='num', start_value=0, start_color='FFFFFF', end_type='num', end_value=1, end_color='A9D18E'))
    AT.freeze_panes = 'B5'
    widths(AT, {'A': 22, **{L(c): 12 for c in range(2, 14 + nb)}})

    # ------------------------------------------------ Tier Rewards
    TR = wb.create_sheet('Tier Rewards')
    tr = json.load(open(a.tiers, encoding='utf-8'))
    title(TR, 'TIER REWARDS · Personal Damage Rewards per damage tier', tr.get('source', ''))
    header(TR, 4, tr['columns'], height=46)
    for i, row in enumerate(tr['rows']):
        for j, v in enumerate(row):
            put(TR, 5 + i, 1 + j, v, align='center')
    k = 5 + len(tr['rows']) + 2
    if tr.get('items'):
        TR.cell(k, 1, 'Item key').font = F(b=True, color=DARK)
        for i, (n, d) in enumerate(tr['items'].items()):
            TR.cell(k + 1 + i, 1, n).font = F(b=True); TR.cell(k + 1 + i, 4, d).font = F(sz=10, color=MUTED)
    TR.freeze_panes = 'D5'
    widths(TR, {'A': 6, 'B': 20, 'C': 14, **{L(c): 15 for c in range(4, 4 + len(tr['columns']))}})
    if a.no_rewards_sheet: del wb['Tier Rewards']

    # ------------------------------------------------ Hist sheets go after Tier Rewards (already created; move)
    for b in BEARS:
        wb.move_sheet(HN[b], offset=len(wb.sheetnames) - 1 - wb.sheetnames.index(HN[b]))

    # ------------------------------------------------ Absent & New
    AN = wb.create_sheet('Absent & New')
    title(AN, 'ABSENT AND NEW PLAYERS', 'Compared with the previous event of each bear. Useful to spot who skipped or who is back.')
    header(AN, 4, ['Bear', 'Player', 'Damage in previous event', 'Previous rank', 'Last seen'])
    absent, new = [], []
    everseen_before = {}
    for b in BEARS:
        if len(EV[b]) < 2:
            continue
        (pdt, _), (cdt, _) = EV[b][-2], EV[b][-1]
        pv, cu = dmg[b][pdt], dmg[b][cdt]
        rk = lambda d, p: sum(1 for x in d.values() if x > d[p]) + 1
        for p in sorted([p for p in pv if p not in cu and not isg(p)], key=lambda p: -pv[p]):
            absent.append((f'Bear {b} · before {shortd(cdt)}', p, pv[p], rk(pv, p), pdt))
        for p in sorted([p for p in cu if p not in pv and not isg(p)], key=lambda p: -cu[p]):
            before = any(p in dmg[bb][d] for bb in BEARS for d in HIST[bb]['dates'] if d < cdt)
            new.append((f'Bear {b} · {shortd(cdt)}', p, cu[p], rk(cu, p), 'No (returning)' if before else 'Yes'))
    r = 5
    for row in absent or [('—', 'Nobody missing (or only one event so far)', None, None, None)]:
        for j, v in enumerate(row):
            put(AN, r, 1 + j, v, FMT_INT if j == 2 else ('mmm dd' if j == 4 else None))
        r += 1
    r += 1
    AN.cell(r, 1, 'New compared with the previous event').font = F(sz=13, b=True, color=DARK)
    header(AN, r + 1, ['Bear', 'Player', 'Damage today', 'Rank today', 'First time ever in history?'])
    r += 2
    for row in new or [('—', 'No new players', None, None, None)]:
        for j, v in enumerate(row):
            put(AN, r, 1 + j, v, FMT_INT if j == 2 else None)
        r += 1
    widths(AN, {'A': 26, 'B': 22, 'C': 24, 'D': 14, 'E': 28})

    # ------------------------------------------------ Names (optional)
    # Every in-game name and its Player. Left out with --no-names-sheet: when the alliance keeps its names in the
    # shared Player Names list, this sheet would only be a copy of it.
    if not NO_NAMES:
        NM = wb.create_sheet('Names')
        title(NM, 'NAME EQUIVALENCES', 'In-game name → Player name used in these reports. One person = one Player, whatever name they use in the game.')
        header(NM, 4, ['In-game name', 'Player', 'Bear(s)', 'First seen', 'Last seen', 'Different?'])
        seen = {}
        for b in BEARS:
            for dt, v in EV[b]:
                for p in v['players']:
                    k_ = (p[0], p[1]); s = seen.setdefault(k_, dict(b=set(), f=dt, l=dt))
                    s['b'].add(b); s['f'] = min(s['f'], dt); s['l'] = max(s['l'], dt)
        keys = sorted(seen, key=lambda k_: (k_[1].lower(), seen[k_]['f'], k_[0].lower()))
        for i, k_ in enumerate(keys):
            r = 5 + i; s = seen[k_]; band = BAND if i % 2 else None
            for j, v in enumerate([k_[0], k_[1], ', '.join(f'Bear {b}' for b in sorted(s['b'])), s['f'], s['l'], 'Yes' if k_[0] != k_[1] else '']):
                put(NM, r, 1 + j, v, 'mmm dd' if j in (3, 4) else None, fill=band)
        NM.freeze_panes = 'A5'
        widths(NM, {'A': 26, 'B': 22, 'C': 18, 'D': 12, 'E': 12, 'F': 11})

    # ------------------------------------------------ Data Check
    DCs = wb.create_sheet('Data Check')
    title(DCs, 'DATA CHECK · listed players vs in-game mail total', 'Where the two differ, the note explains why (for example a player who left before the mail).')
    header(DCs, 4, ['Date', 'Bear', 'Players listed', 'Listed damage', 'Mail total', 'Difference', 'Status', 'Note'])
    r = 5
    for d in days:
        for b in BEARS:
            if str(b) not in d['bears']:
                continue
            v = d['bears'][str(b)]; rng = hcol(b, d['_date']); band = BAND if (r - 5) % 2 else None
            vals = [d['_date'], f'Bear {b}', f"=COUNT({rng})", f"=SUM({rng})", int(v['mail_total']), f"=D{r}-E{r}",
                    f'=IF(F{r}=0,"✔ Matches",IF(H{r}<>"","ℹ See note","✘ Differs"))',
                    ' '.join(([v['excluded']['note']] if v.get('excluded') else []) +
                             [f"{p[1]} is a guest from the {GUEST[p[1]]} alliance; counted in the mail total." for p in v['players'] if isg(p[1])])]
            for j, x in enumerate(vals):
                put(DCs, r, 1 + j, x, [FMT_DAY, None, None, FMT_INT, FMT_INT, FMT_INT, None, None][j], fill=band, align=None if j == 7 else 'center')
            r += 1
    G_ = f"G5:G{r - 1}"
    DCs.conditional_formatting.add(G_, FormulaRule(formula=['LEFT(G5,1)="✔"'], font=F(color=GREEN, b=True)))
    DCs.conditional_formatting.add(G_, FormulaRule(formula=['LEFT(G5,1)="✘"'], font=F(color=RED, b=True)))
    DCs.conditional_formatting.add(G_, FormulaRule(formula=['LEFT(G5,1)="ℹ"'], font=F(color=BLUE, b=True)))
    DCs.freeze_panes = 'A5'
    widths(DCs, {'A': 14, 'B': 10, 'C': 13, 'D': 18, 'E': 18, 'F': 14, 'G': 14, 'H': 80})

    # ------------------------------------------------ Notes & Incidents
    NI = wb.create_sheet('Notes & Incidents')
    title(NI, 'NOTES & INCIDENTS', 'Anything worth remembering about an event: guests, players who left before the mail, rule breakers, odd days.')
    header(NI, 4, ['Date', 'Bear', 'Type', 'Note'])
    for i, (dt, n) in enumerate(notes or [(LATEST, {'bear': '—', 'type': '—', 'note': 'No notes yet.'})]):
        for j, v in enumerate([dt, n.get('bear', ''), n.get('type', ''), n['note']]):
            put(NI, 5 + i, 1 + j, v, FMT_DAY if j == 0 else None)
    widths(NI, {'A': 14, 'B': 12, 'C': 15, 'D': 120})

    # tab colours
    for ws in wb:
        ws.sheet_properties.tabColor = 'C9B298' if ws.title.startswith('Bear ') else (DARK if ws.title == 'Executive Summary' else '9AA5B1')
    wb.active = 0
    wb.properties.creator = 'kingshot-reports by andresito-it'
    wb.properties.title = f'Bear Hunt · [{TAG}] {ANAME} · {longd(LATEST)}'
    wb.properties.description = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
    wb.properties.keywords = 'kingshot-reports, andresito-it'
    wb.save(a.out)
    print('saved', a.out, '| sheets', wb.sheetnames, '| events', len(ALL_DATES), '| latest', LATEST)


if __name__ == '__main__':
    main()
