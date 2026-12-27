# history/

Your⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ alliance's editions: **one JSON file per event** (`edition_YYYY-MM-DD.json`, where the date is the Monday it
starts). It is the source of truth: the Excel is rebuilt from these files, so to fix anything you correct the file and
build again.

Claude fills it. Format: the example file
[`edition.example.json`](../../../skills/kingshot-alliance-mobilization-report/data/edition.example.json) and the header of
[`build_excel.py`](../../../skills/kingshot-alliance-mobilization-report/scripts/build_excel.py). Three editions with
invented players are in [`../examples/history/`](../examples/history/).

| Field | What it is |
|---|---|
| `alliance_rank`, `alliance_points`, `league` | The result of your alliance. |
| `minimum` | Points you asked for in that edition, or `null`. |
| `roster` | Members when it ended, or `null` if nobody looked. |
| `personal[]` | In-game name, missions done, missions taken, points and, when it is different, the Player. |
| `alliances[]` | Tag, name, kingdom, points and arrow of the 20 alliances. |
| `non_participants[]` | Player, reason and note. |
| `visitors[]` | Farm accounts and visitors who did score. |
| `left` | Who left with points, if you know it. |

**Older editions** can have `null` missions and an empty `alliances` list: the points are enough for the tracker.
