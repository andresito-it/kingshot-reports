# Covers

Every⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ PDF starts with a cover: a picture of the event board with your three alliances on it. The empty board is your
**template**; `scripts/cover.py` writes the rest every battle: medals, names, points, banners, "Legion N" and the date.

Covers are **not included**: make your own so they show your alliance's style.

## One template per position

On the event screen your island can be on the **left**, on the **right** or at the **bottom**, and the colours of the
other two change with it. So there are up to three templates. Make the one you need now and the others when they
come up.

| File in your kit | Your island (blue, bright border) | The other two |
|---|---|---|
| `covers/cover_left.png` | Left | red on the right, purple at the bottom |
| `covers/cover_right.png` | Right | yellow on the left, purple at the bottom |
| `covers/cover_bottom.png` | Bottom | yellow on the left, red on the right |
| `covers/medal1.png` … `medal3.png`, `coin.png` | Optional pictures for the ranks and the points. Without them the script draws plain medals | |

Look at your own event screen before making one: if its colours are different, follow your screen.

Vertical, 2:3, 1024 × 1536 or more. It needs these **empty** spaces:
- on each island, room for a hanging banner on top of the tower and a **dark strip** under it (name and points);
- a **plate** under the board for "Legion N";
- a **parchment** at the bottom for the date.

Positions (in pixels of the finished cover, 1170 wide) go in `kit.json` → `cover` ([example](../kit.example.json)).
Claude measures them with you and shows a test with a long alliance name.

## Prompt to generate it with an image AI

Change the words in CAPITALS.

```
Vertical poster, 2:3. Colourful fantasy medieval style, warm candle light on a wooden table.
A big wooden board game seen from above, with THREE islands separated by water: YELLOW island on the left, RED
island on the right, and at the bottom a BLUE island with a glowing cyan border. A small round tower on each island.
Under each tower, a dark translucent horizontal strip, EMPTY. Under the board, a golden plate, EMPTY.
At the bottom, an open parchment scroll, EMPTY.
At the top, a blue and gold ribbon with the text "TRI-ALLIANCE CLASH".
No other text, no logos, no watermarks, no flags on the towers.
```

For the other positions, send the finished picture and ask only for the change of colours (*"keep everything exactly
the same, but the blue island with the cyan border is now the one on the RIGHT, …"*), so the three look alike.

> **Please don't use official game art, logos, emblems or characters in covers you publish.** The
> cover in the example below is shown for illustration only (see the disclaimer in the main README).

## Example

[`example_cover_watermarked.jpg`](example_cover_watermarked.jpg) shows what the author's cover looks
like (logo, alliances and banners blurred). It is a low-resolution, watermarked preview, not for reuse.
