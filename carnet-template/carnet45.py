import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carnet as C
from carnet import Image, ImageDraw, cardo, fira, crop, frame_photo, PAPER, INK, SOFT, RED, L, R, wrap
C.D = os.environ.get('IFYS_IMG_PREFIX', '/home/claude/rv2/img/big_')
W, H = 1080, 1350
def para(d, x, y, text, f, fill, lh):
    for line in wrap(d, text, f, R - x): d.text((x, y), line, font=f, fill=fill); y += lh
    return y
def header(d, title, place):
    d.text((L, 64), title, font=fira('ExtraBold', 28), fill=RED)
    f = fira('SemiBold', 28); d.text((R - d.textlength(place, font=f), 64), place, font=f, fill=SOFT)
    d.line((L, 108, R, 108), fill=(214, 204, 186), width=2)
def page(title, path, place, t, fr, en, gr, cx=.5, cy=.5, ang=0, link=None):
    for s in (1.0, .9, .82):
        img = Image.new('RGBA', (W, H), PAPER + (255,)); d = ImageDraw.Draw(img); header(d, title, place)
        ph = crop(path, 900, 560, cx, cy); frame_photo(img, ph, (90, 150, 990, 710), ang * .6); d = ImageDraw.Draw(img)
        y = 760
        y = para(d, L, y, t, cardo('Bold', int(64*s)), INK, int(72*s)) + 10
        y = para(d, L, y, fr, cardo('Regular', int(40*s)), INK, int(50*s)) + 16
        y = para(d, L, y, en, cardo('Italic', int(32*s)), SOFT, int(40*s)) + 6
        y = para(d, L, y, gr, cardo('Italic', int(32*s)), SOFT, int(40*s))
        if link: y += 18; d.text((L, y), link, font=fira('ExtraBold', 34), fill=RED); y += 46
        if y < 1300: break
    return img.convert('RGB'), y
def quiz(title, place, path, q, en, gr, opts, foot):
    for s in (1.0, .9, .82):
        img = Image.new('RGBA', (W, H), PAPER + (255,)); d = ImageDraw.Draw(img); header(d, title, place)
        ph = crop(path, 900, 330, .5, .5); frame_photo(img, ph, (90, 150, 990, 480), 0); d = ImageDraw.Draw(img)
        y = 530
        d.text((L, y), 'À toi de jouer !', font=fira('ExtraBold', 30), fill=RED); y += 48
        y = para(d, L, y, q, cardo('Bold', int(56*s)), INK, int(64*s)) + 6
        y = para(d, L, y, en, cardo('Italic', int(30*s)), SOFT, int(38*s))
        y = para(d, L, y, gr, cardo('Italic', int(30*s)), SOFT, int(38*s)) + 18
        for letter, opt in zip('ABC', opts):
            d.rounded_rectangle((L, y, R, y + 84), 16, fill=(255, 255, 255), outline=(214, 204, 186), width=2)
            d.text((L + 28, y + 16), letter + ')', font=cardo('Bold', 44), fill=RED)
            d.text((L + 100, y + 18), opt, font=cardo('Regular', 44), fill=INK); y += 100
        d.text((L, y + 6), foot, font=cardo('Italic', 32), fill=SOFT); y += 50
        if y < 1310: break
    return img.convert('RGB'), y
