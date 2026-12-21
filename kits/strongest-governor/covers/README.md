# Covers

Every⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ PDF starts with a cover: your **cover template** with the title ribbon of that PDF, the
kingdoms of the event with their kings, and the date (or "Total ranking" / "Cross-Kingdom ranking" on
the final PDFs). `scripts/cover.py` writes all of that every day, so the template is made **once**.

Covers are **not included**: make your own so it shows your alliance's style.

## The method that works (a hint from the author)

Making the whole cover in one go gives a different picture every day. What works is to build a
**fixed template in steps**, once:

1. **An empty base**: the background scene only (a hall, a throne, a battlefield…), with free space in
   the top part for the ribbon, a row of spaces for the other kingdoms, one bigger space for your
   kingdom, and a parchment scroll at the bottom. No text.
2. **The parts, one at a time**, each made separately and placed on the base: the banners (one per
   kingdom, yours bigger), a castle or crest drawn on each banner, the flags, the event title, a small
   king's crown icon (saved apart as `crown.png`, it goes in front of each king's name), and so on.
   Ask for each part on a plain background so it is easy to cut out.
3. **Save the finished picture** as `cover_template.png`: base + every fixed part, but **without any
   text that changes** (no kingdom numbers, no kings, no date, no day title).
4. **One ribbon per PDF**: the title of each day ("Day 1 – City Construction" …), "Total Results" and
   "Final Results", as separate images with a transparent background (`ribbons/day1.png` …
   `ribbons/day7.png`, `ribbons/total.png`, `ribbons/final.png`).

From then on the script only writes what changes. When a new event comes, only the kings and kingdoms
change (in the week file), never the template.

## Files your kit needs

| File | What it is |
|---|---|
| `covers/cover_template.png` | The finished template (vertical works best, e.g. 940 × 2040; the PDF scales it to 1170 wide). |
| `covers/ribbons/day1.png` … `day7.png`, `total.png`, `final.png` | The title ribbons, transparent background. |
| `covers/crown.png` | Optional: small crown drawn before each king's name. |

Positions (in pixels of your template) go in `kit.json` → `cover` ([example](../kit.example.json)):
the ribbon, every small banner (centre and text line), your kingdom's banner and the scroll. Claude
measures them with you and shows a test with the longest king names.

## Prompts to generate the parts with an image AI

Change the words in CAPITALS. Base:

```
Vertical poster, 9:20. Colourful fantasy medieval style, warm gold and red tones.
A grand royal hall with torches and a red carpet. EMPTY space in the upper third for a title ribbon.
In the lower half, a row of FIVE EMPTY tall hanging banners in different colours, and below them, in the
centre, a single BIGGER EMPTY banner. At the very bottom, an EMPTY parchment scroll across 60% of the width.
No text anywhere, no logos, no watermarks.
```

One part (repeat for each):

```
A single TALL HANGING BANNER, COLOUR red with gold borders, with a small castle drawn in the upper half
and an EMPTY lower half for text. Plain white background, centred, no text, no logos.
```

Ribbon:

```
A golden ornate ribbon banner, horizontal, transparent background, with the text
"STRONGEST GOVERNOR" in big letters and under it "DAY 1 – CITY CONSTRUCTION". No logos.
```

> **Please don't use official game art, logos, emblems or characters in covers you publish.** The
> cover in the example below is shown for illustration only (see the disclaimer in the main README).

## Example

[`example_cover_watermarked.jpg`](example_cover_watermarked.jpg) shows what the author's cover looks
like (kingdoms, kings and logo blurred). It is a low-resolution, watermarked preview, not for reuse.
