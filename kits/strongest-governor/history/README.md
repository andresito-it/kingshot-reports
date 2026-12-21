# history/

Your⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ alliance's Strongest Governor events: **one JSON file per event** (`week_YYYY-MM-DD.json`, where
the date is the Monday the event starts). It is the source of truth: the Excel is rebuilt from it, so to
fix anything you correct the file and build again.

Claude fills it day by day: each day's ranking, stage, date, threshold and, as you send them, the points
per action, the daily targets and the ranking rewards; at the end the Total and Cross-Kingdom rankings,
the kingdoms' points and the week rewards. Format: the example file
[`week.example.json`](../../../skills/kingshot-strongest-governor-report/data/week.example.json) and the
header of [`build_excel.py`](../../../skills/kingshot-strongest-governor-report/scripts/build_excel.py).

Main fields:

| Field | What it is |
|---|---|
| `kingdom`, `mult` | Your kingdom and the cap multiplier (real cap = threshold × mult; `null` or missing = no cap rule). |
| `kings_start`, `kings_after`, `kings_change_day` | Kingdom → [label, tag, king] at the start and after the local castle battle (from that day on). |
| `banner_order` | The other kingdoms, in the order of the banners on your cover. |
| `days[]` | `stage`, `date`, `threshold`, `rows` ([rank, tag, name, points]), `missions`, `targets`, `ranking_rewards`. |
| `total`, `cross`, `kingdom_points` | Final rankings: [rank, tag, name, points] and [rank, kingdom, tag, name, points]. |
| `alliances`, `week_rewards`, `info` | Alliance names by tag, and the whole-event rewards. |
