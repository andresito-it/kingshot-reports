# Page templates (one per trap)

The second page of every Bear PDF is built on a **clean template**: a picture of the in-game result
screen with the header, the "Success" banner, the Battle Overview, the "Trap N Damage Rewards" band and
an empty ranking area (empty rows: no names, avatars, damage or rank numbers). `bear_pdf.py` stretches the ranking area to the number of players of the day and
pastes every row from your screenshots on top, so each PDF looks like one long, tidy screenshot.

Templates are **not included** in this repository: they are made from in-game screenshots (game art
and real player names), so every alliance makes its own, once.

See the second page of [`../examples/Bear_Hunt_example_watermarked.pdf`](../examples/Bear_Hunt_example_watermarked.pdf)
for what a finished page looks like.

## What you need

| File | What it is |
|---|---|
| `page_trap1_<R>rows.jpg` | Clean page for Trap 1, with `R` empty ranking rows (any number, e.g. `page_trap1_26rows.jpg`; it is not a limit, the page grows or shrinks to each day's players) |
| `page_trap2_<R>rows.jpg` | Same for Trap 2 |
| `page_trap3_<R>rows.jpg` | Same for Trap 3 |
| `page_mega_<R>rows.jpg` | Optional: Mega Bear page, with "Mega Trap" in the art banner, the band and the mail sentence |

Technical spec (what `bear_pdf.py` expects):

- Width **1170 px**. Screenshots of [several phones](../README.md#which-phones-work) work, and others can be added.
- Row pitch **222.83 px**, rows from x = 45 to x = 1125. The script finds the rows by itself (it looks
  for the first plain rank box, rank 4), so the art on top can be any height.
- Everything above the ranking (art, Success, Battle Overview, "Rallies" / "Total Alliance Damage"
  lines, rewards band, table header) comes from one screenshot of the **mail** plus one of the top of
  the **Damage Ranking**. The Rallies / Total lines are replaced every day with the ones from that
  day's mail, so their content in the template does not matter.
- The rows must be **empty**: paint over avatars, names, damage and rank numbers with each row's own
  background (and blank the Rallies / Total lines). Every row is replaced anyway, but if a rank were
  ever missing from the screenshots, an empty row shows the problem at a glance, while an old player
  would slip through unnoticed. The script also stops if a rank is missing and warns if a row's rank
  number does not match its place.
- Do **not** touch the rank box of rank 4 (the script finds the rows with it) or the row colours
  (gold, silver, bronze, cream: they are used to recolour the screenshot taker's green row).
- The bottom bar that shows your own rank is removed (it is never shown in the PDF).

## How to make them (first time only)

Ask Claude in a chat with the skill installed:

> First-time setup: build the Bear Hunt page templates. Here are the mail screenshot and the Damage
> Ranking screenshots of Trap 1 (then Trap 2, Trap 3).

Claude makes each one with a single command, `scripts/make_template.py` (see "First-time setup" in `SKILL.md`), and
saves them in your kit. Check that the preview shows no names, damage or arrows.

**Bear 3:** the game only has two traps per alliance, so Bear 3 is hit from a second alliance and
its screens say "Trap 1" or "Trap 2". When building `page_trap3_*`, replace that number with "3" once
(in the "Trap N Damage Rewards" band and in the "[Hunting Trap N]'s" sentence of the mail), so every
Bear 3 PDF reads "Trap 3". No second alliance? You only need the Trap 1 and Trap 2 templates.
