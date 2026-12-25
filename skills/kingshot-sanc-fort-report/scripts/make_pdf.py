#!/usr/bin/env python3
"""make_pdf.py - the PDF of one building: cover + garrison | rally side by side + Contribution Ranking.

    python3 make_pdf.py --cover cover_sanctuary_battle.jpg --garrison S8_G.png --rally S8_R.png \\
                        --ranking CR_S8.png --out Sanctuary_8_Garrison_Rally_SideBySide_2026-12-11.pdf

--rally and --ranking are optional (no rally -> the page has the garrison only; no ranking -> no third page).
Every page is 297 mm wide; 30 px brown (83,59,28) margin around and between, the ranking scaled to the same width.
The cover is used exactly as it is (the one in the user's kit). Credit goes in the PDF properties.
"""
import argparse, io, os
from PIL import Image
import img2pdf
Image.MAX_IMAGE_PIXELS = None
M = 30; BROWN = (83, 59, 28); CW = 1170
CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'


def jpg(im, q=90):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q); return b.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--cover', required=True); ap.add_argument('--garrison', required=True)
    ap.add_argument('--rally'); ap.add_argument('--ranking'); ap.add_argument('--out', required=True)
    ap.add_argument('--title', help='PDF title (default: the file name)')
    a = ap.parse_args()
    if '__' in os.path.basename(a.out): raise SystemExit('File names use a single "_", never "__".')
    cols = [Image.open(a.garrison).convert('RGB')] + ([Image.open(a.rally).convert('RGB')] if a.rally else [])
    for c, n in zip(cols, ('garrison', 'rally')):
        if c.size[0] != CW: raise SystemExit(f'{n}: expected an image {CW} px wide, got {c.size[0]}')
    W = CW * len(cols) + M * (len(cols) + 1); y0 = M
    page = Image.new('RGB', (W, y0 + max(c.size[1] for c in cols) + M), BROWN)
    for i, c in enumerate(cols): page.paste(c, (M + i * (CW + M), y0))
    pages = [open(a.cover, 'rb').read(), jpg(page)]
    if a.ranking:
        im = Image.open(a.ranking).convert('RGB'); PW = 2 * CW + 3 * M; w = PW - 2 * M; h = round(im.size[1] * w / im.size[0])
        rp = Image.new('RGB', (PW, h + 2 * M), BROWN); rp.paste(im.resize((w, h), Image.LANCZOS), (M, M)); pages.append(jpg(rp))
    lay = img2pdf.get_layout_fun((img2pdf.mm_to_pt(297), None))
    open(a.out, 'wb').write(img2pdf.convert(pages, layout_fun=lay, title=a.title or os.path.basename(a.out)[:-4],
                                             author=CREDIT, creator=CREDIT, producer=CREDIT, subject=ABOUT))
    mb = os.path.getsize(a.out) / 1e6
    print(f'-> {a.out}  {len(pages)} pages, {mb:.1f} MB' + ('  (! over 10 MB: Discord may reject it)' if mb > 10 else ''))


if __name__ == '__main__':
    main()
