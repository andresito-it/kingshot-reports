---
name: kingshot-swordland-report
description: Use when the user sends Kingshot Swordland screenshots, Showdown or Summit League (Legion Combatants lists, battle result, MVP, battle mail), and wants the sign-up page, the Power Ranking, the PDF of each legion or the battle Excel, or asks to set up the Swordland kit for the first time.
---

# Kingshot · Swordland report (Showdown and Summit League)

Two alliances fight for the Swordshrine. An alliance can take part with **Legion 1**, **Legion 2** or both; each legion
is a separate battle, with its own rival and at its own time. Deliver:

1. **Before the battle**: a **Power Ranking** PDF of the whole alliance, and the sign-up page of each legion (kept for
   the PDF of the battle; deliver it alone only if the user asks).
2. **After each battle, a PDF per legion**: cover, result sheet with the MVP, the battle mail and the sign-up page.
3. **When every legion has played, one Excel**: result, categories, MVPs, every player, who signed up and did not
   score, comparison with the previous battle, participation history and the Power Ranking compared with the last one.

Talk to the user in the `reply_language` of `config/alliance.json`. Reports are always in English.
Keep messages short. Deliver files loose (never zipped).

**Showdown or Summit League?** Same screens, scripts and Excel. In the Summit League there are also a season and a round
(cover and Excel), 30 + 20 places instead of 30 + 10, another cover template, and 0 points is not always an absence
(more people sign up than fit on the field). Both share one history.

## Two places

**This skill** (same for everyone) — `SKILL` below means the folder of this SKILL.md:
```
SKILL/scripts/  combatants.py (cards, sign-up page, Power Ranking), cover.py, result_page.py, mail_page.py,
                make_pdf.py, build_excel.py, recalc.py, fit_screen.py (other phones)
SKILL/data/battle.example.json   a battle with invented players: every field the Excel reads
SKILL/data/rewards_showdown.example.json, rewards_summit.example.json   values for the optional Rewards sheet
SKILL/data/screens.npz           colours of the fixed parts of each screen, for fit_screen.py
SKILL/scripts/kit_page.py, SKILL/data/kit_page.json, SKILL/data/kit_page.html   the page of the user's kit
```

**The user's kit** (their alliance only): a Claude artifact called **"Swordland Kit [TAG]"**, with the alliance tag in
the name (e.g. "Swordland Kit [ABC]"); if there is none, files the user uploads. To find it, list the user's artifacts
whose title starts with "Swordland Kit [": one → use it; several → ask which alliance. **Never read or write an
artifact that has no `config/alliance.json`**, whatever its name: it is not a kit made by this skill. Download it to
`/home/claude/kit/`, keeping the folders (drop any `.txt` added to file names):
```
config/alliance.json            alliance tag, name, kingdom, own player, language
config/names.json               in-game name -> Player (only without Player Names)
kit.json                        cover templates and where each text goes
covers/                         cover_showdown.png, cover_summit.png, optional shield pictures
data/rewards_showdown.json, data/rewards_summit.json   optional: adds a Rewards sheet
history/battle_YYYY-MM-DD.json  one file per battle day: source of truth for the Excel
index.html, assets/, scripts/   the page of the kit, written by kit_page.py (scripts/ = copies to read, never run them)
config/page_texts.json          optional: texts of the page in a language other than English or Spanish
```
**Never rebuild what is in the kit.** If no kit is found → **First-time setup** at the end.

## Step 1 — Combatants (before the battle)

The user sends the screenshots of **Combatants** of each legion, top to bottom, with every rank open. One complete list
(every member, whatever the status) is enough for the Power Ranking; the other legion only needs who signed up.
Write `event.json` (format: header of `combatants.py`), then:
```
python3 SKILL/scripts/combatants.py cards event.json
```
- Open `work/cards_L<N>.png`: every card with its number, rank and status. **Read every name and power by eye** and
  write them in `"cards"`, in that order. The text beside each card is only a first reading.
- The console says Join / Substitute found and the numbers of the game: they must match before going on. One short: a
  screenshot is missing, or that person is only in the other legion's list (`from_other`).
- If the first rank header is not R5, the cards above it are saved one rank up. Check it.
- `visitors`: farms and guests that should not count. Ask the first time, then keep the list of the last battle.
```
python3 SKILL/scripts/combatants.py pages event.json out
python3 SKILL/scripts/combatants.py save  event.json kit/history/battle_<date>.json
```
- It adds up the 20 strongest who signed up and compares them with the power of the legion on the screen. If they
  differ, a power was read wrong.
- Look at `work/L<N>_preview.png` and at the Power Ranking. Two blocks, "Combatants: n/30" and "Substitutes: n/10",
  each R5 → R1 and by power; every rank header counts only the cards of its block.
- `ranking_date` is the day of the screenshots, not the day of the battle: it names the Power Ranking.
- **Keep `event.json` and `L<N>_page.png` in the kit** until the battle: the list closes before it.

## Step 2 — Images of the battle (per legion)

Make a numbered contact sheet of the screenshots first: they rarely arrive in order. Then write `screens<N>.json`:
```
{"splash": "first.png", "result": "vs.png", "mvp": "mvp.png", "mail": ["m1.png", "m2.png", ...]}
python3 SKILL/scripts/result_page.py screens1.json L1_p2.png
python3 SKILL/scripts/mail_page.py screens1.json L1_p3.png
```
Check, always:
- Result sheet: n/30 under both names, the five rows whole, the hero of the MVP not cut.
- Mail: open `L1_p3_cut.png`: no Rewards block (those are personal), no "Expires in". Any line with "CHECK THIS JOIN"
  must be looked at: no player missing or repeated.
- A finger mark, a coin or a notice over a number: ask for that screenshot again.

## Step 3 — Cover and PDF

`cover.json` (format: header of `cover.py`): names copied character by character, squad powers, tier, and `screen` = the
main screen of the event for that legion, after the battle. The date is the one **the game** shows.
```
python3 SKILL/scripts/cover.py kit/kit.json cover1.json L1_cover.png
python3 SKILL/scripts/make_pdf.py "Swordland_Showdown_Legion1_<Month>_<D>_<YYYY>.pdf" L1_cover.png L1_p2.png L1_p3.png L1_page.png
```
Summit League: `Swordland_Summit_League_<Round>_Legion1_<Month>_<D>_<YYYY>.pdf`.
Look at the cover: the shield is the one of this tier, banners clean, whole names, nothing over an edge.

## Step 4 — `battle_YYYY-MM-DD.json`

The file made by `save` already has the sign-ups and the Power Ranking. Add the rest of each legion (format: header of
`build_excel.py`, example: `SKILL/data/battle.example.json`):
- `ranking`: every player of the mail in order, also the ones with 0. A first reading to compare with yours:
  `python3 SKILL/scripts/mail_page.py --read L1_p3.png draft.json`. Every name and number is read by eye.
- `ours` / `theirs`, `points`, `members`, `mvps`, `sieges`, `mvp`: from the result sheet and the mail.
- `notes`: comments of the Power Ranking (who came back, why somebody left). Only what the user says.
- **Names**: with the **Player Names** list (`kingshot-player-names` skill), follow it. Otherwise `config/names.json`.
  Unknown names: keep the in-game name and ask **once, at the end**. Exact matches only; never merge look-alikes. People
  change name between the sign-up and the battle: when the script lists somebody only in the sign-up list and somebody
  only in the mail, compare the avatar, propose it and wait for a yes.

## Step 5 — Excel (when every legion of the day has played)
```
python3 SKILL/scripts/build_excel.py kit/history/battle_<date>.json "Swordland_Showdown_Battle_Report_<Month>_<D>_<YYYY>.xlsx" \
        --config kit/config/alliance.json --names kit/config/names.json
python3 SKILL/scripts/recalc.py --font Arial "Swordland_Showdown_Battle_Report_<Month>_<D>_<YYYY>.xlsx"
```
- **Always run `recalc.py` with `--font Arial` and deliver that file**: it must print `errors: none`. Without it phone
  previews show empty cells.
- `--names`: with the Player Names list, make the file first (only for the script):
  `python3 <player-names skill>/scripts/players.py map players.csv /tmp/names.json`.
- Add `--no-names-sheet` according to `"names_sheet"` in `config/alliance.json` (`"auto"`: leave the sheet out when the
  Player Names list is used).
- **Rewards sheet (optional)**: if the kit has `data/rewards_showdown.json` (or `data/rewards_summit.json`, by the event of the
  battle), add `--rewards kit/data/rewards_<event>.json`. No file, no sheet: do not ask about it every time.
- Earlier `battle_*.json` files of the folder are the history. If the user has old Excels, a past battle can be just
  `{"date": ..., "legions": {"1": {"scores": {"Player": points}}}}`.
- The script stops when the categories do not add up to the total, the ranking is out of order, a player is twice or an
  MVP is not in the ranking. Look at the screenshot again: **never change a number to make it fit.**
- Render it to PDF with LibreOffice and look at the Overview, one Battle and one Players sheet.

## Not included yet
The final report of a Summit League season (qualifier, championship, leaderboard) is planned for a later version. If the user
asks, say so; the weekly reports do not need it.

## Rules
- The user's own account is one more player: never highlighted.
- KO Rewards and the Swordshrine time are not part of Total Points: the game shows them apart.
- If a legion did not play, make the report with the other one.
- Screenshots of another size: see "Other phones".

## Other phones

The scripts measure on 1170 × 2532 (rows and columns below). **Never refuse a report because of the phone**: tell the
user it may need a small adjustment, and try. When the screenshots have another size, before any other script:
```
python3 SKILL/scripts/fit_screen.py fit *.png
```
- It scales them, recognises each screen (combatants, splash, result, mvp, mail, showdown_main, summit_main) and moves it
  to its place. Use the files of `fit/` from then on.
- "NOT SURE": look at that one. Try `--screen <name>`, or line it up by hand with `--at SEEN:REFERENCE`: the list of the
  mail goes from row 245 (under the top bar) to 2299 (over the Delete button); the list of combatants from 850 to 2090.
- Save what you measure by hand in `kit.json` → `"phones": {"1080x2400": {"mail": "SEEN:REFERENCE"}}` and use it next time.
- Look at `fit/check.png` (ruler every 100 rows), and at the pages with more care than usual the first time.
- Longer phones show a few more rows of a list than the scripts read: if a card is missing, ask for more overlap.
- If a zone still does not fit, change that number in your working copy of the script, for this phone only, and tell the
  user what you did. If it cannot be solved, suggest an issue in the repository with the phone model and a screenshot
  with the names covered.

## Final message
Short: result of each legion, the MVP, who signed up and did not score, big changes of the Power Ranking, and only what
needs the user (names to confirm, missing screenshots). Save the battle file and new names to the kit.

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
3. **Cover**: one template for the event they play now, Showdown or Summit League (`kits/swordland/covers/README.md` of
   the repository has the prompts). Measure where the texts go, write `kit.json` (example:
   `kits/swordland/kit.example.json`), run `cover.py` and show it until the user likes it. No game logos.
4. **Previous battles** (optional): from an old Excel or PDF, write `battle_*.json` files, even with only the points.
5. **Rewards** (optional, ask once): copy the example of the event they play from `SKILL/data/` to the kit without `.example` and
   correct it with their own Rules > Rewards screens. If the account has a bonus on Relic Coins, write the amount without it.
   They can also add it any later day.
6. **First battle**: do it slowly and check every page on their screenshots.
7. **Save everything** (run "Saving the kit" and publish every file it prints) in a NEW artifact called "Swordland Kit [TAG]" with the alliance tag (or, if artifacts are not
   available, tell the user which files to keep and upload next time).
