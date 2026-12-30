---
name: kingshot-special-event-report
description: Use when the user sends screenshots of a Kingshot special event with a daily ranking (Halloween Party, Patron of Plenty, Governor of the Winter and similar seasonal events) and wants the daily PDF, the cumulative Excel or the final report, or asks to set up the Special Events kit for the first time.
---

# Kingshot · Special event report

A few times a year the game runs a seasonal event with one stage per day (usually 7) and a ranking of the kingdom:
Leaderboard → **Stage** (one per day) and → **Total**. Name, colours, art and sometimes the rules change every time; the screens
are the same. Deliver:

1. **Every day, a PDF**: cover (optional) + the stage ranking (Top 100 + the special rows, 200 / 500) as one long, clean page.
2. **Every day, the cumulative Excel**, rebuilt from the kit's files.
3. **At the end**: the Total ranking PDF, one PDF per side ranking (if the event has them) and the final Excel.

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

**These events cannot be tested in advance.** Each one can bring something new (other colours, another number of days, another
ranking). If a script does not fit, fix it in your working copy, finish the report and tell the user in one line what you changed.
Suggest an issue in the repository, and say that a fix can take longer than in the weekly events: it may only be possible to
check it when the game runs the next special event, and nobody knows that date.

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/  detect_cards.py + cards.py (rank of every card), check_points.py (second reading), ranking_pdf.py (PDF),
                make_header.py and title_band.py (title bar and band of the event), stamp_cover.py (date on the cover),
                build_excel.py, recalc.py, fit_screen.py (other phones)
SKILL/data/     event.example.json (every setting of an event), day.example.json (one day)
SKILL/scripts/kit_page.py, SKILL/data/kit_page.json, SKILL/data/kit_page.html   the page of the user's kit
```

**The user's kit** (their alliance only): a Claude artifact called **"Special Events Kit [TAG]"**, with the alliance tag in the
name (e.g. "Special Events Kit [ABC]"); if there is none, files the user uploads. To find it, list the user's artifacts whose
title starts with "Special Events Kit [": one → use it; several → ask which alliance. **Never read or write an artifact that has
no `config/alliance.json`**, whatever its name: it is not a kit made by this skill. Download it to `/home/claude/kit/`, keeping
the folders (drop any `.txt` added to file names):
```
config/alliance.json                alliance tag, name, kingdom, own player, language (shared by every event)
config/names.json                   in-game name -> Player (only without Player Names)
kit.json                            usual rule of the kingdom, phone adjustments
events/<event>/event.json           name, dates, stages, rule, rewards, missions, side rankings, sheets
events/<event>/history/day_<N>.json one per day; total.json and side_<id>.json at the end: source of truth for the Excel
events/<event>/covers/              finished covers
events/<event>/header.png           title bar of the event; band_total.png for the Total page
index.html, assets/, scripts/   the page of the kit, written by kit_page.py (scripts/ = copies to read, never run them)
config/page_texts.json          optional: texts of the page in a language other than English or Spanish
```
`<event>` = short name with the year, e.g. `governor-of-the-winter-2026`.
**Never rebuild what is in the kit.** If no kit is found → **First-time setup** at the end.

## New event (once per event)

1. Copy `SKILL/data/event.example.json` to `events/<event>/event.json` and fill it. Ask what is missing in ONE message:
   - name as in the game, dates, number of days and stages in order;
   - what to report: daily ranking, Total, and any **side ranking** with its own prizes (never assume one);
   - **rule of the kingdom** (optional): some kingdoms limit the points per day (threshold of the day × 2.5, × 3…). Which
     multiplier and which days count. No rule → `"enabled": false`, and the rule sheets and columns disappear;
   - screens, if they want those sheets: Rewards of the stages and of the Total (a day can have its own table), the "!" panel
     with the missions, and the Target Points of each day (its last step is the threshold). Rewards and missions of the example
     are from one kingdom in December 2026: replace them or leave the sheets out. Never deliver example values as real.
2. Title bar, from the first screenshot of the event:
   `python3 SKILL/scripts/make_header.py S01.png kit/events/<event>/header.png --rows 98,246`
   Look at it. If a line of the tabs or a cut edge appears, change `--rows` (another event used 96,252); if rests of the old title
   remain, `--box` / `--title`; if the drawing does not repeat well, `--period`.
3. Covers (optional): `kits/special-events/covers/README.md` of the repository has the prompts. The user makes them with an image
   AI, one per day plus one for the final. Then for each: `python3 SKILL/scripts/stamp_cover.py in.png out.jpg "December 22, 2026" [logo.png]`
   (the logo is the alliance's own, never the game's). Look at every one.
4. Save the event in the kit.

## Every day

Screenshots of **Leaderboard → Stage** of the finished day (after its reset, when the points no longer change), from #1 to #100
plus the special rows. They often come out of order: copy them **in scroll order** as `S01.png`, `S02.png`… to a work folder.

1. **Ranks**: `python3 SKILL/scripts/detect_cards.py <folder> --screen stage`. The colours of the event are measured by themselves.
   - `CHECK` = the numbers of the badges were hard to read there: compare that screenshot with its base rank. Normal on the podium.
   - If the ranks go wrong, give the first whole card of each screenshot, read by eye: `--firsts 1,6,11,…` is always exact.
   - `never fully visible`: the PDF finishes by itself a card cut only by the user's own bar. Any other missing rank = ask for
     that screenshot, or join two with `override` (header of `ranking_pdf.py`).
2. **Read every row** and write `history/day_<N>.json` (`SKILL/data/day.example.json`): rank, `[TAG]Name` **exactly** as shown
   (decorated letters, CJK, spaces; tags are case-sensitive) and points. Copy decorated names from earlier days, do not retype them.
   The user's own row goes in only if it is one of the rows of the list, or between 101 and 200 if they want it.
3. **Second reading**: `python3 SKILL/scripts/check_points.py <folder> <day file>`. Every rank it does not confirm is looked at again
   on the screenshot. The special rows and the own row always end there: check them by eye.
4. **Names**: with the **Player Names** list (`kingshot-player-names` skill), follow it. Otherwise `config/names.json`. In these
   events many people take a themed name for a few days. Unknown names: keep the in-game name and ask **once, at the end**. Exact
   matches only; never merge look-alikes. If a name **changes owner** during the event, write it in the `"names"` of that day only.
   - Good test: whoever is in the daily ranking every day must have the sum of the days equal to the Total. If a renamed player
     fits another one's points exactly, propose it.
5. **PDF**: write `job.json` (format: header of the script) and run `python3 SKILL/scripts/ranking_pdf.py job.json`.
   `"ranks": [1…100, 200]`, `"band": {"rows": [778, 870]}`. Look at the whole page: order, joins, end.
   Name: `<prefix>_Day_<N>_<Weekday>_<Month>_<DD> (<Stage>).pdf`.
6. **Rule**: with a rule, write `threshold`, `rule_counts` and `rule_reason` of the day. If the whole Top 100 is over the limit, or
   even rank 200, tell the user and ask whether that day really counts: kingdoms often leave such days out.
7. **Excel**:
   ```
   python3 SKILL/scripts/build_excel.py --event kit/events/<event> --config kit/config/alliance.json --names kit/config/names.json --out "<prefix>_Day_<N>_<Weekday>_<Month>_<DD>.xlsx"
   python3 SKILL/scripts/recalc.py "<that file>"
   ```
   `recalc.py` must print `errors: none` and `fonts: {'Calibri'}`; without it phone previews show empty cells. Every row of the
   **Data Check** sheet must say OK. `--names`: with the Player Names list, make the file first (only for the script):
   `python3 <player-names skill>/scripts/players.py map players.csv /tmp/names.json`. Add `--no-names-sheet` according to
   `"names_sheet"` in `config/alliance.json` (`"auto"`: leave the sheet out when the Player Names list is used).
8. **Save** the day file, and any new name, to the kit.

## End of the event

- The last day, as always, and **Leaderboard → Total** (Top 100 + 200 / 500) once it says that the rewards were tallied.
- Total: `detect_cards.py <folder> --screen total`, `history/total.json` (`{"rows": […], "notes": […]}`), `check_points.py`. Its page has
  no band on screen: `python3 SKILL/scripts/title_band.py <a Stage screenshot> band_total.png --from <a Total screenshot>`, and in the job
  `"band": {"image": "band_total.png"}`, `"ranks": [1…100, 200, 500]`. Name: `<prefix>_Final_Results (Total Ranking).pdf`.
- Side rankings: `--screen side` (`--max 500` if it is that long), `history/side_<id>.json`, and their entry in `event.json` →
  `side_rankings`. In the job: `"colhdr_rows": [655, 735]` for the column titles and `"page_size": 100` for long ones; band with
  `title_band.py … --text "Personal Ranking"`.
- The same `build_excel.py` gives the final report: `<prefix>_Final_Report.xlsx`.

## Rules
- Nobody's row stands out: the user's own green row gets the colours of the others in the PDF (`"keep_own_green"` leaves it).
- Points that are the same for two players keep the order of the game.
- The Excel is always rebuilt from its files: to fix a day, correct its file and build again.

## Other phones

The scripts measure on 1170 × 2532. **Never refuse a report because of the phone**: tell the user it may need a small adjustment,
and try. When the screenshots have another size, before any other script:
```
python3 SKILL/scripts/fit_screen.py fit *.png
```
- It scales them, recognises each screen (stage, total) and moves it to its place. Use the files of `fit/` from then on.
- **It only knows the colours of one event (Governor of the Winter 2026), so in any other event it says "NOT SURE".** Then line it
  up by hand once: `--at SEEN:REFERENCE` (a line seen at row SEEN of the scaled image must go to row REFERENCE). Rows of
  reference: the top edge of the cream panel, just under the tabs and measured in the centre of the screen, is at 382 in both tabs. The same number is good for every
  screenshot of that phone: save it in `kit.json` → `"phones": {"1080x2400": "SEEN:REFERENCE"}` and use it next time.
- Look at `fit/check.png` (ruler every 100 rows), and at the pages with more care than usual the first time.
- If a zone still does not fit, change that number in your working copy, for this phone only, and tell the user. If it cannot be
  solved, suggest an issue in the repository with the phone model and a screenshot with the names covered.

## Final message
Short: the podium, the alliance's players in the Top 100 and their share, who is over the limit if the day counts, and only what
needs the user (names to confirm, missing screens).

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

1. **Config**: if the user already has another kit of this repository, copy its `config/alliance.json`. Otherwise ask for alliance
   tag, name, kingdom, the Player name of whoever makes the reports (optional) and the language (fields:
   `config/alliance.example.json` in the repository).
2. **Names**: recommend the **Player Names** add-on if they run more than one event; otherwise start an empty
   `config/names.json` (`{"players": {}, "farm_players": [], "lookalikes": []}`).
3. **Rule**: does their kingdom limit the points of these events? Save the usual multiplier in `kit.json` (example:
   `kits/special-events/kit.example.json`), or `null`. Ask again in every event.
4. **Event**: if one is running, do "New event" and the days they already have. If not, stop here: the rest is done when the next
   one starts. Tell them to keep the Stage screenshots of every day: old stages can still be opened while the event is in the game.
5. **Save everything** (run "Saving the kit" and publish every file it prints) in a NEW artifact called "Special Events Kit [TAG]" with the alliance tag (or, if artifacts are not
   available, tell the user which files to keep and upload next time).
