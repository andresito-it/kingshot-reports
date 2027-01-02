# Changelog

What was added or changed, newest first. Dates are YYYY-MM-DD.
To get notified of new events, click **Watch → All Activity** at the top of the repository page.

## 2027-01-02

- **New: [Exalted Award](kits/exalted-award/)**, the awards the King gives after a castle battle
  ([`dist/kingshot-exalted-award-report.zip`](dist/kingshot-exalted-award-report.zip)). One Honor Roll PDF per reign, made from the
  "List of Grants" screenshots, and a cumulative Excel with every reign, player and alliance.
  - It puts the screenshots in order by itself, leaves out the repeats and **warns when two of them do not overlap**, because a grant
    could be missing there.
  - Checked against a real reign: the same page and the same figures. Comes from a workflow that has produced 3 reigns.
  - Other phones: tested with simulated sizes, like the other events.
  - The script that writes the page of the kits now knows this event too. The other skills do not need to be installed again.
- **Bear Hunt**, after a real day with a game message on top of a row (install the skill again:
  [`dist/kingshot-bear-hunt-report.zip`](dist/kingshot-bear-hunt-report.zip)):
  - **"Troops have returned to the city." over a name.** Rows covered by a message could be rebuilt only if the name was clear of it.
    Now the grey band is taken off the name too, and the top of the letters comes from the same letters in other rows.
  - **Shining avatar frame in the top 3.** When your own green row was 1st, 2nd or 3rd, a greenish halo stayed around the avatar.
    It is now drawn on the gold, silver or bronze card without it.
  - Also fixed: in rebuilt rows, letters such as "y" or "g" lost their lower end and tall frames lost their top, and a message
    over rank 4 moved the whole page by one row.
  - Both cases need a screenshot of the mail where the top 10 can be seen; Claude now asks for it.
  - Real-use figures updated: 74 days, 196 bear PDFs and 74 Excels.

## 2027-01-01

- **Sanctuary & Fortress**, after a real day with six buildings (install the skill again:
  [`dist/kingshot-sanc-fort-report.zip`](dist/kingshot-sanc-fort-report.zip)):
  - **Only a maximum of troops.** New optional rule `max_troops`, for alliances that ask joiners not to go over a number but do not
    ask for a full march: whoever sends more is flagged, whoever sends less is not. Before, they were marked "Low troops".
    Kits that already have a rule work exactly as before.
  - **The "..." button** that the game draws on the garrison cards is removed from the image (`garrison_button.py`).
  - **Contribution Ranking:** when your own row was one of the last, a thin green line could stay under it, or a bit of a neighbour's
    shining frame beside it. Fixed, together with a faint white line at the end of the list.
  - Real-use figures updated: 11 days, 52 building PDFs and 11 Excels.

## 2026-12-31

- **Bear Hunt tested from zero:** a second, small alliance did the first-time setup and two real event days with the
  published skill, with no manual fixes. Real-use figures updated: 73 days, 193 bear reports and 6 Mega Bears.
- **Requirements made clearer:** a free Claude account can work too if you can wait for the usage limit to reset;
  a paid plan is more comfortable for several events.

## 2026-12-30

- **A set format for every kit.** All the events now share one model for the page of the kit, and the next events will use it too:
  steps, the message to copy, covers, rules, your settings, the Excel sheet by sheet, common problems, a check before sharing,
  saved reports and every file. It is written in your language (English and Spanish built in, any other one translated by
  Claude) and updated after every report.
  - New in Strongest Governor, Sanctuary & Fortress, Swordland, Tri-Alliance, Alliance Mobilization, Special Events and Player
    Names. Bear Hunt and Tech Contribution already have it.
  - Install the skill of your events again to get it. Your kit is kept: its page changes with the next report.
- **Bear Hunt**, improvements after a first-time setup with a second, small alliance (install the skill again:
  [`dist/kingshot-bear-hunt-report.zip`](dist/kingshot-bear-hunt-report.zip)):
  - The kit now opens as a complete page: steps of a day, the message to copy, covers, templates,
    rules, guests, tiers, the Excel sheet by sheet, common problems, days saved and every file. It is written in your language
    (English and Spanish built in, any other one translated during setup) and updated after every bear.
  - The empty page of each trap is made with one command, `make_template.py`, instead of being assembled by hand.
  - The covers are optional: without one, the PDF gets a plain cover with your alliance, the bear and the date.
  - Alliances with a single bear, and file names that follow your own Capped / FFA.
  - If the trap number in the mail is not the bear you named, Claude asks before making the report.

## 2026-12-29

- **New event: [Special Events](kits/special-events/)**, the seasonal events with one stage per day and a ranking of the kingdom
  (Halloween Party, Patron of Plenty, Governor of the Winter…). One PDF per day with the Top 100 and the special positions, a PDF with the
  Total, and one Excel that grows every day and ends as the final report.
  - The colours of each event are measured on your screenshots, so the same skill serves for the next ones.
  - The points are read twice, and the sum of the days is compared with the Total of the game.
  - Optional: a point limit of the kingdom, side rankings with prizes, rewards, missions and covers.
  - **Fixes can take longer in this one.** Special events appear when the game decides: if you find an error, its fix may come later than usual,
    or have to wait for the next event to be checked. Open an issue anyway, it helps.
  - Checked against the last real event only, and on one phone (1170 × 2532); see "Which phones work?" on its page.
  - Skill ready to install: [`dist/kingshot-special-event-report.zip`](dist/kingshot-special-event-report.zip).

## 2026-12-28

- **Rewards, clearer in the events that have them.** Their pages have a new "Rewards" section: what the Excel shows, how to change
  it and what is optional. Install the skills of Swordland, Sanctuary & Fortress and Bear Hunt again.
  - **Swordland**: new optional Rewards sheet, with the values seen in the game for Showdown and for the Summit League.
  - **Sanctuary & Fortress**: the rewards and coordinates are now in a file you can correct (`data/rewards.json`), not inside the
    script, and the sheet can be left out.
  - **Bear Hunt**: the Tier Rewards sheet can be left out.
- **Swordland**: the final report of a Summit League season is planned for a later version.
- **Any phone, not only iPhone.** Tri-Alliance, Alliance Mobilization, Sanctuary & Fortress and Swordland used to stop with
  screenshots of any size but 1170 × 2532. A new script, `fit_screen.py`, scales them, recognises which screen each one is
  and moves it to its place. Tested with simulated sizes of other phones, not yet with a real one: Claude helps when it is
  not sure. Install those four skills again.
  - Every event's page has a new "Which phones work?" section.
- **New event: [Swordland](kits/swordland/)**, Showdown and Summit League. A Power Ranking of the alliance before the
  battle, one PDF per legion (cover, result and MVP, mail, who signed up) and one Excel per battle day.
  - Sign-ups and powers are checked against the game: the number of Join and Substitute, and the power of the legion.
  - The Excel shows who signed up and did not score, compares every player with the previous battle and every power with
    the last ranking, and keeps one participation history for both events. It is built from one JSON file per battle.
  - Your personal rewards are cut from the mail, and no game art is included: shields and banners come from your own
    screenshots.
  - Measured on one phone (1170 × 2532); see "Which phones work?" on its page.
  - Skill ready to install: [`dist/kingshot-swordland-report.zip`](dist/kingshot-swordland-report.zip).
- **Swordland**, Summit League cover checked with a real event screen (install the skill again:
  [`dist/kingshot-swordland-report.zip`](dist/kingshot-swordland-report.zip)). The tip of the shield covered the name of the
  round: a plate of your template can now stay in front of it (`front` in `kit.json`). The glow of the panel beside the
  banners is removed.
- **Tech Contribution**, fixes from a real weekly report (install the skill again:
  [`dist/kingshot-tech-contribution-report.zip`](dist/kingshot-tech-contribution-report.zip)):
  - An arrow of the mail viewer covered the edge of the "No. 11-25" band in every screenshot and left it deformed. The
    band is now repaired by itself, with the sides of the "No. 4-10" band.
  - An avatar frame covered the same way can be repaired with the new optional `patches` in `week.json`, and `crop` can
    be set for a single week.
- **Tech Contribution**, improvements after a first-time setup with a second, small alliance:
  - The kit now opens as a complete page: weekly steps, the message to copy, cover and page previews, the Excel sheet by
    sheet, rules, saved weeks and every file. It is written in your language (English and Spanish built in, any other one
    translated during setup) and updated every week.
  - The cover is optional: without one, the PDF gets a plain cover with your alliance and the dates.
  - Small alliances: the Excel says how many players the mail lists, and "#25 Cut-off" is now "Last Place Points".
  - Points that are not multiples of 120 can be real. They are read twice, not rejected.
  - The texts now say "up to 25 players": the mail of some alliances lists fewer.
- Real-use figures updated: Tech Contribution, 19 weekly reports.

## 2026-12-27

- **New event: [Alliance Mobilization](kits/alliance-mobilization/)**. One PDF per edition (cover, results screen and both
  rankings as one long page) and one cumulative Excel.
  - The screenshots are joined by the rank they show, so no player is repeated or lost, and your own green card is
    recoloured like the others.
  - The players are added up and compared with the alliance total. When someone left with points, the Excel says so.
  - The minimum is optional and can change every edition. Three reasons for not taking part, and farm accounts with
    points never appear as below the minimum.
  - The Excel is built from one JSON file per edition, so it grows by itself, and it can be a draft while the member list
    is missing.
  - Measured on one phone (1170 × 2532); see "Which phones work?" on its page.
  - Skill ready to install: [`dist/kingshot-alliance-mobilization-report.zip`](dist/kingshot-alliance-mobilization-report.zip).
- **Bear Hunt and Tech Contribution**, fix: `recalc.py` took a player whose name starts with "Er" for a formula error and
  stopped a correct Excel. Now it only looks for real errors. Skills to install again:
  [`dist/kingshot-bear-hunt-report.zip`](dist/kingshot-bear-hunt-report.zip) and
  [`dist/kingshot-tech-contribution-report.zip`](dist/kingshot-tech-contribution-report.zip).
- **Bear Hunt**, fixes from a real report day (install the skill again:
  [`dist/kingshot-bear-hunt-report.zip`](dist/kingshot-bear-hunt-report.zip)):
  - A game message ("Troops have returned to the city.") covered a player in the only screenshot. The row can now be
    rebuilt from the mail and the other rows with the new `covered_row.py`.
  - A row cut at the top in every screenshot can be completed (`fix_top`), and the last player of the ranking is no longer
    left with a cut card or a piece of the bottom bar.
  - Your own green row now gets exactly the same colours as the others on every screenshot size, with no leftovers of the
    neighbour's avatar frame. Avatars with a glow no longer keep a greenish halo (`covered_row.py`).
- Real-use figures updated: Bear Hunt, 71 days and 187 bear reports.

## 2026-12-26

- **New event: [Tri-Alliance Clash](kits/tri-alliance/)**. A combatants page per legion before the battle, one PDF per
  legion (cover, full result, mail, combatants) and one Excel per battle day. Works with one legion or two.
  - Combatants and substitutes are shown in two blocks, and the count is checked against the one of the game.
  - The Merit rankings are joined by rank number, so no player is repeated or lost.
  - The Excel shows who signed up and did not show, compares every player with the previous battle and keeps the
    participation history. It is built from one JSON file per battle, never from an old Excel.
  - Measured on one phone (1170 × 2532); see "Which phones work?" on its page.
  - Skill ready to install: [`dist/kingshot-tri-alliance-report.zip`](dist/kingshot-tri-alliance-report.zip).
- Real-use figures updated: Bear Hunt, 186 bear reports.

## 2026-12-25

- **New event: [Sanctuary & Fortress](kits/sanc-fort/)**, version 1. One PDF per captured building (garrison and
  rally side by side, plus the Contribution Ranking) and one Excel per day with every building.
  - Works from a **screen recording** or from **screenshots**; removes the iPhone floating button, the
    countdowns and the captain's "−" buttons.
  - Troops are checked against the totals of the game before the Excel is written.
  - Join rules (first heroes, formation, full march) are optional and set by each alliance.
  - Known limits: measured on one phone (1170 × 2532), and a recording with two passes may need still frames.
  - Coming later: rebuilding a building that nobody captured on screen from its battle report.
- Real-use figures updated: Bear Hunt, 184 bear reports in 70 event days.
- Shorter main page: the details of each event (real-use figures, screen sizes, setup phrase) are now only on its own page.

## 2026-12-22
**Bear Hunt Excel**
- In a real report, one person had two rows in the history because earlier events were saved under an old
  name. `build_excel.py` has a new option, `--names`, that shows every old label under today's Player while
  building, so attendance and totals stay together. It prints what it changed and never touches your
  history files; if both names have damage in the same bear it stops, because they are two accounts.
- The skill now passes `--names` every time, with `config/names.json` or with the shared
  [Player Names](kits/player-names/) list. Skill to install again:
  [`dist/kingshot-bear-hunt-report.zip`](dist/kingshot-bear-hunt-report.zip).
- Real-use figures updated: 181 bear PDFs over 69 event days as of December 22, 2026.

## 2026-12-21
**New event: [Strongest Governor](kits/strongest-governor/)**
- **Every day**: a PDF with your cover (date, kingdoms and their kings, the day's title ribbon) and the
  stage's Kingdom Personal Ranking as one long, clean page (Top 100 + extra positions). Your own green row
  is recoloured like the others.
- **End of the event**: the Total Results PDF, the Cross-Kingdom PDF (kingdom ranking + personal ranking)
  and a weekly Excel: Summary, one sheet per day, Final Results, Cross-Kingdom Personal, player / alliance
  trackers, week rewards and notes.
- **Points per action, daily targets and rewards are always asked** to you (the game's Tips, targets and
  Rewards screens): they change with the age of the server, so nothing is fixed in the skill.
- **Optional point cap**: some kingdoms agree to cap the points (threshold × 3, × 4…) to save items for
  the KVK preparation. With a cap, everyone over it is flagged; without one, the cap columns are left out.
- The cover is a template you make once, in steps (empty base, then each fixed part); the script writes
  what changes every day. The method and prompts are in the kit's [covers guide](kits/strongest-governor/covers/README.md).
- Lesson from real use: the Excel must go through `recalc.py` before delivering, or phone previews show
  an empty Summary.
- Comes from 3 real events since October 2026 (21 daily PDFs, 6 final PDFs, 3 Excels, as of December 21,
  2026). The published scripts reproduce the latest real event (same daily page, same Excel figures).
- **A kingdom report, not an alliance one** (pointed out right after publishing): the cap is checked for
  every alliance of the kingdom, which is what alliance leaders and a NAP chat need. New **Over the Cap**
  sheet (by alliance, by player with days over, and day by day), and the daily message now gives two
  lists to paste: the whole kingdom grouped by alliance, and your own alliance.
- Shared settings: `config/alliance.example.json` gets an optional `sister_alliance`.

**Examples readable on a phone**
- The GitHub app shows Excel files as unreadable text. Each kit's README now shows **pictures of the
  example Excel** (Bear Hunt, Mega Bear, Tech Contribution, Strongest Governor) and a direct link that
  downloads the file in the phone's browser.
- Skill ready to install: [`dist/kingshot-strongest-governor-report.zip`](dist/kingshot-strongest-governor-report.zip).

**New event: [Tech Contribution](kits/tech-contribution/)**
- Weekly report of the **Alliance Tech Contribution mail** (the Top 25 the game sends every Monday):
  a PDF with your cover and the whole Top 25 as one stitched page, and a cumulative Excel with the latest
  ranking, Hall of Fame, streaks, charts, a summary of every week and the history of ranks and points.
- One command per week (`run_week.py`): it checks the data (points from high to low, multiples of 120,
  nobody twice), saves the week in your history and builds both files. A week that is not comparable can
  be marked as **not counted**: it gets its own sheet and stays out of the statistics.
- Works with the shared [Player Names](kits/player-names/) list or with `config/names.json`; the Names
  sheet is optional, as in Bear Hunt.
- Comes from 18 real weekly reports since August 2026 (as of December 21, 2026). The published scripts
  reproduce the latest real week exactly: same stitched page, same figures.
- Skill ready to install: [`dist/kingshot-tech-contribution-report.zip`](dist/kingshot-tech-contribution-report.zip).

**Bear Hunt PDF**
- `bear_pdf.py` stopped right at the end, when saving the preview images, if the `workdir` folder named
  in the json did not exist yet (seen on a real Bear 1). It now creates the folder by itself.
- Real-use figures updated: 178 bear PDFs over 68 event days as of December 20, 2026.

## 2026-12-20
**Excel**
- Mega Bear Hall of Fame: **new Notes sheet** with the notes of every event, newest first. The first
  sheet only keeps the notes of the latest event, so it no longer grows into a long list.
- **The Names sheet is now optional** in the Bear Hunt and Mega Bear Excels (`"names_sheet"` in
  `config/alliance.json`: `"auto"`, `true` or `false`). By default it stays when your names live in
  `config/names.json` and is left out when you use the shared [Player Names](kits/player-names/) list,
  where it would only be a copy. Nothing changes if you do not use Player Names.

**PDF**
- **More screenshot sizes**: ranking 1182 × 2576 and 750 × 1334, mail 1320 × 2868. The mail and the
  ranking can come from different phones.
- **Own row in green, rank 4 or lower** (any size but 1170 × 2532): rebuilt on a neighbouring normal row,
  with cleaner text and avatar edges.
- **Own row in green with a medal** (rank 1 to 3): drawn on an empty gold / silver / bronze card made
  from a real row, with its real gradient and medal (`bear_pdf.py --medal-card`, once per medal). Before,
  it came out flat, with a hard edge next to the medal.
- **Last row of a screenshot**: the part hidden under the bottom bar is repaired up to 36 px (it was a
  fixed 16 px, and some phones hide more, which left a cut bottom edge).
- The 4th value of a screenshot (`first complete row`) can also be higher than the first rank taken.

**New case**
- **A player who left before the screenshots**: they are in the mail's top 10 but no longer in the
  Damage Ranking, so the rows below show a rank too low. The mail gives the ranks and damage, and the
  missing row is rebuilt from the mail with the new `rebuild_rows.py` helpers. It is a manual, step by
  step procedure, tested on two real bears:
  [`references/missing_from_ranking.md`](skills/kingshot-bear-hunt-report/references/missing_from_ranking.md).

**Kit name**
- The kit artifact is now called **"Bear Hunt Kit [TAG]"**, with your alliance tag (e.g. "Bear Hunt Kit
  [ABC]"), so one account can keep a kit per alliance and the skill never touches another artifact that
  happens to be called "Bear Hunt Kit". A kit made before today keeps working under its old name.

**Examples and docs**
- Mega Bear example Excel rebuilt (Notes sheet, example notes added to two events).
- The READMEs now say how much real use the kit has had: 176 bear reports and 5 Mega Bears (67 event
  days since August 2026) as of December 20, 2026.

## 2026-12-11
- Bear Hunt: **guests from other alliances** (players who join your bear for a day because they could
  not do their own). Mark them with `"guest:<tag>"` in the day file (or list them in
  `config/alliance.json` → `guests`). The Excel keeps their real name, shades their row lavender with
  "GUEST · TAG" (Bear 3: alliance "TAG (guest)"), adds a legend under the table and the notes in
  Data Check and Notes & Incidents by itself, and leaves them out of Attendance, Absent & New and the
  main / farm split.
- Bear Hunt PDF: **safety checks**. It stops if a rank is missing or repeated across the screenshots,
  and warns if the rank number read in a row does not match its place (catches a wrong 4th value in
  `shots`). The OCR check is optional (`pytesseract`).
- Bear Hunt PDF: the screenshot taker's green row on 1179 × 2556 screenshots no longer leaves light
  streaks in the rank box.
- Bear Hunt: page templates should have **empty rows** (no old names, damage or rank numbers), so a
  missing row can never show an old player. Templates README and first-time setup updated; clearer
  explanation of the optional 4th value of each screenshot.

## 2026-12-04
- **New: [Player Names](kits/player-names/)** (support add-on, not an event). One shared list of who is
  who for every report: one fixed name per person, every other name they have used, farms and second
  accounts, Game ID. Templates in CSV and Excel. Recommended if you use more than one event.
- Player Names: optional lookup of unknown names on MightPulse with Claude in Chrome, with a step-by-step
  setup that also works from your phone while you are away from the computer.
- Bear Hunt: uses the Player Names list when you have it (and renames old labels in its history so one
  person is always one row); without it, nothing changes (`config/names.json`).
- This changelog and a "last update" badge on the main page.

## 2026-12-02
- Bear Hunt: **Mega Bear** (server-wide free-for-all bear): PDF and Hall of Fame Excel.
- Bear Hunt: Android screenshots (1080 × 2340) and recolouring of the screenshot taker's own row,
  including ranks 1–3.
- Credits in the generated files, Buy Me a Coffee link.
- Watermarked example PDF and cover.
- **First release: Bear Hunt report** (Trap 1, 2 and 3): skill, kit documentation, config and examples.
