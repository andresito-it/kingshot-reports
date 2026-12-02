# Covers

Every Bear PDF starts with a cover: one image per trap with an **empty band** where the script writes
the date of the event (gold letters, see `scripts/stamp.py`).

Covers are **not included**: make your own so they show your alliance's style.

## Files your kit needs

| File | Size |
|---|---|
| `cover_trap1_1024x1536.png` | Vertical, 1024 × 1536 (2:3). Any size close to 2:3 works; it is resized to 1170 × 1755. |
| `cover_trap2_1024x1536.png` | Same, Trap 2 |
| `cover_trap3_1024x1536.png` | Same, Trap 3 |
| `cover_mega_1024x1536.png` | Optional, Mega Bear (date position saved as `cover_stamp_mega` in `kit.json`) |

The name must start with `cover_trapN_` (or `cover_mega_` for the Mega Bear). For the Mega Bear, use
the same prompt with a title like "MEGA BEAR EVENT" and a subtitle like "SERVER LEGENDS RECORD BOOK".

## Prompt to generate them with an image AI

Change the words in CAPITALS:

```
Vertical poster, 2:3, 1024x1536. Epic fantasy medieval style, warm parchment and gold tones.
Title at the top in large ornate letters: "BEAR HUNT". Under it, smaller: "TRAP 1 · CAPPED".
Centre: a huge armoured bear attacked by knights and archers in a snowy forest, dramatic light.
Small banner with the text "[ABC] YOUR ALLIANCE NAME · KINGDOM #0000".
At the bottom, an EMPTY horizontal parchment scroll (about 50% of the width), with NO text on it:
it will hold the date later. No logos, no watermarks, no other text.
```

Make one per trap (change "TRAP 1 · CAPPED" to "TRAP 2 · CAPPED", "TRAP 3 · FFA", or whatever your
alliance plays). Keep the same style for the three so the reports look like a set.

Then tell Claude where the empty scroll is so the date lands in the middle (it can measure it for
you), and save the values in `kit.json` → `cover_stamp`.

> **Please don't use official game art, logos or characters in covers you publish.** The covers in
> the example below are shown for illustration only (see the disclaimer in the main README).

## Example

[`example_cover_watermarked.jpg`](example_cover_watermarked.jpg) shows what the author's covers look like. It is a
low-resolution, watermarked preview, not for reuse.
