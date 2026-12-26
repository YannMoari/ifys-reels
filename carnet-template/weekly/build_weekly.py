"""Le Carnet de la semaine (dimanche 12:00) : couverture + couvertures des Grands Carnets de la semaine + carte de fin.
Usage: python3 build_weekly.py spec.json OUTDIR   spec = {"date","label","days":[{"day","dest","img"}...]}"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
import cairocffi as cairo
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DMS = os.path.join(ROOT, 'music-template', 'fonts', 'DMSerif-normal.ttf')
FIRA = '/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-{}.ttf'
NAVY = (0x1B, 0x26, 0x44); CREAM = (0xF3, 0xEC, 0xE0); RED = (0xE0, 0x4B, 0x3A); VIOLET = (0x80, 0x69, 0xA8); GOLD = (0xF2, 0xC2, 0x4B)
W, H = 1080, 1350
def fira(w, n): return ImageFont.truetype(FIRA.format(w), n)
def ctext(d, y, t, f, col):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=col)
def mini_map(points, size=210):
    """Navy disc with France outline and one red pin per destination (mandatory map on covers)."""
    sys.path.insert(0, os.path.join(ROOT, 'map-template')); import mapcard as M
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size); ctx = cairo.Context(surf)
    ctx.arc(size / 2, size / 2, size / 2 - 2, 0, 6.2832); ctx.set_source_rgb(*[c / 255 for c in NAVY]); ctx.fill_preserve()
    ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(4); ctx.stroke()
    m = size * 0.16; P = M.Proj(-5.4, 9.8, 41.2, 51.2, (m, m, size - m, size - m))
    for f in M.load('metropole.geojson')['features']:
        M.poly_path(ctx, P, M.rings(f['geometry']))
    ctx.set_source_rgb(*[c / 255 for c in CREAM]); ctx.fill()
    for lat, lon in points:
        x, y = P(lon, lat); ctx.arc(x, y, size * 0.028, 0, 6.2832); ctx.set_source_rgb(*[c / 255 for c in RED]); ctx.fill_preserve()
        ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(1.5); ctx.stroke()
    return M.surface_to_pil(surf)
def main(spec_path, out):
    s = json.load(open(spec_path)); os.makedirs(out, exist_ok=True)
    base = os.path.dirname(os.path.abspath(spec_path))
    days = s['days']
    # cover
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 12), fill=VIOLET)
    d.rounded_rectangle((60, 60, 250, 112), 10, fill=RED); d.text((80, 68), 'IFYS', font=fira('Bold', 34), fill='white')
    d.text((270, 72), 'RENDEZ-VOUS DU DIMANCHE', font=fira('SemiBold', 28), fill=(220, 214, 235))
    ctext(d, 150, 'Le Carnet', ImageFont.truetype(DMS, 104), CREAM)
    ctext(d, 262, 'de la semaine', ImageFont.truetype(DMS, 104), GOLD)
    ctext(d, 390, s['label'], fira('SemiBold', 34), (220, 214, 235))
    ctext(d, 436, 'This week in France · Η εβδομάδα στη Γαλλία', fira('Regular', 28), (180, 176, 200))
    tw, th, gap = 270, 337, 36; x0 = (W - 3 * tw - 2 * gap) // 2; y0 = 505
    for i, dd in enumerate(days[:6]):
        t = Image.open(os.path.join(base, dd['img'])).convert('RGB').resize((tw, th))
        x = x0 + (i % 3) * (tw + gap); y = y0 + (i // 3) * (th + 56)
        im.paste(t, (x, y)); d.rectangle((x, y, x + tw - 1, y + th - 1), outline=CREAM, width=3)
        lab = f"{dd['day']} · {dd['dest']}"; f = fira('SemiBold', 24)
        while d.textlength(lab, font=f) > tw and f.size > 16: f = fira('SemiBold', f.size - 1)
        d.text((x + (tw - d.textlength(lab, font=f)) / 2, y + th + 12), lab, font=f, fill=CREAM)
    mm = mini_map([tuple(x['latlon']) for x in days if 'latlon' in x]); im.paste(mm, (W - 230, 22), mm)
    ctext(d, H - 58, 'Glisse → · Swipe → · Σύρε →', fira('SemiBold', 30), GOLD)
    im.save(os.path.join(out, 'weekly-01.jpg'), quality=92)
    for i, dd in enumerate(days):
        Image.open(os.path.join(base, dd['img'])).convert('RGB').save(os.path.join(out, f'weekly-{i+2:02d}.jpg'), quality=92)
    # closing card
    im = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 12), fill=VIOLET)
    ctext(d, 330, 'Et toi ?', ImageFont.truetype(DMS, 120), NAVY)
    ctext(d, 500, 'Ta destination préférée', ImageFont.truetype(DMS, 72), NAVY)
    ctext(d, 590, 'de la semaine ?', ImageFont.truetype(DMS, 72), NAVY)
    ctext(d, 720, 'Your favourite destination of the week?', fira('SemiBold', 34), (90, 90, 110))
    ctext(d, 770, 'Ο αγαπημένος σου προορισμός της εβδομάδας;', fira('SemiBold', 32), (90, 90, 110))
    ctext(d, 900, 'Réponds en commentaire 👇'.replace('👇', ''), fira('Bold', 38), RED)
    ctext(d, 1180, 'Tous les Grands Carnets sont dans notre fil · @ifys_nicosia', fira('SemiBold', 28), NAVY)
    im.save(os.path.join(out, f'weekly-{len(days)+2:02d}.jpg'), quality=92)
    print('ok', len(days) + 2, 'slides')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
