# Bear Hunt kit

Turns⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ the in-game Bear Hunt screenshots into:

- **One PDF per bear** — a cover with the date, plus the full Damage Ranking as one long, clean page
  (all screenshots stitched together, with the Rallies and Total Alliance Damage of that day).
- **A cumulative Excel** — rankings, comparison with the previous event, attendance, history per
  player, absent and new players, name changes, a data check against the mail and charts.

Examples: a real Bear PDF with names and avatars hidden, watermarked
([`Bear_Hunt_example_watermarked.pdf`](examples/Bear_Hunt_example_watermarked.pdf)), and a sample
Excel made from invented players ([`examples/`](examples/)).

**On a phone?** The GitHub app shows an Excel file as unreadable text. Here is what the example
Excel looks like:

- A bear sheet:

  ![A bear sheet](examples/previews/bear.png)

- Executive Summary:

  ![Executive Summary](examples/previews/executive_summary.png)

- Attendance:

  ![Attendance](examples/previews/attendance.png)

- Mega Bear Hall of Fame · Executive Summary:

  ![Mega Bear Hall of Fame · Executive Summary](examples/previews/mega_bear_summary.png)

To open the file itself on a phone, open this link in your browser (Safari, Chrome…); it downloads
the file, which then opens in the phone's preview or in Excel / Numbers / Google Sheets: [`Bear_Hunt_Event_Monday_November_30_2026 (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/bear-hunt/examples/Bear_Hunt_Event_Monday_November_30_2026%20%28example%29.xlsx) and [`Mega_Bear_Hall_of_Fame_Wednesday_November_18_2026 (example).xlsx`](https://github.com/andresito-it/kingshot-reports/raw/main/kits/bear-hunt/examples/Mega_Bear_Hall_of_Fame_Wednesday_November_18_2026%20%28example%29.xlsx).

**Tested on real reports.** This kit comes from a workflow in use since August 2026: 73 Bear Hunt days,
193 bear PDFs, 73 cumulative Excels and 6 Mega Bears as of December 31, 2026. The cases that broke it on
the way (new screenshot sizes, players leaving mid-event, guests from other alliances) are handled, and
listed in the [changelog](../../CHANGELOG.md).

Also tested from zero: a second, small alliance did the first-time setup and two real event days with the
published skill, with no manual fixes.

## Bear 1, 2 and 3

The game gives each alliance **two** Bear Traps. Bear 3 is the extra bear many alliances hit from a
**second alliance** (farm alliance), so it is optional:

| Report name | In the game | Notes |
|---|---|---|
| Bear 1 | Your alliance's Trap 1 | |
| Bear 2 | Your alliance's Trap 2 | |
| Bear 3 | A trap of your second alliance | Its mail and panel say "Trap 1" or "Trap 2" (it is that alliance's trap), and players may show the other alliance's tag. The Trap 3 page template fixes the label once so the PDF says "Trap 3", and the Excel splits Bear 3 damage between your main and your second alliance. |

No second alliance? Just send Bear 1 and Bear 2. Only one bear? That works too.

## Mega Bear (optional)

Some servers hold a **Mega Bear** every couple of weeks: a host alliance invites the strongest players
of the whole server, everybody joins it for the day and they hit its trap together, free-for-all, to
set new personal bests. The game only knows it as one more trap of the host alliance; the reports call
it **Mega Trap** and keep it apart from your daily Bear Hunt:

- **One PDF** per Mega Bear, same style as the bears, with its own cover.
- **Mega Bear Hall of Fame** Excel: one sheet per event, champions, podium, personal bests and records
  of every player who ever took part, names (tags change every event), a data check and a notes sheet
  with the highlights of every event.

The mail total can be higher than the ranking (players who left the host alliance before the mail);
the report shows the difference instead of failing.

Examples: [`Mega_Bear_example_watermarked.pdf`](examples/Mega_Bear_example_watermarked.pdf) and the
Hall of Fame Excel in [`examples/`](examples/) (invented players).

## What you send to Claude each time

For each bear (Trap 1, 2, 3), in any order, as they finish:

1. A screenshot of the **Bear Hunt mail** (with Rallies and Total Alliance Damage).
2. The **Damage Ranking** screenshots, scrolling from the top to the last ranked player
   (overlapping a little between screenshots is fine).

Then just write something like *"Bear 2 of today"*. When the last bear of the day is in, Claude also
builds the Excel.

## How it is organised

There are two parts:

**1. The skill** — [`skills/kingshot-bear-hunt-report`](../../skills/kingshot-bear-hunt-report/). The same for
everyone; you install it once in Claude. It contains the instructions and the scripts:

| File | What it does |
|---|---|
| `SKILL.md` | Step-by-step instructions Claude follows: reading the screenshots, checks, building the files, first-time setup. |
| `scripts/make_template.py` | First-time setup: makes the empty page of each trap from your own mail and ranking screenshots, in one command. |
| `scripts/kit_page.py`, `data/kit_page.html` | Makes the page you see when you open your kit: steps of a day, message to copy, covers, templates, rules, tiers, the Excel sheet by sheet, days saved and every file. In your language. |
| `scripts/bear_pdf.py` | Builds one bear's PDF in one command: stamps the date on the cover, stretches the template to the number of players, pastes every ranking row from the screenshots and the Rallies/Total lines from the mail. Writes preview images to check the stitching. |
| `scripts/build_excel.py` | Rebuilds the whole Excel from your `history/` folder. |
| `scripts/recalc.py` | Fills in formula results with LibreOffice (so phone previews show numbers), forces Calibri everywhere and checks for errors. |
| `scripts/check_sums.py` | Checks that the listed players add up exactly to the mail total, and spots a player who left before the mail. |
| `scripts/build_mega_excel.py` | Rebuilds the Mega Bear Hall of Fame from `history_mega/`. |
| `scripts/stamp.py` | Writes the date on a cover (gold letters). |
| `scripts/recolor_own_row.py` | The game shows your own row in green; this makes it look like every other row. |
| `scripts/rebuild_rows.py` | Only for a rare case: a player who left the alliance before the screenshots is in the mail but not in the ranking. Helpers to rebuild that row from the mail. Explained in `references/missing_from_ranking.md`. |
| `scripts/covered_row.py` | Only when no screenshot shows a row clean (a game message on top of it, or a halo around a glowing avatar): rebuilds it with real pieces of the same day. Explained in `references/covered_row.md`. |
| `data/tier_rewards.json` | The game's damage tiers and rewards (25 tiers, 2.5K to 38.4B). |

**2. Your kit** — your alliance's own files. Claude creates it with you the first time and keeps it
as an artifact called **"Bear Hunt Kit [TAG]"** (with your alliance tag, e.g. "Bear Hunt Kit [ABC]")
in your Claude account, so every new chat can use it:

| Path | What it is | Who makes it |
|---|---|---|
| `config/alliance.json` | Alliance tag, name, kingdom, farm alliance, how each trap is played, language. [Example](../../config/alliance.example.json) | you answer, Claude writes it (once) |
| `config/names.json` | Every in-game name → the Player it belongs to; farm players; look-alike names that must not be merged. [Example](../../config/names.example.json). Not needed if you use the [Player Names](../player-names/) add-on (recommended with more than one event) | Claude, growing every event |
| `kit.json` | Where the date goes on your covers + file name prefix. [Example](kit.example.json) | Claude (once) |
| `covers/` | Optional: empty covers, one per trap (without them the PDF gets a plain cover with your alliance and the date), plus one for the Mega Bear if you do them. [How to make them](covers/README.md) | you, whenever you like |
| `templates/` | Clean ranking pages, one per trap, plus the Mega Bear one. [What they are](templates/README.md) | Claude, from your screenshots (once) |
| `templates/medal_cards/` | Empty gold, silver and bronze rows. Only used when the person taking the screenshots is in the top 3 (their row is green in the game and has to become a normal medal row). | Claude, from a ranking screenshot, the first time it is needed |
| `data/tier_rewards.json` | Only if the game changed the tiers or their rewards | Claude (once) |
| `history/` | One JSON per event day: the source of truth for the Excel. [Details](history/README.md) | Claude, every event |
| `history_mega/` | One JSON per Mega Bear (only if you do them). | Claude, every Mega Bear |
| `index.html`, `assets/`, `scripts/` | The page of your kit, with a copy of the scripts to read | Claude, after every bear |

This folder (`kits/bear-hunt/`) contains the documentation of the kit and [`examples/`](examples/):
an example history with invented players, example PDF settings and the Excel they produce.

## Setup (first time)

1. Install the skill [`skills/kingshot-bear-hunt-report`](../../skills/kingshot-bear-hunt-report/) in Claude
   (see [Getting started](../../README.md#getting-started) in the main README).
2. Open a new chat and write: *"First-time setup of the Bear Hunt kit"*. Claude will ask you, one at
   a time, for:
   - your alliance tag, name and kingdom, and whether Bear 3 is played in a farm alliance;
   - your members (optional — names can also be added as they appear);
   - which bears you do and whether each one is Capped or FFA;
   - your covers (optional: you can add them any day);
   - the screenshots of one Bear Hunt (mail + ranking) to build the templates.
3. Claude saves everything in an artifact called **"Bear Hunt Kit [TAG]"**. From then on, each new chat
   only needs the screenshots.

Already keeping a Bear Hunt Excel? Send it during setup and Claude turns it into `history/` files,
so your past events stay in the report.

## The Excel, sheet by sheet

| Sheet | Contents |
|---|---|
| Bear 1 / 2 / 3 | Latest event of each bear: rank (medals for the top 3), player, in-game tag and name, exact damage, % of total, cumulative %, previous event damage, change, previous rank, movement (▲ ▼ = NEW), game tier. Total vs mail check. |
| Executive Summary | One row per event: players, rallies, total damage, damage per rally and per player for each bear. Bear 3 main vs farm alliance. Latest notes. Charts. |
| Attendance | Every player: times in each bear, event days, first and last seen, total and average damage, best result, attendance % while active and to date. |
| Tier Rewards | The game's damage tiers and their rewards. |
| Hist Bear 1 / 2 / 3 | Damage of every player in every event (heat-map colours), with events, attendance %, total, average and best. |
| Absent & New | Who was in the previous event but not in this one, and who is new or back. |
| Names (optional) | Every in-game name used and the Player it belongs to, with first and last seen. |
| Data Check | For every event and bear: listed damage vs mail total, with status and notes. |
| Notes & Incidents | Guests, players who left before the mail, rule breakers, odd days. Guest notes are added by themselves. |

**Guests from another alliance** (players who join your bear for a day because they could not do their
own) stay in the ranking, because they count in the mail total. They keep their real name, their row is
shaded lavender with "GUEST · TAG", and they are left out of Attendance, Absent & New and the main / farm
split, so your alliance's numbers stay clean.

## Rewards

The Excel has a Tier Rewards sheet from the start, with the 25 damage tiers of the game and what each one gives. If the game
changes them, send Claude the **Personal Damage Rewards** panel and it saves your own copy in your kit
(`data/tier_rewards.json`). **Optional:** if you don't want the sheet, say so once and it is left out.

## The Mega Bear Hall of Fame, sheet by sheet

| Sheet | Contents |
|---|---|
| Executive Summary | One row per Mega Bear: host, players, rallies, mail total, listed damage, damage not in the ranking, damage per rally and per player, top damage, champion, players above 9.6B and 19.2B. Change vs the previous event, podium, the latest event's notes and a chart. |
| Mega Bear &lt;date&gt; | One sheet per event: rank (podium colours), in-game tag, Player, damage, tier, % and cumulative %, gap to #1, previous Mega Bear damage, change, previous rank and movement. Totals vs the mail. |
| Records | Every player who ever took part: events, personal best and when, tier, best rank, total and average. Champions of every event. |
| Hist | Damage of every player in every Mega Bear. |
| Names (optional) | Every in-game name used and the Player it belongs to. |
| Data Check | Listed ranking vs mail total for every event. |
| Notes | The notes of every Mega Bear, newest first (records, biggest events, damage missing from the ranking), so the first sheet stays short. |

**The Names sheet is your choice.** By default both Excels keep it when your names live in
`config/names.json` (it is the only place where you can read the list), and leave it out when you use
the shared [Player Names](../player-names/) list (it would only be a copy of it). To have it always or
never, set `"names_sheet"` to `true` or `false` in `config/alliance.json`, or just tell Claude.

## Rules the reports follow

- Event date = the date on the mail, not the day you send it.
- Players with 0 damage / unranked are never listed.
- The listed players must add up **exactly** to the mail total; if a player left the alliance before
  the mail, they stay listed and the difference is explained in Data Check and Notes.
- If a player left before the **screenshots** (they are in the mail's top 10 but no longer in the
  ranking), the mail is used for the ranks and damage and their row in the PDF is rebuilt from the mail.
- One person = one Player name in every sheet, whatever in-game name they use that day.
- Nobody's row is highlighted (not even yours).
- Tiers use the game's own ladder.

## Which phones work?

**iPhone and Android.** Measured on real screenshots of these sizes:

- Whole report: 1170 × 2532 and 1179 × 2556 (iPhone), 1080 × 2340 (Android).
- Only the ranking: 1182 × 2576 and 750 × 1334. Only the mail: 1320 × 2868.

**With any other phone it can work too**, but the first time Claude has to measure where the rows are on your screenshots
and add that size (`SIZES` in `scripts/bear_pdf.py`). If the page does not come out right, open an [issue](https://github.com/andresito-it/kingshot-reports/issues)
with the model of your phone and a screenshot with the names covered.

## Requirements (technical)

The scripts run inside Claude's workspace (Python 3 with Pillow, NumPy, openpyxl and LibreOffice),
so there is nothing to install on your side. To run them on your own computer you need the same:
`pip install pillow numpy openpyxl` and LibreOffice (only for `recalc.py`). Optional:
`pip install pytesseract` + Tesseract OCR, for the check that reads each row's rank number in the PDF
(without it the PDF is built the same, only that check is skipped), and `pip install opencv-python-headless`,
only for rebuilding the row of a player who is missing from the ranking.

Screen sizes: see [Which phones work?](#which-phones-work).
