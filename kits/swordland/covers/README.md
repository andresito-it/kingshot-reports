# Covers

Every⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ PDF starts with a cover: a scene with both alliances face to face. The empty picture is your **template**;
`scripts/cover.py` writes the rest every battle: rank shield, banners with their kingdom, names, powers, "Legion N" and
the date (and the season and round in the Summit League).

Covers are **not included**: make your own so they show your alliance's style.

| File in your kit | For |
|---|---|
| `covers/cover_showdown.png` | Swordland Showdown |
| `covers/cover_summit.png` | Swordland Summit League |
| `covers/shield_<tier>.png` | Optional: a sharper picture of the shield of a tier, with transparent background. Without it the script cuts the shield from your own screenshot |

Make only the one you need now. Vertical, 2:3, 1024 × 1536 or more. It needs these **empty** spaces:
- under the title, about a quarter of the width, for the **rank shield**;
- a **panel** split in two, blue on the left and red on the right, for the banners, names and powers;
- a **plate** under the panel for "Legion N", and a **parchment** at the bottom for the date;
- Summit League only: two more small plates, over the shield (season) and under it (round).

Positions (in pixels of the finished cover, 1024 wide) go in `kit.json` → `cover` ([example](../kit.example.json)).
Claude measures them with you and shows a test with a long alliance name.

## Prompt to generate it with an image AI

Change the words in CAPITALS.

```
Vertical poster, 2:3, 1024x1536. Epic fantasy medieval style, AUTUMN SUNSET, dramatic light.
At the top, a red and gold ribbon with the text "SWORDLAND SHOWDOWN". Under the ribbon, open sky: leave it EMPTY.
Centre: a giant sword standing on an old stone altar, and a lone knight with a sword in each hand seen from behind.
In the lower part, a wide panel with rounded corners split in two halves, blue on the left and red on the right, with a
golden "VS" between them. Both halves EMPTY. Under the panel, a golden rounded plate, EMPTY.
At the bottom, an open parchment scroll, EMPTY.
No other text, no logos, no watermarks, no flags or emblems on the panel.
```

Summit League: *"SWORDLAND SUMMIT LEAGUE"* on the ribbon, plus *"a small golden plate over the empty space and another one
under it, both EMPTY"*.

> **Please don't use official game art, logos, emblems or characters in covers you publish.** The
> cover in the example below is shown for illustration only (see the disclaimer in the main README).

## Example

[`example_cover_watermarked.jpg`](example_cover_watermarked.jpg) shows what the author's cover looks
like (logo, alliances and banners blurred). It is a low-resolution, watermarked preview, not for reuse.
