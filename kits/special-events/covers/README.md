# Covers

Every⁠​‌​​‌‌​‌​‌‌​​​​‌​‌‌​​‌​​​‌‌​​‌​‌​​‌​​​​​​‌‌​​​‌​​‌‌‌‌​​‌​​‌​​​​​​‌‌​​​​‌​‌‌​‌‌‌​​‌‌​​‌​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌‌​​‌‌​‌‌​‌​​‌​‌‌‌​‌​​​‌‌​‌‌‌‌​​‌​‌‌​‌​‌‌​‌​​‌​‌‌‌​‌​​​​‌​​​​​​​‌​‌‌​‌​​‌​​​​​​‌​‌​‌​​​‌‌​‌​​​​‌‌​​‌​‌​​‌​​​​​​‌​​‌‌‌‌​‌‌​‌‌‌​​‌‌​​‌​‌​​‌​​​​​​‌​‌​​​​​‌‌​‌​​‌​‌‌​​‌​‌​‌‌​​​‌‌​‌‌​​‌​‌​​‌​​​​​​‌‌​‌​​‌​‌‌‌​​‌‌​​‌​​​​​​‌‌‌​​‌​​‌‌​​‌​‌​‌‌​​​​‌​‌‌​‌‌​​​​‌​​​​‌⁠ special event has its own look, so its covers are made again each time: one per day and one for the final results. They are
**optional**: without them the PDF is only the ranking.

Covers are **not included**: make your own so it shows your alliance's style.

## Files your kit needs

| File | Size |
|---|---|
| `events/<event>/covers/day_1.jpg` … `day_7.jpg`, `final.jpg` | Vertical 2:3 (1024 × 1536 or similar). They are scaled to 1170 wide. |
| `logo.png` | Optional: your alliance's own logo, transparent background. |

## The method that works (a hint from the author)

1. **Make Day 1 until you like it.** With an EMPTY scroll at the bottom: `scripts/stamp_cover.py` writes the date there.
2. **Use Day 1 as the template of the others**: give the image AI your Day 1 picture and ask to change only the ribbon and the scene.
   A new chat for each cover gives better results, and all of them look like one set.
3. Ask for clean sky at the top if you want to add your logo.

## Prompt for Day 1

Change the words in CAPITALS:

```
Vertical poster, 2:3. Bright, cartoony 3D fantasy medieval style. Setting: SNOWY CASTLE AT NIGHT, LIGHTS AND FIR TREES.
Upper part: a big banner with the title "NAME OF THE EVENT", and under it a smaller ribbon with "DAY 1 · POWER BOOST".
Centre: an ORIGINAL cheerful king raising his fist, golden arrows going up and a burst of energy, and an ORIGINAL funny animal
mascot next to him.
Bottom: an empty parchment scroll with NO text.
Leave the top 12% as clean empty sky. No logos, no watermarks, no other text.
```

## Prompt for the other days (image 1 = your Day 1, without the date)

```
Image 1 is the exact template: keep everything identical (style, size, title banner, background, the king's face and clothes,
the parchment). Change ONLY:
1. Ribbon text: "DAY 2 · DEFEAT BEASTS".
2. The scene: THE KING AND THE MASCOT CHARGING AT A GIANT FRIENDLY-LOOKING BEAST.
Keep the parchment empty with NO text. Nothing may cover the title or the ribbon. No logos, no other text.
```

Ideas for the usual stages: Power Boost = raised fist and golden arrows · Defeat Beasts = charging at a beast · Hero
Development = training a young hero · Soldier Training = leading infantry, archers and cavalry · Hero Gear = forging armour ·
Gather Resources = carts of bread, wood, stone and iron · Governor Gear = on a throne, jewels floating around · Final Results =
podium, trophy and confetti.

> **Please don't use official game art, logos or characters in covers you publish.** The cover in the
> example below is shown for illustration only (see the disclaimer in the main README).

## Example

[`example_cover_watermarked.jpg`](example_cover_watermarked.jpg) shows what one of the author's covers looks
like (logo blurred). It is a low-resolution, watermarked preview, not for reuse.
