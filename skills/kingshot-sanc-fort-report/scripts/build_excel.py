#!/usr/bin/env python3
"""build_excel.py - Garrison_Report_Sanc_Fort_<date>.xlsx from one day file.

    python3 build_excel.py day.json [out.xlsx] [--kit kit.json] [--no-names-sheet]
    python3 recalc.py --font Arial out.xlsx                       # must end with errors: none, fonts: {'Arial'}

Everything that changes from day to day lives in day.json (invented example: data/day.example.json): buildings,
players, troops, heroes, contribution, battle reports and the highlight texts. The script stops if a building's
troops do not add up to its Squad / rally Team, or if a battle block does not add up to its Battle Overview:
correct the reading, never the totals.

kit.json -> "rules" (all optional, null = the columns and rows of that rule are left out)
  first_heroes       ["Hero A", "Hero B"]  heroes a joiner may send in the FIRST slot (no hero is accepted too)
  formation          [50, 20, 30]          infantry / cavalry / archers % asked from everyone
  troops_per_player  70000                 full march of one player

day.json
  date            "2026-12-11"
  sources         text for the Summary subtitle (optional)
  names           {"in-game name": "Player"} for the Names sheet (optional)
  buildings[]     name, power, capacity, squad, color (optional),
                  rally {captain, coords, team, sent}            coords = the ones on the rally header
                  players[] in garrison slot order:
                      player, leader (true for the rally leader), heroes [slot order], hero_levels "80/80/-",
                      garrison [[troop name, count], ...], rally [[troop name, count], ...] or null
                      (rally screen not captured: rally null for everyone and rally.sent 0)
                  contribution {player: [rank, points]}          (optional)
                  contribution_joined_after [[rank, name, points]]   in the ranking but not at capture time
                  battle {time_utc, captain, opponent, result, troops_sent, enemy_squad, injured,
                          lightly_injured, survivors, enemy_injured, enemy_lightly_injured, power_lost,
                          enemy_power_lost, label_note, players [[player, troops, kills, injured,
                          lightly injured, survivors, power lost]]}   (optional: only if the mail was sent)
                  rally_note   one line under Rally vs Garrison (optional)
                  fight / fight_note        contested building your alliance LOST: grey, out of the totals
                  defended / defended_note  contested building your alliance WON: it counts like any other capture,
                                            but the garrison was captured while under attack, so rally minus garrison
                                            is more than the rebels' damage: Status accepts anyone above the "low"
                                            limit, "Survivors - Garrison" is n/a and defended_note is written under
                                            its Rally vs Garrison block
                  no_hero_rule              true = the first-hero rule is not judged there
                  joined_after_note         note for contribution_joined_after rows instead of the default one
  Troop tiers: Rookie I, Trained II, Senior III, Veteran IV, Hardy V, Supreme IX, Apex X, Truegold XI.
  highlights      [[block title, [lines]], ...]   first block "Today", then one per building
  battle_time_note   line under the Battle Reports tables (mail time -> UTC)
  rewards_status  {building: text} for buildings fought but not won today (optional)
"""
import sys, json, datetime, argparse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import DataBarRule, CellIsRule, FormulaRule
CREDIT='kingshot-reports by andresito-it'; ABOUT='Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
_ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("day"); _ap.add_argument("out",nargs="?"); _ap.add_argument("--kit"); _ap.add_argument("--no-names-sheet",action="store_true")
ARGS=_ap.parse_args()
DAY=json.load(open(ARGS.day,encoding="utf-8"))
RULES=(json.load(open(ARGS.kit,encoding="utf-8")).get("rules") or {}) if ARGS.kit else {}
VALID=set(RULES.get("first_heroes") or []); VTXT=", ".join(RULES.get("first_heroes") or [])
FORM=RULES.get("formation"); FTXT="/".join(str(x) for x in FORM) if FORM else ""
MARCH=RULES.get("troops_per_player")
if FORM and sum(FORM)!=100: raise SystemExit("kit.json: rules.formation must add up to 100")
_d=datetime.date.fromisoformat(DAY["date"]); DATE=f"{_d.day} {_d.strftime('%b %Y')}"
OUT=ARGS.out or f"Garrison_Report_Sanc_Fort_{DAY['date']}.xlsx"
OKMIN=round((MARCH or 0)*69/70/100)*100; LOWMIN=round((MARCH or 0)*6/7/100)*100; ABOVE=f"Above {(MARCH or 0)/1000:g}k"   # losses to the rebels are normal: a little below the full march is OK
TIER={"Rookie":"I","Trained":"II","Senior":"III","Veteran":"IV","Hardy":"V","Supreme":"IX","Apex":"X","Truegold":"XI"}
def troop(name):
    t=TIER.get(name.split()[0])
    if t is None: raise SystemExit(f"Unknown troop tier: {name}")
    return (name,t)
PALETTE=["D9822B","2A9D8F","7B5EA7","C0504D","4F81BD","9BBB59","8064A2","F79646"]
# Fixed map coordinates (Battle > Ruins). The rally header shows its own coordinates: those go in Rally vs Garrison.
COORDS={"Fortress No. 1":"X:597, Y:800","Fortress No. 2":"X:400, Y:597","Fortress No. 3":"X:597, Y:400","Fortress No. 4":"X:800, Y:597",
 "Sanctuary 1":"X:237, Y:828","Sanctuary 2":"X:237, Y:606","Sanctuary 3":"X:237, Y:348","Sanctuary 4":"X:366, Y:237","Sanctuary 5":"X:588, Y:237","Sanctuary 6":"X:846, Y:237",
 "Sanctuary 7":"X:957, Y:348","Sanctuary 8":"X:957, Y:606","Sanctuary 9":"X:957, Y:828","Sanctuary 10":"X:846, Y:957","Sanctuary 11":"X:606, Y:957","Sanctuary 12":"X:366, Y:957"}
B={}; CONTRIB={}; HERB={}; EXTRA={}; BATTLE={}; RNOTE={}
JA="Joined after the capture — not in the rally or the garrison"
for i,b in enumerate(DAY["buildings"]):
    n=b["name"]
    if n not in COORDS: raise SystemExit(f"Unknown building: {n}")
    rows=[]
    for p in b["players"]:
        h=[x for x in p.get("heroes",[]) if x and x!="—"]
        rows.append((p["player"],len(h),p.get("hero_levels","—"),[(troop(t),c) for t,c in p["garrison"]],
                     [(troop(t),c) for t,c in p["rally"]] if p.get("rally") else None,1 if p.get("leader") else 0,None))
        HERB.setdefault(n,{})[p["player"]]=h
    B[n]=dict(power=b["power"],cap=b["capacity"],squad=b["squad"],color=b.get("color",PALETTE[i%len(PALETTE)]),rally=b["rally"],rows=rows)
    if b.get("defended"): B[n]["defended"]=True; B[n]["defended_note"]=b.get("defended_note","")
    if b.get("no_hero_rule"): B[n]["no_hero_rule"]=True
    if b.get("fight"): B[n]["fight"]=True; B[n]["fight_note"]=b.get("fight_note","Contested battle: troops here were lost to another alliance, not to rebels.")
    if len({r[0] for r in rows})!=len(rows): raise SystemExit(f"{n}: a player appears twice")
    if sum(r[5] for r in rows)!=1: raise SystemExit(f"{n}: exactly one player must be the rally leader")
    g=sum(sum(c for _,c in r[3]) for r in rows)
    if g!=b["squad"]: raise SystemExit(f"{n}: garrison troops add up to {g:,}, Squad says {b['squad']:,}")
    s=sum(sum(c for _,c in r[4]) for r in rows if r[4])
    if s!=b["rally"]["sent"]: raise SystemExit(f"{n}: rally troops add up to {s:,}, Team says {b['rally']['sent']:,}")
    CONTRIB[n]={k:tuple(v) for k,v in b.get("contribution",{}).items()}
    EXTRA[n]=[(e[0],e[1],e[2],b.get("joined_after_note",JA)) for e in b.get("contribution_joined_after",[])]
    if b.get("battle"): BATTLE[n]=b["battle"]
    if b.get("rally_note"): RNOTE[n]=b["rally_note"]
for bn,cm in CONTRIB.items():
    B[bn]["rows"]=[p[:7]+((cm[p[0]][1] if p[0] in cm else 0) if cm else None,) for p in B[bn]["rows"]]
names=list(B)
RANKS={bn:{k:v[0] for k,v in cm.items()} for bn,cm in CONTRIB.items()}
CUR=[None]
class _H(dict):
    def get(self,k,d=None): return HERB[CUR[0]].get(k,d)
HER=_H()
def hero_rule(p):
    h=HER.get(p[0],[])
    if B[CUR[0]].get('no_hero_rule'): return 'Rally Leader' if p[5] else 'Not applied (battle)'
    if p[5]: return 'Rally Leader (all 3 count)'
    if not h or h[0]=='—': return 'No hero (OK)'
    return 'OK' if h[0] in VALID else 'Wrong hero'
cls=lambda n:"Infantry" if "Infantry" in n else "Cavalry" if "Cavalry" in n else "Archer"
AR="Arial"; F=lambda **k:Font(name=AR,**k)
thin=Side(style="thin",color="D0D5DB"); box=Border(top=thin,bottom=thin,left=thin,right=thin)
GREY=PatternFill("solid",fgColor="F3F4F6"); C=Alignment(horizontal="center",vertical="center"); R=Alignment(horizontal="right")
BLUE=F(color="0000FF"); GREEN=F(color="008000")
def head(ws,row,cols,color="3A4552"):
    for i,c in enumerate(cols,1):
        x=ws.cell(row,i,c); x.font=F(bold=True,color="FFFFFF"); x.fill=PatternFill("solid",fgColor=color)
        x.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True); x.border=box
    ws.row_dimensions[row].height=32
def title(ws,t,sub):
    ws["A1"]=t; ws["A1"].font=F(bold=True,size=15); ws["A2"]=sub; ws["A2"].font=F(italic=True,size=9,color="666666")
q=lambda n:f"'{n}'"
wb=Workbook()
td=wb.active; td.title="Troop Detail"
title(td,"Troop Detail — every troop line",f"{DATE} · One row per troop type per player. Garrison = after the capture; Rally = what was sent.")
head(td,4,["Building","Slot","Player","Troop","Class","Tier","Garrison","Rally (sent)","Lost"])
r=5
for n in names:
    for i,p in enumerate(B[n]["rows"],1):
        rally=dict(p[4]) if p[4] else {}
        for t,cnt in p[3]:
            vals=[n,i,p[0],t[0],cls(t[0]),t[1],cnt,rally.get(t),f'=IF(H{r}="","",H{r}-G{r})']
            for j,v in enumerate(vals,1):
                c=td.cell(r,j,v); c.border=box; c.font=BLUE if j in (4,7,8) else F()
                if j in (2,5,6): c.alignment=C
                if j>=7: c.number_format="#,##0;-#,##0;-"
            r+=1
TDL=r-1; td.auto_filter.ref=f"A4:I{TDL}"; td.freeze_panes="A5"
for col,w in zip("ABCDEFGHI",[16,7,20,19,11,7,11,12,8]): td.column_dimensions[col].width=w
T=lambda col:f"'Troop Detail'!${col}$5:${col}${TDL}"
for n in names:
    CUR[0]=n
    d=B[n]; ws=wb.create_sheet(n); rows=d["rows"]; last=4+len(rows); TR=last+1; d["last"]=last; d["T"]=TR
    title(ws,f"{n} — Garrison & Troops",f"{DATE} · Garrisoned {len(rows)}/15 · Blue = read from the "+"screenshots"+" · black = formulas · green = from Troop Detail.")
    head(ws,4,["Slot","Player","Role","Heroes (of 3)","Hero Levels","Infantry","Cavalry","Archers","Total (breakdown)","Troops (in-game)","Check","Inf %","Cav %","Arch %","Formation","Truegold (XI)","Apex (X)","Lower Tiers (I–IX)","Status","Heroes (slot order)","First Hero"]+(["Hero Rule"] if VALID else []),d["color"])
    for i,p in enumerate(rows):
        r=5+i
        s=lambda ex:f'=SUMIFS({T("G")},{T("A")},"{n}",{T("C")},$B{r}{ex})'
        vals=[i+1,p[0],"Rally Leader" if p[5] else "Member",p[1],p[2],
              s(f',{T("E")},"Infantry"'),s(f',{T("E")},"Cavalry"'),s(f',{T("E")},"Archer"'),
              f"=SUM(F{r}:H{r})",sum(c for _,c in p[3]),f"=I{r}-J{r}",
              f"=IF($I{r}=0,0,F{r}/$I{r})",f"=IF($I{r}=0,0,G{r}/$I{r})",f"=IF($I{r}=0,0,H{r}/$I{r})",
              (f'=IF(AND(ABS(L{r}-{FORM[0]/100})<=0.015,ABS(M{r}-{FORM[1]/100})<=0.015,ABS(N{r}-{FORM[2]/100})<=0.015),"{FTXT}",' if FORM else "=")+f'TEXT(L{r},"0%")&" / "&TEXT(M{r},"0%")&" / "&TEXT(N{r},"0%")'+(")" if FORM else ""),
              s(f',{T("F")},"XI"'),s(f',{T("F")},"X"'),f"=I{r}-P{r}-Q{r}",
              (f'=IF(C{r}="Rally Leader","Rally Leader",IF(J{r}>{MARCH},"{ABOVE}",IF(J{r}>={OKMIN},"OK",IF(J{r}>={LOWMIN},"Slightly short","Low troops"))))' if MARCH else "Rally Leader" if p[5] else "Joined")]
        if MARCH and (d.get("fight") or d.get("defended")): vals[-1]=f'=IF(C{r}="Rally Leader","Rally Leader",IF(J{r}>{MARCH},"{ABOVE}",IF(J{r}>={LOWMIN},"OK (building losses)","Low troops")))'
        hh=HER.get(p[0],[])
        vals+=[" / ".join(hh) if hh else "—", hh[0] if hh and hh[0]!="—" else "—"]+([hero_rule(p)] if VALID else [])
        for j,v in enumerate(vals,1):
            c=ws.cell(r,j,v); c.border=box
            c.font=BLUE if j in (2,4,5,10,20,21) else GREEN if j in (6,7,8,16,17) else F()
            if j in (1,3,4,5,15,19,21,22): c.alignment=C
        for j in (6,7,8,9,10,11,16,17,18): ws.cell(r,j).number_format="#,##0;-#,##0;-"
        for j in (12,13,14): ws.cell(r,j).number_format="0.0%"
    ws.cell(TR,2,"Total").font=F(bold=True); ws.cell(TR,2).border=box
    for j,Lc in ((4,"D"),(6,"F"),(7,"G"),(8,"H"),(9,"I"),(10,"J"),(11,"K"),(16,"P"),(17,"Q"),(18,"R")):
        c=ws.cell(TR,j,f"=SUM({Lc}5:{Lc}{last})"); c.font=F(bold=True); c.border=box; c.number_format="#,##0;-#,##0;-"
    for j,Lc in ((12,"F"),(13,"G"),(14,"H")):
        c=ws.cell(TR,j,f"={Lc}{TR}/$I${TR}"); c.number_format="0.0%"; c.font=F(bold=True); c.border=box
    ws.cell(TR+1,2,"In-game squad").font=F(italic=True,color="666666"); c=ws.cell(TR+1,10,d["squad"]); c.font=BLUE; c.number_format="#,##0"
    ws.cell(TR+2,2,"Check (should be 0)").font=F(italic=True,color="666666"); c=ws.cell(TR+2,10,f"=J{TR}-J{TR+1}"); c.number_format="#,##0;-#,##0;0"
    ws.conditional_formatting.add(f"J5:J{last}",DataBarRule(start_type="num",start_value=0,end_type="max",color=d["color"]))
    for txt,fill,col in (("Low troops","F8D7DA","9C0006"),("Slightly short","FCE8C8","8A5300"),("Rally Leader","DDEBF7","1F4E79"),(ABOVE,"E2EFDA","375623")):
        ws.conditional_formatting.add(f"S5:S{last}",FormulaRule(formula=[f'S5="{txt}"'],fill=PatternFill("solid",fgColor=fill),font=Font(name=AR,bold=True,color=col)))
    if FORM: ws.conditional_formatting.add(f"O5:O{last}",FormulaRule(formula=[f'O5="{FTXT}"'],fill=PatternFill("solid",fgColor="E2EFDA"),font=Font(name=AR,color="375623")))
    if FORM: ws.conditional_formatting.add(f"O5:O{last}",FormulaRule(formula=[f'O5<>"{FTXT}"'],fill=PatternFill("solid",fgColor="FCE8C8"),font=Font(name=AR,color="8A5300")))
    for txt,fill,col in (("Wrong hero","F8D7DA","9C0006"),("OK","E2EFDA","375623"),("No hero (OK)","FFF2CC","7F6000"),("Rally Leader (all 3 count)","DDEBF7","1F4E79")) if VALID else ():
        ws.conditional_formatting.add(f"V5:V{last}",FormulaRule(formula=[f'V5="{txt}"'],fill=PatternFill("solid",fgColor=fill),font=Font(name=AR,bold=True,color=col)))
    for col,w in zip("ABCDEFGHIJKLMNOPQRSTUV",[6,20,13,9,11,11,10,10,12,12,8,8,8,8,19,12,11,12,15,28,12,24]): ws.column_dimensions[col].width=w
    ws.freeze_panes="C5"
# ---------- Contribution ----------
cs=wb.create_sheet("Contribution")
title(cs,"Contribution Ranking — per building",f"{DATE} · In-game Contribution Ranking of each building, crossed with the troops each governor sent and garrisoned.")
MISSING_NOTE="In the garrison but not listed in the in-game ranking"
r=4; CT={}
for n in names:
    d=B[n]
    if d["rows"][0][7] is None: continue
    c=cs.cell(r,1,n); c.font=F(bold=True,size=12,color="FFFFFF")
    for j in range(1,8): cs.cell(r,j).fill=PatternFill("solid",fgColor=d["color"])
    r+=1
    head(cs,r,["Rank","Player","Contribution","Share of Total","Rally Troops Sent","Garrisoned","Note"]); h=r; r+=1
    ent=[(RANKS.get(n,{}).get(p[0],99),p[0],p[7],None if (p[0] in RANKS.get(n,{}) or not RANKS.get(n)) else "MISS") for p in d["rows"]]+EXTRA.get(n,[])
    ent.sort(key=lambda e:(e[0] or 0,-e[2]))
    if not RANKS.get(n): ent=[(i+1,)+e[1:] for i,e in enumerate(sorted(ent,key=lambda e:-e[2]))]
    first=h+1; last=h+len(ent)
    for rk,pn,cv,note in ent:
        miss=note=="MISS"
        if miss: rk,cv,note="—","—",MISSING_NOTE
        ex=note is not None and not miss
        vals=[rk,pn,cv,("—" if miss else f"=C{r}/SUM($C${first}:$C${last})"),
              "—" if ex else f'=SUMIFS({T("H")},{T("A")},"{n}",{T("C")},$B{r})',"—" if ex else f'=SUMIFS({T("G")},{T("A")},"{n}",{T("C")},$B{r})',note or ""]
        for j,v in enumerate(vals,1):
            c=cs.cell(r,j,v); c.border=box; c.font=BLUE if j in (2,3) else GREEN if j in (5,6) else F()
            if ex: c.fill=GREY; c.font=Font(name=AR,italic=True,color="7F7F7F")
            if miss and j in (1,3,7): c.font=Font(name=AR,italic=True,color="7F7F7F"); c.alignment=C if j!=7 else Alignment()
            if j==1: c.alignment=C
            if j in (5,6) and ex: c.alignment=C
        for j in (3,5,6): cs.cell(r,j).number_format="#,##0"
        cs.cell(r,4).number_format="0.0%"
        r+=1
    cl=r-1
    cs.cell(r,2,"Total").font=F(bold=True)
    for j,Lc in ((3,"C"),(5,"E"),(6,"F")):
        c=cs.cell(r,j,f"=SUM({Lc}{first}:{Lc}{cl})"); c.font=F(bold=True); c.number_format="#,##0"; c.border=box
    cs.conditional_formatting.add(f"C{first}:C{cl}",DataBarRule(start_type="num",start_value=0,end_type="max",color=d["color"]))
    CT[n]=(h,cl,r); r+=3
for col,w in zip("ABCDEFG",[7,22,15,13,17,13,52]): cs.column_dimensions[col].width=w
# ---------- Rally vs Garrison ----------
ra=wb.create_sheet("Rally vs Garrison")
title(ra,"Rally vs Garrison — troops lost to the rebels",f"{DATE} · What each player sent in the rally vs what is left in the garrison.")
r=4; RT={}
for n in names:
    d=B[n]
    if not d["rally"]["sent"]: continue                    # its rally screen was not captured
    c=ra.cell(r,1,n); c.font=F(bold=True,size=12,color="FFFFFF")
    for j in range(1,11): ra.cell(r,j).fill=PatternFill("solid",fgColor=d["color"])
    r+=1
    info=[("Captain",d["rally"]["captain"]),("Coordinates",d["rally"]["coords"]),("Team",d["rally"]["team"]),("Rally troops sent",d["rally"]["sent"]),("Rally capacity",d["cap"])]
    i0=r
    for a,b in info:
        ra.cell(r,1,a).font=F(bold=True); c=ra.cell(r,2,b); c.font=BLUE; c.number_format="#,##0"; c.alignment=R; r+=1
    r+=1
    head(ra,r,["Slot","Player","Sent (rally)","Garrisoned","Lost","Lost %","Infantry Lost","Cavalry Lost","Archers Lost","Lost per 10k Sent"]); h=r; r+=1
    for i,p in enumerate(d["rows"]):
        base=f'{T("A")},"{n}",{T("C")},$B{r}'
        lost=lambda k:f'=SUMIFS({T("H")},{base},{T("E")},"{k}")-SUMIFS({T("G")},{base},{T("E")},"{k}")'
        vals=[i+1,p[0],f'=SUMIFS({T("H")},{base})',f'=SUMIFS({T("G")},{base})',f"=C{r}-D{r}",f"=IF(C{r}=0,0,E{r}/C{r})",lost("Infantry"),lost("Cavalry"),lost("Archer"),f"=IF(C{r}=0,0,E{r}/C{r}*10000)"]
        if p[4] is None: vals=[i+1,p[0],"—",f'=SUMIFS({T("G")},{base})',"—","—","—","—","—","—"]
        for j,v in enumerate(vals,1):
            c=ra.cell(r,j,v); c.border=box; c.font=GREEN if j in (3,4) else F()
            if j==1: c.alignment=C
        for j in (3,4,5,7,8,9): ra.cell(r,j).number_format="#,##0;-#,##0;-"
        if p[4] is None:
            for j in (3,5,6,7,8,9,10): ra.cell(r,j).alignment=C
        ra.cell(r,6).number_format="0.000%"; ra.cell(r,10).number_format="0.0"; r+=1
    rl=r-1; ra.cell(r,2,"Total").font=F(bold=True)
    for j,Lc in ((3,"C"),(4,"D"),(5,"E"),(7,"G"),(8,"H"),(9,"I")):
        c=ra.cell(r,j,f"=SUM({Lc}{h+1}:{Lc}{rl})"); c.font=F(bold=True); c.border=box; c.number_format="#,##0;-#,##0;-"
    c=ra.cell(r,6,f"=E{r}/C{r}"); c.number_format="0.000%"; c.font=F(bold=True)
    c=ra.cell(r,10,f"=E{r}/C{r}*10000"); c.number_format="0.0"; c.font=F(bold=True)
    RT[n]=r
    if d.get("fight"):
        ra.cell(r+1,2,d.get("fight_note","Contested battle: troops here were lost to another alliance, not to rebels.")).font=F(italic=True,color="666666")
    else:
        ra.cell(r+1,2,"Check vs rally total (should be 0)").font=F(italic=True,color="666666"); c=ra.cell(r+1,3,f"=C{r}-B{i0+3}"); c.number_format="#,##0;-#,##0;0"
    if d.get("defended") and d.get("defended_note"): ra.cell(r+3,2,d["defended_note"]).font=F(italic=True,color="666666")
    if not d.get("fight"):
        ra.cell(r+2,2,"Check vs squad (should be 0)").font=F(italic=True,color="666666"); c=ra.cell(r+2,4,f"=D{r}-{q(n)}!J{d['T']+1}"); c.number_format="#,##0;-#,##0;0"
    r+=5 if d.get("defended") else 4
for n in names:
    if n in RNOTE: ra.cell(r,1,"• "+RNOTE[n]).font=F(); r+=1
for col,w in zip("ABCDEFGHIJ",[22,20,13,13,9,10,12,12,12,13]): ra.column_dimensions[col].width=w
# ---------- Players ----------
pl=wb.create_sheet("Players")
title(pl,"Players — All Buildings",f"{DATE} · Troops each governor has in each building.")
head(pl,4,["Player"]+names+["Buildings Joined","Total Troops"])
order={}
for n in names:
    for p in B[n]["rows"]: order.setdefault(p[0],{})[n]=1
players=sorted(order,key=lambda p:(-len(order[p]),p.lower())); LET="BCDEFGHIJ"; lastc=LET[len(names)-1]; JC=LET[len(names)]
for i,p in enumerate(players):
    r=5+i; pl.cell(r,1,p).border=box
    for j,n in enumerate(names):
        c=pl.cell(r,2+j,f'=IFERROR(INDEX({q(n)}!$J$5:$J${B[n]["last"]},MATCH($A{r},{q(n)}!$B$5:$B${B[n]["last"]},0)),"")'); c.number_format="#,##0"; c.font=GREEN; c.border=box
    c=pl.cell(r,2+len(names),f"=COUNT(B{r}:{lastc}{r})"); c.alignment=C; c.border=box
    c=pl.cell(r,3+len(names),f"=SUM(B{r}:{lastc}{r})"); c.number_format="#,##0"; c.border=box
PL=4+len(players)
pl.conditional_formatting.add(f"{JC}5:{JC}{PL}",CellIsRule(operator="greaterThanOrEqual",formula=["2"],fill=PatternFill("solid",fgColor="FCE8C8"),font=Font(name=AR,bold=True,color="8A5300")))
pl.cell(PL+2,1,"Governors listed").font=F(bold=True); pl.cell(PL+2,2,f"=COUNTA(A5:A{PL})")
pl.cell(PL+3,1,"In more than one building").font=F(bold=True); pl.cell(PL+3,2,f'=COUNTIF({JC}5:{JC}{PL},">=2")')
pl.column_dimensions["A"].width=20
for col in "BCDEFG": pl.column_dimensions[col].width=16
pl.freeze_panes="B5"
# ---------- Rewards ----------
rws=wb.create_sheet("Rewards")
title(rws,"Rewards — Sanctuary & Fortress Battle",f"{DATE} · Generic chests are the same for every Sanctuary and every Fortress (Fortress gives more chests). Each building also has its own allocatable reward.")
CH=[("Warrior's Chest","Victory · Participation","Each governor who defeated the Rebels",1,2,[("100 Gems",4),("1h Training Speedup",10),("1h Healing Speedup",10),("5,000 Hero XP",5)]),
    ("Ally's Chest","Victory · Alliance","All members of the alliance that defeated the Rebels",1,2,[("100 Gems",2),("5m Construction Speedup",60),("5m Research Speedup",60),("1K Bread",400),("1K Wood",400),("1K Stone",80),("1K Iron",20)]),
    ("Ruler's Chest","Victory · Allocatable","Allocated by the alliance",40,100,[("Platinum Key",2),("5m General Speedup",10),("1K Bread",200),("1K Wood",200),("1K Stone",40),("1K Iron",10)]),
    ("Controller's Chest","Control · Alliance","Members of the alliance that controls the building",1,2,[("Gold Key",1),("Platinum Key",2),("5,000 Hero XP",2)])]
r=4; rws.cell(r,1,"Generic chests").font=F(bold=True,size=12); r+=1
head(rws,r,["Chest","Section","Who gets it","Chests per Sanctuary","Chests per Fortress"]); r+=1; CR={}
for name,sec,who,sq,fq,_ in CH:
    for j,v in enumerate([name,sec,who,sq,fq],1):
        c=rws.cell(r,j,v); c.border=box; c.font=BLUE if j in (4,5) else F(bold=(j==1))
        if j in (4,5): c.alignment=C
    CR[name]=r; r+=1
r+=1; rws.cell(r,1,"Chest contents").font=F(bold=True,size=12); r+=1
head(rws,r,["Chest","Item","Per chest","Total — Sanctuary","Total — Fortress"]); r+=1
for name,sec,who,sq,fq,items in CH:
    for it,qty in items:
        for j,v in enumerate([name,it,qty,f"=C{r}*$D${CR[name]}",f"=C{r}*$E${CR[name]}"],1):
            c=rws.cell(r,j,v); c.border=box; c.font=BLUE if j==3 else F()
            if j>=3: c.number_format="#,##0"; c.alignment=R
        r+=1
rws.cell(r,1,"Ruler's Chest totals are for the whole alliance (allocated); the other chests are per governor / member.").font=F(italic=True,color="666666"); r+=2
rws.cell(r,1,"Building rewards (allocatable, for the controlling alliance)").font=F(bold=True,size=12); r+=1
rws.cell(r,1,"Sanctuaries rotate 4 rewards: Epic Hero Shard Chest (1, 5, 9), Hero XP (2, 6, 10), General Speedup (3, 7, 11), Teleporter (4, 8, 12). Grey = not contested today.").font=F(italic=True,color="666666"); r+=1
F_P,F_G,S_P,S_G=53047200,"345K",10491876,"169.4K"
head(rws,r,["Building","Today","Coordinates","Reward","Quantity","Recommended Power","Rebel Garrison","Note"]); r+=1
F_P,F_G,S_P,S_G=53047200,"345K",10491876,"169.4K"
EPIC=("Custom Epic Hero Shard Chest",300,"1 Epic Hero shard of your choice: Howard, Gordon, Quinn, Chenko or Diana")
SPD=("1h General Speedup",400,"400 hours of speedup in total"); XP=("10,000 Hero XP",300,"3,000,000 Hero XP in total"); TP=("Advanced Teleporter",90,"Teleport your town to a chosen location")
NC="Not contested today"
STATUS=dict(DAY.get("rewards_status",{}))
def today(n):
    if n in STATUS: return STATUS[n]
    if n in B: return "Battle (lost)" if B[n].get("fight") else "Captured today"
    return NC
FORT=[("Jaeger Shard",420,"10 shards recruit Jaeger; also used to ascend him"),("Mythic Conquest Skill Book",600,"Upgrades a Mythic Hero's Conquest Skill level"),
      ("Mythic Expedition Skill Manual",600,"Mythic Expedition Skill Manual"),("100 Enhancement XP Part",500,"100 hero Gear Enhancement XP each (50,000 in total)")]
BR=[(f"Fortress No. {i+1}",today(f"Fortress No. {i+1}"),COORDS[f"Fortress No. {i+1}"],FORT[i][0],FORT[i][1],F_P,F_G,FORT[i][2]) for i in range(4)]
SANC={1:EPIC,2:XP,3:SPD,4:TP,5:EPIC,6:XP,7:SPD,8:TP,9:EPIC,10:XP,11:SPD,12:TP}
for i in range(1,13):
    rw_,q_,note=SANC[i]; BR.append((f"Sanctuary {i}",today(f"Sanctuary {i}"),COORDS[f"Sanctuary {i}"],rw_,q_,S_P,S_G,note))
for row in BR:
    for j,v in enumerate(row,1):
        c=rws.cell(r,j,v); c.border=box; c.font=BLUE if j in (2,3,4,5,6,7) else F(bold=(j==1))
        if j in (5,6): c.number_format="#,##0"
        if j in (5,6,7): c.alignment=R
        if row[1]==NC: c.font=Font(name=AR,color="7F7F7F",bold=(j==1)); c.fill=GREY
    r+=1
for col,w in zip("ABCDEFGH",[20,26,16,30,10,19,15,60]): rws.column_dimensions[col].width=w
# ---------- Heroes ----------
hs=wb.create_sheet("Heroes")
title(hs,"Heroes — reference"+(" & join rule" if VALID else ""),f"{DATE} · Only the FIRST hero of each joiner counts; the rally leader uses their own 3 heroes."+(f" Alliance rule for joiners: {VTXT} first, or no hero." if VALID else ""))
HL=[("Epic","Howard, Gordon, Quinn, Chenko, Diana, Amane, Yeonwoo, Fahd"),("Rare","Forrest, Seth, Edwin, Olive"),
    ("Generation 1 (day 0)","Helga, Amadeus, Jabel, Saul"),("Generation 2 (day 40)","Zoe, Hilde, Marlin"),("Generation 3 (day 120)","Eric, Petra, Jaeger"),
    ("Generation 4 (day 195)","Alcar, Margot, Rosa"),("Generation 5 (day 270)","Long Fei, Thrud, Vivian"),("Generation 6 (day 360)","Triton, Sophia, Yang"),
    ("Generation 7 (day 440)","Charles, Ava, Wee & Woo"),("Generation 8 (day 540)","Diego, Liz, Luna"),("Generation 9","Lotte, Bayar, Theia")]
KNOWN={x.strip() for _,b_ in HL for x in b_.split(",")}
for n_ in names:
    for pn_,hh_ in HERB[n_].items():
        for x_ in hh_:
            if x_ not in KNOWN: print(f"! {n_} / {pn_}: hero {x_} is not in the reference list (new hero, or a misread name)")
head(hs,4,["Group","Heroes"])
for i,(a,b) in enumerate(HL):
    c1=hs.cell(5+i,1,a); c2=hs.cell(5+i,2,b); c1.font=F(bold=True); c1.border=box; c2.border=box
r=6+len(HL)
if VALID: hs.cell(r,1,"Valid first hero for joiners").font=F(bold=True); c=hs.cell(r,2," · ".join(RULES["first_heroes"])+" (or no hero)"); c.font=F(bold=True,color="375623"); c.fill=PatternFill("solid",fgColor="E2EFDA")
hs.cell(r+4,1,"Joiners per building").font=F(bold=True,size=12)
head(hs,r+5,["Building","Player","First Hero"]+(["Rule"] if VALID else [])); rr=r+6
for n in names:
    CUR[0]=n
    for p in B[n]["rows"]:
        if p[5]: continue
        hh=HER.get(p[0],[]); fh=hh[0] if hh and hh[0]!="—" else "—"
        for j,v in enumerate([n,p[0],fh]+([hero_rule(p)] if VALID else []),1):
            c=hs.cell(rr,j,v); c.border=box; c.font=F(bold=(j==4 and v=="Wrong hero"),color=("9C0006" if v=="Wrong hero" else "000000"))
        rr+=1
hs.column_dimensions["A"].width=26; hs.column_dimensions["B"].width=62; hs.column_dimensions["C"].width=14; hs.column_dimensions["D"].width=24

# ---------- Battle Reports ----------
br=wb.create_sheet("Battle Reports")
br.sheet_view.showGridLines=False
title(br,"Battle Reports — every attack of the day",f"{DATE} · From the in-game battle mails. Blue = read from the game, black = formulas. 'Hurt' = injured + lightly injured (nobody dies in these battles).")
ATT=[(n,b["time_utc"],b["captain"],b["opponent"],b["result"],b["troops_sent"],b["enemy_squad"],b["injured"],b["lightly_injured"],b["survivors"],
      b["enemy_injured"],b["enemy_lightly_injured"],b["power_lost"],b["enemy_power_lost"]) for n,b in sorted(BATTLE.items(),key=lambda kv:kv[1]["time_utc"])]
NAVY="1F3A5F"; WIN=PatternFill("solid",fgColor="E2EFDA"); LOSS=PatternFill("solid",fgColor="F8D7DA")
# KPI tiles
r=4
tiles=[("Attacks",f"=COUNTA(A9:A{8+len(ATT)})"),("Victories",f'=COUNTIF(E9:E{8+len(ATT)},"Victory")'),("Defeats",f'=COUNTIF(E9:E{8+len(ATT)},"Defeat")'),
       ("Troops sent",f"=SUM(F9:F{8+len(ATT)})"),("Our troops hurt",f"=SUM(J9:J{8+len(ATT)})"),("Enemy troops hurt",f"=SUM(O9:O{8+len(ATT)})")]
for k,(lab,fm) in enumerate(tiles):
    c0=1+k*3
    br.merge_cells(start_row=r,start_column=c0,end_row=r,end_column=c0+1); br.merge_cells(start_row=r+1,start_column=c0,end_row=r+1,end_column=c0+1)
    a=br.cell(r,c0,lab); a.font=F(bold=True,size=9,color="FFFFFF"); a.fill=PatternFill("solid",fgColor=NAVY); a.alignment=C
    b=br.cell(r+1,c0,fm); b.font=F(bold=True,size=16,color=NAVY); b.fill=PatternFill("solid",fgColor="EAF1F8"); b.alignment=C; b.number_format="#,##0"
    br.cell(r,c0+1).fill=PatternFill("solid",fgColor=NAVY); br.cell(r+1,c0+1).fill=PatternFill("solid",fgColor="EAF1F8")
br.row_dimensions[r+1].height=30
# main table
H=["Building","Time (UTC)","Captain","Opponent","Result","Troops Sent","Enemy Squad","Our Injured","Our Lightly Injured","Our Troops Hurt","Our Survivors","Survivors %",
   "Enemy Injured","Enemy Lightly Injured","Enemy Troops Hurt","Our Power Lost","Enemy Power Lost","Hurt Ratio (enemy : ours)"]
r=8; head(br,r,H,NAVY); r+=1; f0=r
for row in ATT:
    bld,t,cap,opp,res,sent,esq,oi,ol,surv,ei,el,op,ep=row
    vals=[bld,t,cap,opp,res,sent,esq,oi,ol,f"=H{r}+I{r}",surv,f"=K{r}/F{r}",ei,el,f"=M{r}+N{r}",-op,-ep,f'=IF(J{r}=0,"—",O{r}/J{r})']
    for j,v in enumerate(vals,1):
        c=br.cell(r,j,v); c.border=box; c.font=BLUE if j in (2,3,4,6,7,8,9,11,13,14,16,17) else F(bold=(j in (1,5)))
        if j>=6: c.number_format="#,##0;-#,##0;0"; c.alignment=R
        if j in (2,5): c.alignment=C
    br.cell(r,12).number_format="0.0%"; br.cell(r,18).number_format='0.0"x"'
    br.cell(r,5).fill=WIN if res=="Victory" else LOSS
    br.cell(r,5).font=F(bold=True,color="375623" if res=="Victory" else "9C0006")
    r+=1
f1=r-1
if ATT: br.conditional_formatting.add(f"J{f0}:J{f1}",DataBarRule(start_type="num",start_value=0,end_type="max",color="E06666"))
if ATT: br.conditional_formatting.add(f"O{f0}:O{f1}",DataBarRule(start_type="num",start_value=0,end_type="max",color="6AA84F"))
if ATT: br.conditional_formatting.add(f"L{f0}:L{f1}",DataBarRule(start_type="num",start_value=0,end_type="num",end_value=1,color="5B9BD5"))
br.cell(r,1,"Rebels always bring 169,440 troops to a Sanctuary and 345,000 to a Fortress; the Hurt Ratio shows how many enemy troops were hurt for each of ours. Our power lost is shown as a negative.").font=F(italic=True,size=9,color="666666")
for col,w in zip("ABCDEFGHIJKLMNOPQR",[24,12,18,12,13,12,12,11,12,12,12,10,12,12,12,13,13,13]): br.column_dimensions[col].width=w
br.row_dimensions[8].height=44; br.freeze_panes="B9"
r=f1+4
PH=["Player","Troops","Kills","Injured","Lightly Injured","Troops Hurt","Survivors","Power Lost","Kills per 1k Troops","Troops − Rally Capture","Survivors − Garrison"]
def ptable(r,label,rows,color,bn):
    c=br.cell(r,1,label); c.font=F(bold=True,color="FFFFFF")
    for j in range(1,12): br.cell(r,j).fill=PatternFill("solid",fgColor=color)
    r+=1; head(br,r,PH,"3A4552"); r+=1; a=r
    for n,tr,k,inj,lt,res,pw in sorted(rows,key=lambda x:-x[2]):
        base=f'{T("A")},"{bn}",{T("C")},$A{r}'
        vals=[n,tr,k,inj,lt,f"=D{r}+E{r}",res,-pw,f"=C{r}/B{r}*1000",f"=B{r}-SUMIFS({T('H')},{base})",f"=G{r}-SUMIFS({T('G')},{base})"]
        if (B[bn].get("defended") or B[bn].get("fight")): vals[-1]="n/a"
        for j,v in enumerate(vals,1):
            c=br.cell(r,j,v); c.border=box; c.font=BLUE if j in (1,2,3,4,5,7,8) else F()
            if j>1: c.number_format="#,##0;-#,##0;0"; c.alignment=R
        br.cell(r,9).number_format="0.0"; r+=1
    b=r-1
    br.conditional_formatting.add(f"C{a}:C{b}",FormulaRule(formula=[f"C{a}=MAX($C${a}:$C${b})"],fill=PatternFill("solid",fgColor="FFE699"),font=Font(name=AR,bold=True,color="7F6000")))
    br.conditional_formatting.add(f"F{a}:F{b}",DataBarRule(start_type="num",start_value=0,end_type="max",color="E06666"))
    for col in ("J" if (B[bn].get("defended") or B[bn].get("fight")) else "JK"):
        br.conditional_formatting.add(f"{col}{a}:{col}{b}",CellIsRule(operator="notEqual",formula=["0"],fill=PatternFill("solid",fgColor="F8D7DA"),font=Font(name=AR,bold=True,color="9C0006")))
    br.cell(r,1,"Total").font=F(bold=True)
    for j,Lc in ((2,"B"),(3,"C"),(4,"D"),(5,"E"),(6,"F"),(7,"G"),(8,"H"),(10,"J"),(11,"K")):
        c=br.cell(r,j,("n/a" if (Lc=="K" and (B[bn].get("defended") or B[bn].get("fight"))) else f"=SUM({Lc}{a}:{Lc}{b})")); c.font=F(bold=True); c.number_format="#,##0;-#,##0;0"; c.border=box; c.alignment=R
    c=br.cell(r,9,f"=C{r}/B{r}*1000"); c.number_format="0.0"; c.font=F(bold=True)
    br.cell(r+1,1,"Check vs overview (= 0)").font=F(italic=True,color="666666")
    for j,Lc,ov in ((2,"B","F"),(3,"C","M"),(4,"D","H"),(5,"E","I"),(7,"G","K")):
        c=br.cell(r+1,j,f"={Lc}{r}-{ov}{f0}"); c.number_format="#,##0;-#,##0;0"; c.font=F(italic=True,color="666666"); c.alignment=R
    return r+3
br.cell(r,1,"Every building — player by player").font=F(bold=True,size=13,color=NAVY); r+=1
br.cell(r,1,"Kills = rebel troops this player hurt. Gold = most kills. 'Troops − Rally Capture' and 'Survivors − Garrison' compare the battle mail with the rally and garrison screenshots (0 = they match).").font=F(italic=True,size=9,color="666666"); r+=2
BRT={row[0]:f0+i for i,row in enumerate(ATT)}
def ptable2(r,label,rows,color,bn,ov):
    global f0
    old=f0; f0=ov; r=ptable(r,label,rows,color,bn); f0=old; return r
for n in names:
    if n not in BATTLE: continue
    b=BATTLE[n]; rows=[tuple(x) for x in b["players"]]
    for k,(key,lab) in zip((1,2,3,4,5,6),(("troops_sent","troops"),("enemy_injured","kills"),("injured","injured"),("lightly_injured","lightly injured"),("survivors","survivors"),("power_lost","power lost"))):
        want=sum(b[x] for x in key.split("+")); got=sum(x[k] for x in rows)
        if got!=want: raise SystemExit(f"{n} battle block: {lab} add up to {got:,}, Battle Overview says {want:,}")
    lab=f"{n} · {b['time_utc']} UTC · {b['captain']}'s rally — {b['result'].upper()}"+(f" ({b['label_note']})" if b.get("label_note") else "")
    r=ptable2(r,lab,rows,B[n]["color"],n,BRT[n])
if DAY.get("battle_time_note"): br.cell(r,1,DAY["battle_time_note"]).font=F(italic=True,size=9,color="666666")
# ---------- Summary ----------
sm=wb.create_sheet("Summary",0)
title(sm,"Garrison Report — Fortresses & Sanctuaries",f"{DATE} · Source: {DAY.get('sources','garrison and rally screenshots')}. Blue = read from the game, green = from other sheets.")
NB=len(names); LET="BCDEFGHIJ"; BL=LET[:NB]; AC_=LET[NB]
SB=[LET[i] for i,n in enumerate(names) if not B[n].get("fight")]
head(sm,4,["Metric"]+[n+(" (battle — lost, not in totals)" if B[n].get("fight") else " (battle — won)" if B[n].get("defended") else "") for n in names]+(["All"] if NB>1 else []))
sm.row_dimensions[4].height=45
def tot(n,c): return f"={q(n)}!{c}{B[n]['T']}"
def rng(n,c): return f"{q(n)}!{c}5:{c}{B[n]['last']}"
RW={}
rows_def=[("power","Total Troops Power",lambda n,c:B[n]["power"],"#,##0","in"),
 ("cap","Squad Capacity",lambda n,c:B[n]["cap"],"#,##0","in"),
 ("troops","Troops Garrisoned",lambda n,c:tot(n,"J"),"#,##0","link"),
 ("fill","Fill Rate",lambda n,c:f"={c}{RW['troops']}/{c}{RW['cap']}","0.0%",""),
 ("free","Free Spots",lambda n,c:f"={c}{RW['cap']}-{c}{RW['troops']}","#,##0",""),
 ("gov","Governors (of 15)",lambda n,c:f"=COUNTA({rng(n,'B')})","0","link"),
 ("rl","Rally Leader",lambda n,c:f'=INDEX({rng(n,"B")},MATCH("Rally Leader",{rng(n,"C")},0))',"@","link"),
 ("inf","Infantry",lambda n,c:tot(n,"F"),"#,##0","link"),("cav","Cavalry",lambda n,c:tot(n,"G"),"#,##0","link"),("arc","Archers",lambda n,c:tot(n,"H"),"#,##0","link"),
 ("mix","Infantry / Cavalry / Archers",lambda n,c:f'=TEXT({c}{RW["inf"]}/{c}{RW["troops"]},"0%")&" / "&TEXT({c}{RW["cav"]}/{c}{RW["troops"]},"0%")&" / "&TEXT({c}{RW["arc"]}/{c}{RW["troops"]},"0%")',"@",""),
 ("tg","Truegold Troops (XI)",lambda n,c:tot(n,"P"),"#,##0","link"),("apex","Apex Troops (X)",lambda n,c:tot(n,"Q"),"#,##0","link"),("low","Lower-Tier Troops (I–IX)",lambda n,c:tot(n,"R"),"#,##0","link"),
 ("f523",f"Members on {FTXT}",lambda n,c:f'=COUNTIF({rng(n,"O")},"{FTXT}")',"0","link"),("fdiff","Members on a Different Mix",lambda n,c:f"={c}{RW['gov']}-{c}{RW['f523']}","0",""),
 ("hero","Hero Slots Used",lambda n,c:tot(n,"D"),"0","link"),("h1","Governors with 1 Hero",lambda n,c:f"=COUNTIF({rng(n,'D')},1)","0","link"),
 ("b60",f"Members Below {LOWMIN:,}",lambda n,c:f'=COUNTIF({rng(n,"J")},"<{LOWMIN}")',"0","link"),
 ("hok","Joiners with a Valid First Hero",lambda n,c:f'=COUNTIF({rng(n,"V")},"OK")',"0","link"),
 ("hno","Joiners with No Hero",lambda n,c:f'=COUNTIF({rng(n,"V")},"No hero (OK)")',"0","link"),
 ("hbad","Joiners with a Wrong First Hero",lambda n,c:f'=COUNTIF({rng(n,"V")},"Wrong hero")',"0","link"),
 ("sent","Rally Troops Sent",lambda n,c:f"='Rally vs Garrison'!C{RT[n]}" if n in RT else "—","#,##0","link"),("lost","Troops Lost to Rebels"+(" (battle report)" if BATTLE else ""),lambda n,c:(f"='Battle Reports'!J{BRT[n]}" if n in BRT else f"='Rally vs Garrison'!E{RT[n]}" if n in RT else "—"),"#,##0","link"),
 ("contrib","Total Contribution",lambda n,c:(f"=Contribution!C{CT[n][2]}" if n in CT else "—"),"#,##0","link")]
rows_def=[x for x in rows_def if not (x[0] in ("f523","fdiff") and not FORM) and not (x[0]=="b60" and not MARCH) and not (x[0] in ("hok","hno","hbad") and not VALID)]
for i,(key,*_) in enumerate(rows_def): RW[key]=5+i
for key,label,fn,fmt,kind in rows_def:
    r=RW[key]; c=sm.cell(r,1,label); c.font=F(bold=True); c.border=box
    for n,col in zip(names,BL):
        c=sm.cell(r,2+names.index(n),fn(n,col)); c.number_format=fmt; c.alignment=R; c.border=box
        c.font=BLUE if kind=="in" else GREEN if kind=="link" else F()
        if B[n].get("fight"): c.fill=GREY
    if NB>1:
        if key in ("power","cap","troops","free","gov","inf","cav","arc","tg","apex","low","f523","fdiff","hero","h1","b60","hok","hno","hbad","sent","lost"):
            t=f"=SUM(B{r}:{SB[-1]}{r})"
        elif key=="fill": t=f"={AC_}{RW['troops']}/{AC_}{RW['cap']}"
        elif key=="mix": t=f'=TEXT({AC_}{RW["inf"]}/{AC_}{RW["troops"]},"0%")&" / "&TEXT({AC_}{RW["cav"]}/{AC_}{RW["troops"]},"0%")&" / "&TEXT({AC_}{RW["arc"]}/{AC_}{RW["troops"]},"0%")'
        elif key=="contrib": t=f"=SUM(B{r}:{SB[-1]}{r})"
        else: t=None
        c=sm.cell(r,2+NB,t); c.number_format=fmt; c.alignment=R; c.border=box; c.font=F(bold=True); c.fill=GREY
r=RW["contrib"]+2
groups=[(g[0],list(g[1])) for g in DAY.get("highlights",[])]
sm.cell(r,1,"Highlights").font=F(bold=True,size=13); r+=1
span=1+len(names)+1
for gname,items in groups:
    c=sm.cell(r,1,gname); c.font=F(bold=True,color="FFFFFF")
    for j in range(1,span+1): sm.cell(r,j).fill=PatternFill("solid",fgColor="3A4552")
    sm.merge_cells(start_row=r,start_column=1,end_row=r,end_column=span); r+=1
    for t in items:
        c=sm.cell(r,1,"•  "+t); c.font=F(); c.alignment=Alignment(wrap_text=True,vertical="top")
        sm.merge_cells(start_row=r,start_column=1,end_row=r,end_column=span); sm.row_dimensions[r].height=15*(-(-len(t)//75)); r+=1
    r+=1
sm.column_dimensions["A"].width=36
for col in "BCDEFGHIJ"[:max(4,NB+1)]: sm.column_dimensions[col].width=22
sm.freeze_panes="B5"
if not BATTLE: del wb["Battle Reports"]
if not any(CONTRIB.values()): del wb["Contribution"]
if len(names)<2: del wb["Players"]
if not RT: del wb["Rally vs Garrison"]
if DAY.get("names") and not ARGS.no_names_sheet:
    ns=wb.create_sheet("Names"); title(ns,"Names — in-game name of each player",f"{DATE} · Player = the fixed name used in every report.")
    head(ns,4,["In-game name","Player"])
    for i,(g_,p_) in enumerate(sorted(DAY["names"].items(),key=lambda kv:kv[1].lower())):
        for j,v in enumerate((g_,p_),1): c=ns.cell(5+i,j,v); c.border=box; c.font=F()
    ns.column_dimensions["A"].width=28; ns.column_dimensions["B"].width=22; ns.freeze_panes="A5"
pr=wb.properties; pr.creator=pr.lastModifiedBy=CREDIT; pr.description=ABOUT; pr.keywords="kingshot-reports"; pr.title="Sanctuary & Fortress garrison report"
wb._sheets=[wb[s] for s in ["Summary"]+names+["Contribution","Battle Reports","Heroes","Rewards","Rally vs Garrison","Troop Detail","Players","Names"] if s in wb.sheetnames]; wb.active=0
for ws_ in wb:                                           # one font everywhere
    for row_ in ws_.iter_rows():
        for c_ in row_:
            if c_.value is not None and c_.font.name!=AR: f_=c_.font; c_.font=Font(name=AR,bold=f_.bold,italic=f_.italic,size=f_.size,color=f_.color)
wb.save(OUT); print("saved",OUT,"- now run recalc.py (0 errors) and check every Check row is 0")