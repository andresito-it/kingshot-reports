---
name: kingshot-bear-hunt-report
description: Use when the user sends Kingshot Bear Hunt (Trap 1/2/3) mail and Damage Ranking screenshots and wants the per-bear PDFs and the cumulative Bear Hunt Excel, or asks to set up the Bear Hunt kit for the first time.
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
SKILL/scripts/   bear_pdf.py, build_excel.py, recalc.py, check_sums.py, stamp.py, recolor_own_row.py
SKILL/data/tier_rewards.json   the game's damage tiers and rewards
```

**The user's kit** (their alliance only): a Claude artifact called **"Bear Hunt Kit"** (so it is
there in every chat); if there is none, files the user uploads. Download it to `/home/claude/kit/`,
keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json       alliance tag, name, kingdom, farm alliance, traps, own player, language
config/names.json          in-game name -> Player, farm players, look-alike pairs
kit.json                   date position on the covers, file name prefix
covers/cover_trapN_*.png   empty covers, one per trap (no date)
templates/page_trapN_<R>rows.jpg   clean ranking page per trap
history/day_YYYY-MM-DD.json        one file per event day = source of truth for the Excel
```
**Never rebuild what is in the kit.** If there is no kit or no `config/alliance.json` → go to
**First-time setup** at the end.

## Every bear (PDF)

1. **Read the screenshots**: every ranked player with their **exact** damage, plus Rallies and
   Total Alliance Damage from the mail. Event date = the date on the mail, not today.
   Never list unranked or 0-damage players. Never show the bottom bar with the viewer's own rank.
2. **Names**: map each in-game name to its Player with `config/names.json`. Unknown names: use the
   in-game name as Player for now and ask the user **once, at the end**, in one short message
   (e.g. "New names: X, Y — new players, or someone who changed name?"). Never merge look-alikes.
   Bear 3 with a farm alliance: give every row `"main"` or `"farm"` (4th value) using
   `farm_players`; ask if unsure.
3. **Add the bear** to `history/day_<date>.json` (format: header of `build_excel.py`; a day with
   1 or 2 bears is fine) and run `python3 SKILL/scripts/check_sums.py /home/claude/kit/history/day_<date>.json`.
   The difference **must be 0**: if not, re-read the digits. If the gap equals exactly one player's
   damage, that player left before the mail: keep them, add `"excluded"` to that bear and a note.
4. **PDF**: write `bN.json` (see `bear_pdf.py` header) and run `python3 SKILL/scripts/bear_pdf.py bN.json`.
   If the screenshot taker's own row is green, set `"own_green": [shot_index, rank]` so it is
   recoloured (nobody is highlighted). **Look at** `prev_rows.png`, `prev_top.png` and
   `prev_seams.png` before delivering: no duplicated or missing rows, clean seams.
5. **Save** the updated history file (and any new names) to the kit right away, so the next bear
   can be done in another chat.

New screenshot size? Measure it and add a row to `SIZES` in `bear_pdf.py` (a copy in the kit
`scripts/` folder overrides the skill's, if the user keeps one).

## Excel (when the day is complete)

```
python3 SKILL/scripts/build_excel.py --config /home/claude/kit/config/alliance.json \
        --history /home/claude/kit/history --tiers SKILL/data/tier_rewards.json \
        --out "/mnt/user-data/outputs/Bear_Hunt_Event_<Weekday>_<Month>_<DD>_<YYYY>.xlsx"
python3 SKILL/scripts/recalc.py "/mnt/user-data/outputs/Bear_Hunt_Event_<...>.xlsx"
```
`recalc.py` must print `errors: none` and `fonts: {'Calibri'}`. The Excel is rebuilt from the whole
history: to fix anything, correct the history JSON and run again.

Sheets: Bear 1/2/3 (latest event, % of total, comparison with the previous event, movement, game
tier), Executive Summary (+ main vs farm for Bear 3, charts), Attendance, Tier Rewards,
Hist Bear 1/2/3, Absent & New, Names, Data Check, Notes & Incidents.

## Notes

- Guests from other alliances in the ranking stay listed (they count in the mail total); add a note
  to the day: `"notes": [{"bear": "Bear 2", "type": "Event", "note": "..."}]`.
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
2. **Names**: ask for a member list, or start with an empty `config/names.json`
   (`{"players": {}, "farm_players": [], "lookalikes": []}`) and fill it as names appear.
3. **Covers**: the user makes 3 empty covers (image prompt in the repository, `kits/bear-hunt/covers/README.md`)
   and sends them. Find the empty band for the date, test `SKILL/scripts/stamp.py` on one cover
   (centre and width in pixels of the 1170 × 1755 page), show it, save the values in `kit.json`:
   `{"cover_stamp": {"cx": ..., "cy": ..., "width": ...}, "file_prefix": "Bear_Hunt_Event"}`.
4. **Templates**: from one Bear Hunt of the user (mail + ranking screenshots of each trap), build
   `templates/page_trapN_<R>rows.jpg`: 1170 px wide; top part composed from the screenshots (art,
   Success, Battle Overview, Rallies / Total lines, rewards band, table header); ranking rows with
   rank 1 centred at y = 1953 and a pitch of 222.83 px between rows, from x = 45 to x = 1125; then
   the bottom edge of the panel, without the viewer's bottom bar. Run `bear_pdf.py` with those same
   screenshots to check the alignment, adjust, and show the result.
5. **Old history** (optional): if the user has an older Bear Hunt Excel, turn every event into
   `history/day_*.json` and check that `build_excel.py` gives the same totals.
6. **Save everything** in an artifact called "Bear Hunt Kit" (or, if artifacts are not available,
   tell the user which files to keep and upload next time).
