# history/

Your⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ alliance's battles: **one JSON file per battle day** (`battle_YYYY-MM-DD.json`) with one or two legions. It is
the source of truth: the Excel is rebuilt from these files, so to fix anything you correct the file and build again.

Claude fills it. Format: the example file
[`battle.example.json`](../../../skills/kingshot-tri-alliance-report/data/battle.example.json) and the header of
[`build_excel.py`](../../../skills/kingshot-tri-alliance-report/scripts/build_excel.py). Three battles with invented
players are in [`../examples/history/`](../examples/history/).

Main fields of each legion:

| Field | What it is |
|---|---|
| `alliances[]` | The three alliances in the game's order: kingdom, tag, name, members, points, points per minute and buildings. |
| `stats[]` | Metric, total of your alliance, MVP and its value. |
| `squad[]` | Every card of the Merit ranking: tag, name, kills, deaths, assists, merit. |
| `signups[]` | Rank, name, power and Join / Substitute. |
| `note` | Optional line for something special. |

**Older battles** without all the data can be just the points of your players:

```
{"date": "2026-09-05", "legions": {"1": {"scores": {"IronFox": 512300, "Ember": 330150}}}}
```
