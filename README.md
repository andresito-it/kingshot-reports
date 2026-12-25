# Kingshot Reports

**Turn⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ in-game screenshots into clean PDF and Excel reports for your Kingshot alliance, with Claude.**

You send Claude the screenshots of an event (the mail and the rankings). It reads every name and
number, checks that everything adds up to the in-game totals, and gives you back:

- a **PDF** ready to post in your alliance chat or Discord (a cover and the full ranking as one tidy page), and
- a **cumulative Excel** with rankings, comparisons with the previous event, attendance, history per
  player, name changes and charts.

Built and used every week by an alliance leader, then made generic so any alliance can use it.
Bear Hunt comes from a workflow that has produced **184 real bear reports and 5 Mega Bears** (70 event
days since August 2026, as of December 25, 2026); the odd cases found on the way are in the
[changelog](CHANGELOG.md). Tech Contribution comes from **18 real weekly reports** since August 2026, and Strongest Governor from
**3 real events** (21 daily PDFs, 6 final PDFs and 3 Excels) since October 2026 (as of December 21, 2026).
Sanctuary & Fortress comes from **10 real battle days** (46 building PDFs and 10 Excels) since October 2026
(as of December 25, 2026).

<a href="CHANGELOG.md"><img src="https://img.shields.io/github/last-commit/andresito-it/kingshot-reports?label=last%20update" alt="Last update"></a>
<a href="https://buymeacoffee.com/andresito.it"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?logo=buymeacoffee&logoColor=black" alt="Buy me a coffee"></a>

---

## Events available

| Event | What you get | Status |
|---|---|---|
| [Bear Hunt](kits/bear-hunt/) | One PDF per trap (Trap 1, 2, 3) + cumulative Excel. Also the server-wide **Mega Bear**: PDF + Hall of Fame Excel | ✅ Available |
| [Tech Contribution](kits/tech-contribution/) | Weekly PDF with the Top 25 of the Alliance Tech Contribution mail + cumulative Excel (Hall of Fame, streaks, charts, history) | ✅ Available |
| [Strongest Governor](kits/strongest-governor/) | One PDF per day (cover with kingdoms and kings + the stage's Kingdom Personal Ranking as one page), Total and Cross-Kingdom PDFs, weekly Excel for the whole kingdom (days, trackers, alliances, rewards, optional point cap with compliance by alliance) | ✅ Available |
| [Sanctuary & Fortress](kits/sanc-fort/) | One PDF per captured building (garrison and rally side by side + Contribution Ranking) from a screen recording or screenshots, and one Excel per day: troops, heroes, join rules, contribution, losses, rewards | ✅ Available · version 1 |
| [Player Names](kits/player-names/) *(support add-on)* | One shared list of who is who for every report: fixed name per person, all the names they have used, farms, Game ID. Optional MightPulse lookup | ✅ Available · recommended with more than one event |
| More events (KVK, Alliance Brawl, Alliance Mobilization, Swordland, Tri-Alliance Clash…) | — | 🔜 Coming one by one |

## What's new

| Date | |
|---|---|
| 2026-12-25 | **New event: Sanctuary & Fortress**, version 1 (garrison + rally PDF per building + daily Excel) |
| 2026-12-22 | Bear Hunt Excel: a player who changed name no longer gets two rows (`--names`) |
| 2026-12-21 | **New event: Strongest Governor** (daily PDF + Total and Cross-Kingdom PDFs + weekly Excel; kingdom-wide point-cap compliance by alliance) |

Full history in the [changelog](CHANGELOG.md). Want to know when a new event arrives? Click
**Watch → All Activity** at the top of this page.

## How it works

Each event has two parts:

1. **A skill** (`skills/…`) — instructions and scripts that teach Claude how to build that report.
   It is the same for every alliance. You install it once.
2. **A kit** — your alliance's own files: settings, name list, covers, page templates and the
   history of past events. Claude creates it with you the first time (it asks you a few questions)
   and keeps it in your Claude account as an artifact, so every new chat can use it. The folder
   `kits/<event>/` explains every file of the kit and has examples.

Your alliance settings (tag, name, kingdom, farm alliance) are filled in **once** and shared by
every event. See [`config/`](config/).

### Using more than one event? Add Player Names

In Kingshot people change their names all the time (event themes, jokes, roles, farms…). With one
report that is easy to follow; with several, each one ends up with its own list and the same person
appears under different names. The **[Player Names](kits/player-names/)** add-on keeps one list of who
is who that every event reads, so you fill it once and every report shows the same name for each
person. Install it from the start if you plan to use more than one event.

Nothing here identifies a real alliance or player: every example uses invented names.

## Getting started

1. **Download the skill** you want, ready to install, from [`dist/`](dist/) — for example
   [`kingshot-bear-hunt-report.zip`](dist/kingshot-bear-hunt-report.zip) (open it and click
   *Download raw file*).
2. **Install it in Claude**: go to **Customize → Skills**, click **+**, then
   **Create skill → Upload a skill**, and choose the ZIP.
3. **Check your settings**: code execution / file creation must be on (in Claude's settings,
   *Capabilities*), since the skills run scripts to build the files.
4. **Open a new chat** and write, for example: *"First-time setup of the Bear Hunt kit"*. Claude
   guides you through the setup.
5. From then on, just send the screenshots of each event (e.g. *"Bear 2 of today"* + screenshots).
   Other events work the same way with their own ZIP, e.g.
   [`kingshot-tech-contribution-report.zip`](dist/kingshot-tech-contribution-report.zip) and
   *"First-time setup of the Tech Contribution kit"*, or
   [`kingshot-strongest-governor-report.zip`](dist/kingshot-strongest-governor-report.zip) and
   *"First-time setup of the Strongest Governor kit"*, or
   [`kingshot-sanc-fort-report.zip`](dist/kingshot-sanc-fort-report.zip) and *"First-time setup of the
   Sanc & Fort kit"*.
6. Using more than one event? Also install [`kingshot-player-names.zip`](dist/kingshot-player-names.zip)
   and write *"First-time setup of Player Names"*.

## Requirements

- A **Claude** account with skills and code execution turned on.
- These reports were built and tested with **Claude Pro and Max** plans. Reading many screenshots
  and building PDFs and Excels uses a fair amount of usage, so **a paid plan may be needed**.
  A free account is **not guaranteed** to be able to process a full report.
- Screenshots from a phone in portrait mode (tested with iPhone 1170 × 2532 and 1179 × 2556, and
  Android 1080 × 2340; ranking screenshots also 1182 × 2576 and 750 × 1334, mail also 1320 × 2868;
  other sizes can be added). Tech Contribution mail and Strongest Governor rankings: tested with iPhone
  1170 × 2532. Sanctuary & Fortress: only iPhone 1170 × 2532 for now (recordings or screenshots).

## Repository layout

```
config/                       your alliance settings (examples to copy)
skills/<skill-name>/          one skill per event (and the Player Names add-on): SKILL.md + scripts + data
dist/<skill-name>.zip         the same skill, zipped, ready to install in Claude
kits/<event>/                 what the kit of that event contains, how to make covers/templates, examples
kits/player-names/            the shared list of who is who (add-on) and the optional MightPulse setup
CHANGELOG.md                  what was added and when
```

## Disclaimer

This is an **unofficial, fan-made** project, made for fun by a player who enjoys the game.
It is **not affiliated with, endorsed, sponsored or approved by** the developers or publishers of
Kingshot. *Kingshot* and all related names, logos, characters, artwork and in-game content are
trademarks and/or copyrighted material of their respective owners.

- No game files, game art or assets are distributed here. Covers and page templates must be made
  by each user. Any image of the author's own reports shown in this repository is a low-resolution,
  watermarked preview for illustration only, not for reuse.
- The tools only read screenshots that **you** take of **your own** game. They do not access the
  game, its servers or any account, and do not automate gameplay.
- If you are a rights holder and want something changed or removed, please
  [open an issue](../../issues) and it will be taken down promptly.
- The software is provided "as is", without warranty of any kind (see [LICENSE](LICENSE)).

## Support

Questions, bugs or ideas: [open an issue](../../issues).
If these reports save you time, you can [buy me a coffee](https://buymeacoffee.com/andresito.it) ☕. Donations are for
the tools and the work behind them, not for any game content.

## License

Code and documentation: [MIT](LICENSE).
The PDFs and Excels made with these tools carry a small credit in their file properties
("kingshot-reports by andresito-it"). Please keep it, and keep the copyright notice if you reuse the code.
