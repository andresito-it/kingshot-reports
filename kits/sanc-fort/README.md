# Sanctuary & Fortress kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the garrison and rally screens of the **Sanctuaries and Fortresses** your alliance captures into:

- **One PDF per building**: cover, then the garrison and the rally side by side as two long, clean images
  (every player with heroes and troops), and the building's Contribution Ranking as one page.
- **One Excel per day** with all the buildings: summary and highlights, one sheet per building, contribution,
  battle reports, heroes, rewards, troops lost, and who was in several buildings.

You send a **screen recording** or **screenshots**; the scripts join them, remove buttons, bars and
countdowns, and check that every player's troops add up to the totals of the game.

> **Version 1.** This is the event with the most odd cases (long lists, cards that open and close, cut
> screens), so expect frequent fixes in the [changelog](../../CHANGELOG.md). If something comes out wrong,
> [open an issue](../../../../issues) with a screenshot (cover the names).
> **Coming later:** rebuilding a building nobody captured on screen from its battle report.

Examples: a real building with names, avatars and coordinates hidden, watermarked
([`Sanc_Fort_example_watermarked.pdf`](examples/Sanc_Fort_example_watermarked.pdf)), and a sample Excel made
from invented players ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- Summary:

  ![Summary](examples/previews/summary.png)

- A building (left part):

  ![A building (left part)](examples/previews/building.png)

- Battle Reports (only when you send the battle mail):

  ![Battle Reports](examples/previews/battle.png)

- Contribution:

  ![Contribution](examples/previews/contribution.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Garrison_Report_Sanc_Fort_2026-11-27 (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/sanc-fort/examples/Garrison_Report_Sanc_Fort_2026-11-27%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow that has produced the reports of **11 battle
days (52 building PDFs and 11 Excels)** since October 2026 (as of January 1, 2027). The first ones were
made with earlier versions of the process; the scripts published here were checked against the latest real
day (the images of one building and the figures of the whole Excel).

## What you send to Claude

For each building:

| Screen | How | Needed? |
|---|---|---|
| **Garrison** of the building | Recording or screenshots, first card to last, **every player card expanded** | Yes |
| **Rally** (War > the rally) | The same, before it disappears | Recommended |
| **Contribution Ranking** | Screenshots, any number, any order | Optional |
| **Battle report** (Mail > the battle > Battle Details) | Recording or screenshots, cards expanded | Optional: losses and kills per player in the Excel |

Tips that save a second try:
- Open all the cards first, then record **one** slow pass from top to bottom and wait a second at the end.
- iPhone: move the AssistiveTouch button to a bottom corner. The script removes it, but there it bothers least.
- Screenshots: overlap them, so every player card is whole in at least one.

Then write something like *"Sanctuary 7 of today"*, and tell Claude which building is the last of the day.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-sanc-fort-report`](../../skills/kingshot-sanc-fort-report/).
The same for everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows, checks and first-time setup. |
| `scripts/video_cards.py` | Recording → one long image of the garrison, the rally or the battle report. |
| `scripts/assistivetouch.py`, `rally_header_clean.py`, `rally_header_center.py` | Used by the one above: remove the iPhone floating button and tidy the rally header. |
| `scripts/shots_cards.py` | The same garrison and rally images from screenshots. |
| `scripts/garrison_button.py` | Removes the round "..." button that the game draws on the garrison cards. |
| `scripts/rally_fix.py` | Last touches on the rally: "Arrived" on every card, no red "−" buttons (captain's recording). |
| `scripts/ranking_page.py` | Contribution Ranking screenshots → one page. Your own green row is recoloured like the others. |
| `scripts/make_pdf.py` | Cover + garrison and rally + ranking → PDF. |
| `scripts/fit_screen.py` | Screenshots of another phone → the size and position the other scripts expect. |
| `scripts/build_excel.py` | The day's Excel. It stops if the troops do not add up to the totals of the game. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers) and checks for errors. |
| `scripts/kit_page.py`, `data/kit_page.json`, `data/kit_page.html` | The page of your kit, in your language: steps, message to copy, covers, rules, settings, the Excel sheet by sheet, saved reports and files. |
| `data/day.example.json` | A day with invented players: every main field the Excel reads. |
| `data/rewards.json` | Chests, building rewards, coordinates and rebel troops of one kingdom. |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it as
an artifact called **"Sanc & Fort Kit [TAG]"** (with your alliance tag, e.g. "Sanc & Fort Kit [ABC]") in
your Claude account, so every new chat can use it:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, language. The same file every event uses. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended with more than one event) | Claude, growing every day |
| `kit.json` | Your join rules (or none) and which cover goes with each building. [Example](kit.example.json) | you answer, Claude writes it (once) |
| `covers/` | A cover for Sanctuaries and one for Fortresses. [How to make them](covers/README.md) | you (once) |
| `heroes/` | Hero portraits cut from your own screenshots, so Claude recognises them next time. None are included here | Claude, after you confirm each name |
| `data/rewards.json` | Only if your kingdom's rewards or coordinates are different | Claude (once) |
| `history/` | One JSON file per day: the source of truth for the Excel. [Details](history/README.md) | Claude, every day |
| `index.html`, `assets/`, `scripts/` | The page of your kit, with a copy of the scripts to read | Claude, after every report |

There are **no page templates** in this kit ([why](templates/README.md)).

## Setup (first time)

1. Install the skill [`skills/kingshot-sanc-fort-report`](../../skills/kingshot-sanc-fort-report/)
   in Claude ([`dist/kingshot-sanc-fort-report.zip`](../../dist/kingshot-sanc-fort-report.zip);
   see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Sanc & Fort kit"*. Claude will ask you, one
   at a time, for:
   - your alliance tag, name and kingdom (skipped if you already have another kit of this repository);
   - your join rules, if you have any: heroes joiners may send first, formation, full march or just a maximum of troops;
   - your two covers ([how](covers/README.md));
   - the screens of one building, to check the result on your phone, and the building's reward screen.
3. Claude saves everything in an artifact called **"Sanc & Fort Kit [TAG]"**. From then on, each
   new chat only needs the screens of the day.

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Summary | Every building side by side and the day's total: power, capacity, fill rate, governors, troops by type and tier, join rules, troops lost, contribution. Highlights of the day. |
| One per building | Each player in garrison order: heroes, troops by type, formation, tiers, status (OK, slightly short, low troops) and, with a rule, whether the first hero is valid. |
| Contribution | The in-game ranking crossed with the troops each player sent and left there. |
| Battle Reports | Only with the battle mail: totals of each attack, and kills, injured and power lost per player. |
| Heroes | List of heroes by generation, your rule and the first hero of every joiner. |
| Rewards | Chests and the reward of each building, marking the ones captured today. |
| Rally vs Garrison | What each player sent and what was left after the rebels. |
| Troop Detail | Every troop line; the other sheets are calculated from it. |
| Players | With two or more buildings: who was in each one. |
| Names | Optional: in-game name of each player. |

## Rewards

The Excel has a Rewards sheet from the start, with the chests, the reward and coordinates of each building and the rebel
troops **of one kingdom**. Claude checks them with you the first time; if yours are different, it saves your own copy in your
kit (`data/rewards.json`). **Optional:** if you don't want the sheet, say so once and it is left out.

## Rules the reports follow

- The building is shown as it was when you captured it on screen; whoever joined later is left out.
- With a battle report, the players in it are the ones who arrived.
- Troops always add up to the totals of the game; a number that does not fit is read again, never forced.
- Nobody's row is highlighted (not even yours).
- **Join rules are yours, or none.** Many alliances have no rules, and that is fine: those columns are simply
  left out. The ones in the examples (first heroes, 50/20/30, 70,000 troops) are only an example, not something
  the game asks for or a recommendation.

## Known limits of version 1

- A building that nobody captured on screen cannot be rebuilt yet.
- If a recording has two passes with the cards in different states, Claude may need to work from still
  frames instead (slower).
- Coordinates, rewards and rebel troops come from one kingdom: Claude checks them with you the first time.

## Which phones work?

**You don't need an iPhone.** The scripts were measured on the author's phone (screenshots of 1170 × 2532), so with that
size they work as they are. With **any other phone, iPhone or Android, it may work at the first try or it may need a small
adjustment**: the game draws everything in proportion to the width of the screen, but the notch and the length of the
screen move things up or down.

`scripts/fit_screen.py` takes care of that by itself: it scales your screenshots, recognises which screen each one is
(garrison, rally, Contribution Ranking, Battle Details and mail) and moves it to its place. It says so when it is
not sure. So far it has been tested with **simulated** sizes of other phones (1179 × 2556, 1290 × 2796, 1080 × 2340,
1080 × 2400 and 1440 × 3200), not yet with screenshots of a real one. In long lists, overlap your screenshots by a whole card.

Look at the pages of your first report with care. If something is cut wrong, tell Claude what you see and it
adjusts it; if it still fails, open an [issue](https://github.com/andresito-it/kingshot-reports/issues) with the model of your phone and a screenshot with the names covered.

## Requirements (technical)

The scripts run inside Claude's workspace (Python 3 with NumPy, OpenCV, Pillow, img2pdf, openpyxl, FFmpeg and
LibreOffice), so there is nothing to install on your side. To run them on your own computer:
`pip install numpy opencv-python pillow img2pdf openpyxl`, plus FFmpeg (recordings) and LibreOffice
(only for `recalc.py`).
