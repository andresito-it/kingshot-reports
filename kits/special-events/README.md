# Special Events kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the screenshots of the seasonal events of Kingshot (Halloween Party, Patron of Plenty, Governor of the Winter… one
stage per day and a ranking of the whole kingdom) into:

- **One PDF per day** — your cover and the ranking of the stage, Top 100 + the special positions (200, 500), as one long, clean
  page. Without the phone bars, the back arrow or your own fixed row.
- **A final PDF** with the Total ranking, and one more for each side ranking if the event has them.
- **A cumulative Excel** that grows every day and ends as the final report: every day, the Total, a tracker of every player, the
  alliances, rewards, missions and, if your kingdom has one, who went over the point limit.

> **Please read this first: fixes can take longer here.** Special events appear whenever the game decides, a few times a year and
> without a known calendar, and each one comes with new colours and sometimes new screens. That means a new event can bring an error
> nobody has seen, and that **a fix may come later than usual, or have to wait for the next special event** to be checked. If
> something fails, tell Claude what you see (most things can be solved in the same chat) and open an
> [issue](https://github.com/andresito-it/kingshot-reports/issues) with a screenshot with the names covered: the more events and
> kingdoms it is tried on, the better it gets.

Examples: a real day with names and avatars hidden, shortened and watermarked
([`Special_Event_example_watermarked.pdf`](examples/Special_Event_example_watermarked.pdf)), and a sample Excel made from invented
players ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- Summary:

  ![Summary](examples/previews/summary.png)

- A day sheet (left part):

  ![A day sheet (left part)](examples/previews/day.png)

- Final Total:

  ![Final Total](examples/previews/final_total.png)

- Rule Check:

  ![Rule Check](examples/previews/rule_check.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Governor_of_the_Winter_2026_Final_Report (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/special-events/examples/Governor_of_the_Winter_2026_Final_Report%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow that has produced the reports of **3 events (21 daily PDFs, 3 Total
PDFs, 3 side ranking PDFs and 3 final Excels)** since October 2026 (as of December 29, 2026): Halloween Party, Patron of Plenty and
Governor of the Winter. The first ones were made with earlier versions of the process. The scripts published here were checked
against the last event only (its 7 days and its Total: same ranks, same pages, same figures in the Excel).

## What you send to Claude

**Once, when the event starts** (only what you want in the report):

| Screen | What for |
|---|---|
| Any screen with the name and the dates of the event | Titles and file names |
| **Rewards** of the stages and of the Total | Rewards sheet, and what each player gets |
| The **"!"** panel of each stage | Missions sheet |
| **Target Points** of each day | The last step is the threshold of the day, needed for the point limit |

**Every day**, when the stage has closed:

| Screen | How | Needed? |
|---|---|---|
| **Leaderboard → Stage** | From #1 to #100, about five players at a time, down to the end of the list (200 / 500) | Yes |

**At the end**: the last day, and **Leaderboard → Total**, the same way.

Overlap the screenshots a little, so every card is whole in one of them. Any order is fine. Then write something like
*"Governor of the Winter, day 3"* or *"final results of the event"*.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-special-event-report`](../../skills/kingshot-special-event-report/).
The same for everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows: new event, every day, the end, checks and first-time setup. |
| `scripts/detect_cards.py`, `scripts/cards.py` | Find every card of the ranking and give it its rank. The colours of the event are measured on your screenshots. |
| `scripts/check_points.py` | Second reading of the points, to catch a misread digit; also finds repeated names and points out of order. |
| `scripts/ranking_pdf.py` | Cover + the long ranking page → PDF. Your own green row is recoloured like the others. |
| `scripts/make_header.py`, `scripts/title_band.py` | The title bar and the "Total Ranking" band of the event, made from your screenshots. |
| `scripts/stamp_cover.py` | Writes the date on the scroll of your cover and, if you want, your alliance's logo. |
| `scripts/build_excel.py` | Builds the whole Excel from the files of the event. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers), forces Calibri everywhere and checks for errors. |
| `scripts/kit_page.py`, `data/kit_page.json`, `data/kit_page.html` | The page of your kit, in your language: steps, message to copy, covers, rules, settings, the Excel sheet by sheet, saved reports and files. |
| `scripts/fit_screen.py` | Adapts the screenshots of other phones to the size the scripts measure on. |
| `data/event.example.json`, `data/day.example.json` | Every setting of an event, and one day, with invented players. |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it as an artifact called
**"Special Events Kit [TAG]"** (with your alliance tag, e.g. "Special Events Kit [ABC]") in your Claude account, so every new chat
can use it. One kit is enough for every event:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, language. The same file every event uses. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended: in these events many people change their name for a few days) | Claude, growing every event |
| `kit.json` | The usual point limit of your kingdom (or none) and, only for other phones, how much the screen moves. [Example](kit.example.json) | Claude (once) |
| `events/<event>/event.json` | Name, dates, stages, rule, rewards, missions, side rankings and sheets of that event. [Example](examples/event/event.json) | you answer, Claude writes it (once per event) |
| `events/<event>/history/` | One JSON file per day, and the Total: the source of truth for the Excel. [Details](history/README.md) | Claude, every day |
| `events/<event>/covers/` | Your covers, one per day (optional). [How to make them](covers/README.md) | you (once per event) |
| `index.html`, `assets/`, `scripts/` | The page of your kit, with a copy of the scripts to read | Claude, after every report |

There are **no page templates** in this kit: the pages are your screenshots, tidied up ([why](templates/README.md)).

## Setup (first time)

1. Install the skill [`skills/kingshot-special-event-report`](../../skills/kingshot-special-event-report/)
   in Claude ([`dist/kingshot-special-event-report.zip`](../../dist/kingshot-special-event-report.zip);
   see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Special Events kit"*. Claude will ask you, one at a time, for your alliance
   (skipped if you already have another kit of this repository), whether your kingdom limits the points, and the event, if one is
   running.
3. Claude saves everything in an artifact called **"Special Events Kit [TAG]"**. When the next event starts, just send its first
   screens: Claude adds it to the same kit.

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Summary | Day by day (points of the Top 100, #1, cut-off, your alliance's players and share, limit), Top 10 by sum of days, Top 10 of the Total and a chart. |
| Final Total | The Total ranking: share, gap, sum of the days in the ranking, points made outside it, days listed and rewards. |
| Day 1 … Day N | Rank, name, alliance, Player, points, gap, reward, and the change of points and rank against the day before. With a rule, how many times the threshold and who is over the limit. |
| Player Tracker | Every player: points and rank per day, days listed, sum, average, best rank and official Total. |
| Rule Check | Only with a rule: everyone over the limit on the days that count, and by how much. |
| Alliances | Players, points and share of every alliance in the Top 100, day by day. |
| Side rankings | One sheet each, with prizes and targets. Only if the event has them. |
| Kingdom Rule | Only with a rule: threshold, limit and whether each day counts, with the reason. |
| Rewards, Missions | The tables of the event, as you sent them. |
| Names | In-game names and their Player (optional). |
| Data Check | Checks of every ranking: no rank missing, points in order, nobody twice. |
| Notes & Sources | Where everything comes from. |

You can leave out any sheet (`sheets` in `event.json`).

## Rewards

**Optional.** Rewards, missions and targets are read from your own screens. The values in the example file were seen in one kingdom
in December 2026: they are there to show the format, and they can be different in yours and in every event.

## Rules the reports follow

- Names are written exactly as the game shows them; tags are case-sensitive (`ABC` is not `Abc`).
- With a point limit: 1 point over = over the limit, only on the days your kingdom counts.
- Nobody's row is highlighted in the PDF (not even yours). In the Excel, your alliance has a soft gold background.
- A themed name is never joined to a person because it looks similar: Claude asks.

## Which phones work?

**You don't need an iPhone.** The scripts were measured on the author's phone (screenshots of 1170 × 2532), so with that
size they work as they are. With **any other phone, iPhone or Android, it may work at the first try or it may need a small
adjustment**: the game draws everything in proportion to the width of the screen, but the notch and the length of the
screen move things up or down.

`scripts/fit_screen.py` scales your screenshots and moves them to their place. It recognises the screens of Governor of the Winter 2026
by itself; in an event with other colours, Claude measures one line of the screen with you, once, and keeps it in your kit. So far
it has been tested with **simulated** sizes of other phones (1179 × 2556, 1290 × 2796, 1080 × 2340, 1080 × 2400 and 1440 × 3200), not
yet with screenshots of a real one.

Look at the pages of your first report with care. If something is cut wrong, tell Claude what you see and it
adjusts it; if it still fails, open an [issue](https://github.com/andresito-it/kingshot-reports/issues) with the model of your phone and a screenshot with the names covered.

## Requirements (technical)

The scripts run inside Claude's workspace (Python 3 with Pillow, NumPy, SciPy, openpyxl, Tesseract and LibreOffice), so
there is nothing to install on your side. To run them on your own computer:
`pip install pillow numpy scipy openpyxl`, Tesseract (`detect_cards.py`, `check_points.py`) and LibreOffice (only for `recalc.py`).
