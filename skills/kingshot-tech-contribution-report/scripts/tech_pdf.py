"""Weekly Tech Contribution PDF: page 1 = your cover with the week stamped on it, page 2 = the Top 25
of the mail as one long page (the strip made by mail_stitch.py).

usage:  python3 tech_pdf.py cover.png "December 7 - 13, 2026" strip.png out.pdf CX CY WIDTH [top_crop] [bottom_crop]

cover.png    your EMPTY cover (no date on it). Any size; the ranking page is scaled to its width.
CX CY WIDTH  where the date goes on the cover, in pixels of the cover (see stamp.py); saved in kit.json.
top_crop / bottom_crop   rows of the strip cut off at the top (mail picture and thank-you text, so the
             page starts at "No. 1"; default 450) and at the bottom (default 57). ALWAYS look at the
             previews page2_top.png / page2_bottom.png (written next to the PDF's work folder, the
             current folder) and adjust them once; then save them in kit.json.
Pages are written at 100 ppi. Needs: opencv-python-headless, img2pdf, pypdf, Pillow, numpy.
"""
import sys, os, io, cv2, img2pdf, pypdf, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stamp import stamp

CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'


def make(cover_png, date_text, strip_png, out_pdf, cx, cy, width, top_crop=450, bot_crop=57, title=None):
    cover = stamp(cover_png, date_text, 'cover_stamped.png', cx, cy, width)
    cover.save('cover_stamped.jpg', quality=92)
    W = cover.size[0]
    m = cv2.imread(strip_png)
    page = m[top_crop:m.shape[0] - bot_crop]
    h = round(page.shape[0] * W / page.shape[1])
    page = cv2.resize(page, (W, h), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite('page2.jpg', page, [cv2.IMWRITE_JPEG_QUALITY, 90])
    cv2.imwrite('page2_top.png', page[:1200]); cv2.imwrite('page2_bottom.png', page[-600:])
    lay = img2pdf.get_fixed_dpi_layout_fun((100, 100))
    w = pypdf.PdfWriter()
    for f in ('cover_stamped.jpg', 'page2.jpg'):
        r = pypdf.PdfReader(io.BytesIO(img2pdf.convert(f, layout_fun=lay)))
        w.add_page(r.pages[0])
    w.add_metadata({'/Title': title or ('Weekly Tech Contribution Ranking ' + date_text),
                    '/Author': CREDIT, '/Creator': CREDIT, '/Subject': ABOUT})
    w.write(out_pdf)
    print(out_pdf, '| page 2:', page.shape[1], 'x', page.shape[0], 'px | look at page2_top.png and page2_bottom.png')



def plain_cover(out, tag, name):
    """Simple cover for alliances that have not made theirs yet (no game art). Returns cx, cy, width for the date."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1672, 941; F = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
    g = np.linspace(0, 1, H)[:, None, None]
    im = Image.fromarray((np.array([28, 44, 84]) * (1 - g) + np.array([12, 18, 38]) * g).repeat(W, 1).astype('uint8')); d = ImageDraw.Draw(im)
    gold = (242, 184, 75)
    d.rounded_rectangle((36, 36, W - 37, H - 37), 28, outline=gold, width=6); d.rounded_rectangle((54, 54, W - 55, H - 55), 20, outline=(120, 92, 44), width=2)
    def line(t, y, size, fill):
        f = ImageFont.truetype(F, size)
        while d.textlength(t, font=f) > W - 260: size -= 2; f = ImageFont.truetype(F, size)
        d.text((W / 2, y), t, font=f, fill=fill, anchor='mm')
    line(f'[{tag}] {name}', 205, 58, (214, 224, 244)); line('WEEKLY CONTRIBUTION', 365, 104, gold); line('RANKING', 490, 104, gold)
    line('Alliance Technology', 605, 46, (214, 224, 244)); d.line((W / 2 - 300, 670, W / 2 + 300, 670), fill=gold, width=3)
    im.save(out); return W // 2, 765, 760


if __name__ == '__main__':
    a = sys.argv[1:]
    make(a[0], a[1], a[2], a[3], float(a[4]), float(a[5]), float(a[6]),
         int(a[7]) if len(a) > 7 else 450, int(a[8]) if len(a) > 8 else 57)
