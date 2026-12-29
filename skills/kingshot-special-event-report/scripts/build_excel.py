"""build_excel.py - the cumulative / final Excel of a special event, always rebuilt from its files.

usage:  python3 build_excel.py --event kit/events/<event> --config kit/config/alliance.json [--names names.json] [--no-names-sheet] --out OUT.xlsx
        python3 recalc.py OUT.xlsx              (must say: errors: none)

  <event>/event.json             name, dates, stages, rule, rewards, side rankings, sheets, notes   (data/event.example.json)
  <event>/history/day_<N>.json   one per day: day, date, weekday, stage, threshold, rule_counts, rule_reason, rows
                                 [[rank, "[TAG]Name", points], ...], notes [[title, text]]
                                 "names": {"in-game name": "Player"} (optional) = only for that day, when a name changes owner
  <event>/history/total.json     optional: the Total ranking {rows, notes}
  <event>/history/side_<id>.json optional: one per side ranking of event.json
  --names                        {"players": {"in-game name": "Player"}}

Only the days in history/ are built, so the same command makes the Excel of day N and the final one. Any number of stages, any
rewards, with or without rule, Total or side rankings.
"""
import argparse, glob, json, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule, DataBarRule, CellIsRule
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as L

ap = argparse.ArgumentParser()
ap.add_argument("--event", required=True); ap.add_argument("--config", required=True); ap.add_argument("--names"); ap.add_argument("--no-names-sheet", action="store_true"); ap.add_argument("--out", required=True)
A = ap.parse_args()
CFG = json.load(open(os.path.join(A.event, "event.json"))); ALL = json.load(open(A.config))["alliance"]
NAMES = dict(json.load(open(A.names)).get("players", {})) if A.names and os.path.exists(A.names) else {}
CFG.setdefault("kingdom", ALL.get("kingdom", ""))
H = os.path.join(A.event, "history")
DAYS = {}
for f in glob.glob(os.path.join(H, "day_*.json")):
    j = json.load(open(f)); DAYS[int(j["day"])] = j
day_ids = sorted(DAYS)
TOTAL = json.load(open(os.path.join(H, "total.json"))) if os.path.exists(os.path.join(H, "total.json")) else None
SIDES = []
for s in CFG.get("side_rankings", []):
    p = os.path.join(H, f"side_{s['id']}.json")
    if os.path.exists(p): SIDES.append((s, json.load(open(p))))
STAGES = CFG["stages"]; TOPN = CFG.get("top_n", 100); EV = f"{CFG['event_name']} {CFG['year']}"
OWN = "[" + ALL["tag"] + "]"
RULE = CFG.get("rule", {}).get("enabled", False)
WANT = CFG.get("sheets", ["Summary", "Final Total", "Days", "Player Tracker", "Rule Check", "Alliances", "Side",
                          "Kingdom Rule", "Names", "Data Check", "Notes & Sources"])
if A.no_names_sheet: WANT = [s for s in WANT if s != "Names"]
want = lambda s: s in WANT

F = "Calibri"; PURPLE, ORANGE, DARK, LILAC, GREY, GOLD = "7A2E0E", "E8862A", "3A1F0F", "FCEBD5", "D9D9D9", "FFF2CC"
thin = Side(style="thin", color="E3C9A8"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
def fnt(**k): k.setdefault("name", F); return Font(**k)
def fill(c): return PatternFill("solid", fgColor=c)
def banner(ws, t, s, w):
    w = max(w, 4)
    for r, txt, c, sz in [(1, t, PURPLE, 16), (2, s, ORANGE, 10)]:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=w)
        x = ws.cell(r, 1, txt); x.font = fnt(size=sz, bold=(r == 1), italic=(r == 2), color="FFFFFF")
        x.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        for col in range(1, w + 1): ws.cell(r, col).fill = fill(c)
    ws.row_dimensions[1].height = 30
def header(ws, r, cols, start=1):
    for i, h in enumerate(cols):
        c = ws.cell(r, start + i, h); c.font = fnt(bold=True, color="FFFFFF", size=10); c.fill = fill(DARK); c.border = BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[r].height = 32
def body(c, fmt=None, bold=False, color="000000", align="center", italic=False):
    c.font = fnt(size=10, bold=bold, color=color, italic=italic); c.border = BOX
    c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=(align == "left" and isinstance(c.value, str) and len(c.value) > 60))
    if fmt: c.number_format = fmt
def card(ws, row, col, label, formula, fmt="#,##0", span=2):
    ws.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col + span - 1)
    ws.merge_cells(start_row=row + 1, start_column=col, end_row=row + 1, end_column=col + span - 1)
    a = ws.cell(row, col, label); a.font = fnt(size=9, bold=True, color=PURPLE)
    b = ws.cell(row + 1, col, formula); b.font = fnt(size=14, bold=True, color=DARK); b.number_format = fmt
    for r in (row, row + 1):
        for cc in range(col, col + span):
            ws.cell(r, cc).fill = fill(LILAC); ws.cell(r, cc).border = BOX
            ws.cell(r, cc).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row + 1].height = 26
def split(tn):
    m = re.match(r"\[(.*?)\](.*)", tn)
    return ("(no alliance)", tn) if not m else ("[" + m.group(1) + "]", m.group(2))
def pname(nm, d=None): return (DAYS[d].get("names", {}).get(nm) if d in DAYS else None) or NAMES.get(nm, nm)   # history "names": {in-game: Player} only for that day (two players swapping a name)
def q(s): return "'" + s.replace("'", "''") + "'"
def own_cf(ws, rng, first, tagcol="C", rankcol="A", topn=None):
    f = f'EXACT(${tagcol}{first},"{OWN}")' + (f",${rankcol}{first}<={topn}" if topn else "")
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND({f})"], fill=fill(GOLD)))

wb = Workbook(); wb.remove(wb.active)
created = []
def sheet(name):
    ws = wb.create_sheet(name); created.append(name); return ws

# ---------------- info sheets (rewards, missions, side-event info) ----------------
BLOCK = {}
def render_info(spec):
    ws = sheet(spec["name"]); ncol = max([len(b["header"] or []) for b in spec["blocks"]] + [max([len(r) for r in b["rows"]] or [1]) for b in spec["blocks"]] + [2])
    banner(ws, spec.get("title") or spec["name"], spec.get("subtitle") or "", ncol)
    r = 4
    for b in spec["blocks"]:
        if b.get("title"):
            ws.cell(r, 1, b["title"]).font = fnt(bold=True, size=12, color=PURPLE); r += 1
        if b.get("header"): header(ws, r, b["header"]); r += 1
        first = r
        for row in b["rows"]:
            strs = [x for x in row if x is not None]
            hdrlike = not b.get("header") and len(strs) >= 2 and all(isinstance(x, str) and not x.startswith("=") for x in strs)
            if hdrlike: header(ws, r, row); r += 1; continue
            for c, x in enumerate(row):
                if x is None: continue
                if isinstance(x, str) and x.startswith("="):
                    x = re.sub(r"\{r([+-]\d+)\}", lambda m: str(r + int(m.group(1))), x)
                cell = ws.cell(r, 1 + c, x)
                isval = not (isinstance(x, str) and x.startswith("="))
                fmt = "0%" if isinstance(x, float) and x <= 1 else ("#,##0" if isinstance(x, (int, float)) else None)
                if isinstance(x, str) and x.startswith("=") and "SUM" in x and b.get("header") is None: fmt = "0%"
                body(cell, fmt=fmt, align="left" if isinstance(x, str) and not x.startswith("=") and c != 2 else "center",
                     color="0000FF" if isval and not isinstance(x, str) else "000000")
            r += 1
        if b.get("id"): BLOCK[b["id"]] = (spec["name"], first, r - 1, len(b["header"] or b["rows"][0]), b["header"] or [])
        for n in b.get("notes", []):
            ws.cell(r, 1, n).font = fnt(size=9, italic=True); r += 1
        r += 1
    ws.column_dimensions["A"].width = 46 if spec["name"] != "Rewards" else 12
    for c in range(2, ncol + 1): ws.column_dimensions[L(c)].width = 16
    if spec["name"] == "Missions": ws.column_dimensions["C"].width = 62
    if spec["name"] == "Rewards": ws.column_dimensions["A"].width = 14
    return ws
for spec in CFG.get("info_sheets", []):
    if want(spec["name"]): render_info(spec)
def brange(bid): s, a, b, n, h = BLOCK[bid]; return f"{q(s)}!$A${a}:${L(n)}${b}", h

# ---------------- Kingdom Rule ----------------
RULE_ROW = {}
if RULE:
    wk = sheet("Kingdom Rule")
    kcols = ["Day", "Date", "Stage", "Daily Threshold", "Multiplier", "Daily Limit", "Rule Counts?", "Reason"]
    banner(wk, "Kingdom-wide rule", CFG["rule"].get("text", ""), len(kcols)); header(wk, 4, kcols)
    for i, st in enumerate(STAGES):
        d = i + 1; r = 5 + i; RULE_ROW[d] = r; j = DAYS.get(d, {})
        vals = [f"Day {d}", j.get("date", ""), st, j.get("threshold"), CFG["rule"]["multiplier"], f'=IF(D{r}="","",D{r}*E{r})',
                ("Yes" if j.get("rule_counts") else "No") if j else "Pending", j.get("rule_reason", "Pending") if j else "Pending"]
        for c, v in enumerate(vals):
            body(wk.cell(r, 1 + c, v), fmt=[None, None, None, "#,##0", "0.0x", "#,##0", None, None][c], align="left" if c == 7 else "center",
                 color="0000FF" if c in (3, 4, 6, 7) else "000000")
    for c, w_ in enumerate([8, 12, 20, 14, 10, 14, 12, 70]): wk.column_dimensions[L(c + 1)].width = w_

# ---------------- Day sheets ----------------
SR = CFG.get("stage_rewards")
DAYINFO = {}; COL = {}
FIRST = 9
for d in day_ids:
    info = DAYS[d]; rows = info["rows"]; ws = sheet(f"Day {d}")
    cols = ["Rank", "In-game Name", "Alliance", "Player", "Points", f"% of Top {TOPN}", "Gap to Rank Above"]
    if RULE: cols += ["Points ÷ Threshold", f"Above {CFG['rule']['multiplier']}x Limit?", "Rule Status"]
    rew = None
    if SR and (SR.get("by_day", {}).get(str(d)) or SR.get("default")) in BLOCK:
        rew = SR.get("by_day", {}).get(str(d)) or SR["default"]; rr_, rh = brange(rew)
        cols += ["Reward Bracket"] + rh[3:]
    cols += ["Prev. Day Points", "Δ Points", "Prev. Rank", "Movement"]
    ci = {c: i + 1 for i, c in enumerate(cols)}; C = lambda name: L(ci[name]); COL[d] = ci
    lastr = FIRST + len(rows) - 1; DAYINFO[d] = (ws.title, FIRST, lastr)
    special = " / ".join(str(x[0]) for x in rows if x[0] > TOPN)
    banner(ws, f"{EV} — Day {d}: {info['stage']}", f"{info.get('weekday', '')} {info.get('date', '')} · Kingdom #{CFG.get('kingdom', '')} · Stage ranking (Top {TOPN}" + (f" + special rows {special})" if special else ")"), len(cols))
    rg = lambda col: f"${col}${FIRST}:${col}${lastr}"
    card(ws, 4, 1, f"Top {TOPN} total points", f'=SUMIFS({rg("E")},{rg("A")},"<={TOPN}")')
    card(ws, 4, 3, "#1 player", f'=INDEX({rg("D")},MATCH(1,{rg("A")},0))', fmt="@")
    card(ws, 4, 5, "#1 points", f'=INDEX({rg("E")},MATCH(1,{rg("A")},0))')
    card(ws, 4, 7, f"Cut-off rank {TOPN}", f'=IFERROR(INDEX({rg("E")},MATCH({TOPN},{rg("A")},0)),"")')
    card(ws, 4, 9, f"{OWN} players in Top {TOPN}", f'=SUMPRODUCT(EXACT({rg("C")},"{OWN}")*({rg("A")}<={TOPN}))', fmt="0")
    card(ws, 4, 11, f"{OWN} share of Top {TOPN}", f'=SUMPRODUCT(EXACT({rg("C")},"{OWN}")*({rg("A")}<={TOPN})*{rg("E")})/A5', fmt="0.0%")
    if RULE:
        rr = RULE_ROW[d]
        card(ws, 4, 13, f"Daily limit ({CFG['rule']['multiplier']}x)", f"='Kingdom Rule'!F{rr}")
        card(ws, 4, 15, f"Top {TOPN} over limit", f'=COUNTIFS({rg(C(cols[8]))},"Yes",{rg("A")},"<={TOPN}")', fmt="0")
        card(ws, 4, 17, "Rule counts?", f"='Kingdom Rule'!G{rr}", fmt="@", span=3)
        ws.merge_cells(start_row=7, start_column=1, end_row=7, end_column=len(cols))
        c = ws.cell(7, 1, f"='Kingdom Rule'!H{rr}"); c.font = fnt(size=9, italic=True, color="9C0006")
    header(ws, 8, cols)
    prev = DAYINFO.get(d - 1)
    for i, (rank, tn, pts) in enumerate(rows):
        r = FIRST + i; tag, nm = split(tn)
        v = {"Rank": rank, "In-game Name": tn, "Alliance": tag, "Player": pname(nm, d), "Points": pts,
             f"% of Top {TOPN}": f'=IF(A{r}<={TOPN},E{r}/$A$5,"")',
             "Gap to Rank Above": f'=IF(OR(A{r}=1,A{r}>{TOPN}),"",E{r-1}-E{r})' if i else '=""'}
        if RULE:
            rr = RULE_ROW[d]; lim = cols[8]; ab = C(lim)
            v["Points ÷ Threshold"] = f"=IF('Kingdom Rule'!$D${rr}=\"\",\"\",E{r}/'Kingdom Rule'!$D${rr})"
            v[lim] = f"=IF('Kingdom Rule'!$F${rr}=\"\",\"\",IF(E{r}>'Kingdom Rule'!$F${rr},\"Yes\",\"No\"))"
            v["Rule Status"] = f"=IF('Kingdom Rule'!$G${rr}<>\"Yes\",\"Excluded\",IF({ab}{r}=\"Yes\",\"Over limit\",\"OK\"))"
        if rew:
            rng, rh = brange(rew); mp = SR.get("min_points", 0); bc = C("Reward Bracket")
            v["Reward Bracket"] = f'=IFERROR(IF(AND(A{r}<=500,E{r}>={mp}),VLOOKUP(A{r},{rng},3,TRUE),""),"")'
            for k, hname in enumerate(rh[3:]): v[hname] = f'=IF({bc}{r}="","",VLOOKUP(A{r},{rng},{4 + k},TRUE))'
        if prev:
            pt, pf, pl = prev
            v["Prev. Day Points"] = f"=IFERROR(INDEX({q(pt)}!$E${pf}:$E${pl},MATCH(D{r},{q(pt)}!$D${pf}:$D${pl},0)),\"New\")"
            pp = C("Prev. Day Points"); pr = C("Prev. Rank")
            v["Δ Points"] = f'=IF(ISNUMBER({pp}{r}),E{r}-{pp}{r},"")'
            v["Prev. Rank"] = f"=IFERROR(INDEX({q(pt)}!$A${pf}:$A${pl},MATCH(D{r},{q(pt)}!$D${pf}:$D${pl},0)),\"—\")"
            v["Movement"] = f'=IF(ISNUMBER({pr}{r}),IF({pr}{r}>A{r},"▲ "&({pr}{r}-A{r}),IF({pr}{r}<A{r},"▼ "&(A{r}-{pr}{r}),"=")),"New")'
        else:
            v["Prev. Day Points"] = "n/a (first day)"
        fm = {"Rank": "0", "Points": "#,##0", f"% of Top {TOPN}": "0.00%", "Gap to Rank Above": "#,##0", "Points ÷ Threshold": "0.0x",
              "Prev. Day Points": "#,##0", "Δ Points": "+#,##0;-#,##0;0", "Prev. Rank": "0"}
        for name, col in ci.items():
            val = v.get(name, "")
            body(ws.cell(r, col, val), fmt=fm.get(name, "#,##0" if name in (rh[3:] if rew else []) else None),
                 align="left" if name in ("In-game Name", "Player") else "center",
                 color="0000FF" if name in ("Rank", "In-game Name", "Points") else "000000", bold=(name == "Points"))
        if rank > TOPN:
            for col in range(1, len(cols) + 1):
                ws.cell(r, col).fill = fill(GREY); ws.cell(r, col).font = fnt(size=10, italic=True, color="595959")
    if special:
        ws.cell(lastr + 2, 1, f"Rows {special} are the special positions the game shows after the Top {TOPN} (greyed, not counted in Top {TOPN} totals).").font = fnt(size=9, italic=True)
    last = L(len(cols))
    if RULE: ws.conditional_formatting.add(f"{C('Rule Status')}{FIRST}:{C('Rule Status')}{lastr}", CellIsRule(operator="equal", formula=['"Over limit"'], font=fnt(color="9C0006", bold=True), fill=fill("FFC7CE")))
    own_cf(ws, f"A{FIRST}:{last}{lastr}", FIRST, topn=TOPN)
    ws.conditional_formatting.add(f"E{FIRST}:E{FIRST + TOPN - 1}", DataBarRule(start_type="num", start_value=0, end_type="max", color="F4B183"))
    for name, col in ci.items():
        ws.column_dimensions[L(col)].width = {"Rank": 7, "In-game Name": 32, "Alliance": 13, "Player": 22, "Points": 13}.get(name, 11)
    ws.freeze_panes = f"C{FIRST}"; ws.auto_filter.ref = f"A8:{last}{lastr}"

# ---------------- Player Tracker ----------------
players = {}
for d in day_ids:
    for rank, tn, pts in DAYS[d]["rows"]:
        tag, nm = split(tn); p = pname(nm, d)
        e = players.setdefault(p, dict(tag=tag, names=[], tot=0))
        if tn not in e["names"]: e["names"].append(tn)
        e["tot"] += pts; e["tag"] = tag
order = sorted(players, key=lambda p: -players[p]["tot"])
NS = len(STAGES)
tcols = ["Player", "Alliance", "In-game Name(s)"] + [f"Day {d} Points" for d in range(1, NS + 1)] + [f"Day {d} Rank" for d in range(1, NS + 1)] + \
        ["Days Listed", "Sum of Days", "Avg per Day Listed", "Best Rank", "Stage Gems Earned", "Sort Key"]
if TOTAL: tcols += ["Official Total", "Total Rank"]
TI = {c: i + 1 for i, c in enumerate(tcols)}; T = lambda n: L(TI[n])
PT = "'Player Tracker'"
if want("Player Tracker") or want("Summary") or want("Rule Check") or want("Final Total"):
    wt = sheet("Player Tracker")
    banner(wt, f"Player Tracker — {EV}", "One row per player (stable name). Points and ranks pulled from each day sheet.", len(tcols))
    header(wt, 4, tcols)
    P1, PN, R1, RN = T("Day 1 Points"), T(f"Day {NS} Points"), T("Day 1 Rank"), T(f"Day {NS} Rank")
    for i, p in enumerate(order):
        r = 5 + i; e = players[p]
        body(wt.cell(r, 1, p), align="left", bold=True); body(wt.cell(r, 2, e["tag"])); body(wt.cell(r, 3, " / ".join(e["names"])), align="left")
        for d in range(1, NS + 1):
            cp, cr = wt.cell(r, TI[f"Day {d} Points"]), wt.cell(r, TI[f"Day {d} Rank"])
            if d in DAYINFO:
                t, f1, f2 = DAYINFO[d]
                cp.value = f"=IFERROR(INDEX({q(t)}!$E${f1}:$E${f2},MATCH($A{r},{q(t)}!$D${f1}:$D${f2},0)),\"\")"
                cr.value = f"=IFERROR(INDEX({q(t)}!$A${f1}:$A${f2},MATCH($A{r},{q(t)}!$D${f1}:$D${f2},0)),\"\")"
            body(cp, fmt="#,##0"); body(cr, fmt="0")
        gparts = []
        for d, (t, f1, f2) in DAYINFO.items():
            if "Gems" in COL[d]:
                g = L(COL[d]["Gems"]); gparts.append(f"IFERROR(INDEX({q(t)}!${g}${f1}:${g}${f2},MATCH($A{r},{q(t)}!$D${f1}:$D${f2},0))*1,0)")
        vals = [(f"=COUNT({P1}{r}:{PN}{r})", "0"), (f"=SUM({P1}{r}:{PN}{r})", "#,##0"),
                (f'=IF({T("Days Listed")}{r}=0,"",{T("Sum of Days")}{r}/{T("Days Listed")}{r})', "#,##0"),
                (f'=IF({T("Days Listed")}{r}=0,"",MIN({R1}{r}:{RN}{r}))', "0"), ("=" + ("+".join(gparts) if gparts else "0"), "#,##0"),
                (f"={T('Sum of Days')}{r}+(10000-ROW())/100000", "0.00000")]
        for j, (v, fm) in enumerate(vals): body(wt.cell(r, TI["Days Listed"] + j, v), fmt=fm, bold=(j == 1))
    lt = 4 + len(order)
    own_cf(wt, f"A5:{L(len(tcols))}{lt}", 5, tagcol="B")
    wt.conditional_formatting.add(f"{T('Sum of Days')}5:{T('Sum of Days')}{lt}", DataBarRule(start_type="num", start_value=0, end_type="max", color="F4B183"))
    wt.column_dimensions["A"].width = 22; wt.column_dimensions["B"].width = 13; wt.column_dimensions["C"].width = 32
    for c in range(4, len(tcols) + 1): wt.column_dimensions[L(c)].width = 11
    wt.freeze_panes = "D5"; wt.auto_filter.ref = f"A4:{L(len(tcols))}{lt}"

# ---------------- Final Total ----------------
FF = 9
if TOTAL:
    FIN = TOTAL["rows"]; FL = FF + len(FIN) - 1
    wf = sheet("Final Total")
    fcols = ["Rank", "In-game Name", "Alliance", "Player", "Total Points", f"% of Top {TOPN}", "Gap to Rank Above",
             f"Sum of Daily Top-{TOPN} Points", f"Points Outside Daily Top {TOPN}", "Days in Daily Ranking"]
    trw = CFG.get("total_rewards")
    if trw in BLOCK: trng, trh = brange(trw); fcols += ["Reward Bracket"] + trh[3:]
    side_pts = [(sx, d_) for sx, d_ in SIDES if sx["kind"] == "personal" and sx.get("in_final_total") and want("Side")]
    fcols += [f"{sx['sheet']} Points" for sx, _ in side_pts]
    banner(wf, f"{EV} — Final Total Ranking", f"Kingdom #{CFG.get('kingdom', '')} · Leaderboard › Total after the event · rewards mailed after the event", len(fcols))
    rg = lambda col: f"${col}${FF}:${col}${FL}"
    card(wf, 4, 1, f"Top {TOPN} total points", f'=SUMIFS({rg("E")},{rg("A")},"<={TOPN}")')
    card(wf, 4, 3, "Champion", f'=INDEX({rg("D")},MATCH(1,{rg("A")},0))', fmt="@")
    card(wf, 4, 5, "Champion points", f'=INDEX({rg("E")},MATCH(1,{rg("A")},0))')
    card(wf, 4, 7, f"Cut-off rank {TOPN}", f'=IFERROR(INDEX({rg("E")},MATCH({TOPN},{rg("A")},0)),"")')
    card(wf, 4, 9, f"{OWN} players in Top {TOPN}", f'=SUMPRODUCT(EXACT({rg("C")},"{OWN}")*({rg("A")}<={TOPN}))', fmt="0")
    card(wf, 4, 11, f"{OWN} share of Top {TOPN}", f'=SUMPRODUCT(EXACT({rg("C")},"{OWN}")*({rg("A")}<={TOPN})*{rg("E")})/A5', fmt="0.0%")
    card(wf, 4, 13, f"{OWN} in Top 10", f'=SUMPRODUCT(EXACT({rg("C")},"{OWN}")*({rg("A")}<=10))', fmt="0")
    wf.merge_cells(start_row=7, start_column=1, end_row=7, end_column=len(fcols))
    wf.cell(7, 1, "Sum of daily points counts only the days the player appeared in the daily ranking with a mapped name; the rest of the Total comes from days outside those rows.").font = fnt(size=9, italic=True, color="9C0006")
    header(wf, 8, fcols)
    for i, (rank, tn, pts) in enumerate(FIN):
        r = FF + i; tag, nm = split(tn)
        vals = [rank, tn, tag, pname(nm), pts, f'=IF(A{r}<={TOPN},E{r}/$A$5,"")', f'=IF(OR(A{r}=1,A{r}>{TOPN}),"",E{r-1}-E{r})' if i else '=""',
                f"=IFERROR(INDEX({PT}!${T('Sum of Days')}$5:${T('Sum of Days')}$2000,MATCH(D{r},{PT}!$A$5:$A$2000,0)),0)", f"=E{r}-H{r}",
                f"=IFERROR(INDEX({PT}!${T('Days Listed')}$5:${T('Days Listed')}$2000,MATCH(D{r},{PT}!$A$5:$A$2000,0)),0)"]
        if trw in BLOCK: vals += [f'=IFERROR(VLOOKUP(A{r},{trng},{k},TRUE),"")' for k in range(3, len(trh) + 1)]
        for sx, d_ in side_pts:
            sa = 9; sb = sa + len(d_["rows"]) - 1; sn = q(sx["sheet"])
            vals.append(f'=IFERROR(INDEX({sn}!$E${sa}:$E${sb},MATCH(D{r},{sn}!$D${sa}:$D${sb},0)),"")')
        for j, v in enumerate(vals):
            body(wf.cell(r, 1 + j, v), fmt=["0", None, None, None, "#,##0", "0.00%", "#,##0", "#,##0", "#,##0", "0"][j] if j < 10 else (None if j == 10 else "#,##0"),
                 align="left" if j in (1, 3) else "center", color="0000FF" if j in (0, 1, 4) else "000000", bold=(j == 4))
        if rank > TOPN:
            for j in range(len(fcols)): wf.cell(r, 1 + j).fill = fill(GREY); wf.cell(r, 1 + j).font = fnt(size=10, italic=True, color="595959")
    own_cf(wf, f"A{FF}:{L(len(fcols))}{FL}", FF, topn=TOPN)
    wf.conditional_formatting.add(f"E{FF}:E{FF + TOPN - 1}", DataBarRule(start_type="num", start_value=0, end_type="max", color="F4B183"))
    for j in range(len(fcols)): wf.column_dimensions[L(j + 1)].width = {0: 7, 1: 32, 2: 13, 3: 22, 4: 14}.get(j, 12)
    wf.freeze_panes = f"C{FF}"; wf.auto_filter.ref = f"A8:{L(len(fcols))}{FL}"
    if "Player Tracker" in created:
        oc, orc = TI["Official Total"], TI["Total Rank"]
        for i in range(len(order)):
            r = 5 + i
            body(wt.cell(r, oc, f"=IFERROR(INDEX('Final Total'!$E${FF}:$E${FL},MATCH($A{r},'Final Total'!$D${FF}:$D${FL},0)),\"\")"), fmt="#,##0")
            body(wt.cell(r, orc, f"=IFERROR(INDEX('Final Total'!$A${FF}:$A${FL},MATCH($A{r},'Final Total'!$D${FF}:$D${FL},0)),\"\")"), fmt="0")

# ---------------- Rule Check ----------------
RD = [d for d in day_ids if RULE and DAYS[d].get("rule_counts")]
if RD and want("Rule Check"):
    wr = sheet("Rule Check")
    rcols = ["Player", "Alliance"] + sum([[f"Day {d} Rank", f"Day {d} Points", f"Day {d} Over By"] for d in RD], []) + ["Days Over Limit", "Max Over By"]
    banner(wr, f"Rule Check — kingdom limit ({CFG['rule']['multiplier']}x the daily threshold)", "Only the days the rule counts (" + ", ".join(f"Day {d}" for d in RD) + "). No tolerance: 1 point over = over the limit.", len(rcols))
    who = [p for p in order if any(pname(split(tn)[1], d) == p for d in RD for _, tn, _ in DAYS[d]["rows"])]
    RF = 9; RL = RF + len(who) - 1; n = len(rcols); dc = L(n - 1)
    card(wr, 4, 1, "Players over limit (any counted day)", f'=COUNTIF({dc}{RF}:{dc}{RL},">0")', fmt="0", span=3)
    card(wr, 4, 4, f"{OWN} players over limit", f'=SUMPRODUCT(EXACT(B{RF}:B{RL},"{OWN}")*({dc}{RF}:{dc}{RL}>0))', fmt="0", span=3)
    card(wr, 4, 7, "Over limit on every counted day", f'=COUNTIF({dc}{RF}:{dc}{RL},{len(RD)})', fmt="0", span=3)
    wr.merge_cells(start_row=7, start_column=1, end_row=7, end_column=n)
    wr.cell(7, 1, "Every player seen in the daily ranking on a counted day. Over By = points above that day's limit (blank = within the limit or not listed).").font = fnt(size=9, italic=True, color="9C0006")
    header(wr, 8, rcols)
    for i, p in enumerate(who):
        r = RF + i; body(wr.cell(r, 1, p), align="left", bold=True); body(wr.cell(r, 2, players[p]["tag"])); overs = []
        for k, d in enumerate(RD):
            t, f1, l1 = DAYINFO[d]; c0 = 3 + 3 * k; lim = f"'Kingdom Rule'!$F${RULE_ROW[d]}"
            body(wr.cell(r, c0, f"=IFERROR(INDEX({q(t)}!$A${f1}:$A${l1},MATCH($A{r},{q(t)}!$D${f1}:$D${l1},0)),\"\")"), fmt="0")
            body(wr.cell(r, c0 + 1, f"=IFERROR(INDEX({q(t)}!$E${f1}:$E${l1},MATCH($A{r},{q(t)}!$D${f1}:$D${l1},0)),\"\")"), fmt="#,##0")
            body(wr.cell(r, c0 + 2, f'=IF(ISNUMBER({L(c0+1)}{r}),IF({L(c0+1)}{r}>{lim},{L(c0+1)}{r}-{lim},""),"")'), fmt="#,##0", color="9C0006")
            overs.append(f"{L(c0+2)}{r}")
        body(wr.cell(r, n - 1, "=" + "+".join(f"ISNUMBER({o})*1" for o in overs)), fmt="0", bold=True)
        body(wr.cell(r, n, f'=IF({dc}{r}=0,"",MAX({",".join(overs)}))'), fmt="#,##0")
    wr.conditional_formatting.add(f"{dc}{RF}:{dc}{RL}", CellIsRule(operator="greaterThan", formula=["0"], fill=fill("FFC7CE"), font=fnt(color="9C0006", bold=True)))
    own_cf(wr, f"A{RF}:{L(n)}{RL}", RF, tagcol="B")
    for j in range(n): wr.column_dimensions[L(j + 1)].width = 22 if j == 0 else 12
    wr.freeze_panes = f"C{RF}"; wr.auto_filter.ref = f"A8:{L(n)}{RL}"

# ---------------- Alliances ----------------
if want("Alliances") and day_ids:
    wa = sheet("Alliances"); tot = {}
    for d in day_ids:
        for rk, tn, p in DAYS[d]["rows"]:
            if rk <= TOPN: tot[split(tn)[0]] = tot.get(split(tn)[0], 0) + p
    tags = sorted(tot, key=lambda t: -tot[t])
    acols = ["Alliance (case-sensitive)"] + sum([[f"Day {d} Players", f"Day {d} Points", f"Day {d} Share"] for d in day_ids], []) + ["Total Points (days so far)", "Share"]
    banner(wa, f"Alliances in the Top {TOPN}", f"Players and points of each alliance tag among ranks 1–{TOPN}. Tags are case-sensitive.", len(acols))
    header(wa, 4, acols); lastA = 4 + len(tags)
    for i, t in enumerate(tags):
        r = 5 + i; body(wa.cell(r, 1, t), bold=True)
        for k, d in enumerate(day_ids):
            tt, f1, f2 = DAYINFO[d]; c0 = 2 + 3 * k
            cond = f"EXACT({q(tt)}!$C${f1}:$C${f2},$A{r})*({q(tt)}!$A${f1}:$A${f2}<={TOPN})"
            body(wa.cell(r, c0, f"=SUMPRODUCT({cond})"), fmt="0")
            body(wa.cell(r, c0 + 1, f"=SUMPRODUCT({cond}*{q(tt)}!$E${f1}:$E${f2})"), fmt="#,##0")
            body(wa.cell(r, c0 + 2, f"={L(c0+1)}{r}/SUM({L(c0+1)}$5:{L(c0+1)}${lastA})"), fmt="0.0%")
        ct = 2 + 3 * len(day_ids)
        body(wa.cell(r, ct, "=" + "+".join(f"{L(3+3*k)}{r}" for k in range(len(day_ids)))), fmt="#,##0", bold=True)
        body(wa.cell(r, ct + 1, f"={L(ct)}{r}/SUM({L(ct)}$5:{L(ct)}${lastA})"), fmt="0.0%")
    tr = lastA + 1; body(wa.cell(tr, 1, "Total"), bold=True)
    for col in range(2, len(acols) + 1):
        body(wa.cell(tr, col, f"=SUM({L(col)}5:{L(col)}{lastA})"), fmt="0.0%" if "Share" in acols[col - 1] else "#,##0", bold=True)
    wa.column_dimensions["A"].width = 24
    for col in range(2, len(acols) + 1): wa.column_dimensions[L(col)].width = 14
    ch = BarChart(); ch.type = "bar"; ch.style = 10; ch.title = f"Top {TOPN} points by alliance (Day {day_ids[-1]})"; ch.legend = None
    kl = len(day_ids) - 1
    ch.add_data(Reference(wa, min_col=3 + 3 * kl, min_row=4, max_row=lastA), titles_from_data=True)
    ch.set_categories(Reference(wa, min_col=1, min_row=5, max_row=lastA)); ch.height = 9; ch.width = 18
    ch.series[0].graphicalProperties.solidFill = "C0612B"; wa.add_chart(ch, f"A{tr+3}")

# ---------------- Side rankings ----------------
SIDEINFO = {}
if want("Side"):
    for s, data in SIDES:
        rows = data["rows"]; ws = sheet(s["sheet"]); a = 9; b = a + len(rows) - 1; SIDEINFO[s["id"]] = (s["sheet"], a, b, s["kind"])
        rg = lambda col: f"${col}${a}:${col}${b}"
        rew = s.get("rewards") if s.get("rewards") in BLOCK else None
        if rew: rrng, rrh = brange(rew)
        if s["kind"] == "personal":
            cols = ["Rank", "In-game Name", "Alliance", "Player", "Points", f"% of Top {len(rows)}", "Gap to Rank Above"]
            if rew: cols += ["Reward Bracket"] + rrh[3:]
            tp = s.get("target_points")
            if tp: cols += [f"{tp:,} Reached?", f"Points to {tp:,}"]
            if s.get("prize_rules"): cols += ["Prize Result"]
            est = s.get("estimates")
            if est:
                ac, vn = est.get("action", "Actions"), est.get("value", "Cost")
                cols += [f"Est. {ac} ({est['points_per_action']} pts each)", f"Max {vn} (no free {ac.lower()})"]
                if est.get("free_rate"): cols += [f"Est. Free {ac} (base rate)", f"Est. {vn} (base rate)"]
            banner(ws, s["title"], s.get("subtitle", ""), len(cols))
            card(ws, 4, 1, f"Top {len(rows)} total points", f"=SUM({rg('E')})")
            card(ws, 4, 3, "#1 player", f"=D{a}", fmt="@"); card(ws, 4, 5, "#1 points", f"=E{a}")
            if tp: card(ws, 4, 7, f"Reached {tp:,}", f'=COUNTIF({rg("E")},">={tp}")', fmt="0")
            pc = L(len(cols))
            if s.get("prize_rules"):
                pcol = L(cols.index("Prize Result") + 1); w0 = s["prize_rules"][0]["label"].split()[0]
                card(ws, 4, 9, f"{w0} prizes", f'=COUNTIF({rg(pcol)},"{w0}*")', fmt="0")
            card(ws, 4, 11, f"{OWN} in ranking", f'=SUMPRODUCT(--EXACT({rg("C")},"{OWN}"))', fmt="0")
            card(ws, 4, 13, f"{OWN} in Top 10", f'=SUMPRODUCT(EXACT({rg("C")},"{OWN}")*({rg("A")}<=10))', fmt="0")
            header(ws, 8, cols)
            for i, (rank, tn, pts) in enumerate(rows):
                r = a + i; tag, nm = split(tn)
                vals = [rank, tn, tag, pname(nm), pts, f"=E{r}/$A$5", f'=IF(A{r}=1,"",E{r-1}-E{r})' if i else '=""']
                if rew: vals += [f'=IFERROR(VLOOKUP(A{r},{rrng},{k},TRUE),"")' for k in range(3, len(rrh) + 1)]
                if tp: vals += [f'=IF(E{r}>={tp},"Yes","No")', f'=IF(E{r}>={tp},"",{tp}-E{r})']
                if s.get("prize_rules"):
                    f = '"—"'
                    for rule in reversed(s["prize_rules"]):
                        cond = f"A{r}<={rule['max_rank']}" if "max_rank" in rule else f"E{r}>={rule['min_points']}"
                        f = f'IF({cond},"{rule["label"]}",{f})'
                    vals.append("=" + f)
                if est:
                    ea = L(len(vals) + 1); vals += [f"=E{r}/{est['points_per_action']}", f"={ea}{r}*{est['value_per_action']}"]
                    if est.get("free_rate"):
                        fa = L(len(vals) + 1); vals += [f"={ea}{r}*{est['free_rate']}*{est.get('free_avg', 1)}", f"=({ea}{r}-{fa}{r})*{est['value_per_action']}"]
                for j, v in enumerate(vals):
                    body(ws.cell(r, 1 + j, v), fmt="0.00%" if j == 5 else ("#,##0" if j in (4, 6) or (isinstance(v, str) and "VLOOKUP" in v and j > 7) or cols[j].startswith(("Points to", "Est.", "Max ")) else None),
                         align="left" if j in (1, 3) else "center", color="0000FF" if j in (0, 1, 4) else "000000", bold=(j == 4))
            own_cf(ws, f"A{a}:{pc}{b}", a)
            if s.get("prize_rules"):
                pcol = L(cols.index("Prize Result") + 1)
                ws.conditional_formatting.add(f"{pcol}{a}:{pcol}{b}", FormulaRule(formula=[f'LEFT(${pcol}{a},{len(s["prize_rules"][0]["label"].split()[0])})="{s["prize_rules"][0]["label"].split()[0]}"'], fill=fill("C6EFCE"), font=fnt(color="006100", bold=True)))
            if est: ws.merge_cells(start_row=7, start_column=1, end_row=7, end_column=len(cols)); ws.cell(7, 1, est.get("note", "Estimates, not real values.")).font = fnt(size=9, italic=True, color="9C0006")
            ws.conditional_formatting.add(f"E{a}:E{b}", DataBarRule(start_type="num", start_value=0, end_type="max", color="F4B183"))
            for j in range(len(cols)): ws.column_dimensions[L(j + 1)].width = {0: 7, 1: 32, 2: 12, 3: 22, 4: 13}.get(j, 12)
            ws.freeze_panes = f"C{a}"; ws.auto_filter.ref = f"A8:{pc}{b}"
        else:
            cols = ["Rank", "Alliance", "Tag", "Points", "% of Total", "Gap to Rank Above"]
            if rew: cols += ["Reward Bracket"] + rrh[3:]
            mem = SIDEINFO.get(s.get("members_from"))
            if mem: cols += ["Members in Personal Ranking", "Their Personal Points", "Top Contributor"]
            banner(ws, s["title"], s.get("subtitle", ""), len(cols))
            card(ws, 4, 1, "Winner", f"=B{a}", fmt="@", span=3); card(ws, 4, 4, "Winner points", f"=D{a}")
            card(ws, 4, 6, "Lead over #2", f"=D{a}-D{a+1}" if len(rows) > 1 else "=0"); card(ws, 4, 8, "Alliances ranked", f"=COUNTA(A{a}:A{b})", fmt="0")
            card(ws, 4, 10, f"{OWN} share of total", f'=SUMPRODUCT(EXACT({rg("C")},"{OWN}")*{rg("D")})/SUM({rg("D")})', fmt="0.0%")
            ws.merge_cells(start_row=7, start_column=1, end_row=7, end_column=len(cols))
            ws.cell(7, 1, "Alliance points ≈ sum of its members' personal points (small differences: members outside the personal ranking or who changed alliance).").font = fnt(size=9, italic=True, color="9C0006")
            header(ws, 8, cols)
            for i, (rank, tn, pts) in enumerate(rows):
                r = a + i; tag, nm = split(tn)
                vals = [rank, tn, tag, pts, f"=D{r}/SUM($D${a}:$D${b})", f'=IF(A{r}=1,"",D{r-1}-D{r})' if i else '=""']
                if rew: vals += [f'=IFERROR(VLOOKUP(A{r},{rrng},{k},TRUE),"")' for k in range(3, len(rrh) + 1)]
                if mem:
                    ms, ma, mb, _ = mem; pr = lambda c: f"{q(ms)}!${c}${ma}:${c}${mb}"
                    vals += [f"=SUMPRODUCT(--EXACT({pr('C')},C{r}))", f"=SUMPRODUCT(EXACT({pr('C')},C{r})*{pr('E')})",
                             f'=IFERROR(INDEX({pr("D")},MATCH(1,INDEX(EXACT({pr("C")},C{r})*1,0),0)),"")']
                for j, v in enumerate(vals):
                    body(ws.cell(r, 1 + j, v), fmt="0.0%" if j == 4 else ("#,##0" if j in (3, 5) or (j >= 6 and cols[j] not in ("Reward Bracket", "Top Contributor") and not isinstance(rows, str)) else None),
                         align="left" if j in (1,) or cols[j] in ("Top Contributor",) else "center", color="0000FF" if j in (0, 1, 3) else "000000", bold=(j == 3))
            own_cf(ws, f"A{a}:{L(len(cols))}{b}", a)
            for j in range(len(cols)): ws.column_dimensions[L(j + 1)].width = {0: 7, 1: 26, 2: 9, 3: 14}.get(j, 13)
            ws.freeze_panes = f"C{a}"
            if len(rows) >= 2:
                bc2 = BarChart(); bc2.type = "bar"; bc2.title = "Points (Top 10)"; bc2.legend = None; bc2.style = 10
                bc2.add_data(Reference(ws, min_col=4, min_row=8, max_row=min(b, a + 9)), titles_from_data=True)
                bc2.set_categories(Reference(ws, min_col=2, min_row=a, max_row=min(b, a + 9))); bc2.series[0].graphicalProperties.solidFill = ORANGE
                bc2.x_axis.scaling.orientation = "maxMin"; bc2.height = 9; bc2.width = 18; ws.add_chart(bc2, f"B{b + 3}")

# ---------------- Summary ----------------
if want("Summary"):
    ws = sheet("Summary")
    banner(ws, f"{EV} — Kingdom #{CFG.get('kingdom', '')}", f"{CFG.get('parent_event', '')} · {CFG.get('dates_utc', '')} · {len(STAGES)} daily stages" +
           (" + Total ranking" if TOTAL else "") + ("".join(f" + {s['sheet']}" for s, _ in SIDES)), 14)
    nrow = 10 + NS - 1
    card(ws, 4, 1, "Days reported", f'=COUNTIF(D10:D{nrow},">0")', fmt="0")
    if TOTAL:
        card(ws, 4, 3, "Final champion", "='Final Total'!C5", fmt="@"); card(ws, 4, 5, "Champion total", "='Final Total'!E5")
    elif day_ids:
        t1 = DAYINFO[day_ids[-1]][0]; card(ws, 4, 3, f"Day {day_ids[-1]} #1", f"={q(t1)}!C5", fmt="@"); card(ws, 4, 5, f"Day {day_ids[-1]} #1 points", f"={q(t1)}!E5")
    if "Player Tracker" in created:
        sd, dl = T("Sum of Days"), T("Days Listed")
        card(ws, 4, 7, "Leader (sum of days)", f"=INDEX({PT}!A5:A2000,MATCH(MAX({PT}!{sd}5:{sd}2000),{PT}!{sd}5:{sd}2000,0))", fmt="@")
        card(ws, 4, 9, "Leader points", f"=MAX({PT}!{sd}5:{sd}2000)"); card(ws, 4, 11, "Players tracked", f"=COUNTA({PT}!A5:A2000)", fmt="0")
    if day_ids: card(ws, 4, 13, f"{OWN} in Top {TOPN} (last day)", f"={q(DAYINFO[day_ids[-1]][0])}!I5", fmt="0")
    ws.cell(8, 1, "Day by day").font = fnt(bold=True, size=12, color=PURPLE)
    scols = ["Day", "Date", "Stage", f"Top {TOPN} Points", "#1 Player", "#1 Points", f"Rank {TOPN} Cut-off", f"{OWN} in Top {TOPN}", f"{OWN} Share"]
    if RULE: scols += ["Threshold", "Limit", f"Over Limit (Top {TOPN})", "Rule", "Note"]
    header(ws, 9, scols)
    for i in range(NS):
        d = i + 1; r = 10 + i; body(ws.cell(r, 1, f"Day {d}"), bold=True)
        if d in DAYINFO:
            t = q(DAYINFO[d][0]); j = DAYS[d]
            vals = [j.get("date", ""), j["stage"], f"={t}!A5", f"={t}!C5", f"={t}!E5", f"={t}!G5", f"={t}!I5", f"={t}!K5"]
            if RULE:
                rr = RULE_ROW[d]; vals += [f"='Kingdom Rule'!D{rr}", f"='Kingdom Rule'!F{rr}", f"={t}!O5", f"=IF('Kingdom Rule'!G{rr}=\"Yes\",\"Counts\",\"Excluded\")", f"='Kingdom Rule'!H{rr}"]
        else:
            vals = ["", STAGES[i]] + [None] * (len(scols) - 4) + ["Pending"]
        fm = [None, None, "#,##0", None, "#,##0", "#,##0", "0", "0.0%", "#,##0", "#,##0", "0", None, None]
        for jx, v in enumerate(vals):
            c = ws.cell(r, 2 + jx, v); body(c, fmt=fm[jx] if jx < len(fm) else None, align="left" if jx in (3, 12) else "center")
        ws.row_dimensions[r].height = 28
    r0 = 10 + NS + 1
    if "Player Tracker" in created:
        ws.cell(r0, 1, f"Top 10 by sum of daily points").font = fnt(bold=True, size=12, color=PURPLE)
        header(ws, r0 + 1, ["#", "Player", "Alliance", "Days Listed", "Sum of Days", "Best Rank"])
        sk = T("Sort Key")
        for i in range(10):
            r = r0 + 2 + i; m = f"MATCH(LARGE({PT}!${sk}$5:${sk}$2000,{i+1}),{PT}!${sk}$5:${sk}$2000,0)"
            vals = [i + 1] + [f"=IFERROR(INDEX({PT}!${c}$5:${c}$2000,{m}),\"\")" for c in ("A", "B", T("Days Listed"), T("Sum of Days"), T("Best Rank"))]
            for j, v in enumerate(vals): body(ws.cell(r, 1 + j, v), fmt=[None, None, None, "0", "#,##0", "0"][j], align="left" if j == 1 else "center")
        r0 += 13
    if TOTAL:
        ws.cell(r0, 1, "Final Total — Top 10").font = fnt(bold=True, size=12, color=PURPLE)
        header(ws, r0 + 1, ["#", "Player", "Alliance", "In-game Name", "Total Points"])
        for i in range(10):
            r = r0 + 2 + i; s_ = FF + i
            for j, v in enumerate([f"='Final Total'!A{s_}", f"='Final Total'!D{s_}", f"='Final Total'!C{s_}", f"='Final Total'!B{s_}", f"='Final Total'!E{s_}"]):
                body(ws.cell(r, 1 + j, v), fmt=[None, None, None, None, "#,##0"][j], align="left" if j in (1, 3) else "center")
        r0 += 13
    for sid, (sn, a, b, kind) in SIDEINFO.items():
        ws.cell(r0, 1, f"{sn} — Top 3").font = fnt(bold=True, size=12, color=PURPLE)
        header(ws, r0 + 1, ["#", "Name", "Points"])
        for i in range(3):
            r = r0 + 2 + i; pc = "D" if kind == "personal" else "B"; vc = "E" if kind == "personal" else "D"
            for j, v in enumerate([f"={q(sn)}!A{a+i}", f"={q(sn)}!{pc}{a+i}", f"={q(sn)}!{vc}{a+i}"]):
                body(ws.cell(r, 1 + j, v), fmt=[None, None, "#,##0"][j], align="left" if j == 1 else "center")
        r0 += 6
    for j, w_ in enumerate([8, 20, 18, 15, 20, 13, 14, 11, 10, 11, 12, 12, 11, 50]): ws.column_dimensions[L(j + 1)].width = w_
    if day_ids:
        bc = BarChart(); bc.type = "col"; bc.title = f"Top {TOPN} points per day"; bc.legend = None; bc.style = 10
        bc.add_data(Reference(ws, min_col=4, min_row=9, max_row=9 + NS), titles_from_data=True)
        bc.set_categories(Reference(ws, min_col=1, min_row=10, max_row=9 + NS)); bc.series[0].graphicalProperties.solidFill = ORANGE
        bc.height = 8; bc.width = 16; ws.add_chart(bc, f"H{10 + NS + 1}")

# ---------------- Names ----------------
if want("Names"):
    wn = sheet("Names")
    banner(wn, "Name mapping (in-game name → Player)", "Player = the stable name of the person. Names without a Player are kept exactly as in the game.", 4)
    header(wn, 4, ["In-game Name (no tag)", "Player"])
    used = {split(tn)[1] for d in day_ids for _, tn, _ in DAYS[d]["rows"]}
    if TOTAL: used |= {split(tn)[1] for _, tn, _ in TOTAL["rows"]}
    for s, data in SIDES:
        if s["kind"] == "personal": used |= {split(tn)[1] for _, tn, _ in data["rows"]}
    items = sorted([(k, v) for k, v in NAMES.items() if k in used and k != v], key=lambda x: (x[1].lower(), x[0].lower()))
    for i, (k, v) in enumerate(items):
        body(wn.cell(5 + i, 1, k), align="left"); body(wn.cell(5 + i, 2, v), align="left", bold=True)
        if i % 2: [setattr(wn.cell(5 + i, c), "fill", fill(LILAC)) for c in (1, 2)]
    wn.column_dimensions["A"].width = 30; wn.column_dimensions["B"].width = 24

# ---------------- Data Check ----------------
if want("Data Check"):
    wd = sheet("Data Check")
    banner(wd, "Data Check", "Integrity checks per ranking sheet. All checks should read OK.", 7)
    header(wd, 4, ["Sheet", "Rows listed", f"Ranks 1–N present", "Rank sum check", "Points in order (ties allowed)", "Duplicate players", "Status"])
    checks = [(DAYINFO[d][0], DAYINFO[d][1], DAYINFO[d][2], "E", "D", TOPN) for d in day_ids]
    if TOTAL: checks.append(("Final Total", FF, FF + len(TOTAL["rows"]) - 1, "E", "D", TOPN))
    for sid, (sn, a, b, kind) in SIDEINFO.items():
        checks.append((sn, a, b, "E" if kind == "personal" else "D", "D" if kind == "personal" else "B", b - a + 1))
    for i, (t, f1, l1, pc, nc, n) in enumerate(checks):
        r = 5 + i; tt = q(t)
        vals = [t, f"=COUNTA({tt}!A{f1}:A{l1})", f"=COUNTIFS({tt}!A{f1}:A{l1},\"<={n}\")", f"=SUMIFS({tt}!A{f1}:A{l1},{tt}!A{f1}:A{l1},\"<={n}\")",
                f"=SUMPRODUCT(--({tt}!{pc}{f1}:{pc}{l1-1}>={tt}!{pc}{f1+1}:{pc}{l1}))=ROWS({tt}!{pc}{f1}:{pc}{l1-1})",
                f"=SUMPRODUCT(--(COUNTIF({tt}!{nc}{f1}:{nc}{l1},{tt}!{nc}{f1}:{nc}{l1})>1))",
                f'=IF(AND(C{r}={n},D{r}={n*(n+1)//2},E{r},F{r}=0),"OK","CHECK")']
        for j, v in enumerate(vals): body(wd.cell(r, 1 + j, v))
    wd.conditional_formatting.add(f"G5:G{5 + len(checks)}", CellIsRule(operator="equal", formula=['"OK"'], fill=fill("C6EFCE"), font=fnt(color="006100", bold=True)))
    wd.conditional_formatting.add(f"G5:G{5 + len(checks)}", CellIsRule(operator="equal", formula=['"CHECK"'], fill=fill("FFC7CE"), font=fnt(color="9C0006", bold=True)))
    wd.column_dimensions["A"].width = 20
    for col in "BCDEFG": wd.column_dimensions[col].width = 18

# ---------------- Notes & Sources ----------------
if want("Notes & Sources"):
    wo = sheet("Notes & Sources"); banner(wo, "Notes & Sources", f"{EV} — what each sheet is based on.", 2)
    notes = list(CFG.get("notes", []))
    for d in day_ids: notes += DAYS[d].get("notes", [])
    if TOTAL: notes += TOTAL.get("notes", [])
    for s, data in SIDES: notes += data.get("notes", [])
    notes += [["Pending", p] for p in CFG.get("pending", [])]
    for i, (k, v) in enumerate(notes):
        a_ = wo.cell(4 + i, 1, k); a_.font = fnt(bold=True, color=PURPLE); a_.alignment = Alignment(vertical="top")
        b_ = wo.cell(4 + i, 2, v); b_.font = fnt(size=10); b_.alignment = Alignment(wrap_text=True, vertical="top")
    wo.column_dimensions["A"].width = 26; wo.column_dimensions["B"].width = 120

# ---------------- order & page setup ----------------
order_names = []
for s in WANT:
    if s == "Days": order_names += [DAYINFO[d][0] for d in day_ids]
    elif s == "Side": order_names += [x["sheet"] for x, _ in SIDES if x["sheet"] in created]
    elif s in created: order_names.append(s)
order_names += [n for n in created if n not in order_names]
wb._sheets = [wb[n] for n in order_names]
for s in wb.worksheets:
    s.sheet_view.showGridLines = False
    s.page_setup.orientation = "landscape"; s.page_setup.fitToWidth = 1; s.page_setup.fitToHeight = 0; s.sheet_properties.pageSetUpPr.fitToPage = True
wb.active = 0
wb.properties.creator = 'kingshot-reports by andresito-it'; wb.properties.title = f"{EV} · Kingdom {CFG['kingdom']}"
wb.properties.description = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'; wb.properties.keywords = 'kingshot-reports, andresito-it'
wb.save(A.out); print("saved", A.out, "| sheets:", ", ".join(order_names))
