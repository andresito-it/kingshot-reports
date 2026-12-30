---
name: kingshot-strongest-governor-report
description: Use when the user sends Kingshot Strongest Governor screenshots (Kingdom Personal Ranking of a stage, Total tab, Cross-Kingdom rankings) and wants the daily PDF, the Total / Cross-Kingdom PDFs or the weekly Excel, or asks to set up the Strongest Governor kit for the first time.
---

# Kingshot · Strongest Governor report

Strongest Governor is a 7-day event (one stage per day, I–VII) where a few kingdoms compete. Every
governor of the kingdom earns points; each day has a personal-reward threshold and a ranking. Deliver:

1. **Every day — a PDF**: cover (date, kingdoms and kings) + the stage's Kingdom Personal Ranking as
   one long, tidy page (Top 100 + extra positions such as #200).
2. **End of the event**: the **Total Results** PDF (Total tab of your kingdom), the **Cross-Kingdom**
   PDF (Kingdom ranking page + Personal ranking page) and the **weekly Excel** (Summary, one sheet per
   day, Over the Cap, Final Results, Cross-Kingdom Personal, trackers, rewards, notes).

**Point cap (optional).** Some kingdoms agree an item-saving rule (save items for the KVK
preparation): a real point cap = the personal-reward threshold × a multiplier (×3, ×4…), and the report
flags everyone over it, even by 1 point. Many kingdoms have no such rule: then `"mult"` is `null` and
every cap column, card and message is left out. Never assume a cap: ask at setup.

This is a **kingdom** report, not an alliance one: every governor of the kingdom's ranking is read, and
the cap is checked for all the alliances. It is most useful to whoever follows the kingdom's rule (the
alliance leaders, a NAP chat). The user's own alliance is only highlighted, so they can also check
their own members.

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/  rows.py (finds the ranking cards of each screenshot), pages.py (long ranking pages),
                cover.py (cover from the user's template), make_pdf.py, check_points.py,
                build_excel.py (weekly Excel from week.json), recalc.py
SKILL/data/week.example.json   the week file with invented players: every field the Excel reads
SKILL/scripts/kit_page.py, SKILL/data/kit_page.json, SKILL/data/kit_page.html   the page of the user's kit
```

**The user's kit** (their alliance only): a Claude artifact called **"Strongest Governor Kit [TAG]"**,
with the alliance tag in the name (e.g. "Strongest Governor Kit [ABC]"); if there is none, files the
user uploads. To find it, list the user's artifacts whose title starts with "Strongest Governor Kit [":
one → use it; several → ask which alliance. **Never read or write an artifact that has no
`config/alliance.json`**, whatever its name: it is not a kit made by this skill.
Download it to `/home/claude/kit/`, keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json      alliance tag, name, kingdom, optional sister alliance, own player, language
config/names.json         in-game name -> Player (only without Player Names)
kit.json                  cover positions (banners, scroll, ribbon), multiplier, optional screen zones
covers/cover_template.png the finished cover template (made once, see the kit's covers/README.md)
covers/ribbons/*.png      the title ribbon of each day + total + final
covers/crown.png          optional small crown drawn before each king's name
history/week_YYYY-MM-DD.json   one file per event (date = Monday): source of truth for the Excel
index.html, assets/, scripts/   the page of the kit, written by kit_page.py (scripts/ = copies to read, never run them)
config/page_texts.json          optional: texts of the page in a language other than English or Spanish
```
**Never rebuild what is in the kit.** If no kit is found → **First-time setup** at the end.

## Ask, every day: missions, targets and rewards

The actions that give points, the daily targets and the rewards **depend on the age of the server**,
so nothing is fixed in this skill. Every day ask the user (once, short) for what is still missing:
- the **threshold** of the day (the last daily target; with a cap rule, real cap = threshold × mult);
- the **Tips** screen of the stage (actions and points) and the **targets** screen (the four targets
  and their items);
- the stage's **Rewards** screen (ranking rewards), once per week if they are the same every day;
- at the start of the event: whether the kingdom's cap rule (if any) changed, and the week rewards
  screens (Total ranking, Cross-Kingdom personal and kingdom rankings, milestones).
Whatever has not arrived stays "Pending" in the Excel: deliver anyway and say what is missing.

## Every day (the previous day's stage)

The user sends the screenshots of **Kingdom Personal Ranking → Stage tab** of the finished stage
(taken the next morning): from #1 down to #100, plus the extra position (#200) and the own row bar.

1. **Order the screenshots** by the first rank they show (not by upload order) and write `day.json`:
   `{"tab": "stage", "screens": [{"file": "...", "first_rank": 1}, ...], "ranks": [1..100, 200],
   "out": "rows.json"}` (add `"kit": "/home/claude/kit/kit.json"` when it has `"rows"` zones). Run
   `python3 SKILL/scripts/rows.py day.json`. It must print `missing none`; a missing rank = a
   screenshot is missing: ask for it before delivering.
2. **Read every row**: rank, tag, name **exactly** as shown (decorated letters, CJK, symbols) and
   points. Tags are case-sensitive (`ABC` ≠ `Abc`). Write them in the day's entry of
   `history/week_<monday>.json` (`days[N-1].rows` = `[rank, tag, name, points]`; format:
   `SKILL/data/week.example.json`). Add the stage name, date, threshold and whatever missions / targets /
   rewards the user sent.
3. **Names**: if the user has the **Player Names** list (`kingshot-player-names` skill), follow it: the
   Excel's Player columns use its Player names, confirmed new names go to that list. Otherwise use
   `config/names.json`. Unknown names: keep the in-game name and ask **once, at the end**. Exact matches
   only; never merge look-alikes.
4. **Check**: `python3 SKILL/scripts/check_points.py history/week_<monday>.json N`. Points must go down
   the ranking; a row with more points than the row above is a misread digit (5 read as 9, 3 or 8,
   6 as 8): it prints the 9→5 guess. Look at that row again on the screenshot. No name twice.
5. **Page**: `python3 SKILL/scripts/pages.py stage rows.json page.png`. It keeps the title, the stage
   label and every card, and recolours the user's own green row like the others (nobody's row
   stands out). Look at the page (several crops): ranks 1–100 in order, no repeats, clean seams.
6. **Cover**: `python3 SKILL/scripts/cover.py kit/kit.json history/week_<monday>.json N cover.png`.
   Kings: `kings_start` until the local castle battle, then `kings_after` from `kings_change_day`
   (ask the user for the **Cross-Kingdom → Kingdom** screenshot when the kings change).
7. **PDF**: `python3 SKILL/scripts/make_pdf.py "<name>.pdf" cover.png page.png`.
   Name: `Strongest_Governor_Day_N_<Weekday>_<Month>_<D>_<YYYY> (<Stage>).pdf`.
8. **Message**: threshold, #1 of the day, #100 / #200 cut-offs and, only with a cap rule, two
   easy-to-copy code blocks: the **whole kingdom grouped by alliance** (for the kingdom / NAP chat, e.g.
   `[ABC] 3: Name1 (+120,000), Name2 (+45,000)` per alliance, most offenders first) and **the user's own
   alliance** alone (name and excess, one per line). The Excel is only delivered at the end.
9. **Save** the week file to the kit.

## End of the event

The user sends Day 7, the **Total** tab (Top 100 + extra positions such as #200, #500), the
**Cross-Kingdom → Kingdom** screenshot (final kingdom points) and **Cross-Kingdom → Personal**
(Top 100 + cut-offs 150, 300, 500, 1000, 2000).

- Total page: `rows.py` with `"tab": "total"`, then `pages.py total rows.json total.png`; cover
  `cover.py ... total`; PDF `Strongest_Governor_Total_Results_Week_D-D_<Month>_<YYYY>.pdf`.
- Cross-Kingdom: `pages.py kingdom K.png kingdom.png` and `rows.py` with `"tab": "cross"` +
  `pages.py cross rows.json cross.png`; cover `cover.py ... final`; one PDF with both pages:
  `Strongest_Governor_Final_Results_Cross-Kingdom_Week_D-D_<Month>_<YYYY>.pdf`.
- Fill `total` (`[rank, tag, name, points]`), `cross` (`[rank, kingdom, tag, name, points]`) and
  `kingdom_points` in the week file; check with `check_points.py`.
- **Excel**:
  ```
  python3 SKILL/scripts/build_excel.py history/week_<monday>.json "Strongest_Governor_Week_D-D_<Month>_Complete_Ranking.xlsx" --config kit/config/alliance.json
  python3 SKILL/scripts/recalc.py "Strongest_Governor_Week_D-D_<Month>_Complete_Ranking.xlsx"
  ```
  **Always run `recalc.py` and deliver that file**: without it phone previews (Discord, WhatsApp, Files)
  show an empty Summary. It must print `errors: none` and `fonts: {'Calibri'}`. Look at the Summary, one
  Day sheet and Final Results (render to PDF with LibreOffice) before delivering.
- Message: the week's **Over the Cap** summary as a code block (per alliance: players and times over;
  then the user's alliance, player by player with days over), your kingdom's place in the kingdom ranking, the Total #1, the user's rank only if asked,
  how many of your kingdom's governors are in the Cross-Kingdom Top 100.

## Notes

- The user's own account is one more player: never highlighted. If `own_player` is set in
  `config/alliance.json`, the Excel notes show that name.
- Screens: measured on iPhone 1170 × 2532. Never refuse another phone: any other size is scaled to 1170 wide; if `rows.py` finds no
  cards or wrong ones, measure once on a screenshot scaled to 1170 wide (card background colour and its
  x, card height, pitch, top and bottom of the list) and save them in `kit.json` → `"rows"` (keys: see
  the header of `rows.py`).
- A temporary tag (a player who joined another alliance for one day) is counted with the tag shown
  that day.

## Final message

Short: the figures above and only what needs the user (names to confirm, screenshots missing). No
recap of the steps.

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
   Otherwise ask for alliance tag, name and kingdom, a sister alliance (optional), the Player name of the
   person who makes the reports (optional) and the language, and write `config/alliance.json` (fields:
   `config/alliance.example.json` in the repository).
2. **Names**: recommend the **Player Names** add-on if they run more than one event; otherwise start an
   empty `config/names.json` (`{"players": {}, "farm_players": [], "lookalikes": []}`).
3. **Point cap**: ask whether their kingdom has an item-saving cap rule (some kingdoms limit the points
   to save items for KVK; many don't). If yes, which multiplier (threshold ×3, ×4…); if not, `null`.
   Save it as `"mult"` in `kit.json` and copy it into each week file.
4. **Cover template**: explain the method in `kits/strongest-governor/covers/README.md` of the
   repository (an empty base picture, then its fixed parts placed one by one, saved as one finished
   template; then a ribbon per day). The user makes them with an image AI and sends them. Save
   `covers/cover_template.png` and `covers/ribbons/`. Measure where the text goes (each banner's centre
   and label line, your kingdom's banner, the scroll at the bottom, the ribbon), write `kit.json` →
   `"cover"` (see `kits/strongest-governor/kit.example.json`), run `cover.py` with the longest king
   names of the week and show it until the user likes it. No game emblems or logos.
5. **First day**: run the daily steps with care and check the page on their screen size (Notes).
6. **Save everything** (run "Saving the kit" and publish every file it prints) in a NEW artifact called "Strongest Governor Kit [TAG]" with the alliance tag
   (or, if artifacts are not available, tell the user which files to keep and upload next time).
