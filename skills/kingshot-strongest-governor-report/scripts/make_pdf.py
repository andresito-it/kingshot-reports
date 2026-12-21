"""PDF = cover (scaled to the page width) + one or more long pages.

usage:  python3 make_pdf.py out.pdf cover.png page1.png [page2.png ...]
Sets the credit in the PDF properties (author/creator/subject).
"""
import sys
from PIL import Image

CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'


def make(out, cover, pages, title=None):
    ims = [Image.open(p).convert('RGB') for p in pages]
    W = ims[0].width
    c = Image.open(cover).convert('RGB'); c = c.resize((W, round(c.height * W / c.width)), Image.LANCZOS)
    c.save(out, save_all=True, append_images=ims, resolution=100, title=title or out.rsplit('/', 1)[-1][:-4],
           author=CREDIT, creator=CREDIT, producer=CREDIT, subject=ABOUT)
    return out


if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2], sys.argv[3:]); print('pdf', sys.argv[1])
