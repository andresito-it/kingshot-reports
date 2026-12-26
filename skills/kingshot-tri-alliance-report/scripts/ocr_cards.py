"""First reading of the Merit Squad cards, to compare with what you read by eye.

usage:  python3 ocr_cards.py list_squad.png ocr.json              reads kills, deaths, assists and merit of every card
        python3 ocr_cards.py --check battle_YYYY-MM-DD.json 1 ocr.json    compares it with legion 1 of the battle file

OCR misses some digits (5/3, 11, 9): it is only a second opinion. Every line printed by --check must be looked at
on the screenshot. Names and tags are always read by eye.
"""
import json, sys
import numpy as np, pytesseract
from PIL import Image, ImageOps


def num(im, wl='0123456789'):
    g = ImageOps.grayscale(im); g = ImageOps.expand(g.resize((g.width * 3, g.height * 3), Image.LANCZOS), 30, fill=245)
    return pytesseract.image_to_string(g, config=f'--psm 7 -c tessedit_char_whitelist={wl}').strip().replace(',', '')


def read(path):
    from merit_lists import card_tops
    im = Image.open(path).convert('RGB'); out = []
    for i, y in enumerate(card_tops(np.asarray(im))):
        c = im.crop((0, y, 1170, y + 200)); f = lambda a, b: num(c.crop((a, 98, b, 164)))
        out.append([i + 1, f(478, 565), f(606, 685), f(731, 815), num(c.crop((880, 55, 1060, 135)), '0123456789,')])
    return out


def check(battle, legion, ocr):
    sq = json.load(open(battle))['legions'][str(legion)]['squad']; o = json.load(open(ocr)); bad = 0
    if len(sq) != len(o): print(f'! {len(sq)} players in the battle file, {len(o)} cards in the image')
    for (tag, name, *v), r in zip(sq, o):
        for lab, a, b in zip(('kills', 'deaths', 'assists', 'merit'), v, r[1:]):
            if str(a) != b: bad += 1; print(f'  #{r[0]} [{tag}]{name}: {lab} {a} in the file, OCR read "{b}"')
    print(bad, 'differences to look at')


if __name__ == '__main__':
    if sys.argv[1] == '--check': check(*sys.argv[2:5])
    else: r = read(sys.argv[1]); json.dump(r, open(sys.argv[2], 'w')); print(len(r), 'cards read')
