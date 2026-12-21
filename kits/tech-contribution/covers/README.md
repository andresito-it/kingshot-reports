# Cover

Every⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ weekly PDF starts with a cover: one image with an **empty band** where the script writes the dates
of the week (gold letters, see `scripts/stamp.py`), e.g. "December 7 - 13, 2026".

Covers are **not included**: make your own so it shows your alliance's style.

## File your kit needs

| File | Size |
|---|---|
| `cover_tech_1672x941.png` | Horizontal, 16:9 (1672 × 941 or similar). The ranking page of the PDF is scaled to the width of your cover, so any size works. |

The name must start with `cover_tech_`. A vertical cover works too.

## Prompt to generate it with an image AI

Change the words in CAPITALS:

```
Horizontal poster, 16:9. Colourful fantasy medieval style, blue and gold tones.
Title in large ornate letters: "WEEKLY CONTRIBUTION RANKING". Under it, smaller: "ALLIANCE TECHNOLOGY".
Scene: a castle courtyard where builders and scholars carry crates, scrolls and glowing blue crystals
to a workshop, banners with a crown on the walls.
Small banner with the text "[ABC] YOUR ALLIANCE NAME · KINGDOM #0000".
At the bottom, an EMPTY horizontal parchment plaque (about 45% of the width), with NO text on it:
it will hold the dates later. No logos, no watermarks, no other text.
```

Then tell Claude where the empty plaque is so the dates land in the middle (it can measure it for you),
and save the values in `kit.json` → `cover_stamp`. The longest text it has to hold looks like
"November 30 - December 6, 2026".

> **Please don't use official game art, logos or characters in covers you publish.** The cover in the
> example below is shown for illustration only (see the disclaimer in the main README).

## Example

[`example_cover_watermarked.jpg`](example_cover_watermarked.jpg) shows what the author's cover looks
like. It is a low-resolution, watermarked preview, not for reuse.
