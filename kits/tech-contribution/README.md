# Tech Contribution kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the weekly **Alliance Tech Contribution** mail (the ranking the game sends every Monday, with up to 25 players) into:

- **One PDF per week** — a cover with the dates of the week, plus the whole ranking as one long, clean
  page (all the screenshots stitched together, without the phone bars or the mail buttons).
- **A cumulative Excel** — the week's ranking compared with each player's previous appearance, a Hall
  of Fame, streaks, charts, a summary of every week and the full history of ranks and points.

Examples: a real weekly PDF with names and avatars hidden, watermarked
([`Tech_Contribution_example_watermarked.pdf`](examples/Tech_Contribution_example_watermarked.pdf)), and
a sample Excel made from invented players ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- Latest Ranking:

  ![Latest Ranking](examples/previews/latest_ranking.png)

- Hall of Fame:

  ![Hall of Fame](examples/previews/hall_of_fame.png)

- Streaks:

  ![Streaks](examples/previews/streaks.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Weekly_Alliance_Tech_Contribution_Nov23-29_2026 (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/tech-contribution/examples/Weekly_Alliance_Tech_Contribution_Nov23-29_2026%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow that has produced 19 weekly reports since
August 2026 (as of December 28, 2026). The first months were made with earlier versions of the process;
the scripts published here reproduce the latest real week exactly (same stitched page, same figures).

## Only the mail, on purpose

The mail lists up to 25 players. In some alliances it lists fewer (we have seen 9): the report works the same.

The report uses **only the mail**. The mail is fixed: it arrives once the week is over and never changes.
The full alliance ranking inside the game resets at the end of the week, so it has to be captured in the
last minutes, when points can still move. A report made from the mail is always exact and every week is
comparable with the others.

## What you send to Claude each week

The screenshots of the **Tech Contribution ranking mail**, scrolling from the top ("No. 1") to the last
player and the "Expires in…" line. Overlapping between screenshots is fine, and so is sending them out
of order. Then write something like *"Weekly tech of last week"*.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-tech-contribution-report`](../../skills/kingshot-tech-contribution-report/).
The same for everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows: reading the mail, names, checks, building the files, first-time setup. |
| `scripts/run_week.py` | The whole week in one command: checks the data, saves the week in your history, stitches the mail, builds the Excel, recalculates it and makes the PDF. |
| `scripts/mail_stitch.py` | Joins the mail screenshots into one continuous strip. It measures the scroll between screenshots and avoids the two arrows the mail viewer draws over the list, and repairs the header bands when an arrow covers their edge. |
| `scripts/tech_pdf.py` | Builds the PDF: your cover with the dates stamped on it + the ranking page. Writes preview images to check the top and bottom of the page. |
| `scripts/build_excel.py` | Rebuilds the whole Excel from your `history/` folder. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers), forces Calibri everywhere and checks for errors. |
| `scripts/stamp.py` | Writes the dates on the cover (gold letters). |
| `scripts/kit_page.py`, `data/kit_page.html` | The page of your kit, in your language. |
| `data/rewards.json` | The gems and coins the mail gives to each rank, and the points step used to catch misread digits. |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it as
an artifact called **"Tech Contribution Kit [TAG]"** (with your alliance tag, e.g. "Tech Contribution
Kit [ABC]") in your Claude account, so every new chat can use it:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, language. The same file every event uses. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended with more than one event) | Claude, growing every week |
| `kit.json` | Where the dates go on your cover, the file name prefix and, only for other phone sizes, the zones of the mail screenshot. [Example](kit.example.json) | Claude (once) |
| `covers/` | 1 empty cover, optional: without it the PDF gets a plain cover. [How to make it](covers/README.md) | you (once) |
| `index.html`, `assets/`, `scripts/` | The page you see when you open the kit: steps, previews, rules, weeks and files, in your language | Claude, every week |
| `data/rewards.json` | Only if your mail shows other gems or coins | Claude (once) |
| `history/` | One JSON per week: the source of truth for the Excel. [Details](history/README.md) | Claude, every week |

There are **no page templates** in this kit: the ranking page is the mail itself, stitched.

This folder (`kits/tech-contribution/`) contains the documentation of the kit and
[`examples/`](examples/): an example history with invented players, the Excel it produces and an example
of the weekly settings file.

## Setup (first time)

1. Install the skill [`skills/kingshot-tech-contribution-report`](../../skills/kingshot-tech-contribution-report/)
   in Claude ([`dist/kingshot-tech-contribution-report.zip`](../../dist/kingshot-tech-contribution-report.zip);
   see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Tech Contribution kit"*. Claude will ask you, one
   at a time, for:
   - your alliance tag, name and kingdom (skipped if you already have another kit of this repository);
   - your members (optional — names can also be added as they appear);
   - your cover (optional; you can add it later);
   - the mail screenshots of one week, to check the page on your phone's screen size.
3. Claude saves everything in an artifact called **"Tech Contribution Kit [TAG]"**. From then on, each
   new chat only needs the screenshots.

Already keeping a Tech Contribution Excel? Send it during setup and Claude turns it into `history/`
files, so your past weeks stay in the report.

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Latest Ranking | The week's Top 25: rank (medal colours for the top 3), Player, in-game name that week, points, gems and coins of the mail, status (continuing / returning / new), the week it is compared with, previous rank, rank and points change, weeks in the Top 25 so far and current streak. |
| Hall of Fame | Everyone who ever reached the Top 25, sorted by weeks at #1, then Top 3, Top 10 and Top 25: best and average rank, total, average and best points, gems and coins earned, current and longest streaks. |
| Streaks | Records of consecutive weeks at #1, in the Top 3, Top 10 and Top 25 (who, how long, from when to when, still active or ended), and the streaks that are running right now. |
| Charts | Rank and points per week of the Top 8 of the Hall of Fame. |
| Weekly Summary | One row per week: total and average points of the Top 25, #1 and #2 with their points and the gap, the points of the last place, who entered and who left the Top 25, the biggest rise and fall, notes. |
| Rank History | Rank of every player in every week (gold, silver, bronze, green for 4–10). |
| Points History | Points of every player in every week. |
| Names (optional) | Every in-game name seen in the mail and the Player it belongs to, with first and last week. |
| &lt;week&gt; (not counted) | Only if you mark a week as not counted: its ranking, shown apart. |

**A week that should not count.** Some weeks are not comparable (for example, most members left the
alliance for a few days for another event, so the mail only lists the few who stayed). Tell Claude and
that week is kept on its own sheet and left out of every statistic; streaks continue across it.

**The Names sheet is your choice.** By default the Excel keeps it when your names live in
`config/names.json`, and leaves it out when you use the shared [Player Names](../player-names/) list
(it would only be a copy of it). To have it always or never, set `"names_sheet"` to `true` or `false` in
`config/alliance.json`, or just tell Claude.

## Rewards

The gems and coins of each rank are two columns of the ranking, from the start. If your mail shows other amounts, tell Claude and
it saves your own copy in your kit (`data/rewards.json`).

## Rules the reports follow

- The week runs Monday to Sunday; it is the week **before** the date on the mail.
- Names are written exactly as the game shows them; one person = one Player name in every sheet,
  whatever in-game name they use that week.
- Points must go from high to low. Almost all are multiples of 120; any other total is read again and kept
  if the mail really shows it.
- Changes are measured against each player's previous appearance in the Top 25, which may be more than
  one week ago.
- Nobody's row is highlighted (not even yours).

## Which phones work?

**You don't need an iPhone.** The scripts were measured on the author's phone (screenshots of 1170 × 2532), so with that
size they work as they are. With **any other phone, iPhone or Android, it may work at the first try or it may need a small
adjustment**: other sizes are scaled to that width by themselves, and if the parts of the screen are not where the
scripts expect them, Claude measures them once during setup and keeps the numbers in your kit (`kit.json` → `mail`).

Look at the pages of your first report with care. If something is cut wrong, tell Claude what you see and it
adjusts it; if it still fails, open an [issue](https://github.com/andresito-it/kingshot-reports/issues) with the model of your phone and a screenshot with the names covered.

## Requirements (technical)

The scripts run inside Claude's workspace (Python 3 with Pillow, NumPy, OpenCV, openpyxl, img2pdf, pypdf
and LibreOffice), so there is nothing to install on your side. To run them on your own computer:
`pip install pillow numpy opencv-python-headless openpyxl img2pdf pypdf` and LibreOffice (only for
`recalc.py`).
