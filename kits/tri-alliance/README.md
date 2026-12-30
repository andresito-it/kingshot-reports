# Tri-Alliance Clash kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the screenshots of the **Tri-Alliance Clash** into:

- **A combatants page per legion**, before the battle: who signed up as Join and as Substitute, by rank and power.
- **One PDF per legion**, after the battle: cover, the whole result in one long page (Best Legion, MVP, Point Details
  and both Merit rankings), the battle mail and the combatants.
- **One Excel per battle day** with every legion: result, buildings, MVPs, every player, who signed up and did not
  show, comparison with the previous battle and participation since the first one.

It works with one legion or two. Each legion is its own battle, with its own rivals.

Examples: a real battle with names, avatars and alliances hidden, shortened and watermarked
([`Tri-Alliance_example_watermarked.pdf`](examples/Tri-Alliance_example_watermarked.pdf)), and a sample Excel made
from invented players ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- Overview:

  ![Overview](examples/previews/overview.png)

- Battle:

  ![Battle](examples/previews/battle.png)

- Players:

  ![Players](examples/previews/players.png)

- Merit:

  ![Merit](examples/previews/merit.png)

- Participation:

  ![Participation](examples/previews/participation.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Tri-Alliance_Clash_Battle_Report_November_28_2026 (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/tri-alliance/examples/Tri-Alliance_Clash_Battle_Report_November_28_2026%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow that has produced the reports of **5 battle days
(10 legion PDFs and 7 Excels)** since September 2026 (as of December 26, 2026). The first ones were made with earlier
versions of the process; the scripts published here were checked against the latest real battle (the pages of both
legions and the figures of the whole Excel).

## What you send to Claude

**Before the battle** (the list closes when it starts):

| Screen | How | Needed? |
|---|---|---|
| **Combatants** of each legion | Screenshots from top to bottom, every rank open, each one overlapping the previous | Recommended: last page of the PDF and "did not show" in the Excel |

**After each battle**, for each legion:

| Screen | How | Needed? |
|---|---|---|
| **Event screen** (the board with the three islands) | One screenshot, once the battle is over | Yes, for the cover |
| **Battle Results**: Best Legion and MVP | One screenshot each | Yes |
| **Point Details** | Each alliance open and whole in at least one screenshot (usually 3) | Yes |
| **Personal Merit Ranking**: Squad and Alliance | Screenshots from rank 1 to the last | Yes |
| **Battle mail** | The top (date, Stats and MVP) and its Personal Point Ranking to the end | Yes, for the Stats |

Tips that save a second try:
- In the rankings, scroll about four players at a time so that every card is whole in one screenshot.
- Any order is fine. Say which legion they are.

Then write something like *"Tri-Alliance, Legion 1"*.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-tri-alliance-report`](../../skills/kingshot-tri-alliance-report/).
The same for everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows, checks and first-time setup. |
| `scripts/combatants.py` | Combatants screenshots → one page per legion, and checks the count against the game. |
| `scripts/cover.py` | Your template + medals, names, points, banners, legion and date. |
| `scripts/merit_lists.py` | Merit screenshots → one long list, with a check sheet. Your own green card is recoloured like the others. |
| `scripts/result_page.py` | Best Legion, MVP, Point Details and both lists → one long page. |
| `scripts/mail_page.py` | The mail → one page, without buttons or your personal rewards. |
| `scripts/make_pdf.py` | Cover + pages → PDF. |
| `scripts/fit_screen.py` | Screenshots of another phone → the size and position the other scripts expect. |
| `scripts/ocr_cards.py` | Second reading of the numbers, to catch a misread digit. |
| `scripts/build_excel.py` | The Excel. It stops if the buildings do not add up to the total of the game. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers) and checks for errors. |
| `scripts/kit_page.py`, `data/kit_page.json`, `data/kit_page.html` | The page of your kit, in your language: steps, message to copy, covers, rules, settings, the Excel sheet by sheet, saved reports and files. |
| `data/battle.example.json` | A battle with invented players: every field the Excel reads. |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it as
an artifact called **"Tri-Alliance Kit [TAG]"** (with your alliance tag, e.g. "Tri-Alliance Kit [ABC]") in
your Claude account, so every new chat can use it:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, language. The same file every event uses. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended with more than one event) | Claude, growing every battle |
| `kit.json` | Your cover templates and where each text goes. [Example](kit.example.json) | Claude, measuring with you (once) |
| `covers/` | One template per position of your island. [How to make them](covers/README.md) | you (once) |
| `history/` | One JSON file per battle day: the source of truth for the Excel. [Details](history/README.md) | Claude, every battle |
| `index.html`, `assets/`, `scripts/` | The page of your kit, with a copy of the scripts to read | Claude, after every report |

There are **no page templates** in this kit ([why](templates/README.md)).

## Setup (first time)

1. Install the skill [`skills/kingshot-tri-alliance-report`](../../skills/kingshot-tri-alliance-report/)
   in Claude ([`dist/kingshot-tri-alliance-report.zip`](../../dist/kingshot-tri-alliance-report.zip);
   see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Tri-Alliance kit"*. Claude will ask you, one
   at a time, for:
   - your alliance tag, name and kingdom (skipped if you already have another kit of this repository);
   - your cover template ([how](covers/README.md));
   - your previous battles, if you want them in the history (even only the points of each player).
3. Claude saves everything in an artifact called **"Tri-Alliance Kit [TAG]"**. From then on, each
   new chat only needs the screenshots of the battle.

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Overview | Both legions side by side: place, points, gap, members, sign-ups, no-shows, averages; top 3, biggest rise and drop. |
| L1 / L2 Battle | The three alliances, buildings held, points per minute, Stats and MVPs, merit podium, comparison with the previous battle. |
| L1 / L2 Players | Personal ranking, everyone who signed up with "Participated?" and points per 1M power, and the change of each player since the previous battle. |
| L1 / L2 Merit | Weight of each alliance and the full Merit ranking of the three, with kills, deaths and assists; your alliance apart. |
| Participation | One column per battle and legion: who played, battles played, total and average. |
| Names | Optional: in-game name of each player. |

## Rules the reports follow

- Nobody's row is highlighted (not even yours), and your personal rewards never appear.
- Substitutes are shown apart from the combatants: each count is the one of its own block.
- A number that does not fit is read again, never forced.
- People who change name between the sign-up and the battle are only joined after you confirm it.

## Known limits

- The banners on the cover are cut from your event screen: if a button covers one, Claude may ask for another
  screenshot or a picture of the banner.

## Which phones work?

**You don't need an iPhone.** The scripts were measured on the author's phone (screenshots of 1170 × 2532), so with that
size they work as they are. With **any other phone, iPhone or Android, it may work at the first try or it may need a small
adjustment**: the game draws everything in proportion to the width of the screen, but the notch and the length of the
screen move things up or down.

`scripts/fit_screen.py` takes care of that by itself: it scales your screenshots, recognises which screen each one is
(combatants, Best Legion, MVP, Point Details, both Merit rankings, mail and event screen) and moves it to its place. It says so when it is
not sure. So far it has been tested with **simulated** sizes of other phones (1179 × 2556, 1290 × 2796, 1080 × 2340,
1080 × 2400 and 1440 × 3200), not yet with screenshots of a real one. In long lists, overlap your screenshots by a whole card.

Look at the pages of your first report with care. If something is cut wrong, tell Claude what you see and it
adjusts it; if it still fails, open an [issue](https://github.com/andresito-it/kingshot-reports/issues) with the model of your phone and a screenshot with the names covered.

## Requirements (technical)

The scripts run inside Claude's workspace (Python 3 with NumPy, OpenCV, Pillow, pytesseract, ReportLab, openpyxl and
LibreOffice), so there is nothing to install on your side. To run them on your own computer:
`pip install numpy opencv-python pillow pytesseract reportlab openpyxl fonttools`, plus Tesseract and LibreOffice
(only for `recalc.py`).
