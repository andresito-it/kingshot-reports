# A ranking row that no screenshot shows clean

Tested on real bears (Dec 2026 and Jan 2027, iPhone 1179 x 2556). Ask first for a new screenshot if the ranking is
still open in the game: it takes ten seconds and is always better. If there is none, `covered_row.py`
rebuilds the row from real pieces of the same day.

## When

- **A game message covers a row**, for example "Troops have returned to the city.". Damage: read it in the
  mail's top 10, and the players must still add up to the mail total. The **name must be readable** and
  the player must be in the mail's top 10 (the avatar comes from there). If the see-through band of the message
  lies on the name too, the script takes it off by itself and completes the top of the letters with the same
  letters of other rows.
- **The green own row has an avatar frame with a glow** and the normal page shows a greenish halo around it.
  It needs the same mail screenshot. If that row is rank 1, 2 or 3, add `"card"` with the kit's empty medal card
  (`templates/medal_cards/card_rank<N>.png`).
- **The mail screenshot must show the top 10.** If the one you have stops at Rallies and Total, ask the user to
  scroll down in the same mail and send one more.

## Steps

1. Run `bear_pdf.py` as usual with `"save_page": "w3/page.png"` in `bN.json` (a lossless copy of the page).
   Often the covered row hides its own rank box, so the first COMPLETE box the script finds is the next one:
   set the 4th value of that screenshot (a covered 6 → `[file, 6, 10, 7]`).
2. Do the same with another bear of the day: it lends its rank boxes and more digits.
3. Write `covered.json` (format: header of `covered_row.py`) and run
   `python3 SKILL/scripts/covered_row.py covered.json`. `mail_ref` is a row with a plain white avatar frame
   that is clean in both the ranking and the mail; give the centre of its avatar in the mail, roughly: the
   script fits the exact scale and position.
4. Add the result to `bN.json` and run `bear_pdf.py` again: `"patch_rows": {"6": "w3/row6.png", "4": "w3/row4.png"}`.
5. Look at the rows at full size, next to a captured one.

## What the messages mean

- `digit spacing: largest error`: normally below 1.5 px. 2 or more: a damage in `"digits"` is mistyped.
- `skipped (glyphs touch)`: that row is not used. Fine while every digit appears in another row.
- `difference with the ranking`: about 6. Over 15: wrong `mail_ref`.
- `name: message band removed, N letters completed`: compare the name with the screenshot. With `LOOK at x`, a tall
  letter is not in any row of `"digits"`: add a clean row that has it with `"letters": [rank]` in that row.
- `damage ends at x`: if the last digits of the covered row can still be seen, they must end there too.

Tell the user in one line which row was rebuilt and why.
