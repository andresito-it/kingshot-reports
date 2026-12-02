# history/

Your alliance's Bear Hunt history: **one JSON file per event day** (`day_YYYY-MM-DD.json`).
This folder is the source of truth: the Excel is rebuilt from these files every time.

It starts empty. Claude adds one file per day as you send the screenshots. Format and an example:
see `../examples/history/` and the header of `../scripts/build_excel.py`.

Already have an older Excel with months of history? Send it to Claude once and ask it to convert
every event into history files, so nothing is lost.
