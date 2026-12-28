---
name: kingshot-tech-contribution-report
description: Use when the user sends the screenshots of the weekly Kingshot Alliance Tech Contribution ranking mail (up to 25 players) and wants the weekly PDF and the cumulative Excel (e.g. "weekly tech of last week"), or asks to set up the Tech Contribution kit for the first time.
---

# Kingshot · Weekly Tech Contribution report

Every Monday the game sends each alliance a mail with the **ranking of the week's Alliance Tech
Contribution**, up to 25 players (names, points, gems and coins). The user sends the screenshots of that mail. Deliver:

1. **The PDF**: cover with the dates of the week + the ranking as one long page (the mail, stitched).
2. **The cumulative Excel**, rebuilt from the kit's history with the new week.

Only the mail is used. It is fixed data; the full in-game ranking resets when the week ends and can
still change in its last minutes, so it is not part of this report.

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/   run_week.py (the whole week in one command), mail_stitch.py, tech_pdf.py, build_excel.py,
                 recalc.py, stamp.py, kit_page.py (the page of the user's kit)
SKILL/data/rewards.json   gems and coins of each rank, and the points step (120)
SKILL/data/kit_page.html  look of the kit's page
```

**The user's kit** (their alliance only): a Claude artifact called **"Tech Contribution Kit [TAG]"**,
with the alliance tag in the name (e.g. "Tech Contribution Kit [ABC]"), so it is there in every chat; if
there is none, files the user uploads. To find it, list the user's artifacts whose title starts with
"Tech Contribution Kit [": one → use it; several → ask which alliance. **Never read or write an artifact
that has no `config/alliance.json`**, whatever its name: it is not a kit made by this skill.
Download it to `/home/claude/kit/`, keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json       alliance tag, name, kingdom, own player, language (shared by every event)
config/names.json          in-game name -> Player (only without Player Names)
kit.json                   date position on the cover, file name prefix, optional mail zones / crop
covers/cover_tech_*.png    the empty cover (no date); without one, the PDF gets a plain cover
history/week_YYYY-MM-DD.json   one file per week (date = Monday) = source of truth for the Excel
data/rewards.json          optional: only if the game changed the rewards
index.html, assets/, scripts/   the page of the kit, written by kit_page.py (scripts/ = copies to read, never run them)
config/page_texts.json     optional: texts of the page in a language other than English or Spanish
```
**Never rebuild what is in the kit.** If no such kit is found → go to **First-time setup** at the end
(it creates a new artifact; it never reuses one that already exists).

## Every week

1. **Read the mail**: every name in it (up to 25; some alliances have fewer) **exactly** as shown (special characters, dots, underscores and
   spaces included) and their points. The week is the Monday–Sunday **before** the date on the mail
   (mail of 2026-12-14 → `"start": "2026-12-07"`). Put the screenshots in **scroll order** (No. 1
   first) by what they show, not by the order they were uploaded.
2. **Names**: if the user has the **Player Names** list (the `kingshot-player-names` skill and its
   "Player Names" artifact or file), follow that skill: it is the only list, the report shows its
   **Player** column, old labels in `history/` are renamed so one person is always one row, and
   confirmed new names go to that list, not to `config/names.json`. Otherwise map each in-game name with
   `config/names.json`. Either way, unknown names: use the in-game name as Player for now and ask the
   user **once, at the end**, in one short message (e.g. "New names: X, Y — new players, or someone who
   changed name?"). Exact matches only; never merge look-alikes. Event disguises (Halloween, Christmas…)
   are just in-game names: the Player stays the same.
3. **Write `week.json`** (format: header of `run_week.py`; example in the repository,
   `kits/tech-contribution/examples/week.example.json`) with `"kit": "/home/claude/kit"`, `start`,
   `shots`, `top` and `names` (in-game name → Player, only where they differ), and run it from a work
   folder:
   ```
   python3 SKILL/scripts/run_week.py week.json
   ```
   It checks the data (rows, points from high to low, no Player twice; points that are not multiples of 120 give a
   WARNING: read them again, and keep them if the screenshot says so), writes
   `history/week_<start>.json`, stitches the mail, rebuilds the Excel, recalculates it (must print
   `errors: none` and `fonts: {'Calibri'}`) and makes the PDF. On `STOP` fix the cause and run again;
   read every `WARNING` (a "first time in the Top 25" player may be an old player under a new name:
   then add them to `names` and run again).
   **Names sheet**: `"names_sheet"` in `config/alliance.json` is `"auto"` (or missing) → add
   `"names_sheet": false` to `week.json` when the alliance uses the Player Names list, leave it out
   otherwise; `true` → never add it; `false` → always add `"names_sheet": false`.
4. **Look at** `page2_top.png` and `page2_bottom.png` before delivering: the page must start at the
   "No. 1" band and end after the last player, with no phone bars, mail header or Delete button. If the
   stitch printed inpainted rows, look at those rows of `strip.png` too (card edges, divider line,
   avatar corners). The sides of a "No. 4-10" / "No. 11-25" band are repaired by the script; a damaged
   player row is repaired with `"patches"` in `week.json` (copy the clean pixels from another screenshot,
   or the same part of an identical avatar frame in another row). If a piece of the mail text or of the
   "Expires in" line shows in the previews, set `"crop"` in `week.json` for that week. Low confidence or a scroll ≤ 0 in a join = wrong order or a missing screenshot.
5. **Save the whole kit** right away: `run_week.py` ends by rewriting the page of the kit and printing
   "files to publish"; publish all of them to the same artifact. After changing the kit by hand (names,
   cover) run `python3 SKILL/scripts/kit_page.py /home/claude/kit` first. Never write your own
   index.html: the page always comes from `kit_page.py`.

**A week that should not count** (e.g. most members were out of the alliance that week, so the mail is
not comparable): add `"excluded": "<the reason, one or two sentences>"` to `week.json`. The week gets
its own sheet and is left out of every statistic; streaks continue across it. Only when the user says so.

To fix an old week, correct its file in `history/` and run `build_excel.py` + `recalc.py` again (see the
header of `build_excel.py`). The Excel is always rebuilt from the whole history.

File names: `<file_prefix>_<Mon><d>-<d>_<yyyy>` → `Weekly_Alliance_Tech_Contribution_Dec7-13_2026.pdf`
and `.xlsx`; across two months `..._Nov30-Dec6_2026`. Cover text: "December 7 - 13, 2026",
"November 30 - December 6, 2026".

Excel sheets: Latest Ranking (rank, Player, in-game name of the week, points, gems, coins, status,
comparison with the player's previous Top 25 appearance, weeks in the Top 25, streak), Hall of Fame,
Streaks (records and active ones for #1, Top 3, Top 10, Top 25), Charts (rank and points per week of the
Top 8 of the Hall of Fame), Weekly Summary (one row per week), Rank History, Points History, Names
(optional), one sheet per week that is not counted.

## Notes

- The user's own account is one more player: never highlighted.
- Rewards changed in the game? Copy `SKILL/data/rewards.json` to the kit as `data/rewards.json`, update
  it from the mail (the icons next to each rank) and save the kit; `run_week.py` uses the kit's copy.
- Screenshots: measured on iPhone 1170 × 2532. Never refuse another phone: any other size is scaled to 1170 wide and
  `mail_stitch.py` warns: measure once, on a screenshot scaled to 1170 wide, the first and last row of
  the part that scrolls and the rows covered by the two side arrows of the mail viewer, and save them in
  `kit.json` → `"mail": {"zones": [top, bottom, arrow_top, arrow_bottom], "crop": [top_crop, bottom_crop]}`
  (`crop` = rows cut off the strip so the page starts at "No. 1" and ends after the last player).

## Final message

Short: the podium, who entered and who left the Top 25, and only the names that need confirming.
No recap of the steps.

---

## First-time setup

Guide the user step by step, one question at a time, in their language.

1. **Config**: if the user already has another kit of this repository (e.g. "Bear Hunt Kit [TAG]"), copy
   its `config/alliance.json`. Otherwise ask for alliance tag, name and kingdom, the Player name of the
   person who makes the reports (optional) and the language to talk in (`reply_language`; if they do not
   say, the language they write in or, if unclear, the one of their Claude app), and write `config/alliance.json`
   (fields: see `config/alliance.example.json` in the repository; the Bear Hunt fields can stay empty).
2. **Names**: never use a list you happen to find in the account (e.g. a sheet with a similar name) without
   asking first. If they use (or plan to use) more than one event, recommend the **Player Names** add-on
   (`kingshot-player-names`) and set it up instead. Otherwise ask for a member list, or start with an
   empty `config/names.json` (`{"players": {}, "farm_players": [], "lookalikes": []}`) and fill it as
   names appear. Leave `"names_sheet": "auto"` unless they ask; tell them in one line that they can have
   the Names sheet either way.
3. **Cover** (optional, can be added any week): without one the PDF uses a plain cover with the alliance and
   the dates, and `kit.json` needs no `cover_stamp`, so do not stop here. With one: the user makes one empty cover (image prompt in the repository,
   `kits/tech-contribution/covers/README.md`) and sends it; save it as `covers/cover_tech_<W>x<H>.png`.
   Find the empty band for the dates, test `SKILL/scripts/stamp.py` with the longest text
   ("November 30 - December 6, 2026": centre and width in pixels of the cover), show it, and save the
   values in `kit.json`: `{"cover_stamp": {"cx": ..., "cy": ..., "width": ...},
   "file_prefix": "Weekly_Alliance_Tech_Contribution"}`.
4. **First week**: ask for the mail screenshots of one week and run the weekly steps. Check the strip
   and the page previews carefully; if the screenshots are not 1170 × 2532, measure the zones and the
   crop (see Notes) and save them in `kit.json` → `mail`.
5. **Old history** (optional): if the user has an older Tech Contribution Excel, turn every week into
   `history/week_*.json` (rank order, points, Player; the in-game name when it is known) and check that
   `build_excel.py` gives the same totals.
6. **Page of the kit**: `run_week.py` has already written it (`kit_page.py` does it alone). It follows
   `page_language` or, without it, `reply_language`: English and Spanish are built in. For any other
   language run `kit_page.py --texts`, translate the values, save them as `config/page_texts.json` and run
   `kit_page.py` again.
7. **Save everything** (all the "files to publish") in a NEW artifact called "Tech Contribution Kit [TAG]" with the alliance tag of
   `config/alliance.json`, e.g. "Tech Contribution Kit [ABC]" (or, if artifacts are not available, tell
   the user which files to keep and upload next time).
