---
name: kingshot-tri-alliance-report
description: Use when the user sends Kingshot Tri-Alliance Clash screenshots (Legion Combatants lists, battle results, Point Details, Merit ranking, battle mail) and wants the combatants page, the PDF of each legion or the battle Excel, or asks to set up the Tri-Alliance kit for the first time.
---

# Kingshot · Tri-Alliance Clash report

Three alliances fight on one map; an alliance can take part with **Legion 1**, **Legion 2** or both. Each legion
is a separate battle, with its own rivals and at its own time. Deliver:

1. **Before the battle — combatants page** (one per legion): who signed up as Join and as Substitute.
2. **After each battle — a PDF per legion**: cover, result sheet (Best Legion, MVP, Point Details, Merit Squad and
   Merit Alliance in one long page), the battle mail, and the combatants page.
3. **When every legion has played — one Excel** with the battle: result, buildings, MVPs, every player, who signed
   up and did not show, comparison with the previous battle and participation history.

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/  combatants.py (sign-up page), cover.py (cover from the user's template),
                merit_lists.py (stitches the Merit rankings), result_page.py, mail_page.py, make_pdf.py,
                ocr_cards.py (second reading of the numbers), build_excel.py, recalc.py, fit_screen.py (other phones)
SKILL/data/battle.example.json   a battle with invented players: every field the Excel reads
SKILL/data/screens.npz   colours of the fixed parts of each screen, for fit_screen.py
SKILL/scripts/kit_page.py, SKILL/data/kit_page.json, SKILL/data/kit_page.html   the page of the user's kit
```

**The user's kit** (their alliance only): a Claude artifact called **"Tri-Alliance Kit [TAG]"**, with the alliance
tag in the name (e.g. "Tri-Alliance Kit [ABC]"); if there is none, files the user uploads. To find it, list the
user's artifacts whose title starts with "Tri-Alliance Kit [": one → use it; several → ask which alliance.
**Never read or write an artifact that has no `config/alliance.json`**, whatever its name: it is not a kit made by
this skill. Download it to `/home/claude/kit/`, keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json            alliance tag, name, kingdom, own player, language
config/names.json               in-game name -> Player (only without Player Names)
kit.json                        cover templates and where each text goes
covers/cover_left.png, cover_right.png, cover_bottom.png     by where YOUR island is on the board
history/battle_YYYY-MM-DD.json  one file per battle day: source of truth for the Excel
index.html, assets/, scripts/   the page of the kit, written by kit_page.py (scripts/ = copies to read, never run them)
config/page_texts.json          optional: texts of the page in a language other than English or Spanish
```
**Never rebuild what is in the kit.** If no kit is found → **First-time setup** at the end.

## Step 1 — Combatants page (any time before the battle)

The user sends the screenshots of **Combatants** for each legion, top to bottom, with every rank open.
Write `combatants.json` (format: header of the script) and run `python3 SKILL/scripts/combatants.py combatants.json`.
- `rank_totals` = the y of the x/y rank headers (members of each rank); `join` / `sub` = the numbers the game shows.
  The script counts the cards itself and stops if they do not match: a screenshot is missing or one was read wrong.
- Two blocks: "Combatants: n/30" and "Substitutes: n/10", each R5 → R1 and by power. Every rank header counts only
  the cards of its block. "No engagements" is left out.
- Look at `L<N>_preview.png`: no card cut or repeated. A line with "CHECK THIS JOIN" must be looked at.
- Read names and powers now and save them as `signups` in the battle file (step 4).
- **Keep `L<N>_page.png` in the kit** until the battle: it is the last page of the PDF. The list closes before the
  battle, so without these screenshots there is no page and no "did not show" column.

## Step 2 — Images of the battle (per legion)

Make a numbered contact sheet of the screenshots first: they rarely arrive in order. Then write `screens.json`:
```
{"dir": "/path/", "board": "event.png",
 "best": "x.png", "mvp": "x.png", "points": ["p1.png", "p2.png", "p3.png"],
 "squad": [["s1.png", 1], ["s2.png", 5], ...], "alliance": [["a1.png", 1], ...],
 "mail": ["top.png", "r1.png", "r2.png"]}
```
The number next to each Merit screenshot is the **rank of its first whole card, read by eye**. Then, in one folder
per legion:
```
python3 SKILL/scripts/merit_lists.py screens.json          # list_squad.png, list_alliance.png and their check sheets
python3 SKILL/scripts/result_page.py screens.json page2.png
python3 SKILL/scripts/mail_page.py screens.json page3.png
```
Check, always:
- `list_*_check.png`: the red number equals the rank of every card, from 1 to the last, none missing or repeated.
- Point Details: every alliance's table must be open and whole in at least one screenshot. If the script stops, ask
  for that screenshot.
- Zoom on the joins of page 2 and page 3, on the user's own card (recoloured: nobody stands out) and on the end of
  the mail: no Rewards block (those are personal), no "Expires in".

## Step 3 — Cover and PDF

`cover.json` (format: header of `cover.py`): names copied character by character, points, rank, and the colour of
each island; `"own"` marks the user's alliance and chooses the template. `board` is the event screen after the battle.
```
python3 SKILL/scripts/cover.py kit/kit.json cover.json cover.png
python3 SKILL/scripts/make_pdf.py "Tri-Alliance_Clash_Legion1_<Month>_<D>_<YYYY>.pdf" cover.png page2.png page3.png L1_page.png
```
Look at the cover: medal = rank, whole name, banner clean, nothing over the edge of a strip.

## Step 4 — `battle_YYYY-MM-DD.json`

One file per day with both legions; format in the header of `build_excel.py`, example in `SKILL/data/battle.example.json`.
- **Squad**: every card, in order: tag, in-game name exactly as shown, kills (sword), deaths (tombstone), assists,
  merit. Then compare with the second reading and look again at every line it prints:
  `python3 SKILL/scripts/ocr_cards.py list_squad.png ocr.json` and `... --check battle_<date>.json 1 ocr.json`.
- **Point Details**: members, points, points per minute and, per building, how many and points per minute.
- **Stats / MVP** come from the mail and are only of the user's alliance. A metric without MVP: `null`.
- **A player without alliance tag** (left the alliance during the event) who signed up with the user's alliance:
  write the user's tag and explain it in `"note"`. The alliance then has one more player than Point Details; the
  script warns about it.
- **A rival with the user's same tag**, even with other capitals: write it as `"ABC (2)"` in `alliances` and `squad`.
- **Names**: with the **Player Names** list (`kingshot-player-names` skill), follow it. Otherwise `config/names.json`.
  Unknown names: keep the in-game name and ask **once, at the end**. Exact matches only; never merge look-alikes. In
  this event many people change name between the sign-up and the battle: someone who "did not show" next to someone who
  scored "without a sign-up" is often the same person. Compare power and avatar, propose it, and wait for a yes.

## Step 5 — Excel (when every legion of the day has played)
```
python3 SKILL/scripts/build_excel.py kit/history/battle_<date>.json "Tri-Alliance_Clash_Battle_Report_<Month>_<D>_<YYYY>.xlsx" \
        --config kit/config/alliance.json --names kit/config/names.json
python3 SKILL/scripts/recalc.py --font Arial "Tri-Alliance_Clash_Battle_Report_<Month>_<D>_<YYYY>.xlsx"
```
- **Always run `recalc.py` with `--font Arial` and deliver that file**: it must print `errors: none`. Without it phone
  previews show empty cells.
- `--names`: with the Player Names list, make the file first (only for the script):
  `python3 <player-names skill>/scripts/players.py map players.csv /tmp/names.json`.
- Add `--no-names-sheet` according to `"names_sheet"` in `config/alliance.json` (`"auto"`: leave the sheet out when the
  Player Names list is used).
- Earlier `battle_*.json` files of the folder are the history. If the user has old Excels, a past battle can be just
  `{"date": ..., "legions": {"1": {"scores": {"Player": points}}}}`.
- The script stops when buildings do not add up to the rate, merit is out of order or a player is twice. Look at the
  screenshot again: **never change a number to make it fit.**
- Render it to PDF with LibreOffice and look at the Overview, one Battle and one Players sheet.

## Rules
- Points are final when the battle ends; "Event Ends In" on the event screen is only the event closing.
- The user's own account is one more player: never highlighted.
- If a legion did not play, make the report with the other one.
- Screenshots of another size: see "Other phones".

## Other phones

The scripts measure on 1170 × 2532 (rows and columns below). **Never refuse a report because of the phone**: tell the
user it may need a small adjustment, and try. When the screenshots have another size, before any other script:
```
python3 SKILL/scripts/fit_screen.py fit *.png
```
- It scales them, recognises each screen (combatants, best_legion, mvp, point_details, merit_squad, merit_alliance, mail, event_screen)
  and moves it to its place. Use the files of `fit/` from then on.
- "NOT SURE": look at that one. Try `--screen <name>`, or line it up by hand, one kind of screen at a time, with
  `--at SEEN:REFERENCE` (a line seen at row SEEN of the scaled image must go to row REFERENCE). Rows of reference:
  combatants list 1093 to 1890 · Merit lists 834 to 1784 · mail 280 (under the top bar) to 2300 (over the Delete button) ·
  Point Details: list from 511 to 2076 · event screen: top of the two upper banners 820, of the lower one 1183.
- Save what you measure by hand in `kit.json` → `"phones": {"1080x2400": {"<kind of screen>": "SEEN:REFERENCE"}}` and use it next time.
- Look at `fit/check.png` (ruler every 100 rows), and at the pages with more care than usual the first time.
- Longer phones show a few more rows of a list than the scripts read: if a card is missing, ask for more overlap.
- If a zone still does not fit, change that number in your working copy of the script, for this phone only, and tell the
  user what you did. If it cannot be solved, suggest an issue in the repository with the phone model and a screenshot
  with the names covered.

## Final message
Short: result of each legion (place, points, gap), the MVP, who signed up and did not show, and only what needs the
user (names to confirm, missing screenshots). Save the battle file and new names to the kit.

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
3. **Covers**: up to three templates, by where their island is on the board: left, right or bottom
   (`kits/tri-alliance/covers/README.md` of the repository has the prompts). Start with the one this battle needs.
   Measure where the texts go, write `kit.json` (example: `kits/tri-alliance/kit.example.json`), run `cover.py` and
   show it until the user likes it. No game logos.
4. **Previous battles** (optional): from an old Excel or PDF, write `battle_*.json` files, even with only the points.
5. **First battle**: do it slowly and check every page on their screenshots.
6. **Save everything** (run "Saving the kit" and publish every file it prints) in a NEW artifact called "Tri-Alliance Kit [TAG]" with the alliance tag (or, if artifacts are
   not available, tell the user which files to keep and upload next time).
