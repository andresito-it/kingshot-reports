---
name: kingshot-sanc-fort-report
description: Use when the user sends Kingshot Sanctuary or Fortress screens (garrison, War rally, Contribution Ranking, battle report) as a recording or screenshots and wants the PDF of each building and the day's garrison Excel, or asks to set up the Sanc & Fort kit for the first time.
---

# Kingshot · Sanctuary & Fortress garrison report

After an alliance captures a Sanctuary or a Fortress, deliver:

1. **One PDF per building**: cover, then the garrison (left) and the rally (right) side by side as two
   long clean images, then the Contribution Ranking as one page.
2. **One Excel per day** with every building: summary, troops and heroes of each player, contribution,
   troops lost, rewards.

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

**This is version 1.** A building that was not captured on screen cannot be rebuilt from its battle
report yet: say so and make the report with what there is (see "Something is missing").

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/  video_cards.py (recording -> images; uses assistivetouch.py, rally_header_*.py),
                shots_cards.py (screenshots -> images), rally_fix.py, ranking_page.py,
                make_pdf.py, build_excel.py (the day's Excel from day.json), recalc.py,
                garrison_button.py (removes the "..." button of the cards), fit_screen.py (other phones)
SKILL/data/day.example.json   a day with invented players: every field the Excel reads
SKILL/data/rewards.json   chests, building rewards, coordinates and rebel troops of one kingdom
SKILL/data/screens.npz   colours of the fixed parts of each screen, for fit_screen.py
SKILL/scripts/kit_page.py, SKILL/data/kit_page.json, SKILL/data/kit_page.html   the page of the user's kit
```

**The user's kit** (their alliance only): a Claude artifact called **"Sanc & Fort Kit [TAG]"**, with the
alliance tag in the name (e.g. "Sanc & Fort Kit [ABC]"); if there is none, files the user uploads. To
find it, list the user's artifacts whose title starts with "Sanc & Fort Kit [": one → use it; several →
ask which alliance. **Never read or write an artifact that has no `config/alliance.json`**, whatever its
name: it is not a kit made by this skill.
Download it to `/home/claude/kit/`, keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json          alliance tag, name, kingdom, own player, language
config/names.json             in-game name -> Player (only without Player Names)
kit.json                      join rules (first heroes, formation, full march) and covers
covers/cover_sanctuary.jpg    covers made by the user (+ cover_fortress.jpg, optional winner covers)
heroes/<Name>.png             portraits cut from the user's own screenshots, once the user has named them
data/rewards.json             optional: only if this kingdom is different
history/day_YYYY-MM-DD.json   one file per day: source of truth for the Excel
index.html, assets/, scripts/   the page of the kit, written by kit_page.py (scripts/ = copies to read, never run them)
config/page_texts.json          optional: texts of the page in a language other than English or Spanish
```
**Never rebuild what is in the kit.** If no kit is found → **First-time setup** at the end.

## What the user sends (per building)

- **Garrison** screen and **Rally** screen (War > the rally), from the first card to the last, with every
  player card **expanded**. A screen recording is best; screenshots also work.
- **Contribution Ranking**: screenshots, any number, any order.
- Optional: the **battle report** (Mail > the battle > Battle Details, cards expanded). It is only used for
  the Excel and to know who really arrived. Never insist on it.

Tips to give in one line when something went wrong: expand every card first and then record **one** slow
pass from top to bottom; stop a moment at the end; keep the iPhone AssistiveTouch button in a bottom
corner. For screenshots: make each one overlap the previous one so that every card is complete in one.

Several buildings a day are normal. Ask which one is the last, make each PDF as its screens arrive, and
rebuild the Excel with all of them.

## Rules

- The report shows the building **as it was when captured on screen**. Whoever joined later is left out
  (they only appear, in grey, in the Contribution sheet if the ranking lists them).
- **Who arrived**: with a battle report, its players are the ones who arrived: their cards show
  "Arrived" (`rally_fix.py --arrived`), and the card of anyone not in it is removed. Without one, go by
  the card: still counting down when the rally left = removed.
- Losing a few troops to the rebels is normal: 69,997 instead of 70,000 is not an error.
- **Contested building** (fought against another alliance): ask who won before choosing the cover
  (`kit.json` → `covers.contested`, else the normal one). In `day.json`: lost → `"fight": true`
  (out of the totals); won and garrisoned → `"defended": true`. Join rules are not judged there
  (`"no_hero_rule": true`).
- The user's own account is one more player: never highlighted.

## Step 1 — Images

**Recording:**
```
python3 SKILL/scripts/video_cards.py VIDEO.mp4 --out S7       # S7_G.png garrison, S7_R.png rally, S7_B.png battle report
python3 SKILL/scripts/video_cards.py VIDEO.mp4 --out S7 --kind rally --drop 12        # without card 12 (did not arrive)
```
Same `--out` for all the videos of a building. Then check, always:
- open `*_preview.jpg`: slot numbers 1..N in order, none missing or repeated, as many cards as the header says;
- `S7_cards.json`: `rows_missing` must be 0 for each card (otherwise that part was never recorded);
- read the lines starting with `!`; look at full size at the area where the AssistiveTouch button was.

If the recording fails (cards missing, two passes with cards in different states), take still frames
(`ffmpeg -i VIDEO.mp4 -vf "fps=10,scale=1170:2532" f_%04d.png`), choose sharp ones and go on as with
screenshots, with `"brown": [72, 52, 28]`.

**Screenshots:**
```
python3 SKILL/scripts/shots_cards.py tabs garrison a.png b.png ...     # where each card starts
python3 SKILL/scripts/shots_cards.py build plan.json                   # plan format: header of the script
```
Look at the screenshots to know which player each tab is; every card must be taken from a screenshot
where it is whole (or in `pieces`).

**Garrison, last touch:** `garrison_button.py S7_G.png`. The game draws a round "..." button on the user's own
card, or on every card when their rank can manage the garrison; cards without it are not touched.

**Rally, last touches:** `rally_fix.py S7_R.png --arrived --out S7_R.png`. If it was recorded by the
captain, every joiner has a red "−" button: `--no-kick --garrison S7_G.png [other garrisons of the day]`.

**Contribution Ranking:** `ranking_page.py r1.png r2.png ... --out CR_S7.png`. "! NOT CLEAN" (exit code
3) = a pressed row or a notification with no clean copy: ask for one more screenshot of those rows.
Ranks must run with no gaps.

Look at every image at full size before the PDF: no seams, no repeated rows.

## Step 2 — `day.json`

Read the numbers from the finished images. One file per day, `history/day_YYYY-MM-DD.json`; format in the
header of `build_excel.py`, example in `SKILL/data/day.example.json`.
- Garrison header: Total Troops Power, Squad X/Y, governors N/15. Rally header: captain, coordinates,
  Team N/15, troops. If someone did not arrive, `rally.team` and `rally.sent` are those who arrived.
- Each player in slot order: garrison troops per type, rally troops per type, heroes in slot order, levels.
- **Heroes**: compare each portrait with `heroes/` of the kit. **Never name a hero from memory**: if the
  portrait is not there, crop it, show it to the user and ask; save the confirmed crop as
  `heroes/<Name>.png`. A new hero only gives a warning in the Excel script.
- **Names**: with the **Player Names** list (`kingshot-player-names` skill), follow it. Otherwise
  `config/names.json`. Unknown names: keep the in-game name and ask **once, at the end**. Exact matches
  only; never merge look-alikes. Remove the alliance tag shown on rally names.
- **Battle report** (if sent): the overview totals and, per player, troops, kills, injured, lightly
  injured, survivors and power lost. Mail times are the phone's local time: convert to UTC.
- **Highlights**: a "Today" block and one per building, 1–3 lines each. Count them from the data, not by eye.
- A tier name the script does not know stops it: check the reading first, then add it to `TIER`.

The script stops when troops do not add up to the Squad / Team, or a battle block to its overview: look at
the numbers again on the image. **Never change a total to make it fit.**

## Step 3 — PDF and Excel
```
python3 SKILL/scripts/make_pdf.py --cover kit/covers/cover_sanctuary.jpg --garrison S7_G.png --rally S7_R.png \
        --ranking CR_S7.png --out Sanctuary_7_Garrison_Rally_SideBySide_YYYY-MM-DD.pdf
python3 SKILL/scripts/build_excel.py kit/history/day_YYYY-MM-DD.json Garrison_Report_Sanc_Fort_YYYY-MM-DD.xlsx --kit kit/kit.json
python3 SKILL/scripts/recalc.py --font Arial Garrison_Report_Sanc_Fort_YYYY-MM-DD.xlsx
```
`--rally` and `--ranking` are optional. Fortress files: `Fortress_No_1_Garrison_Rally_SideBySide_...`.
**Always run `recalc.py` with `--font Arial` and deliver that file**: it must print `errors: none` and
`fonts: {'Arial'}`, and every "Check" cell must be 0. Without it phone previews show empty cells.
Names sheet: put the in-game names of the day in `"names"` of the day file. Add `--no-names-sheet`
according to `"names_sheet"` in `config/alliance.json` (`"auto"`: with the Player Names list, leave it out).

**Rewards sheet**: the coordinates, rewards and rebels' troops of `SKILL/data/rewards.json` are the ones of the kingdom
where this was made. **The first time, ask for a screenshot of the building's reward and coordinates.** If theirs are
different, copy the file to the kit as `data/rewards.json`, correct it there, and always add `--rewards kit/data/rewards.json`.
The sheet is optional: if the user does not want it, save `"rewards_sheet": false` in `kit.json` and add `--no-rewards-sheet`.

## Something is missing
- No rally screen: the PDF has the garrison only and `"rally": null` for each player of that building in
  `day.json` (with `"rally": {"captain": ..., "coords": "—", "team": "—", "sent": 0}`). Leave
  `contribution` or `battle` out when they were not sent.
- No garrison screen: that building cannot be reported yet. Never draw or invent cards.

## Final message
Short: files, 3–5 facts (troops lost, low troops, wrong first heroes, players in several buildings) and
only what needs the user (names or heroes to confirm). Save the day file, new names and hero portraits to
the kit.

## Other phones

The scripts measure on 1170 × 2532 (rows and columns below). **Never refuse a report because of the phone**: tell the
user it may need a small adjustment, and try. When the screenshots have another size, before any other script:
```
python3 SKILL/scripts/fit_screen.py fit *.png
```
- It scales them, recognises each screen (garrison, rally, ranking, battle_details, mail)
  and moves it to its place. Use the files of `fit/` from then on.
- "NOT SURE": look at that one. Try `--screen <name>`, or line it up by hand, one kind of screen at a time, with
  `--at SEEN:REFERENCE` (a line seen at row SEEN of the scaled image must go to row REFERENCE). Rows of reference:
  garrison list 664 to 2246 · rally list from 984 · Contribution Ranking list 360 to 2215 · Battle Details list 584 to 2110.
- Save what you measure by hand in `kit.json` → `"phones": {"1080x2400": {"<kind of screen>": "SEEN:REFERENCE"}}` and use it next time.
- Look at `fit/check.png` (ruler every 100 rows), and at the pages with more care than usual the first time.
- Longer phones show a few more rows of a list than the scripts read: if a card is missing, ask for more overlap.
- If a zone still does not fit, change that number in your working copy of the script, for this phone only, and tell the
  user what you did. If it cannot be solved, suggest an issue in the repository with the phone model and a screenshot
  with the names covered.
- A recording of another size is scaled by `video_cards.py` itself; if the cards are not found, work from still frames.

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

1. **Config**: if the user already has another kit of this repository, copy its `config/alliance.json`.
   Otherwise ask for alliance tag, name, kingdom, the Player name of whoever makes the reports (optional)
   and the language (fields: `config/alliance.example.json` in the repository).
2. **Names**: recommend the **Player Names** add-on if they run more than one event; otherwise start an
   empty `config/names.json` (`{"players": {}, "farm_players": [], "lookalikes": []}`).
3. **Join rules** (`kit.json` → `rules`), one by one: which heroes may joiners send first? is there a
   fixed formation? is there a full march everyone must send (`troops_per_player`, less is flagged) or only
   a maximum (`max_troops`, only more is flagged)? One of the two, never both. No rule → `null`, and the Excel leaves it out.
   Many alliances have no rules at all. The values in the repository's `kit.example.json` are only an
   example: never copy or suggest them, and never assume a rule.
4. **Covers**: one for Sanctuaries and one for Fortresses, landscape 16:9 (`kits/sanc-fort/covers/README.md`
   of the repository has the prompt).
5. **First building**: do it slowly and check the images on their phone's screen size: the scripts are
   measured on 1170 × 2532. For another size, follow "Other phones".
6. **Save everything** (run "Saving the kit" and publish every file it prints) in a NEW artifact called "Sanc & Fort Kit [TAG]" with the alliance tag (or, if
   artifacts are not available, tell the user which files to keep and upload next time).
