---
name: kingshot-bear-hunt-report
description: Use when the user sends Kingshot Bear Hunt (Trap 1/2/3) or Mega Bear (Mega Trap) mail and Damage Ranking screenshots and wants the per-bear PDFs, the cumulative Bear Hunt Excel or the Mega Bear Hall of Fame, or asks to set up the Bear Hunt kit for the first time.
---

# Kingshot · Bear Hunt report

Bear Hunt runs every 2 days. The game gives each alliance **two** traps: Bear 1 = Trap 1, Bear 2 =
Trap 2. Many alliances add **Bear 3** by hitting a trap of a second (farm) alliance; its mail and panel
then say "Trap 1"/"Trap 2" and some players show the other alliance's tag — it is still Bear 3, and its
page template already says "Trap 3". No second alliance → only Bear 1 and 2. For each bear the user sends the in-game
**mail** (Rallies, Total Alliance Damage) and the **Damage Ranking** screenshots. Deliver:

1. **One PDF per bear**, as soon as that bear arrives: cover with the date + one long ranking page.
2. **The cumulative Excel**, only when all the bears of the day are in (unless the user asks earlier).

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/   bear_pdf.py, build_excel.py, build_mega_excel.py, recalc.py, check_sums.py, stamp.py, recolor_own_row.py,
                 rebuild_rows.py (only for the rare case in references/missing_from_ranking.md),
                 covered_row.py (only for a row a screenshot does not show clean, references/covered_row.md)
SKILL/data/tier_rewards.json   the game's damage tiers and rewards
SKILL/references/missing_from_ranking.md   a player is in the mail but no longer in the Damage Ranking
SKILL/references/covered_row.md   a game message covers a row, or the green own row has an avatar with a glow
```

**The user's kit** (their alliance only): a Claude artifact called **"Bear Hunt Kit [TAG]"**, with
the alliance tag in the name (e.g. "Bear Hunt Kit [ABC]"), so it is there in every chat; if there is
none, files the user uploads. To find it, list the user's artifacts whose title starts with
"Bear Hunt Kit [": one → use it; several → ask which alliance. A kit made before December 20, 2026 is
called just "Bear Hunt Kit": use it only if it contains `config/alliance.json`. **Never read or write
an artifact that has no `config/alliance.json`**, whatever its name: it is not a kit made by this skill.
Download it to `/home/claude/kit/`,
keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json       alliance tag, name, kingdom, farm alliance, traps, own player, language
config/names.json          in-game name -> Player, farm players, look-alike pairs (only without Player Names)
kit.json                   date position on the covers, file name prefix
covers/cover_trapN_*.png   empty covers, one per trap (no date)
templates/page_trapN_<R>rows.jpg   clean ranking page per trap
history/day_YYYY-MM-DD.json        one file per event day = source of truth for the Excel
templates/page_mega_<R>rows.jpg    clean Mega Bear page (optional, only if they do Mega Bears)
covers/cover_mega_*.png            empty Mega Bear cover (optional)
history_mega/mega_YYYY-MM-DD.json  one file per Mega Bear (optional)
```
**Never rebuild what is in the kit.** If no such kit is found → go to **First-time setup** at the end
(it creates a new artifact; it never reuses one that already exists).

## Every bear (PDF)

1. **Read the screenshots**: every ranked player with their **exact** damage, plus Rallies and
   Total Alliance Damage from the mail. Event date = the date on the mail, not today.
   Never list unranked or 0-damage players. Never show the bottom bar with the viewer's own rank.
2. **Names**: if the user has the **Player Names** list (the `kingshot-player-names` skill and its
   "Player Names" artifact or file), follow that skill: it is the only list, the report shows its
   **Player** column, old labels in `history/` are renamed with its `relabel`, and confirmed new names go
   to that list, not to `config/names.json`. Otherwise map each in-game name with `config/names.json`.
   Either way, unknown names: use the in-game name as Player for now and ask the user **once, at the
   end**, in one short message (e.g. "New names: X, Y — new players, or someone who changed name?").
   Never merge look-alikes.
   Bear 3 with a farm alliance: give every row `"main"` or `"farm"` (4th value) using
   `farm_players`; ask if unsure.
   **Guests** (a player of ANOTHER alliance who joins your bear for a day because they could not do
   their own): keep them listed (they count in the mail total), Player = their real name from the
   list, and 4th value `"guest:<their tag>"` in any bear. Add them to `config/alliance.json` →
   `"guests": {"Player": "TAG"}` the first time. The Excel then marks and notes them by itself.
3. **Add the bear** to `history/day_<date>.json` (format: header of `build_excel.py`; a day with
   1 or 2 bears is fine) and run `python3 SKILL/scripts/check_sums.py /home/claude/kit/history/day_<date>.json`.
   The difference **must be 0**: if not, re-read the digits. If the gap equals exactly one player's
   damage, that player left before the mail: keep them, add `"excluded"` to that bear and a note.
   The opposite case, the ranking is **short** of the mail and the gap is exactly a player of the mail's
   top 10 who is not in the ranking (rows below show a rank too low): that player left before the
   screenshots. Ranks and damage are the mail's; read `SKILL/references/missing_from_ranking.md` before
   building the PDF.
4. **PDF**: write `bN.json` (see `bear_pdf.py` header) and run `python3 SKILL/scripts/bear_pdf.py bN.json`.
   Each screenshot is `[file, first rank taken, last rank taken]`, plus an optional 4th value: the
   rank of the first COMPLETE row of that screenshot, when it is not the first rank taken.
   The row cut off at the top of the list does not count (e.g. a screenshot showing half of 10, then
   11-15, taking 14-15 → `[file, 14, 15, 11]`). It can also be higher: if the first row taken is cut by
   a couple of pixels the script counts from the next one, and `ATENCION ... row 11 shows 12` means
   exactly that → `[file, 11, 15, 12]`.
   If the screenshot taker's own row is green, set `"own_green": [shot_index, rank]` so it is
   turned into a normal row (nobody is highlighted). With a medal (rank 1-3) it is drawn on the kit's
   empty medal card, `templates/medal_cards/card_rank<N>.png`. If the kit does not have that card yet,
   make it once from any sharp ranking screenshot that starts at rank 1 and shows that medal on a normal
   row (not the green one), then save `templates/medal_cards/` to the kit:
   `python3 SKILL/scripts/bear_pdf.py --medal-card <screenshot> <rank> /home/claude/kit`
   (without the card the row is recoloured on the template: flat, with a hard edge next to the medal).
   A row that is **cut at the top** in every screenshot (name and damage visible, card or avatar frame
   not complete): add `"fix_top": [[row, donor, px]]`, e.g. `[[6, 8, 41]]`: its first `px` pixels come from
   another plain row, one with the same avatar frame. A row **covered by a game message** ("Troops have
   returned to the city."), or a halo around the avatar of the green own row (frames with a glow): read
   `SKILL/references/covered_row.md`. A cleaner screenshot is always better: ask for it if it is still possible.
   The script stops with `STOP` if a rank is missing or repeated across the screenshots, and prints
   `ATENCION / WARNING` if the rank number read in a row does not match its place (almost always a
   wrong 4th value): fix the json and run it again. **Look at** `prev_rows.png`, `prev_top.png` and
   `prev_seams.png` before delivering: no duplicated or missing rows, clean seams.
5. **Save** the updated history file (and any new names) to the kit right away, so the next bear
   can be done in another chat.

Screenshot sizes already measured: iPhone 1170 × 2532 and 1179 × 2556, Android 1080 × 2340; ranking screenshots
also 1182 × 2576 and 750 × 1334; mail also 1320 × 2868. Another phone is not a reason to refuse: measure it and add a row to `SIZES` in
`bear_pdf.py` (ranking: rank box pitch and scale; mail: scale and position of the Rallies / Total lines).
The mail and the ranking screenshots can come from different phones.

## Excel (when the day is complete)

```
python3 SKILL/scripts/build_excel.py --config /home/claude/kit/config/alliance.json \
        --history /home/claude/kit/history --tiers SKILL/data/tier_rewards.json \
        --names /home/claude/kit/config/names.json \
        --out "/mnt/user-data/outputs/Bear_Hunt_Event_<Weekday>_<Month>_<DD>_<YYYY>.xlsx"
python3 SKILL/scripts/recalc.py "/mnt/user-data/outputs/Bear_Hunt_Event_<...>.xlsx"
```
`recalc.py` must print `errors: none` and `fonts: {'Calibri'}`. The Excel is rebuilt from the whole
history: to fix anything, correct the history JSON and run again.

**Always pass `--names`**, so a person saved under an old label does not end up with two rows. With
`config/names.json`, pass that file. With the Player Names list, make the file first (it is only for the
script, do not save it to the kit): `python3 <player-names skill>/scripts/players.py map players.csv /tmp/names.json`.
The script prints each old label it replaced: tell the user in one line. If it stops with "a Player appears
twice", both names have damage in the same bear, so they are two accounts: ask the user.

**Names sheet, yes or no** (`"names_sheet"` in `config/alliance.json`: `"auto"`, `true` or `false`; this
also applies to the Mega Bear Excel). `"auto"` (or no key): keep the sheet when the names live in
`config/names.json`, and add `--no-names-sheet` to the `build_excel.py` / `build_mega_excel.py` command
when the alliance uses the Player Names list (the sheet would only be a copy of it). `true`: always keep
it. `false`: always add `--no-names-sheet`.

Sheets: Bear 1/2/3 (latest event, % of total, comparison with the previous event, movement, game
tier), Executive Summary (+ main vs farm for Bear 3, charts), Attendance, Tier Rewards,
Hist Bear 1/2/3, Absent & New, Names (optional, see above), Data Check, Notes & Incidents.

## Mega Bear (separate report)

A server-wide, free-for-all bear that happens every couple of weeks: a host alliance invites the
strongest players of the server, everybody joins it (so everybody wears the host's tag) and they hit
its trap to set personal bests. It is **never mixed** with the Bear Hunt history or Excel.

1. **Read** the mail (Rallies, Total Alliance Damage, date) and every ranked player: in-game tag + name
   and exact damage. Map names to Players as in step 2 of a bear (Player Names list, or `config/names.json`); players from other alliances keep
   their in-game name as Player. Ask about unknown names once, at the end.
2. **History**: write `history_mega/mega_<date>.json` (format: header of `build_mega_excel.py`). The
   ranking may add up to **less** than the mail (damage of players who left the host alliance before the
   mail): write the difference in `"notes"`. It can never add up to more: re-read the digits.
   `"notes"` also takes one or two highlights of the event (new record, biggest or smallest event,
   change vs the previous one), written as full sentences with exact figures.
3. **PDF**: same as a bear, with `"trap": "mega"` in `bN.json` → uses `templates/page_mega_*` and
   `covers/cover_mega_*`, name `Mega_Bear_Event_<Weekday>_<Month>_<DD>_<YYYY> (Mega Bear - FFA).pdf`.
   The screenshot taker's own row is green: set `"own_green": [shot_index, rank]`; for ranks 1-3 it is
   drawn on the kit's medal card (see step 4 of a bear). Look at the previews.
4. **Excel** (right away, one event = complete):
   ```
   python3 SKILL/scripts/build_mega_excel.py --history /home/claude/kit/history_mega \
           --out "/mnt/user-data/outputs/Mega_Bear_Hall_of_Fame_<Weekday>_<Month>_<D>_<YYYY>.xlsx"
   python3 SKILL/scripts/recalc.py --font Arial "/mnt/user-data/outputs/Mega_Bear_Hall_of_Fame_<...>.xlsx"
   ```
   Sheets: Executive Summary (one row per event, change vs previous, podium, chart, and only the latest
   event's notes), one sheet per event (rank, tag, Player, damage, tier, %, gap to #1, previous Mega Bear,
   movement), Records (personal bests + Champions), Hist, Names (optional: same `names_sheet` rule as
   the Bear Hunt Excel), Data Check, Notes (every note of every event, newest first).
5. **Save** the history file (and new names) to the kit.

First Mega Bear: the user sends an empty Mega Bear cover; build `templates/page_mega_<R>rows.jpg` like the
bear templates, with the panel title "Mega Trap Damage Rewards" and "[Hunting Mega Trap]'s" in the mail
sentence (ask the user for clean text strips, or edit the trap number), and add the date position to
`kit.json` as `"cover_stamp_mega"`.

## Notes

- Guests from other alliances: see step 2 (`"guest:<tag>"`). The Excel shades their row lavender,
  shows "GUEST · TAG" in Movement (Bear 3: alliance "TAG (guest)"), adds a legend under the table and a
  note in Data Check and Notes & Incidents, and leaves them out of Attendance, Absent & New and the
  main / farm split. No manual note needed.
- Other notes for a day: `"notes": [{"bear": "Bear 2", "type": "Event", "note": "..."}]`.
- The Tier Rewards sheet is optional: if the user does not want it, save `"rewards_sheet": false` in `kit.json` and add
  `--no-rewards-sheet` to `build_excel.py`.
- Tier rewards changed in the game? Re-read the Personal Damage Rewards panel and update a copy of
  `tier_rewards.json` in the kit (`data/`), and pass it with `--tiers`.

## Final message

Short: what was delivered, that the players add up to the mail total, and only the names that need
confirming. No recap of the steps.

---

## First-time setup

Guide the user step by step, one question at a time, in their language.

1. **Config**: ask for alliance tag, name and kingdom; whether they do a Bear 3 from a second
   alliance (the game has only two traps per alliance) and that alliance's tag; how each trap is played (Capped / FFA); the Player name of the
   person who makes the reports (optional); the language to talk in. Write `config/alliance.json`
   (fields: see `config/alliance.example.json` in the repository, or the list in this step).
2. **Names**: if they use (or plan to use) more than one event, recommend the **Player Names**
   add-on (`kingshot-player-names`) and set it up instead. Otherwise ask for a member list, or start
   with an empty `config/names.json` (`{"players": {}, "farm_players": [], "lookalikes": []}`) and fill
   it as names appear. Then set `"names_sheet"` in `config/alliance.json`: leave `"auto"` unless they ask
   (Names sheet in the Excel without Player Names, none with it); tell them in one line that they can
   have it either way.
3. **Covers**: the user makes 3 empty covers (image prompt in the repository, `kits/bear-hunt/covers/README.md`)
   and sends them. Find the empty band for the date, test `SKILL/scripts/stamp.py` on one cover
   (centre and width in pixels of the 1170 × 1755 page), show it, save the values in `kit.json`:
   `{"cover_stamp": {"cx": ..., "cy": ..., "width": ...}, "file_prefix": "Bear_Hunt_Event"}`.
4. **Templates**: from one Bear Hunt of the user (mail + ranking screenshots of each trap), build
   `templates/page_trapN_<R>rows.jpg`: 1170 px wide; top part composed from the screenshots (art,
   Success, Battle Overview, Rallies / Total lines, rewards band, table header); ranking rows with a
   pitch of 222.83 px between rows, from x = 45 to x = 1125 (the script finds rank 4's box itself); then
   the bottom edge of the panel, without the viewer's bottom bar. Then **empty the rows**: paint over
   avatars, names, damage and rank numbers (rows 4+) with each row's own background, and blank the
   Rallies / Total lines, so no old data can ever show. Keep untouched the rank-4 box (the script finds
   the rows with it) and the row colours (gold / silver / bronze / cream, used for the green own row).
   Run `bear_pdf.py` with those same screenshots to check the alignment, adjust, and show the result.
5. **Old history** (optional): if the user has an older Bear Hunt Excel, turn every event into
   `history/day_*.json` and check that `build_excel.py` gives the same totals.
6. **Save everything** in a NEW artifact called "Bear Hunt Kit [TAG]" with the alliance tag of
   `config/alliance.json`, e.g. "Bear Hunt Kit [ABC]" (or, if artifacts are not available,
   tell the user which files to keep and upload next time).
