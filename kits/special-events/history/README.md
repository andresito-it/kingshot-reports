# history/

Your⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ events, in your kit: **one folder per event** (`events/<event>/`), with one JSON file per day. They are the source of truth: the
Excel is rebuilt from them, so to fix anything you correct the file and build again.

| File | What it is |
|---|---|
| `event.json` | Settings of the event. [Example](../examples/event/event.json) |
| `history/day_<N>.json` | `date`, `weekday`, `stage`, `threshold`, `rule_counts`, `rule_reason`, `rows` ([rank, "[TAG]Name", points]) and `notes`. [Example](../examples/event/history/day_1.json) |
| `history/total.json` | The Total ranking: `rows` and `notes`. [Example](../examples/event/history/total.json) |
| `history/side_<id>.json` | One per side ranking, the same format. |

`"names"` in a day file is optional and only counts for that day: it is for a name that changed owner in the middle of the event.
Format of every field: header of [`build_excel.py`](../../../skills/kingshot-special-event-report/scripts/build_excel.py).
