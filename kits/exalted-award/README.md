# Exalted Award kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the screenshots of **Exalted Award → List of Grants** (the awards the King gives after a castle battle) into:

- **One PDF per reign**, the Honor Roll — your cover with the dates of the reign, and one clean page with every General's
  Commendation, Knight's Award and Soldier's Commendation, grouped by award and alliance.
- **A cumulative Excel** — every reign, what each player has received in all of them, and the share of each alliance.

It is not an event with points: it is a record of who has been honoured, so nobody is forgotten and nobody always repeats.

Examples: a real reign with every name changed for an invented one, watermarked
([`Exalted_Award_example_watermarked.pdf`](examples/Exalted_Award_example_watermarked.pdf)), and a sample Excel made from
invented players ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- Battles:

  ![Battles](examples/previews/battles.png)

- Players:

  ![Players](examples/previews/players.png)

- Alliances:

  ![Alliances](examples/previews/alliances.png)

- One battle:

  ![One battle](examples/previews/battle.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Exalted_Award_History (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/exalted-award/examples/Exalted_Award_History%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow that has produced the reports of **3 reigns (3 PDFs and one
cumulative Excel with 104 awards)** since November 2026 (as of January 2, 2027). The first ones were made with earlier
versions of the process; the scripts published here were checked against the latest real reign (the same list page, pixel by
pixel, and the same figures).

## What you send to Claude

| Screen | How | Needed? |
|---|---|---|
| **List of Grants** | Screenshots from the top to the bottom of the list. **Repeat the last grant of each screenshot in the next one** | Yes |
| **Date of the castle battle** | Just write it | Yes |

Any order is fine. Then write something like *"Exalted Award of this reign, castle battle of December 19"*.

**When?** The King can give the awards in one day or little by little until the next battle. Send them when he has finished,
or just before the next castle battle. If he gives more later, send those and both files are made again.

**Tip:** the overlap matters. Without it nobody can know if a grant was left between two screenshots; Claude tells you where
it happens and asks.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-exalted-award-report`](../../skills/kingshot-exalted-award-report/).
The same for everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows, checks and first-time setup. |
| `scripts/extract_grants.py` | Screenshots → every grant, without the repeats of the overlap, with a check sheet. Warns when two screenshots do not overlap. |
| `scripts/make_pdf.py` | Cover with the dates + the list page → PDF. |
| `scripts/build_excel.py` | Rebuilds the whole Excel from your `history/` folder. |
| `scripts/grants.py` | Order and dates, shared by the PDF and the Excel. |
| `scripts/fit_screen.py`, `data/screens.npz` | Screenshots of another phone → the size and position the other scripts expect. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers) and checks for errors. |
| `scripts/kit_page.py`, `data/kit_page.json`, `data/kit_page.html` | The page of your kit, in your language: steps, message to copy, covers, rules, settings, the Excel sheet by sheet, saved reports and files. |
| `data/battle.example.json` | A reign with invented players: every field the scripts read. |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it as
an artifact called **"Exalted Award Kit [TAG]"** (with your alliance tag, e.g. "Exalted Award Kit [ABC]") in your
Claude account, so every new chat can use it:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, language. The same file every event uses. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended with more than one event) | Claude, growing every reign |
| `kit.json` | Days of a reign, awards per reign and where the dates go on your cover. [Example](kit.example.json) | Claude (once) |
| `covers/` | One cover, optional. [How to make it](covers/README.md) | you (once) |
| `history/` | One JSON file per reign: the source of truth for the Excel. [Details](history/README.md) | Claude, every reign |
| `index.html`, `assets/`, `scripts/` | The page of your kit, with a copy of the scripts to read | Claude, after every report |

There are **no page templates** in this kit: the list is made with pieces of your own screenshots.

## Setup (first time)

1. Install the skill [`skills/kingshot-exalted-award-report`](../../skills/kingshot-exalted-award-report/)
   in Claude ([`dist/kingshot-exalted-award-report.zip`](../../dist/kingshot-exalted-award-report.zip);
   see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Exalted Award kit"*. Claude will ask you, one
   at a time, for:
   - your alliance tag, name and kingdom (skipped if you already have another kit of this repository);
   - every how many days a castle battle changes the King, and how many awards he can give;
   - your cover ([how](covers/README.md)), if you want one;
   - your previous reigns, if you want them in the history.
3. Claude saves everything in an artifact called **"Exalted Award Kit [TAG]"**. From then on, each
   new chat only needs the screenshots.

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Battles | One row per reign: castle battle, dates, King and awards given of each kind. |
| Players | Totals of every player and one column per battle with what they got in it. |
| Alliances | Awards of each alliance in all the reigns, and its share. |
| One sheet per battle | Every grant with the Player and the in-game name, and the summary by alliance. Newest first. |
| Names *(optional)* | Every in-game name and the Player it belongs to. |

## The rules are yours

These are only how it works in the author's kingdom:

- **A reign lasts 14 days**, from the castle battle that makes the King to the next one that changes him. The cover and the
  Excel show those dates, not the day of each grant.
- **1 gold, 5 blue and 30 brown** awards per reign. The number is only used to tell you that some are still missing.

## Known limits

- The game does not say how many grants the list has. That is why the overlap between screenshots matters.
- Names with unusual symbols are copied as an image in the PDF (always exact), but typed by Claude in the Excel: look at them.

## Which phones work?

**You don't need an iPhone.** The scripts were measured on the author's phone (screenshots of 1170 × 2532), so with that
size they work as they are. With **any other phone, iPhone or Android, it may work at the first try or it may need a small
adjustment**: the game draws everything in proportion to the width of the screen, but the notch and the length of the
screen move things up or down.

`scripts/fit_screen.py` takes care of that by itself: it scales your screenshots, recognises the window and moves it to its
place. It says so when it is not sure. So far it has been tested with **simulated** sizes of other phones (1179 × 2556,
1290 × 2796, 1080 × 2340, 1080 × 2400 and 1440 × 3200), not yet with screenshots of a real one.

Look at the pages of your first report with care. If something is cut wrong, tell Claude what you see and it
adjusts it; if it still fails, open an [issue](https://github.com/andresito-it/kingshot-reports/issues) with the model of your phone and a screenshot with the names covered.
