---
name: kingshot-alliance-mobilization-report
description: Use when the user sends screenshots of the Kingshot Alliance Mobilization event (results screen, Personal Ranking, Alliance Ranking, member list) and wants the PDF and the cumulative Excel, or asks to set up the Alliance Mobilization kit for the first time.
---

# Kingshot · Alliance Mobilization report

Alliance Mobilization is an event of about one week, roughly once a month: every member takes missions and adds points
for the alliance, and 20 alliances of a league compete. When it ends, deliver:

1. **The PDF**: cover, results screen, and the whole Personal Ranking + Alliance Ranking as one long, clean page.
2. **The cumulative Excel**, rebuilt from the kit's history with the new edition.

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/   ranking_pages.py, check_rows.py, make_pdf.py, build_excel.py, recalc.py, fit_screen.py (other phones)
SKILL/data/      edition.example.json (every field the Excel reads), rewards.example.json (optional sheet)
SKILL/scripts/kit_page.py, SKILL/data/kit_page.json, SKILL/data/kit_page.html   the page of the user's kit
```

**The user's kit** (their alliance only): a Claude artifact called **"Alliance Mobilization Kit [TAG]"**, with the
alliance tag in the name (e.g. "Alliance Mobilization Kit [ABC]"); if there is none, files the user uploads. To find it,
list the user's artifacts whose title starts with "Alliance Mobilization Kit [": one → use it; several → ask which
alliance. **Never read or write an artifact that has no `config/alliance.json`**, whatever its name: it is not a kit
made by this skill. Download it to `/home/claude/kit/`, keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json              alliance tag, name, kingdom, own player, language (shared by every event)
config/names.json                 in-game name -> Player (only without Player Names)
kit.json                          file name prefix, usual minimum, most missions, status rules
covers/cover_mobilization.png     the cover, used as it is
history/edition_YYYY-MM-DD.json   one file per edition (date = the Monday it starts): source of truth for the Excel
data/rewards.json                 optional: adds a Rewards sheet
index.html, assets/, scripts/   the page of the kit, written by kit_page.py (scripts/ = copies to read, never run them)
config/page_texts.json          optional: texts of the page in a language other than English or Spanish
```
**Never rebuild what is in the kit.** If no kit is found → **First-time setup** at the end.

## Step 1 — What to ask, once and together

- **Minimum points** of this edition. It can change every time. No minimum → `null`, and the Excel leaves it out.
- **Member list** when the event ended (screenshots of Alliance Members), for the people who did not take part. A second
  list from the **first day** shows who left the alliance with points: suggest it for the next edition.
- Any missing screenshot. Do not wait for the answers to start: the PDF needs none of them, and the Excel can be a
  draft that says "Pending" (`"roster": null`, `"non_participants": []`). Say clearly that it is a draft.

## Step 2 — Pages

Screenshots often come in two messages, out of order and with duplicates. Order them by the ranks they show, never by
file name. Write `screens.json` (format: header of the script) with the **rank of the first whole card of each
screenshot, read by eye**, and run in a work folder:
```
python3 SKILL/scripts/ranking_pages.py screens.json
```
Check, always:
- No `CHECK THIS JOIN`, no `WRONG SPACING`. They mean a wrong rank in `screens.json`: fix it, never accept it.
- `list_personal_check.png` and `list_alliance_check.png`: the red number equals the rank of every card.
- `page3.png`: the top, the separator between both rankings (a clean cream strip, then only the "Alliance Ranking" tab)
  and the end. The user's own card is recoloured like the others; `"keep_own_green": true` leaves it as in the game.
```
python3 SKILL/scripts/make_pdf.py "<prefix>_<dates>.pdf" kit/covers/cover_mobilization.png page2.png page3.png
```

## Step 3 — `history/edition_YYYY-MM-DD.json`

Format in the header of `build_excel.py`; example in `SKILL/data/edition.example.json`. The event runs Monday to
Saturday (six days); use the real dates of the user's event.
- **Personal ranking**: every row, name exactly as shown (special characters, dots, spaces), missions done / taken, points.
  Then the second reading: `python3 SKILL/scripts/check_rows.py list_personal.png edition.json`, and look again at every
  row it prints.
- **Alliance ranking**: tag (capitals and digits exactly as in the game, `H0T` is not `HOT`), name, kingdom, points and
  the arrow (`"up"`, `"down"` or `""`).
- **The players add up to less than the alliance?** Somebody left with points. Ask who once; if nobody knows, leave
  `"left": null` and the Excel explains it without names. More than the alliance = a misread number: the script stops.
  **Never change a number to make it fit.**
- **Names**: with the **Player Names** list (`kingshot-player-names` skill), follow it. Otherwise `config/names.json`.
  Unknown names: keep the in-game name and ask **once, at the end**, with the candidates `build_excel.py` prints (people
  of the previous edition who are not in this one). Exact matches only; never merge look-alikes.
- **Who did not take part** = member list − ranking. `participants + non-participants` must equal the members. Status:
  - `Inactive`: has not connected for days. **Look at the last connection in the member list**: someone online hours
    ago is not inactive.
  - `Active – did not participate`: connected during the event and did no missions.
  - `Visitor`: farm accounts and people passing through.
  Propose them and let the user correct them. No days and no "expel" wording: that is for the alliance to decide.
- **Farm accounts and visitors with points** go in `"visitors"`: their points count for the alliance, so they are
  participants, but they never appear as below the minimum.

## Step 4 — Excel
```
python3 SKILL/scripts/build_excel.py --history kit/history --config kit/config/alliance.json --names kit/config/names.json \
        [--rewards kit/data/rewards.json] --out "<prefix>_<dates>.xlsx"
python3 SKILL/scripts/recalc.py "<prefix>_<dates>.xlsx"
```
- `recalc.py` must print `errors: none` and `fonts: {'Calibri'}`. Without it phone previews show empty cells.
- `--names`: with the Player Names list, make the file first (only for the script):
  `python3 <player-names skill>/scripts/players.py map players.csv /tmp/names.json`.
- Add `--no-names-sheet` according to `"names_sheet"` in `config/alliance.json` (`"auto"`: leave the sheet out when the
  Player Names list is used; `true`: never add it; `false`: always).
- The Excel is always rebuilt from the whole history. To fix an old edition, correct its file and build again.
- Render it to PDF with LibreOffice and look at the Summary and the Dashboard.

File names: `<prefix>_<Month>_<d>-<d>_<yyyy>` → `Alliance_Mobilization_November_23-28_2026.pdf` and `.xlsx`; across two
months `..._September_28-October_3_2026`.

Sheets: Summary, Dashboard, Leaderboard, Comparison (from the second edition), Player Tracker, Alliance Ranking,
Editions, Rewards (optional), Names (optional).

## Rules
- The ranking is final once the event is in "Tally Stage". Before that, say that the points can still change.
- The user's own account is one more player: never highlighted.
- Screenshots of another size: see "Other phones".
- Save the new edition file and any new names to the kit right away.

## Other phones

The scripts measure on 1170 × 2532 (rows and columns below). **Never refuse a report because of the phone**: tell the
user it may need a small adjustment, and try. When the screenshots have another size, before any other script:
```
python3 SKILL/scripts/fit_screen.py fit *.png
```
- It scales them, recognises each screen (results, personal, alliance)
  and moves it to its place. Use the files of `fit/` from then on.
- "NOT SURE": look at that one. Try `--screen <name>`, or line it up by hand, one kind of screen at a time, with
  `--at SEEN:REFERENCE` (a line seen at row SEEN of the scaled image must go to row REFERENCE). Rows of reference:
  both rankings: the list goes from 1016 to 1863, the title band ends at 548.
- Save what you measure by hand in `kit.json` → `"phones": {"1080x2400": {"<kind of screen>": "SEEN:REFERENCE"}}` and use it next time.
- Look at `fit/check.png` (ruler every 100 rows), and at the pages with more care than usual the first time.
- Longer phones show a few more rows of a list than the scripts read: if a card is missing, ask for more overlap.
- If a zone still does not fit, change that number in your working copy of the script, for this phone only, and tell the
  user what you did. If it cannot be solved, suggest an issue in the repository with the phone model and a screenshot
  with the names covered.

## Final message
Short: the alliance's place and points against the previous edition, the podium, how many met the minimum, and only what
needs the user (names, statuses, who left).

## Saving the kit

After every report, and after any change (names, a cover, a setting), save the **whole** kit:
```
python3 SKILL/scripts/kit_page.py /home/claude/kit --pdf "<the PDF just delivered>"
```
It writes the page of the kit (steps, message to copy, covers, rules, settings, Excel, saved reports, files) and prints the
files to publish: publish all of them to the same artifact. `--pdf` is optional. **Never write your own index.html and never
save adapted copies of the scripts in the kit**: the page always comes from `kit_page.py`. It follows `page_language` of
`config/alliance.json` or, without it, `reply_language`: English and Spanish are built in; for any other language run
`kit_page.py --texts`, translate the values and save them as `config/page_texts.json`.

---

## First-time setup

Guide the user step by step, one question at a time, in their language.

1. **Config**: if the user already has another kit of this repository, copy its `config/alliance.json`. Otherwise ask
   for alliance tag, name, kingdom, the Player name of whoever makes the reports (optional) and the language (fields:
   `config/alliance.example.json` in the repository).
2. **Names**: recommend the **Player Names** add-on if they run more than one event; otherwise start an empty
   `config/names.json` (`{"players": {}, "farm_players": [], "lookalikes": []}`).
3. **Rules of the alliance**: do they ask for a minimum? how much, usually? Save it in `kit.json` (example:
   `kits/alliance-mobilization/kit.example.json`); ask again every edition, it is only the default. Also the most
   missions one player can do, free + bought (69 in the author's kingdom at the end of 2026; look at the top of the ranking).
4. **Cover**: one image without dates, so it is made once (prompt in `kits/alliance-mobilization/covers/README.md` of the
   repository). No game logos.
5. **Rewards** (optional): copy `SKILL/data/rewards.example.json` to `data/rewards.json` and correct it with the user's own
   Rewards screens. They can change with the league.
6. **Previous editions** (optional): from an old Excel or PDF, write one `edition_*.json` each. Missions can be `null`.
7. **First edition**: do it slowly and check every page on their screenshots.
8. **Save everything** (run "Saving the kit" and publish every file it prints) in a NEW artifact called "Alliance Mobilization Kit [TAG]" with the alliance tag (or, if artifacts
   are not available, tell the user which files to keep and upload next time).
