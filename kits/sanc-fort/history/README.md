# history/

Your⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ alliance's Sanctuary and Fortress days: **one JSON file per day** (`day_YYYY-MM-DD.json`) with all its
buildings. It is the source of truth: the Excel is rebuilt from it, so to fix anything you correct the file and
build again.

Claude fills it building by building. Format: the example file
[`day.example.json`](../../../skills/kingshot-sanc-fort-report/data/day.example.json) and the header of
[`build_excel.py`](../../../skills/kingshot-sanc-fort-report/scripts/build_excel.py).

Main fields of each building:

| Field | What it is |
|---|---|
| `power`, `capacity`, `squad` | The numbers of the garrison header. |
| `rally` | Captain, coordinates, team and troops sent. |
| `players[]` | In garrison order: heroes, levels, garrison troops and rally troops. |
| `contribution` | Player → [rank, points]. |
| `battle` | Optional: totals and players of the battle report. |
| `fight` / `defended` | A building fought against another alliance: lost / won. |
