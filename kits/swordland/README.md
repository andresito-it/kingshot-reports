# Swordland kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the screenshots of **Swordland Showdown** and **Swordland Summit League** into:

- **A Power Ranking** of the whole alliance, before the battle, with the cards of the game.
- **One PDF per legion**, after the battle: cover, result and MVP, the battle mail and who signed up.
- **One Excel per battle day** with every legion: result, points by category, MVPs, every player, who signed up and did
  not score, comparison with the previous battle, participation, and the Power Ranking compared with the last one.

It works with one legion or two. Each legion is its own battle, with its own rival.

Examples: a real battle with names, avatars and alliances hidden, shortened and watermarked
([`Swordland_example_watermarked.pdf`](examples/Swordland_example_watermarked.pdf)), and a sample Excel made from
invented players ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- Overview:

  ![Overview](examples/previews/overview.png)

- Battle:

  ![Battle](examples/previews/battle.png)

- Players:

  ![Players](examples/previews/players.png)

- Participation:

  ![Participation](examples/previews/participation.png)

- Power Ranking:

  ![Power Ranking](examples/previews/power_ranking.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Swordland_Showdown_Battle_Report_December_6_2026 (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/swordland/examples/Swordland_Showdown_Battle_Report_December_6_2026%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow that has produced the reports of **12 battle days
(24 legion PDFs, 16 Excels and 11 Power Rankings)** since September 2026, Showdown and Summit League (as of December 27,
2026). The first ones were made with earlier versions of the process; the scripts published here were checked against
the latest real battle, a Showdown (the pages of both legions, and the player and power comparisons of the Excel).

## What you send to Claude

**Before the battle** (the list closes when it starts):

| Screen | How | Needed? |
|---|---|---|
| **Combatants** of each legion | Screenshots from top to bottom, every rank open, each one overlapping the previous. One of the two lists complete, with every member | Yes, for the Power Ranking, the last page of the PDF and "did not score" |

**After each battle**, for each legion:

| Screen | How | Needed? |
|---|---|---|
| **Victory / Failed** | The three screens that open one after another: both alliances with n/30, the table of points, and the MVP | Yes |
| **Event screen** | One screenshot once the battle is over, with that legion selected | Yes, for the cover |
| **Battle mail** | From the top to the last player, each screenshot overlapping the previous | Yes |

Tips that save a second try:
- The result screens open only once. If you missed them, the event screen has a **Battle Results** button.
- Before the first screenshot of the mail, wait until the coins and messages of the game are gone.
- Any order is fine. Say which legion they are.

Then write something like *"Swordland, Legion 1"*.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-swordland-report`](../../skills/kingshot-swordland-report/).
The same for everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows, checks and first-time setup. |
| `scripts/combatants.py` | Combatants screenshots → numbered cards, one sign-up page per legion and the Power Ranking. Checks the count and the power against the game. |
| `scripts/cover.py` | Your template + shield, banners, names, powers, legion, date and round. |
| `scripts/result_page.py` | Result, points and MVP → one page. |
| `scripts/mail_page.py` | The mail → one page, without buttons or your personal rewards. Also a first reading of the ranking. |
| `scripts/make_pdf.py` | Cover + pages → PDF. |
| `scripts/fit_screen.py` | Screenshots of another phone → the size and position the other scripts expect. |
| `scripts/build_excel.py` | The Excel. It stops if the numbers do not add up to the ones of the game. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers) and checks for errors. |
| `scripts/kit_page.py`, `data/kit_page.json`, `data/kit_page.html` | The page of your kit, in your language: steps, message to copy, covers, rules, settings, the Excel sheet by sheet, saved reports and files. |
| `data/battle.example.json` | A battle with invented players: every field the Excel reads. |
| `data/rewards_showdown.example.json`, `data/rewards_summit.example.json` | Rewards seen in the game, for the optional Rewards sheet. Check them against yours. |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it as
an artifact called **"Swordland Kit [TAG]"** (with your alliance tag, e.g. "Swordland Kit [ABC]") in
your Claude account, so every new chat can use it:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, language. The same file every event uses. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended with more than one event) | Claude, growing every battle |
| `kit.json` | Your cover templates and where each text goes. [Example](kit.example.json) | Claude, measuring with you (once) |
| `covers/` | One template for each event you play. [How to make them](covers/README.md) | you (once) |
| `data/rewards_showdown.json`, `data/rewards_summit.json` | Optional: your Rewards screens | Claude (once) |
| `history/` | One JSON file per battle day: the source of truth for the Excel. [Details](history/README.md) | Claude, every battle |
| `index.html`, `assets/`, `scripts/` | The page of your kit, with a copy of the scripts to read | Claude, after every report |

There are **no page templates** in this kit ([why](templates/README.md)).

## Setup (first time)

1. Install the skill [`skills/kingshot-swordland-report`](../../skills/kingshot-swordland-report/)
   in Claude ([`dist/kingshot-swordland-report.zip`](../../dist/kingshot-swordland-report.zip);
   see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Swordland kit"*. Claude will ask you, one
   at a time, for:
   - your alliance tag, name and kingdom (skipped if you already have another kit of this repository);
   - your cover template ([how](covers/README.md));
   - your previous battles, if you want them in the history (even only the points of each player).
3. Claude saves everything in an artifact called **"Swordland Kit [TAG]"**. From then on, each
   new chat only needs the screenshots of the battle.

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Overview | Both legions side by side: result, points, categories, sign-ups, who did not score; top 3, biggest rise and drop, summary of the Power Ranking. |
| L1 / L2 Battle | Both alliances, points by category, MVPs and the comparison with the previous battle. |
| L1 / L2 Players | Personal ranking, everyone who signed up with "Scored?" and points per 1K power, and the change of each player since the previous battle. |
| Participation | One column per battle and legion, Showdown and Summit League together: battles played, sign-ups, sign-ups with 0 points, total and average. |
| Power Ranking | Every member by power, change of power and position since the last one, who is new, who left, and visitors apart. |
| Rewards | Optional: what each tier, place and bracket gives. See below. |
| Names | Optional: in-game name of each player. |

## Rewards

**Optional.** The Excel can have a Rewards sheet with what each tier, place and bracket gives. To add it, tell Claude
*"add the rewards"*. It starts from the values one alliance saw in the game in 2026, one file for Showdown and another for the
Summit League, and corrects them with your own **Rules → Rewards** screens. Without that, the Excel simply has no such sheet.
These are the general tables of the game: the rewards you received yourself never appear.

## Rules the reports follow

- Nobody's row is highlighted (not even yours), and your personal rewards never appear.
- Substitutes are shown apart from the combatants: each count is the one of its own block.
- Farms and guests ("visitors") are listed apart and not counted.
- A number that does not fit is read again, never forced.
- People who change name between the sign-up and the battle are only joined after you confirm it.

## Known limits

- The Summit League uses the same pages and Excel. Its **cover** was checked with a real event screen; the result and mail
  pages have only been run on a real Showdown with these published scripts.
- **Coming later:** the final report of a Summit League season (qualifier, championship, leaderboard). It will be optional. It
  needs the screens of a whole season, so it will be prepared and tested when the next one ends. The weekly reports do not need it.

## Which phones work?

**You don't need an iPhone.** The scripts were measured on the author's phone (screenshots of 1170 × 2532), so with that
size they work as they are. With **any other phone, iPhone or Android, it may work at the first try or it may need a small
adjustment**: the game draws everything in proportion to the width of the screen, but the notch and the length of the
screen move things up or down.

`scripts/fit_screen.py` takes care of that by itself: it scales your screenshots, recognises which screen each one is
(combatants, result, MVP, mail, event screen) and moves it to its place. It says so when it is not sure. So far it has been
tested with **simulated** sizes of other phones (1179 × 2556, 1290 × 2796, 1080 × 2340, 1080 × 2400 and 1440 × 3200), not
yet with screenshots of a real one. In long lists, overlap your screenshots by a whole card.

Look at the pages of your first report with care. If something is cut wrong, tell Claude what you see and it
adjusts it; if it still fails, open an [issue](https://github.com/andresito-it/kingshot-reports/issues) with the model of your phone and a screenshot with the names covered.

## Requirements (technical)

The scripts run inside Claude's workspace (Python 3 with NumPy, SciPy, OpenCV, Pillow, pytesseract, ReportLab, openpyxl
and LibreOffice), so there is nothing to install on your side. To run them on your own computer:
`pip install numpy scipy opencv-python pillow pytesseract reportlab openpyxl fonttools`, plus Tesseract and LibreOffice
(only for `recalc.py`).
