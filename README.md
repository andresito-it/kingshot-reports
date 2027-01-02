# Kingshot Reports

**Turn⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ in-game screenshots into clean PDF and Excel reports for your Kingshot alliance, with Claude.**

Send Claude the screenshots of an event. It reads every name and number, checks that they add up to the
in-game totals, and gives you back a **PDF** ready to post in your alliance chat or Discord and an **Excel**
with rankings, history and comparisons.

Built and used every week by an alliance leader since August 2026, then made generic so any alliance can use
it. Each event's page says how many real reports it comes from.

<a href="CHANGELOG.md"><img src="https://img.shields.io/github/last-commit/andresito-it/kingshot-reports?label=last%20update" alt="Last update"></a>
<a href="https://buymeacoffee.com/andresito.it"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?logo=buymeacoffee&logoColor=black" alt="Buy me a coffee"></a>

---

## Events available

Open an event to see examples, what to send and how to set it up.

| Event | What you get | Install |
|---|---|---|
| [Bear Hunt](kits/bear-hunt/) | PDF per trap + cumulative Excel. Includes **Mega Bear** | [ZIP](dist/kingshot-bear-hunt-report.zip) |
| [Tech Contribution](kits/tech-contribution/) | Weekly ranking PDF (up to 25 players) + cumulative Excel | [ZIP](dist/kingshot-tech-contribution-report.zip) |
| [Strongest Governor](kits/strongest-governor/) | Daily PDF + final PDFs + weekly Excel for the whole kingdom | [ZIP](dist/kingshot-strongest-governor-report.zip) |
| [Sanctuary & Fortress](kits/sanc-fort/) *(version 1)* | PDF per captured building + daily Excel | [ZIP](dist/kingshot-sanc-fort-report.zip) |
| [Swordland](kits/swordland/) | Power Ranking, PDF per legion + battle Excel. Showdown and Summit League | [ZIP](dist/kingshot-swordland-report.zip) |
| [Tri-Alliance Clash](kits/tri-alliance/) | Combatants page, PDF per legion + battle Excel | [ZIP](dist/kingshot-tri-alliance-report.zip) |
| [Alliance Mobilization](kits/alliance-mobilization/) | PDF with both rankings + cumulative Excel | [ZIP](dist/kingshot-alliance-mobilization-report.zip) |
| [Special Events](kits/special-events/) | Halloween, Thanksgiving, Christmas…: daily ranking PDF + cumulative Excel | [ZIP](dist/kingshot-special-event-report.zip) |
| [Exalted Award](kits/exalted-award/) | Honor Roll PDF of the King's awards + cumulative Excel | [ZIP](dist/kingshot-exalted-award-report.zip) |
| [Player Names](kits/player-names/) *(add-on)* | One list of who is who, shared by every event. Recommended with more than one event | [ZIP](dist/kingshot-player-names.zip) |

🔜 Coming one by one: KVK, Alliance Brawl…

## What's new

| Date | |
|---|---|
| 2027-01-02 | New: Exalted Award, the King's awards of every reign in a PDF and an Excel |
| 2027-01-02 | Bear Hunt: names covered by a game message and shining avatars in the top 3, fixed |
| 2027-01-01 | Sanctuary & Fortress: a maximum of troops as a rule, cleaner garrison and ranking images |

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

1. **Download the ZIP** of the event you want from the [table above](#events-available) (open it and click
   *Download raw file*).
2. **Install it in Claude**: go to **Customize → Skills**, click **+**, then
   **Create skill → Upload a skill**, and choose the ZIP.
3. **Check your settings**: code execution / file creation must be on (in Claude's settings,
   *Capabilities*), since the skills run scripts to build the files.
4. **Open a new chat** and ask for the first-time setup, for example *"First-time setup of the Bear Hunt
   kit"*. Claude guides you. The exact phrase for each event is on its page.
5. From then on, just send the screenshots of each event (e.g. *"Bear 2 of today"* + screenshots).

## Requirements

- A **Claude** account with skills and code execution turned on.
- These reports were built and tested with **Claude Pro and Max** plans. A **free account can
  work too** if you are not in a hurry: reading many screenshots and building PDFs and Excels
  uses a fair amount of usage, so you may have to wait for your usage limit to reset, sometimes
  more than once. A single small report (one Bear Hunt, for example) is the easiest on a free
  account; several events in the same days are much more comfortable with a paid plan.
- Screenshots from **any phone, iPhone or Android**, in portrait mode. The scripts were measured on an iPhone
  (1170 × 2532); with other phones they may work at once or need a small adjustment that Claude makes with you the
  first time. See "Which phones work?" on each event's page.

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
