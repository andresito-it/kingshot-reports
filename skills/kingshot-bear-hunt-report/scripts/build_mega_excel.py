"""Mega Bear Hall of Fame Excel, rebuilt from scratch from the Mega Bear history folder.

usage:
    python3 build_mega_excel.py --history <kit>/history_mega --out Mega_Bear_Hall_of_Fame_<...>.xlsx
    python3 recalc.py --font Arial Mega_Bear_Hall_of_Fame_<...>.xlsx

The Mega Bear is a server-wide, free-for-all bear: a host alliance invites the strongest players
of the server, so the ranking mixes players from many alliances. It is kept apart from the daily
Bear Hunt Excel and works as a "record book": champions, personal bests, records.

History file format (history_mega/mega_YYYY-MM-DD.json), one per event:
{
  "date": "2026-10-23",                 # date on the mail
  "host": "HOST",                       # host alliance tag (the tag everybody wears that day)
  "rallies": 108,
  "mail_total": 264608241096,           # Total Alliance Damage on the mail
  "players": [["[HOST]Iron·Fox·Prime", "IronFox", 19135798636], ...],   # in-game tag+name, Player, damage
  "notes": ["2,536,489,593 of damage is in the mail but not in the ranking."]   # optional
}
The ranking can add up to LESS than the mail total (damage of players who are no longer in the host
alliance when the mail arrives). It can never add up to MORE: the script stops if it does.
"""
import argparse, glob, json, os, datetime
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import DataBarRule
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as L

PURPLE, MUTED, GREEN, RED = '4A1A5C', '7F6A8A', '2E7D32', 'C62828'
GOLD, SILVER, BRONZE, LAV, CREAM = 'FFD966', 'D9D9D9', 'E6B98A', 'F7F1FA', 'F6E3A1'
thin = Side(style='thin', color='DDD3E3'); BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name='Arial', **k)
FILL = lambda c: PatternFill('solid', fgColor=c)
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
INT, DELTA, PCT, MOVE = '#,##0', '\\+#,##0;\\-#,##0;0', '0.00%', '"▲ "0;"▼ "0;\\='
LADDER = [("38.4B", 38.4e9), ("19.2B", 19.2e9), ("9.6B", 9.6e9), ("4.8B", 4.8e9), ("2.4B", 2.4e9),
          ("1.2B", 1.2e9), ("635M", 635e6), ("330M", 330e6), ("175M", 175e6), ("90M", 90e6),
          ("47M", 47e6), ("20.5M", 20.5e6), ("8.9M", 8.9e6), ("3.9M", 3.9e6), ("1.7M", 1.7e6),
          ("745K", 745e3), ("325K", 325e3), ("145K", 145e3), ("62.5K", 62.5e3), ("27.5K", 27.5e3),
          ("12K", 12e3), ("8K", 8e3), ("5K", 5e3), ("2.5K", 2.5e3)]


def tier(d):
    return next((n for n, v in LADDER if d >= v), "< 2.5K")


def tier_formula(c):
    f = '"< 2.5K"'
    for n, v in reversed(LADDER):
        f = f'IF({c}>={int(v)},"{n}",{f})'
    return '=' + f


lab = lambda d: f"{d:%b} {d.day}, {d.year}"          # Oct 23, 2026
short = lambda d: f"{d:%b} {d.day}"                     # Oct 23


def title(ws, t, sub):
    ws['A1'] = t; ws['A1'].font = F(sz=16, b=True, color=PURPLE)
    ws['A2'] = sub; ws['A2'].font = F(sz=10, color=MUTED)
    ws.sheet_view.showGridLines = False


def header(ws, row, labels, col=1):
    for i, t in enumerate(labels):
        c = ws.cell(row, col + i, t); c.font = F(b=True, color='FFFFFF'); c.fill = FILL(PURPLE); c.alignment = CENTER
    ws.row_dimensions[row].height = 32


def put(ws, r, c, v, fmt=None, bold=False, fill=None, color=None, align=None):
    x = ws.cell(r, c, v); x.font = F(b=bold, color=color); x.border = BORDER
    if fmt: x.number_format = fmt
    if fill: x.fill = FILL(fill)
    if align: x.alignment = Alignment(horizontal=align, vertical='center')
    return x


def widths(ws, w):
    for k, v in w.items():
        ws.column_dimensions[k].width = v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--history', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--no-names-sheet', action='store_true', help='leave the Names sheet out (names kept in the Player Names list)')
    a = ap.parse_args(); NO_NAMES = a.no_names_sheet
    EV = []
    for f in sorted(glob.glob(os.path.join(a.history, 'mega_*.json'))):
        e = json.load(open(f, encoding='utf-8')); e['_d'] = datetime.date.fromisoformat(e['date'])
        s = sum(int(p[2]) for p in e['players'])
        assert s <= int(e['mail_total']), f"{os.path.basename(f)}: players add up to {s:,}, MORE than the mail ({int(e['mail_total']):,})"
        names = [p[1] for p in e['players']]
        assert len(names) == len(set(names)), f"{os.path.basename(f)}: a Player appears twice"
        e['players'] = sorted(e['players'], key=lambda p: -int(p[2]))
        EV.append(e)
    assert EV, 'no Mega Bear history files found'
    EV.sort(key=lambda e: e['_d'])
    SN = {id(e): f"Mega Bear {short(e['_d'])}" for e in EV}
    wb = Workbook(); ES = wb.active; ES.title = 'Executive Summary'

    # ---------------------------------------------------------------- one sheet per event
    rng = {}
    for i, e in enumerate(EV):
        ws = wb.create_sheet(SN[id(e)]); prev = EV[i - 1] if i else None
        n = len(e['players']); last = 4 + n; D = f"$D$5:$D${last}"
        title(ws, f"Mega Bear Event — {lab(e['_d'])}",
              f"Host alliance {e['host']} · Mega Trap · FFA · server-wide event · {e['rallies']} rallies")
        cols = ['Rank', 'Game Tag', 'Player', 'Damage', 'Tier', '% of Total', 'Cumulative %', 'Gap to #1']
        if prev:
            cols += [f"Prev. Mega Bear ({short(prev['_d'])})", 'Δ Damage', 'Prev. Rank', 'Movement']
        header(ws, 4, cols)
        pd = {p[1]: (int(p[2]), k + 1) for k, p in enumerate(prev['players'])} if prev else {}
        for k, p in enumerate(e['players']):
            r = 5 + k; fill = {0: GOLD, 1: SILVER, 2: BRONZE}.get(k, LAV if k % 2 else None); top = k < 3
            put(ws, r, 1, k + 1, bold=True, fill=fill, align='center')
            put(ws, r, 2, p[0], bold=top, fill=fill); put(ws, r, 3, p[1], bold=top, fill=fill)
            put(ws, r, 4, int(p[2]), INT, bold=top, fill=fill)
            put(ws, r, 5, tier_formula(f'D{r}'), fill=fill, align='center')
            put(ws, r, 6, f'=D{r}/SUM({D})', PCT, fill=fill)
            put(ws, r, 7, f'=SUM($D$5:D{r})/SUM({D})', PCT, fill=fill)
            put(ws, r, 8, f'=$D$5-D{r}', INT, fill=fill)
            if prev:
                if p[1] in pd:
                    put(ws, r, 9, pd[p[1]][0], INT, fill=fill); put(ws, r, 10, f'=D{r}-I{r}', DELTA, fill=fill)
                    put(ws, r, 11, pd[p[1]][1], fill=fill, align='center')
                    put(ws, r, 12, f'=K{r}-A{r}', MOVE, fill=fill, align='center')
                else:
                    for c in (9, 10, 11): put(ws, r, c, None, fill=fill)
                    put(ws, r, 12, 'NEW', fill=fill, color=GREEN, bold=True, align='center')
        t = last + 1
        ws.cell(t, 3, 'Listed total').font = F(b=True); x = ws.cell(t, 4, f'=SUM(D5:D{last})'); x.number_format = INT; x.font = F(b=True)
        ws.cell(t + 1, 3, 'Mail total (Battle Overview)').font = F(); x = ws.cell(t + 1, 4, int(e['mail_total'])); x.number_format = INT; x.font = F()
        ws.cell(t + 2, 3, 'Difference').font = F(b=True); x = ws.cell(t + 2, 4, f'=D{t + 1}-D{t}'); x.number_format = INT; x.font = F(b=True)
        diff = int(e['mail_total']) - sum(int(p[2]) for p in e['players'])
        ws.cell(t + 2, 5, 'Ranking matches the mail total exactly.' if diff == 0 else
                f'{diff:,} of damage is in the mail but not in the ranking.').font = F(sz=10, color=MUTED)
        ws.conditional_formatting.add(f'D5:D{last}', DataBarRule(start_type='num', start_value=0, end_type='max', color='B39DDB'))
        ws.freeze_panes = 'A5'
        widths(ws, {'A': 7, 'B': 26, 'C': 22, 'D': 18, 'E': 9, 'F': 10, 'G': 12, 'H': 17, 'I': 18, 'J': 17, 'K': 10, 'L': 12})
        rng[id(e)] = (SN[id(e)], last)

    # ---------------------------------------------------------------- Executive Summary
    title(ES, 'Mega Bear — Server Legends Record Book',
          'Honorary record of the Mega Bear (Mega Trap, FFA): a host alliance gathers the strongest players of the '
          'server to set new personal bests. Separate from the daily Bear Hunt reports.')
    header(ES, 4, ['Event Date', 'Host', 'Players Listed', 'Rallies', 'Mail Total Damage', 'Listed Damage', 'Not in Ranking',
                   'Damage / Rally', 'Avg / Player', 'Top Damage', 'Champion', 'Players ≥ 9.6B', 'Players ≥ 19.2B'])
    for i, e in enumerate(EV):
        r = 5 + i; sn, last = rng[id(e)]; D = f"'{sn}'!D5:D{last}"; C = f"'{sn}'!C5:C{last}"
        vals = [lab(e['_d']), e['host'], f'=COUNT({D})', e['rallies'], int(e['mail_total']), f'=SUM({D})', f'=E{r}-F{r}',
                f'=E{r}/D{r}', f'=F{r}/C{r}', f'=MAX({D})', f'=INDEX({C},MATCH(J{r},{D},0))',
                f'=COUNTIF({D},">="&9600000000)', f'=COUNTIF({D},">="&19200000000)']
        fm = [None, None, None, None, INT, INT, INT, INT, INT, INT, None, None, None]
        for j, (v, f) in enumerate(zip(vals, fm)):
            put(ES, r, 1 + j, v, f, align=None if j in (0, 10) else 'center')
    lr = 4 + len(EV)
    if len(EV) > 1:
        r = lr + 1
        put(ES, r, 1, 'Change vs previous', bold=True, fill=CREAM); put(ES, r, 2, None, fill=CREAM)
        for c in range(3, 11):
            if c == 7: put(ES, r, c, None, fill=CREAM); continue
            put(ES, r, c, f'={L(c)}{lr}-{L(c)}{lr - 1}', DELTA, bold=True, fill=CREAM, align='center')
        for c in (11, 12, 13): put(ES, r, c, None, fill=CREAM)
    # podium of the latest event
    last_e = EV[-1]; sn, _ = rng[id(last_e)]; pr = lr + 3
    ES.cell(pr, 5, f"Podium — {lab(last_e['_d'])}").font = F(sz=12, b=True, color=PURPLE)
    header(ES, pr + 1, ['Place', 'Player', 'Damage', 'Tier'], col=5)
    for k, (pl, fill) in enumerate([('1st', GOLD), ('2nd', SILVER), ('3rd', BRONZE)]):
        if k >= len(last_e['players']): break
        r = pr + 2 + k
        put(ES, r, 5, pl, bold=True, fill=fill, align='center'); put(ES, r, 6, f"='{sn}'!C{5 + k}", bold=True, fill=fill)
        put(ES, r, 7, f"='{sn}'!D{5 + k}", INT, bold=True, fill=fill); put(ES, r, 8, f"='{sn}'!E{5 + k}", bold=True, fill=fill, align='center')
    # notes
    nr = pr + 7
    ES.cell(nr, 1, 'Notes').font = F(sz=12, b=True, color=PURPLE)
    notes = ['Player column uses stable Player names (config/names.json); in-game names and tags change every event.',
             'Tiers use the game ladder (38.4B, 19.2B, 9.6B, 4.8B, 2.4B, 1.2B, 635M, …).']
    # only the latest event's notes here; every event's notes are on the "Notes" sheet, so this list never grows
    notes += [f"{short(last_e['_d'])}: {n}" for n in last_e.get('notes', [])]
    if len(EV) > 1:
        notes.append('Notes of earlier Mega Bears: see the "Notes" sheet.')
    for i, n in enumerate(notes):
        ES.cell(nr + 1 + i, 1, '• ' + n).font = F(sz=10)
    ch = BarChart(); ch.type = 'col'; ch.title = 'Total damage per Mega Bear'; ch.height = 7.5; ch.width = 16; ch.legend = None
    ch.add_data(Reference(ES, min_col=5, min_row=4, max_row=lr), titles_from_data=True)
    ch.set_categories(Reference(ES, min_col=1, min_row=5, max_row=lr))
    ch.series[0].graphicalProperties.solidFill = '7B4A92'; ch.series[0].graphicalProperties.line.solidFill = '7B4A92'
    ES.add_chart(ch, f'J{pr}')
    ES.freeze_panes = 'B5'
    widths(ES, {'A': 14, 'B': 8, 'C': 9, 'D': 8, 'E': 19, 'F': 17, 'G': 15, 'H': 16, 'I': 16, 'J': 17, 'K': 18, 'L': 10, 'M': 10})

    # ---------------------------------------------------------------- Hist
    HS = wb.create_sheet('Hist')
    title(HS, 'Mega Bear History', 'Damage per player and event (one column per Mega Bear). Empty = did not take part.')
    dmg = defaultdict(dict); latest_tag = {}; best_rank = {}
    for e in EV:
        for k, p in enumerate(e['players']):
            dmg[p[1]][e['_d']] = int(p[2]); latest_tag[p[1]] = p[0]
            best_rank[p[1]] = min(best_rank.get(p[1], 999), k + 1)
    players = sorted(dmg, key=lambda p: (-max(dmg[p].values()), p.lower()))
    header(HS, 4, ['Player', 'Latest Game Tag'] + [lab(e['_d']) for e in EV])
    hrow = {}
    for i, p in enumerate(players):
        r = 5 + i; hrow[p] = r; fill = LAV if i % 2 else None
        put(HS, r, 1, p, bold=True, fill=fill); put(HS, r, 2, latest_tag[p], fill=fill)
        for j, e in enumerate(EV):
            put(HS, r, 3 + j, dmg[p].get(e['_d']), INT, fill=fill)
    HC0, HC1 = L(3), L(2 + len(EV))
    HS.freeze_panes = 'C5'
    widths(HS, {'A': 22, 'B': 26, **{L(3 + j): 16 for j in range(len(EV))}})

    # ---------------------------------------------------------------- Records (+ Champions)
    RS = wb.create_sheet('Records', 1 + len(EV))
    title(RS, 'Mega Bear Records', 'Personal best of every participant across all Mega Bears, and the champion of each event.')
    header(RS, 4, ['#', 'Player', 'Latest Game Tag', 'Events', 'Personal Best', 'PB Event', 'Tier of PB', 'Best Rank', 'Total Damage', 'Average'])
    for i, p in enumerate(players):
        r = 5 + i; hr = hrow[p]; rngp = f'Hist!{HC0}{hr}:{HC1}{hr}'
        vals = [i + 1, p, latest_tag[p], f'=COUNT({rngp})', f'=MAX({rngp})',
                f'=INDEX(Hist!${HC0}$4:${HC1}$4,MATCH(E{r},{rngp},0))', tier_formula(f'E{r}'),
                best_rank[p], f'=SUM({rngp})', f'=AVERAGE({rngp})']
        fm = [None, None, None, None, INT, None, None, None, INT, INT]
        for j, (v, f) in enumerate(zip(vals, fm)):
            put(RS, r, 1 + j, v, f, bold=(j == 1), align='center' if j in (0, 3, 5, 6, 7) else None)
    RS.conditional_formatting.add(f'E5:E{4 + len(players)}', DataBarRule(start_type='num', start_value=0, end_type='max', color='B39DDB'))
    header(RS, 4, ['Champions', 'Player', 'Damage', 'Tier'], col=12)
    for i, e in enumerate(EV):
        sn, _ = rng[id(e)]; r = 5 + i
        put(RS, r, 12, lab(e['_d']), bold=True, fill=CREAM); put(RS, r, 13, f"='{sn}'!C5", bold=True, fill=CREAM)
        put(RS, r, 14, f"='{sn}'!D5", INT, fill=CREAM); put(RS, r, 15, f"='{sn}'!E5", fill=CREAM, align='center')
    RS.freeze_panes = 'C5'
    widths(RS, {'A': 5, 'B': 22, 'C': 26, 'D': 8, 'E': 18, 'F': 14, 'G': 10, 'H': 10, 'I': 18, 'J': 17, 'K': 3, 'L': 14, 'M': 18, 'N': 17, 'O': 9})

    # ---------------------------------------------------------------- Names (optional)
    # Left out with --no-names-sheet (names kept in the shared Player Names list).
    if not NO_NAMES:
        NS = wb.create_sheet('Names')
        title(NS, 'Names', 'Game tag seen in each Mega Bear → stable Player name used in every report.')
        header(NS, 4, ['Event', 'Game Tag', 'Player', 'Status'])
        r = 5
        for e in EV:
            for p in e['players']:
                bare = p[0].split(']', 1)[-1].strip()
                same = bare == p[1]
                put(NS, r, 1, short(e['_d'])); put(NS, r, 2, p[0]); put(NS, r, 3, p[1])
                put(NS, r, 4, 'Same as tag' if same else 'Confirmed name change', fill=None if same else 'FFF2CC')
                r += 1
        NS.freeze_panes = 'A5'
        widths(NS, {'A': 12, 'B': 28, 'C': 22, 'D': 26})

    # ---------------------------------------------------------------- Data Check
    DC = wb.create_sheet('Data Check')
    title(DC, 'Data Check', 'Listed ranking vs Battle Overview mail.')
    header(DC, 4, ['Event Date', 'Rallies', 'Players Listed', 'Listed Sum', 'Mail Total', 'Difference', 'Note'])
    for i, e in enumerate(EV):
        r = 5 + i; sn, last = rng[id(e)]; D = f"'{sn}'!D5:D{last}"
        diff = int(e['mail_total']) - sum(int(p[2]) for p in e['players'])
        note = (f"OK — exact match ({len(e['players'])} players)." if diff == 0 else
                'Mail total is higher than the ranking: damage from player(s) no longer listed when the mail arrived.')
        for j, (v, f) in enumerate(zip([lab(e['_d']), e['rallies'], f'=COUNT({D})', f'=SUM({D})', int(e['mail_total']), f'=E{r}-D{r}', note],
                                       [None, None, None, INT, INT, INT, None])):
            put(DC, r, 1 + j, v, f, align=None if j == 6 else 'center')
    widths(DC, {'A': 14, 'B': 9, 'C': 10, 'D': 18, 'E': 18, 'F': 16, 'G': 80})

    # ---------------------------------------------------------------- Notes (every event, newest first)
    NT = wb.create_sheet('Notes')
    title(NT, 'Notes', 'Highlights and incidents of every Mega Bear, newest first.')
    header(NT, 4, ['Event Date', 'Note'])
    r = 5
    for k, e in enumerate(reversed(EV)):
        fill = LAV if k % 2 == 0 else None
        for n in (e.get('notes') or ['—']):
            put(NT, r, 1, lab(e['_d']), bold=True, fill=fill, align='center')
            c = put(NT, r, 2, n, fill=fill); c.alignment = Alignment(wrap_text=True, vertical='center')
            NT.row_dimensions[r].height = 15 * max(1, -(-len(n) // 125)) + 6
            r += 1
    NT.freeze_panes = 'A5'
    widths(NT, {'A': 16, 'B': 130})

    for ws in wb:
        ws.sheet_properties.tabColor = PURPLE if ws.title == 'Executive Summary' else ('B39DDB' if ws.title.startswith('Mega Bear') else '9AA5B1')
    wb.properties.creator = 'kingshot-reports by andresito-it'
    wb.properties.title = f"Mega Bear Hall of Fame · {lab(EV[-1]['_d'])}"
    wb.properties.description = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
    wb.save(a.out)
    print('saved', a.out, '| sheets', wb.sheetnames, '| events', len(EV))


if __name__ == '__main__':
    main()
