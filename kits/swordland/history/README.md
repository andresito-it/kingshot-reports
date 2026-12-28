# history/

Your⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ alliance's battles: **one JSON file per battle day** (`battle_YYYY-MM-DD.json`) with one or two legions, Showdown
and Summit League together. It is the source of truth: the Excel is rebuilt from these files, so to fix anything you
correct the file and build again.

Claude fills it. Format: the example file
[`battle.example.json`](../../../skills/kingshot-swordland-report/data/battle.example.json) and the header of
[`build_excel.py`](../../../skills/kingshot-swordland-report/scripts/build_excel.py). Three battles with invented
players are in [`../examples/history/`](../examples/history/).

Main fields:

| Field | What it is |
|---|---|
| `event`, `season`, `round` | `showdown` or `summit`; season and round only in the Summit League. |
| `rival`, `members`, `points`, `ours`, `theirs` | Of each legion: the other alliance, players on the field, totals and points by category. |
| `mvps[]`, `mvp`, `sieges` | MVP of each category, MVP of the battle and Sieges by Mercenaries. |
| `ranking[]` | Personal Relic Points of the mail, also the players with 0. |
| `signups[]` | Rank, name, power and Join / Substitute. |
| `power_ranking[]`, `visitors[]` | Every member with their power, and the accounts that are not counted. |
| `notes` | Optional comments for the Power Ranking. |

**Older battles** without all the data can be just the points of your players:

```
{"date": "2026-10-11", "legions": {"1": {"scores": {"IronFox": 512300, "Ember": 330150}}}}
```
