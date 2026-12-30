# Alliance Mobilization kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the screenshots of the **Alliance Mobilization** event into:

- **One PDF per edition** — your cover, the results screen, and the whole Personal Ranking and Alliance Ranking as
  one long, clean page (all the screenshots joined, without the phone bars or the fixed row at the bottom).
- **A cumulative Excel** — who met the minimum and who did not take part, every player compared with the previous
  edition, a tracker with all the editions, the alliance ranking and the trend of your alliance.

Examples: a real edition with names, avatars and alliances hidden, shortened and watermarked
([`Alliance_Mobilization_example_watermarked.pdf`](examples/Alliance_Mobilization_example_watermarked.pdf)), and a sample
Excel made from invented players ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- Summary:

  ![Summary](examples/previews/summary.png)

- Dashboard:

  ![Dashboard](examples/previews/dashboard.png)

- Leaderboard:

  ![Leaderboard](examples/previews/leaderboard.png)

- Comparison:

  ![Comparison](examples/previews/comparison.png)

- Player Tracker:

  ![Player Tracker](examples/previews/player_tracker.png)

- Alliance Ranking:

  ![Alliance Ranking](examples/previews/alliance_ranking.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Alliance_Mobilization_November_23-28_2026 (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/alliance-mobilization/examples/Alliance_Mobilization_November_23-28_2026%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow that has produced the reports of **6 editions (6 PDFs and 6
Excels)** since August 2026 (as of December 27, 2026). The first ones were made with earlier versions of the process; the
scripts published here were checked against the latest real edition (the same ranking page and the same figures).

## What you send to Claude

When the event ends ("Tally Stage"):

| Screen | How | Needed? |
|---|---|---|
| **Personal Ranking** | Screenshots from rank 1 to the last, about three players at a time so every card is whole in one of them | Yes |
| **Alliance Ranking** | The same, from 1 to 20 | Yes |
| **Results screen** (the shelves with the trophies) | One screenshot | Recommended: second page of the PDF |
| **Alliance Members** | Screenshots with every rank open, from top to bottom | Recommended: who did not take part, and when they last connected |

**Tip:** take the member list on the **first day** too. If someone leaves with points, comparing both lists tells you who.

Any order is fine, also in two messages. Then write something like *"Alliance Mobilization of this week, minimum 7,000"*.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-alliance-mobilization-report`](../../skills/kingshot-alliance-mobilization-report/).
The same for everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows, checks and first-time setup. |
| `scripts/ranking_pages.py` | Screenshots → the results page and one long page with both rankings, with a check sheet of each. Your own green card is recoloured like the others. |
| `scripts/check_rows.py` | Second reading of missions and points, to catch a misread digit, and compares the sum with the alliance total. |
| `scripts/make_pdf.py` | Cover + pages → PDF. |
| `scripts/fit_screen.py` | Screenshots of another phone → the size and position the other scripts expect. |
| `scripts/build_excel.py` | Rebuilds the whole Excel from your `history/` folder. It stops if something does not add up. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers) and checks for errors. |
| `scripts/kit_page.py`, `data/kit_page.json`, `data/kit_page.html` | The page of your kit, in your language: steps, message to copy, covers, rules, settings, the Excel sheet by sheet, saved reports and files. |
| `data/edition.example.json` | An edition with invented players: every field the Excel reads. |
| `data/rewards.example.json` | Rewards seen in one league, for the optional Rewards sheet. Check them against yours. |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it as
an artifact called **"Alliance Mobilization Kit [TAG]"** (with your alliance tag, e.g. "Alliance Mobilization Kit
[ABC]") in your Claude account, so every new chat can use it:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, language. The same file every event uses. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended with more than one event) | Claude, growing every edition |
| `kit.json` | Your usual minimum, farm accounts and file name. [Example](kit.example.json) | Claude (once) |
| `covers/` | One cover. [How to make it](covers/README.md) | you (once) |
| `history/` | One JSON file per edition: the source of truth for the Excel. [Details](history/README.md) | Claude, every edition |
| `data/rewards.json` | Optional: your Rewards screens | Claude (once) |
| `index.html`, `assets/`, `scripts/` | The page of your kit, with a copy of the scripts to read | Claude, after every report |

There are **no page templates** in this kit: the pages are your own screenshots, joined.

## Setup (first time)

1. Install the skill [`skills/kingshot-alliance-mobilization-report`](../../skills/kingshot-alliance-mobilization-report/)
   in Claude ([`dist/kingshot-alliance-mobilization-report.zip`](../../dist/kingshot-alliance-mobilization-report.zip);
   see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Alliance Mobilization kit"*. Claude will ask you, one
   at a time, for:
   - your alliance tag, name and kingdom (skipped if you already have another kit of this repository);
   - whether you ask your members for a minimum;
   - your cover ([how](covers/README.md));
   - your previous editions, if you want them in the history.
3. Claude saves everything in an artifact called **"Alliance Mobilization Kit [TAG]"**. From then on, each
   new chat only needs the screenshots.

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Summary | Place, points, members, participants, how many met the minimum, who did not take part and why, visitors with points. |
| Dashboard | The main figures, the trend of every edition and three charts. |
| Leaderboard | Every player: missions done and taken, completion, points, status and % of the possible missions. |
| Comparison | Every player against the previous edition: rank, points, missed missions, share of the total. From the second edition. |
| Player Tracker | One row per person with the points and ranks of all the editions, average, best, times below the minimum and trend. |
| Alliance Ranking | The 20 alliances, the gap with yours and who goes up or down. |
| Editions | Dates, place, points, members and minimum of every edition. |
| Rewards *(optional)* | Your Rewards screens. |
| Names *(optional)* | Every in-game name and the Player it belongs to. |

## Rewards

**Optional.** The Excel can have a Rewards sheet with what each place gives, for players and for alliances. To add it, tell Claude
*"add the rewards"*. It starts from the values of one league and corrects them with your own **Rewards** screens, because they can
change with the league. Without that, the Excel simply has no such sheet.

## The rules are yours

Every alliance is different. These are only how the author's alliance does it:

- **A minimum** of points, announced each time. If you have none, everything about it disappears from the Excel.
- **Three reasons** for not taking part: *Inactive* (has not connected for days), *Active – did not participate*
  (connected, but did no missions) and *Visitor* (farm accounts and people passing through).
- **Farm accounts with points** help the alliance, so they count as participants, but are never shown as below the minimum.

## Known limits

- If someone leaves the alliance with points, the game stops showing them: the players add up to less than the alliance.
  The Excel says so, and names the person only if you know who it was.

## Which phones work?

**You don't need an iPhone.** The scripts were measured on the author's phone (screenshots of 1170 × 2532), so with that
size they work as they are. With **any other phone, iPhone or Android, it may work at the first try or it may need a small
adjustment**: the game draws everything in proportion to the width of the screen, but the notch and the length of the
screen move things up or down.

`scripts/fit_screen.py` takes care of that by itself: it scales your screenshots, recognises which screen each one is
(results and both rankings) and moves it to its place. It says so when it is
not sure. So far it has been tested with **simulated** sizes of other phones (1179 × 2556, 1290 × 2796, 1080 × 2340,
1080 × 2400 and 1440 × 3200), not yet with screenshots of a real one. In long lists, overlap your screenshots by a whole card.

Look at the pages of your first report with care. If something is cut wrong, tell Claude what you see and it
adjusts it; if it still fails, open an [issue](https://github.com/andresito-it/kingshot-reports/issues) with the model of your phone and a screenshot with the names covered.
