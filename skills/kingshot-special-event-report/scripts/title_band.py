"""title_band.py - the band with the name of a ranking that has none on screen (Total tab, side rankings), in the colour of the event.

usage:  python3 title_band.py <Stage tab screenshot> band_total.png [--from <Total tab screenshot> | --text "Total Ranking"]
        [--rows 778,870]

It takes the "Stage N: name" band of the Stage screenshot and wipes its text. Then it writes:
  --from   the "Total Ranking" words the Total tab shows in its Rewards strip once the event has ended, so the letters are the
           ones of the game. Look at the result: if the strip does not say that yet, use --text.
  --text   any text, in a plain bold font.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('stage'); p.add_argument('out')
p.add_argument('--from', dest='src'); p.add_argument('--text', default='Total Ranking'); p.add_argument('--rows', default='778,870'); a = p.parse_args()
y0, y1 = map(int, a.rows.split(',')); s = np.asarray(Image.open(a.stage).convert('RGB'))[y0:y1, 30:1140].copy()
s[:, 130:980] = s[:, 120:121]                                              # clean column over the text
band = Image.fromarray(s); M = Image.new('L', band.size, 0)
if a.src:
    t = np.asarray(Image.open(a.src).convert('RGB')).astype(float)[466:520, 806:1112]; bg = t[2, 2]; far = np.abs(t - bg).sum(2)
    fg = t[far >= np.percentile(far, 97)].mean(0); k = np.clip(((t - bg) @ (fg - bg)) / ((fg - bg) @ (fg - bg)), 0, 1)
    m = Image.fromarray((k * 255).astype('uint8')); M.paste(m, ((band.width - m.width) // 2, 24))
else:
    f = ImageFont.truetype(FONT, 38); b = f.getbbox(a.text); ImageDraw.Draw(M).text(((band.width - b[2]) // 2, 50 - (b[1] + b[3]) // 2), a.text, font=f, fill=255)
S = Image.new('L', band.size, 0); S.paste(M.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)), (1, 2))
band.paste(tuple(int(c * .42) for c in s[46, 120]), mask=S); band.paste((255, 255, 255), mask=M); band.save(a.out); print('saved', a.out)
