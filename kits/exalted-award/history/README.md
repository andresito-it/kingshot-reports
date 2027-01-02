# history/

Your⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ reigns: **one JSON file per King** (`battle_YYYY-MM-DD.json`, where the date is the castle battle that made him King).
It is the source of truth: the Excel is rebuilt from these files, so to fix anything you correct the file and build again.

Claude fills it. Format: the example file
[`battle.example.json`](../../../skills/kingshot-exalted-award-report/data/battle.example.json) and the header of
[`build_excel.py`](../../../skills/kingshot-exalted-award-report/scripts/build_excel.py). Three reigns with
invented players are in [`../examples/history/`](../examples/history/).

| Field | What it is |
|---|---|
| `castle_battle` | Date of the battle. The end of the reign is worked out with `reign_days` of `kit.json`. |
| `king` | The King, with his tag. |
| `grants` | `G` (General's Commendation), `K` (Knight's Award) and `S` (Soldier's Commendation): number in the screenshots, tag and in-game name, oldest first. |
| `header`, `tag_swap` | Optional, only for the PDF page. |

**Older reigns** typed by hand have `null` as number: they go in the Excel, but without the screenshots there is no PDF page.
