# Strongest Governor kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the screenshots of the Kingshot **Strongest Governor** event (7 stages, one per day, several
kingdoms competing) into:

- **One PDF per day** — a cover with the date, the kingdoms and their kings, plus the stage's Kingdom
  Personal Ranking as one long, clean page (Top 100 + extra positions such as #200).
- **Two final PDFs** — your kingdom's **Total** ranking, and the **Cross-Kingdom** results (kingdom
  ranking + personal ranking of all the kingdoms).
- **A weekly Excel** — Summary, one sheet per day (ranking, alliances, your alliance, points per action,
  daily targets, rewards), Final Results, Cross-Kingdom Personal, Player / alliance trackers, week
  rewards and notes.

**A kingdom report.** Every governor of your kingdom's ranking is read, whatever their alliance, so the
report is most useful to whoever follows a kingdom-wide rule: alliance leaders, a NAP chat between the
alliances. Your own alliance is only highlighted, to check your members too.

**Optional point cap.** Some kingdoms agree an item-saving rule (save items for the KVK preparation): a
real point cap = the daily reward threshold × a multiplier (×3, ×4…). If yours does, everyone above it,
even by 1 point, is flagged: an **Over the Cap** sheet by alliance, by player and by day, and two lists
ready to paste every day (the whole kingdom grouped by alliance, and your alliance alone). If it doesn't, the cap
columns and cards are simply left out.

Examples: a real daily PDF with names and avatars hidden, watermarked
([`Strongest_Governor_example_watermarked.pdf`](examples/Strongest_Governor_example_watermarked.pdf)), and
a sample Excel made from invented players and kingdoms ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- Summary:

  ![Summary](examples/previews/summary.png)

- A day sheet (left part):

  ![A day sheet (left part)](examples/previews/day.png)

- Over the Cap:

  ![Over the Cap](examples/previews/over_the_cap.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Strongest_Governor_Week_14-20_December_Complete_Ranking (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/strongest-governor/examples/Strongest_Governor_Week_14-20_December_Complete_Ranking%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow that has produced the reports of 3 events
(21 daily PDFs, 3 Total PDFs, 3 Cross-Kingdom PDFs and 3 weekly Excels) since October 2026 (as of
December 21, 2026). The first events were made with earlier versions of the process; the scripts
published here reproduce the latest real event (same daily page, same Excel figures).

## What you send to Claude

**Every morning**, for the stage that ended the day before:
- the screenshots of **Kingdom Personal Ranking → Stage** tab, from #1 down to #100, plus the bottom
  of the list (#200 and your own row);
- the **threshold** of the day, and the stage's **Tips** (actions and points), **targets** and
  **Rewards** screens. These change with the age of your server, so Claude always asks for them
  instead of using a fixed list. Anything missing stays "Pending" and can be added later;
- when the kings change (local castle battle), the **Cross-Kingdom → Kingdom** screenshot.

**After the last day**: Day 7, the **Total** tab (Top 100 + extra positions), **Cross-Kingdom →
Kingdom** and **Cross-Kingdom → Personal** (Top 100 + the cut-offs 150, 300, 500, 1000, 2000). The
Excel is delivered once, at the end.

Then write something like *"Strongest Governor, day 3"* or *"Strongest Governor final results"*.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-strongest-governor-report`](../../skills/kingshot-strongest-governor-report/).
The same for everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows: what to ask each day, reading the ranking, names, checks, building the files, first-time setup. |
| `scripts/rows.py` | Finds the ranking cards in each screenshot and gives every card its rank (and tells you if a rank is missing). |
| `scripts/pages.py` | Builds the long ranking pages (Stage, Total, Cross-Kingdom Personal and Kingdom). Your own green row is recoloured like the others. |
| `scripts/cover.py` | Writes the date, kingdoms, kings and the day's title ribbon on your cover template. |
| `scripts/make_pdf.py` | Cover + page(s) → PDF. |
| `scripts/check_points.py` | Points must go down the ranking: catches misread digits (a 5 read as 9…) and names listed twice. |
| `scripts/build_excel.py` | Builds the whole weekly Excel from the week file. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers), forces Calibri everywhere and checks for errors. |
| `scripts/kit_page.py`, `data/kit_page.json`, `data/kit_page.html` | The page of your kit, in your language: steps, message to copy, covers, rules, settings, the Excel sheet by sheet, saved reports and files. |
| `data/week.example.json` | The week file with invented players: every field the Excel reads. |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it as
an artifact called **"Strongest Governor Kit [TAG]"** (with your alliance tag, e.g. "Strongest
Governor Kit [ABC]") in your Claude account, so every new chat can use it:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, optional sister alliance, language. The same file every event uses. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended with more than one event) | Claude, growing every event |
| `kit.json` | Where the texts go on your cover, the cap multiplier (or none) and, only for other phone sizes, the zones of the ranking screen. [Example](kit.example.json) | Claude (once) |
| `covers/` | Your cover template, one title ribbon per day (+ Total and Final) and an optional crown icon. [How to make them](covers/README.md) | you (once) |
| `history/` | One JSON file per event: the source of truth for the Excel. [Details](history/README.md) | Claude, every day |
| `index.html`, `assets/`, `scripts/` | The page of your kit, with a copy of the scripts to read | Claude, after every report |

There are **no page templates** in this kit: the ranking pages are your screenshots, tidied up
([why](templates/README.md)).

## Setup (first time)

1. Install the skill [`skills/kingshot-strongest-governor-report`](../../skills/kingshot-strongest-governor-report/)
   in Claude ([`dist/kingshot-strongest-governor-report.zip`](../../dist/kingshot-strongest-governor-report.zip);
   see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Strongest Governor kit"*. Claude will ask you, one
   at a time, for:
   - your alliance tag, name and kingdom (skipped if you already have another kit of this repository),
     and a sister alliance if you have one;
   - whether your kingdom uses a point cap (threshold × 3, × 4…) or none;
   - your cover template and ribbons ([how](covers/README.md));
   - the screenshots of one day, to check the page on your phone's screen size.
3. Claude saves everything in an artifact called **"Strongest Governor Kit [TAG]"**. From then on, each
   new chat only needs the screenshots (and the day's Tips / targets / rewards).

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Summary | Day by day: stage, threshold, multiplier, real cap, #1 of the day, Top 100 total, #100 / #200 cut-offs, your alliance's players, points and share, players over the cap. Top 100 points by alliance per day, the kingdoms' final ranking, charts, Top 10 of the week and your alliance's Top 10. |
| Day 1 … Day 7 | The stage's ranking (Top 100 + extra positions) with gap to #1, rank in alliance and, with a cap rule, % of the cap and "Over limit" / "Within"; points by alliance; your sister alliance and your own alliance's members; on the right, points per action (with speedup hours to reach the cap), the daily targets and the stage's ranking rewards. |
| Over the Cap | Only with a cap rule. By alliance: players over the cap, times over, total excess and day by day; every player over the cap, most days first; and the full list day by day. Your alliance in gold. |
| Final Results | Cross-Kingdom kingdom ranking, Top 10 + cut-offs of the personal ranking, your kingdom's governors in the Cross-Kingdom Top 100, and your kingdom's Total ranking with each player's days over the cap. |
| Cross-Kingdom Personal | All the governors of the Cross-Kingdom Top 100 + cut-offs, Top 100 by kingdom and your kingdom by alliance. |
| Player Tracker | Every player of your kingdom's daily rankings: points and rank per day, days listed, week points, best rank, days over the cap. |
| &lt;TAG&gt; Tracker | The same, only your alliance. |
| Alliance Tracker | Top 100 points of every alliance per day, appearances, over-cap flags and best player. |
| Week Rewards & Info | The whole-event rewards you sent (Total ranking, Cross-Kingdom rankings, milestones…). |
| Notes & Sources | How the workbook is built: sources, cap rule, tags, names. |

## Rewards

There are no fixed values here: targets and rewards change with the age of your server, so the Excel only shows the ones you
send. **Optional:** without those screens the report is made all the same, and that part says "Pending".

## Rules the reports follow

- Names are written exactly as the game shows them (decorated letters, CJK…); tags are
  case-sensitive (`ABC` is not `Abc`).
- Each day counts the tag a player shows that day.
- With a cap rule: 1 point over the real cap = over the limit.
- Nobody's row is highlighted (not even yours).
- Points per action, targets and rewards are always the ones your server shows: nothing is assumed.

## Which phones work?

**You don't need an iPhone.** The scripts were measured on the author's phone (screenshots of 1170 × 2532), so with that
size they work as they are. With **any other phone, iPhone or Android, it may work at the first try or it may need a small
adjustment**: other sizes are scaled to that width by themselves, and if the parts of the screen are not where the
scripts expect them, Claude measures them once during setup and keeps the numbers in your kit (`kit.json` → `rows`).

Look at the pages of your first report with care. If something is cut wrong, tell Claude what you see and it
adjusts it; if it still fails, open an [issue](https://github.com/andresito-it/kingshot-reports/issues) with the model of your phone and a screenshot with the names covered.

## Requirements (technical)

The scripts run inside Claude's workspace (Python 3 with Pillow, NumPy, openpyxl and LibreOffice), so
there is nothing to install on your side. To run them on your own computer:
`pip install pillow numpy openpyxl fonttools` and LibreOffice (only for `recalc.py`).
