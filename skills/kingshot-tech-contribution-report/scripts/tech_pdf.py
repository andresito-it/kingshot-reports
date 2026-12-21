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
import sys, os, io, cv2, img2pdf, pypdf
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


if __name__ == '__main__':
    a = sys.argv[1:]
    make(a[0], a[1], a[2], a[3], float(a[4]), float(a[5]), float(a[6]),
         int(a[7]) if len(a) > 7 else 450, int(a[8]) if len(a) > 8 else 57)
