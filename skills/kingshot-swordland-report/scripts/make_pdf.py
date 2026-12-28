"""Battle PDF of one legion: cover + result sheet + mail + combatants. Every page has the same width.

usage:  python3 make_pdf.py out.pdf cover.png page2.png [page3.png] [combatants.png]
Sets the credit in the PDF properties (author/creator/subject).
"""
import io, sys
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'


def make(out, pages, title=None, quality=90):
    ims = []
    for p in pages:
        im = Image.open(p).convert('RGB') if isinstance(p, str) else p
        ims.append(im if im.width == 1170 else im.resize((1170, round(im.height * 1170 / im.width)), Image.LANCZOS))
    K = min(0.44, 14300 / max(i.height for i in ims))              # PDF pages cannot be taller than 14,400 points
    c = canvas.Canvas(out); c.setTitle(title or out.rsplit('/', 1)[-1][:-4]); c.setAuthor(CREDIT); c.setCreator(CREDIT); c.setProducer(CREDIT); c.setSubject(ABOUT)
    for im in ims:
        b = io.BytesIO(); im.save(b, 'JPEG', quality=quality); b.seek(0); W, H = im.width * K, im.height * K
        c.setPageSize((W, H)); c.drawImage(ImageReader(b), 0, 0, W, H); c.showPage()
    c.save(); return out


if __name__ == '__main__':
    import os
    make(sys.argv[1], sys.argv[2:]); print('pdf', sys.argv[1], round(os.path.getsize(sys.argv[1]) / 1e6, 1), 'MB (Discord limit without boosts: 10 MB)')
