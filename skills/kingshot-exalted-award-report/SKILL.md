---
name: kingshot-exalted-award-report
description: Use when the user sends screenshots of the Kingshot Exalted Award "List of Grants" (General's Commendation, Knight's Award, Soldier's Commendation given by the King) and wants the PDF and the cumulative Excel, or asks to set up the Exalted Award kit for the first time.
---

# Kingshot · Exalted Award report

After a castle battle the King can give Exalted Awards to the players of the kingdom: **General's Commendation** (gold
chest), **Knight's Award** (blue) and **Soldier's Commendation** (brown). The game keeps them in "List of Grants". Once
per reign, deliver:

1. **The PDF** (Honor Roll): cover with the dates of the reign + one clean page with every grant, grouped by award and alliance.
2. **The cumulative Excel**, rebuilt from the kit's history with the new reign.

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/   extract_grants.py, make_pdf.py, build_excel.py, grants.py (shared), recalc.py, fit_screen.py (other phones)
SKILL/data/      battle.example.json, screens.npz (for fit_screen.py)
SKILL/scripts/kit_page.py, SKILL/data/kit_page.json, SKILL/data/kit_page.html   the page of the user's kit
```

**The user's kit** (their alliance only): a Claude artifact called **"Exalted Award Kit [TAG]"**, with the alliance tag in
the name (e.g. "Exalted Award Kit [ABC]"); if there is none, files the user uploads. To find it, list the user's artifacts
whose title starts with "Exalted Award Kit [": one → use it; several → ask which alliance. **Never read or write an
artifact that has no `config/alliance.json`**, whatever its name: it is not a kit made by this skill. Download it to
`/home/claude/kit/`, keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json              alliance tag, name, kingdom, language (shared by every event)
config/names.json                 in-game name -> Player (only without Player Names)
kit.json                          days of a reign, awards per reign, where the date goes on the cover, file name prefix
covers/cover_exalted_award.png    the cover, with an empty scroll for the dates
history/battle_YYYY-MM-DD.json    one file per reign (date = its castle battle): source of truth for the Excel
index.html, assets/, scripts/     the page of the kit, written by kit_page.py (scripts/ = copies to read, never run them)
config/page_texts.json            optional: texts of the page in a language other than English or Spanish
```
**Never rebuild what is in the kit.** If no kit is found → **First-time setup** at the end.

## Step 1 — What to ask, once

- **Date of the castle battle** that made this King, if the user has not said it. Propose it: the last one of their calendar
  on or before the first grant. All the grants of one reign are ONE report, even if they were given on different days.
- Any missing part of the list. Do not wait for the answers to start.

## Step 2 — Read the screenshots

In a work folder, with the screenshots in any order:
```
python3 SKILL/scripts/extract_grants.py *.png
```
- Look at `sheet.png`: every grant read, the right chest (G, K, S), the repeats of the overlap in grey, every name whole to
  its last character.
- **`NO OVERLAP between A and B`**: the list may have grants that are in no screenshot. Ask for that part, or for the user's
  confirmation that nothing is missing. Never invent a grant.
- The same award twice for one player at different times is real: both are kept.
- A name cut at the top or the bottom is not read: if it is in no other screenshot, ask for one more.

Copy `battle_draft.json` to `battle.json` and correct it (`SKILL/data/battle.example.json`, header of `build_excel.py`):
- `castle_battle` and `king` (his usual name **with the tag**; if he changed name during the reign, the one most of the grants
  show). If he had another tag for a while, keep the usual one and choose in `header` a grant that shows it.
- Every tag and name against `sheet.png`: the OCR often misses symbols, `_`, and letters of other alphabets. Tags are
  case-sensitive (`[ABC]` is not `[abc]`). Say which decorated names are approximate.
- If the user says that somebody was only passing through another alliance, write the real tag and use `tag_swap` (header of
  `make_pdf.py`) so the page shows it too.

## Step 3 — PDF
```
python3 SKILL/scripts/make_pdf.py battle.json --kit /home/claude/kit
```
Look at `cover.jpg` (the dates inside the scroll) and `list.jpg` (no name cut or repeated; gold, blue, brown; the King's
alliance first). `CHECK` = a grant of the screenshots is not in `battle.json`. `not given yet, or missing` compares with
`awards_per_reign`: say it to the user, it is not an error if the King has not given them.

## Step 4 — Excel

Save `battle.json` as `kit/history/battle_<castle_battle>.json`, then:
```
python3 SKILL/scripts/build_excel.py --history kit/history --config kit/config/alliance.json --kit kit/kit.json \
        --names kit/config/names.json --out Exalted_Award_History.xlsx
python3 SKILL/scripts/recalc.py Exalted_Award_History.xlsx
```
- `recalc.py` must print `errors: none` and `fonts: {'Calibri'}`. Without it phone previews show empty cells.
- The total of the new battle in `Battles` = the grants counted in Step 2.
- **Names**: with the **Player Names** list (`kingshot-player-names` skill), make the file first:
  `python3 <player-names skill>/scripts/players.py map players.csv /tmp/names.json`. Otherwise `config/names.json`. Exact
  matches only; never merge look-alikes. Unknown names keep the in-game name and are asked **once, at the end**.
- Add `--no-names-sheet` according to `"names_sheet"` in `config/alliance.json` (`"auto"`: leave the sheet out when the
  Player Names list is used; `true`: never add it; `false`: always).
- The Excel is always rebuilt from the whole history. To fix an old reign, correct its file and build again.

File names: `Exalted_Award_Honor_Roll_<castle_battle>.pdf` and `Exalted_Award_History.xlsx`.

Sheets: Battles, Players (totals + one column per battle), Alliances, one sheet per battle (newest first), Names (optional).

## Rules
- Dates shown are always the whole reign (castle battle → next one that changes the King), never the days of the grants.
- The user's own account is one more player: never highlighted.
- The PDF shows the in-game names; the Excel shows the Player, with the in-game name next to it.
- If the King gives more awards after the report, add them to the same battle file and make both files again.
- Screenshots of another size: see "Other phones".

## Other phones

The scripts measure on 1170 × 2532 (rows and columns below). **Never refuse a report because of the phone**: tell the
user it may need a small adjustment, and try. When the screenshots have another size, before any other script:
```
python3 SKILL/scripts/fit_screen.py fit *.png
```
- It scales them, recognises the window and moves it to its place. Use the files of `fit/` from then on. `rows short at the
  bottom` does not matter here: the list ends well above the bottom of the screen.
- "NOT SURE": look at that one, or line it up by hand with `--at SEEN:REFERENCE` (a line seen at row SEEN of the scaled image
  must go to row REFERENCE). Rows of reference: the title bar goes from 578 to 680; the window ends at 1980.
- Save what you measure by hand in `kit.json` → `"phones": {"1080x2400": {"grants": "SEEN:REFERENCE"}}` and use it next time.
- Look at `fit/check.png` (ruler every 100 rows), and at the page with more care than usual the first time.
- If a zone still does not fit, change that number in your working copy of the script, for this phone only, and tell the
  user what you did. If it cannot be solved, suggest an issue in the repository with the phone model and a screenshot
  with the names covered.

## Final message
Short: how many awards of each kind and the total, per alliance if it helps, and only what needs the user (names, a part of
the list that may be missing).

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
   for alliance tag, name, kingdom and the language (fields: `config/alliance.example.json` in the repository).
2. **Names**: recommend the **Player Names** add-on if they run more than one event; otherwise start an empty
   `config/names.json` (`{"players": {}, "farm_players": [], "lookalikes": []}`).
3. **The reign**: every how many days does a castle battle change the King in their kingdom? (14 in the author's.) How many
   awards can the King give? (1 gold, 5 blue and 30 brown in the author's; `null` if they don't know.) Save both in
   `kit.json` (example: `kits/exalted-award/kit.example.json`).
4. **Cover** (optional: without one, the PDF gets a plain cover): one image with an empty scroll, made once (prompt in
   `kits/exalted-award/covers/README.md` of the repository). No game logos. Measure the centre and the width of the scroll,
   write them in `kit.json` → `cover` and show a test with a long date ("December 19, 2026 – January 2, 2027").
5. **Previous reigns** (optional): from an old Excel or list, write one `battle_*.json` each, with `null` as number.
6. **First report**: do it slowly and check both pages on their screenshots.
7. **Save everything** (run "Saving the kit" and publish every file it prints) in a NEW artifact called "Exalted Award Kit
   [TAG]" with the alliance tag (or, if artifacts are not available, tell the user which files to keep and upload next time).
