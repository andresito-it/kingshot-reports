---
name: kingshot-player-names
description: Use when a Kingshot report needs to know who is who (in-game names, theme names, renames, farms, alts), to set up or update the shared Player Names list, or to look up unknown names (optionally on MightPulse with Claude in Chrome). Every kingshot-* report skill reads this list when it exists.
---

# Kingshot · Player Names

In Kingshot people change their names all the time: event themes, jokes, new roles, farms named
after the main account. This skill keeps **one list of who is who**, shared by every report, so each
person always shows up under the same name and their history never splits in two.

Talk to the user in the `reply_language` of `config/alliance.json` (default: the user's language).

## The list

A table with these columns (CSV, the same columns in an Excel file, or a Claude Sheet):

| Column | Meaning |
|---|---|
| **Player** | The stable name of the person. Every report shows this name. Never empty. |
| Other in-game names | Every other name this person has used, separated by `, ` (themes, old names, typos the game showed). |
| Alliance | Current tag, exactly as in the game (tags are case-sensitive: `ONE` ≠ `One`). |
| Kingdom | Kingdom number. |
| Account | `Main`, `Farm` or `Alt` (a second account of the same person, counted as its own player). |
| Last seen | Date of the last report the player appeared in. |
| Seen in | Reports the player appeared in (`Bear Hunt, KVK…`). |
| Notes | Anything that avoids mistakes: "farm of X", "not Y (different player)", "left the game". |
| Game ID | The in-game ID. The safest proof that two names are the same person. |

**Where it lives** (ask the user the first time, then always the same place):
1. A Claude artifact called **"Player Names"** holding `players.csv` (default; works on every account), or
2. a **Claude Sheet** called "Player Names" with the same columns, if the user prefers to edit it like a spreadsheet, or
3. a `players.csv` / `players.xlsx` the user uploads each time (no artifacts).

Download it to `/home/claude/players/players.csv` (from a Sheet: read the cells and write the CSV).
`SKILL` below means the folder of this SKILL.md.

## Rules (every report)

1. **Read the list first**, before matching any name. Run
   `python3 SKILL/scripts/players.py check players.csv` and tell the user about any problem it finds.
2. **Match** each in-game name (tag removed, characters exact) against Player and every Other
   in-game name: `python3 SKILL/scripts/players.py lookup players.csv "Name 1" "Name 2"`.
   Exact matches only: never merge two names because they look alike. A name in two rows → ask.
3. **Label**: the report always shows the **Player** column. If an older report or history file used
   another label for that person, rename it: `python3 SKILL/scripts/players.py relabel players.csv <history folder>`
   rewrites the Player of every `[in-game name, Player, …]` row, so one person = one row everywhere.
   For scripts that want a plain map, `players.py map players.csv names_map.json` writes
   `{"players": {in-game name: Player}}`.
4. **Unknown names** (only the ones of this report, never a sweep): keep the in-game name for now,
   deliver what does not depend on them, and ask the user **once, at the end, in one message**
   ("New names: X, Y — new players, or someone who changed name?"). If the user has Claude in Chrome,
   offer to look them up first: follow `SKILL/references/mightpulse.md`.
5. **Write back only what the user confirms**: same person → add the new name to Other in-game names
   (keep what is there), fill Game ID if found and empty, update Last seen and Seen in. New person → new
   row. Then save the list back to where it lives, so every other report knows it.
6. The list is the **only** list of names: report kits keep no name lists of their own.

## Saving the list as an artifact

When the list lives in the "Player Names" artifact, save it with its page:
`python3 SKILL/scripts/kit_page.py /home/claude/players --lang <reply language>`. It writes `index.html` (steps, the list as a
table, rules and files) and prints the files to publish: publish all of them to the same artifact. Never write your own
index.html. English and Spanish are built in; for any other language run `kit_page.py --texts`, translate the values and save
them as `config/page_texts.json`.

## First-time setup

1. Ask where the list should live (see above).
2. Fill it, whichever is easiest for the user:
   - from an old Bear Hunt `config/names.json`: `python3 SKILL/scripts/players.py convert names.json players.csv`;
   - from a member list (screenshots of the alliance members, or a pasted list): one row per member, Account `Main`;
   - or start empty (header row only) and let it grow report by report.
3. Ask about farms and second accounts ("farm of X", Account `Farm` / `Alt`) and about names that look
   alike but are different people (write `Not X (different player)` in Notes).
4. Run `check`, show the user how many players it has, and save it.
5. Offer the optional MightPulse step and, if they want it, explain the setup in
   `kits/player-names/README.md` of the repository (Claude in Chrome, step by step).
