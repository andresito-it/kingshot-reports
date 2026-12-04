# Player Names (support add-on)

**One⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ list of who is who, shared by every report.** Not an event: a helper that the event skills use.

## Why this exists

In Kingshot people change their names constantly. Event themes (everyone becomes a pumpkin, a vampire
or a sea creature for a week), jokes, new roles, farms named after the main account, a second account
that looks almost the same… With one report that is fine. When I was making four or five different
reports every week, each one had its own little list of names, and the same person ended up with three
different names in three different Excels, their history split in two, and I spent more time asking
"who is this?" than making the reports.

This is what I ended up doing to stop the headaches:

- **One list** for every report: a table with one row per person.
- **One fixed name per person** (the *Player*). Every report shows that name, whatever the game shows this week.
- **Every other name** that person has used goes in the same row, so Claude recognises them next time.
- **The Game ID**, when you know it, because it is the only thing that never changes.
- **Nothing is written without asking you.** Claude proposes, you confirm.

**Do you need it?** If you only use one event (for example Bear Hunt), no: the event's own simple
`config/names.json` is enough. **If you use, or plan to use, more than one event, install it from the
start**: every event will read the same list and you fill it only once.

## What is in it

| | |
|---|---|
| Skill | [`skills/kingshot-player-names`](../../skills/kingshot-player-names/) (ready to install: [`dist/kingshot-player-names.zip`](../../dist/kingshot-player-names.zip)) |
| Template | [`config/players.example.csv`](../../config/players.example.csv) or the same in Excel: [`config/players.example.xlsx`](../../config/players.example.xlsx) (invented players) |
| Optional | Looking up unknown names on MightPulse with Claude in Chrome (below) |

### The columns

| Column | What goes in it | Example |
|---|---|---|
| **Player** | The fixed name of the person. Every report shows this. | `IronFox` |
| Other in-game names | Every other name, separated by `, ` | `Iron·Fox·Prime, Frosty Fox` |
| Alliance | Tag exactly as in the game (upper/lower case matters) | `EXA` |
| Kingdom | Kingdom number | `9999` |
| Account | `Main`, `Farm`, or `Alt` (second account of the same person, counted as its own player) | `Farm` |
| Last seen | Last report the player appeared in | `2026-11-30` |
| Seen in | Which reports | `Bear Hunt, Mega Bear` |
| Notes | Anything that avoids mistakes | `Farm of Moonbeam`, `Not Moonbeam (different player)` |
| Game ID | The in-game ID (tap the player's profile) | `100000001` |

## Getting started

1. Install the skill: download [`kingshot-player-names.zip`](../../dist/kingshot-player-names.zip),
   then in Claude **Customize → Skills → + → Create skill → Upload a skill**.
2. Open a new chat and write *"First-time setup of Player Names"*. Claude asks where to keep the list
   (by default an artifact called **"Player Names"** in your account, so every chat can read it) and how
   to fill it: from your Bear Hunt `names.json` (converted automatically), from your member list, or
   empty, growing report by report.
3. That's it. From then on every event report reads the list first, and when it finds a new name it
   asks you once, at the end, in a single message.

You can open the list and edit it yourself at any time (it is just a table).

## Optional: looking up new names on MightPulse

[MightPulse](https://mightpulse.com) is a free, unofficial site that tracks Kingshot players per
kingdom. For a name that is not in your list, Claude can look it up there and tell you who it is: the
player's Game ID, alliance and **old names** (if one of them is already in your list, it is the same
person). You still confirm before anything is written.

It needs **Claude in Chrome**, the Claude extension for Google Chrome on a computer. It is only
available on paid Claude plans. Everything else in this repository works without it: Claude simply
asks you about new names.

### Set it up once, at the computer

1. Open **Google Chrome** on your computer (other browsers and phones are not supported).
2. Install **Claude in Chrome** from the Chrome Web Store: *Add to Chrome*, sign in with **the same
   Claude account** you use on your phone, pin it (puzzle icon → pin next to *Claude*) and accept the
   permissions it asks for.
3. Visit [mightpulse.com](https://mightpulse.com) once, open the Claude side panel and ask it to look
   up one player of your kingdom. If Chrome asks whether Claude may use the site, **allow it**. Doing
   this once at the computer means nothing will be waiting for your approval later.
4. If you also use the Claude desktop app: *Settings → Cowork → Preferred browser →
   Chrome (Claude in Chrome)*, so Claude uses your Chrome for web tasks.

### Using it when you are away from the computer (from your phone)

Claude on your phone can use the Chrome of your computer, as long as:

- the computer is **on and awake** (not sleeping) and **connected to the internet**;
- **Chrome is open** with the Claude extension signed in (leave a Chrome window open; closing Chrome
  closes the extension);
- you set it up once as described above.

Before leaving home: leave Chrome open and set the computer so it does not go to sleep (or only
after a long time). Then, from your phone, send the report as usual. When there are new names,
Claude asks *"Do you have Chrome open with the Claude extension?"*: answer yes, and it checks that
Chrome really answers before searching. If the computer is asleep or Chrome is closed, Claude tells you
and simply asks you about the names instead.

Notes:
- Claude only searches the new names of that report, never the whole kingdom.
- MightPulse can change its pages at any time; if a search stops working, Claude says so and asks you.
- Official help: [Get started with Claude in Chrome](https://support.claude.com/en/articles/12012173-get-started-with-claude-in-chrome).

## For the event skills (how they use it)

If a "Player Names" list exists, an event skill reads it before matching any name, shows the
**Player** in every report, renames old labels in its history so one person is always one row
(`players.py relabel`), and writes confirmed new names back to the list, never to a list of its own.
If there is no list, the event uses its own simple `config/names.json`.
