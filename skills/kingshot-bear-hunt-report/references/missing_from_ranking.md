# A player is in the mail but no longer in the Damage Ranking

Tested on two real bears (Dec 2026, iPhone screenshots). It is rare, but when it happens the normal
`bear_pdf.py` run cannot produce a correct page.

## How to recognise it

A player leaves the alliance after the bear and before the Damage Ranking screenshots are taken.

- The **mail** is complete: its top-10 list has everybody and the players add up to Total Alliance Damage.
- The **Damage Ranking** panel no longer shows that player: one row is missing and every row below it
  shows a rank one too low (two players gone: two too low). A player may even be shown with a medal
  colour that is not theirs (the real 4th shown as 3rd, in bronze).
- So the ranking screenshots add up to **less** than the mail, and the gap is exactly the damage of the
  missing player(s), who are in the mail's top 10.

This is the opposite of `"excluded"` (a player still listed in the ranking whose damage is NOT in the
mail total). Here nobody is excluded: the mail is right and the ranking is short.

If the missing player was outside the top 10, the mail cannot give their row: tell the user, keep the
data as the mail total allows (see `"excluded"` and notes) and build the page from what was captured.

## Data

- Ranks and damage are the **mail's**. Players below the top 10 keep the damage shown in the ranking, in
  their real rank (shown rank + number of missing players above them).
- `check_sums.py` must give 0 against the mail total, as always.
- Add a note for that day, for example: *"Bear 2: Saffron (3rd) and Pyre (5th) were no longer in the
  in-game Damage Ranking when it was captured; their rows in the PDF were rebuilt from the mail."*
- Tell the user in the final message, in one line.

## PDF: put the page together with `rebuild_rows.py`

`SKILL/scripts/rebuild_rows.py` has the helpers (needs `pip install opencv-python-headless`). There is no
one-command script: the page is assembled row by row in a short script like the example below.

Where each part of a rebuilt row comes from:

| Part | Source |
|---|---|
| Card (background, edges) and rank box | A real ranking row of the same day with that rank (or any plain row, plus the rank box of the right number from another screenshot, even of another bear of that day). |
| `[TAG]` and `Damage Points:` | Lifted from a real row (they are the same in every row). |
| Avatar | The mail, scaled by 0.7245. |
| Damage digits | The mail, scaled by 1.088. |
| Name | Glyph by glyph from real ranking rows, each glyph placed where the mail puts it. Do not scale the mail's name: it is bolder and it shows. |

Rows that were captured but show the wrong rank: take the row as it is and paste over it the rank box of
its real rank (`BOX`). A row captured with a medal colour that is not its own (real 4th shown in bronze)
is rebuilt as a plain row: lift its two text lines from the medal row and draw them on a cleared plain card.

### Calibration (once per day, with a player who is BOTH in the mail and in the ranking)

- `Mail(file, first_rank_center, pitch)`: y of the centre of rank 1's row in the mail's list and the
  distance between its rows, measured by hand on the mail screenshot.
- `KX = np.polyfit(mail glyph centres, page glyph centres, 1)`: where the mail's name glyphs land on the
  page. Use a name without underscores or odd glyph counts; both lists must have the same length (the
  mail's top 10 shows names without the alliance tag; if yours shows it, drop those centres).
- `DX`, `DY`: page and mail position of that player's damage digits.
- Avatar: `put_avatar` has a default centre; check it on the first rebuilt row and adjust if it is off.
- The scales 0.7245 (avatar) and 1.088 (digits) did not change between days on 1170 to 1182 px wide mails.

### Example

A Bear 2 with 14 players. In the ranking screenshots 12 rows show ranks 1 to 12, because two players
left: the real 3rd (Saffron) and the real 5th (Pyre). The row shown as 3rd, in bronze, is really the 4th.

```python
import sys, numpy as np
from PIL import Image
sys.path.insert(0, 'SKILL/scripts')
from rebuild_rows import *

KIT = '/home/claude/kit'
tpl, C1 = load_tpl(KIT, 2); B.C1 = C1
S0 = Shot('rank1.png', 4); S1 = Shot('rank2.png', 6); S2 = Shot('rank3.png', 8)   # rank shown in the first plain box
MAIL = Mail('mail_top10.png', 569.5, 234.0)

# words captured in the ranking that lend their glyphs: word -> (its band, another band with the same tag)
WORDS = {'Starling': (S0.band(4), S0.band(5)), 'Wolfsbane': (S0.band(5), S0.band(4)), 'IronFox': (S1.band(6), S1.band(7))}
GL = {w: strip_bracket(glyphs_of(name_after_tag(b, o)[0])) for w, (b, o) in WORDS.items()}

# calibration on Starling: shown as 4th in the ranking, 6th in the mail
REF, REF2 = S0.band(4), S0.band(5)
al, x0 = name_after_tag(REF, REF2); rc = [x0 + g['c'] for g in strip_bracket(glyphs_of(al))]
mc = MAIL.centres(6); assert len(rc) == len(mc)
KX = np.polyfit(mc, rc, 1)
aN = line_alpha(REF, NAME_Y); xn = first_diff(aN, line_alpha(REF2, NAME_Y))        # end of "[TAG"
gl = glyphs_of(aN[:, xn:])
if gl[0]['bot'] >= 47 and gl[0]['w'] < 14: xn += int(np.ceil(gl[0]['c'] + gl[0]['w']/2)) + 1   # keep the "]"
xd = first_diff(line_alpha(REF, DMG_Y), line_alpha(REF2, DMG_Y))                    # end of "Damage Points:"
PRE_N = aN[:, :xn]; PRE_D = line_alpha(REF, DMG_Y)[:, :xd]
_, NC = alpha_of(REF.crop((TX0, NAME_Y[0], TX1, NAME_Y[1])), BG)                    # name colour
_, DC = alpha_of(REF.crop((TX0, DMG_Y[0], TX1, DMG_Y[1])), BG)                      # damage colour
bd = bbox(line_alpha(REF, DMG_Y)[:, xd:]); md = MAIL.digits(6)
DX = (TX0 + xd + bd[0], md['x']); DY = (DMG_Y[0] + bd[1], md['y'])

# "Saffron" written with captured glyphs: (word, index of the glyph in that word)
SAFFRON = [('Starling', 0), ('Starling', 2), ('Wolfsbane', 3), ('Wolfsbane', 3), ('Starling', 3), ('IronFox', 2), ('Starling', 6)]
PYRE = [('Pebble', 0), ('Grizzly', 6), ('Starling', 3), ('Wolfsbane', 8)]           # add those words to WORDS too

img = lambda o: Image.fromarray(np.clip(o, 0, 255).astype('uint8'))
def rebuilt(card, bg, rank_in_mail, spec, ncol, dcol):
    o = cleared(card, bg)
    put_alpha(o, PRE_N, TX0, NAME_Y[0], ncol); put_alpha(o, name_line(MAIL.centres(rank_in_mail), spec, GL, KX), TX0, NAME_Y[0], ncol)
    put_alpha(o, PRE_D, TX0, DMG_Y[0], dcol); put_digits(o, MAIL.digits(rank_in_mail), dcol, DX, DY)
    put_avatar(o, MAIL.avatar(rank_in_mail)); return img(o)

bands = {1: S0.band(1), 2: S0.band(2)}
# 3: Saffron, on the real bronze card (the row shown as 3rd); its gradient is read column by column
BRZ = S0.band(3); cb = colbg(BRZ)
_, BNC = alpha_of(BRZ.crop((TX0, NAME_Y[0], TX1, NAME_Y[1])), cb[TX0:TX1])          # bronze text colours
_, BDC = alpha_of(BRZ.crop((TX0, DMG_Y[0], TX1, DMG_Y[1])), cb[TX0:TX1])
bands[3] = rebuilt(BRZ, cb, 3, SAFFRON, BNC, BDC)
# 4: the player captured in bronze is really 4th -> plain row: texts lifted from the bronze row, avatar from the mail
den = lambda a: np.clip((a - 0.14)/0.80, 0, 1)                                     # drops the faint texture of the gradient
hN = den(alpha_of(BRZ.crop((TX0, NAME_Y[0], TX1, NAME_Y[1])), cb[TX0:TX1], BNC)[0])
hD = den(alpha_of(BRZ.crop((TX0, DMG_Y[0], TX1, DMG_Y[1])), cb[TX0:TX1], BDC)[0])
o = cleared(REF); put_alpha(o, hN, TX0, NAME_Y[0], NC); put_alpha(o, hD, TX0, DMG_Y[0], DC); put_avatar(o, MAIL.avatar(4)); bands[4] = img(o)
# 5: Pyre, on a plain card (a cleared plain row keeps its own rank box: paste the "5" box below if it is not a 5)
bands[5] = rebuilt(REF2, None, 5, PYRE, NC, DC)
# 6..14: captured rows (shown as 4..12) with the rank box of their real rank, taken from any screenshot that shows it
shown = {6: (S0, 4), 7: (S0, 5), 8: (S1, 6), 9: (S1, 7), 10: (S2, 8), 11: (S2, 9), 12: (S2, 10), 13: (S2, 11), 14: (S2, 12)}
boxes_from = {4: (S0, 4), 5: (S0, 5), 6: (S1, 6), 7: (S1, 7), 8: (S2, 8), 9: (S2, 9), 10: (S2, 10), 11: (S2, 11), 12: (S2, 12)}
# ranks 13 and 14 are not shown in this bear's screenshots: take their boxes from another bear of the same day
B1 = Shot('bear1_rank3.png', 10); boxes_from.update({13: (B1, 13), 14: (B1, 14)})
for k in (4, 5):
    s, j = boxes_from[k]; bands[k].paste(s.band(j).crop(BOX), BOX[:2])
for k, (s, j) in shown.items():
    b = s.band(j); bs, bj = boxes_from[k]; b.paste(bs.band(bj).crop(BOX), BOX[:2]); bands[k] = b

# page: template cut to N rows, rows pasted, Rallies / Total from the mail, cover, PDF
N = 14; NOLD = 18                                                                   # NOLD = rows of your template file name
Yk = lambda k: int(round(C1 + (k - 1)*P + P/2))
out = Image.new('RGB', (1170, tpl.height - (Yk(NOLD) - Yk(N))))
out.paste(tpl.crop((0, 0, 1170, Yk(N))), (0, 0)); out.paste(tpl.crop((0, Yk(NOLD), 1170, tpl.height)), (0, Yk(N)))
for k in range(1, N + 1):
    y0 = int(round(C1 + (k - 1)*P - P/2)); out.paste(bands[k].crop((45, 0, 1125, bands[k].height)), (45, y0))
B.check_ranks(out, N)
SHIFT = C1 - 1953.0; x0, x1, ya, yb = 150, 1020, int(1385 + SHIFT), int(1535 + SHIFT)
m = Image.open('mail.png').convert('RGB'); g = B.SIZES[m.size]; S = g['S']; oy = C1 + g['oy_rel'] if 'oy_rel' in g else g['oy'] + SHIFT
out.paste(m.transform((x1 - x0, yb - ya), Image.AFFINE, (1/S, 0, (x0 - g['ox'])/S + g['ix'], 0, 1/S, (ya - oy)/S + g['iy']), resample=Image.BICUBIC), (x0, ya))
B.KIT = KIT; cover = B.stamp_cover(2, 'November 30, 2026')
name = 'Bear_Hunt_Event_Monday_November_30_2026 (Bear 2 - Capped)'
cover.save('/mnt/user-data/outputs/' + name + '.pdf', save_all=True, append_images=[out], resolution=100, title=name.replace('_', ' '),
           author='kingshot-reports by andresito-it', creator='kingshot-reports by andresito-it',
           subject='Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports')
```

### Things that went wrong the first times

- **Glyphs from different screenshots** can sit 1 px higher or lower: look at the name at full size and
  shift the odd one.
- **A frame with a soft glow** around the avatar: `put_avatar(..., glow=True)`.
- **A glow next to the medal card** pollutes the card's background: read the gradient (`colbg`) from the
  same medal row of another bear of that day whose avatar has no glow.
- **Underscores and similar** give a wrong glyph count: calibrate `KX` on a plain name.
- `check_ranks` may print "row 9 shows 2" for a correct row (it misreads the 9): look at the page.
- Always look at the finished rows at full size before delivering, next to a captured row.
