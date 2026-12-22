#!/usr/bin/env python3
"""IFYS Reel cover « le rêve » – sell a piece of France while teaching French.
Photo fades into night blue; one French dream phrase, its pronunciation for English speakers, English · Greek.
Top: IFYS chip + location pill + MANDATORY mini map (France, featured département in red, exact pin). Numbered set 1/3 · 2/3 · 3/3 so a grid row = one place.
   python3 cover-template/cover.py spec.json   (one object or a list; see README.md)"""
import json, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'map-template'))
import mapcard as M
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageOps, ImageFilter

NIGHT = (0.07, 0.13, 0.23)
SLOTS = {'lieux': 'LIEUX', 'activites': 'ACTIVITÉS', 'saveurs': 'SAVEURS', 'marche': 'LE MARCHÉ',
         'famille': 'EN FAMILLE', 'insolite': 'INSOLITE', 'culture': 'CULTURE',
         'carnet': 'LE CARNET', 'musique': 'MUSIQUE'}
W, H, PH = 1080, 1920, 1300
CREAM = (246, 239, 227, 255)

def fit_font(d, text, name, weight, size, maxw, minsize=40):
    while size > minsize and d.textlength(text, font=M.font(name, size, weight)) > maxw: size -= 3
    return M.font(name, size, weight)

def brand_chip(d, loc, x=60, y=280):
    """Navy « IFYS » chip joined to the white location pill: IFYS ● Saint-Germain · Paris 6e"""
    fb = M.font('Montserrat.ttf', 36, 'ExtraBold'); fl = M.font('Montserrat.ttf', 34, 'Bold')
    bw = d.textlength('IFYS', font=fb) + 56; px = x + bw
    size = 34
    while px + d.textlength(loc, font=fl) + 92 > MAP_BOX[0] - 20 and size > 22:   # never overlap the mandatory map
        size -= 2; fl = M.font('Montserrat.ttf', size, 'Bold')
    tw = d.textlength(loc, font=fl)
    if px + tw + 92 > MAP_BOX[0] - 20: raise SystemExit(f"COVER REFUSED: location « {loc} » too long, it would overlap the map")
    d.rounded_rectangle([px - 36, y, px + tw + 92, y + 72], radius=36, fill=(255, 255, 255, 240))
    d.ellipse([px + 24, y + 22, px + 52, y + 50], fill=M.rgb(M.RED)); d.text((px + 66, y + 36), loc, font=fl, fill=M.rgb(M.NAVY), anchor='lm')
    d.rounded_rectangle([x, y, px + 8, y + 72], radius=36, fill=M.rgb(M.NAVY))
    w1 = d.textlength('IFY', font=fb); w2 = d.textlength('S', font=fb); tx = x + (bw + 8 - w1 - w2) / 2
    d.text((tx, y + 37), 'IFY', font=fb, fill=(255, 255, 255, 255), anchor='lm'); d.text((tx + w1, y + 37), 'S', font=fb, fill=M.rgb(M.RED), anchor='lm')

# ---- Mandatory cover map component (permanent branding rule, Stephanie 22/12/2026) -------------------
# Same size, position and style on every cover: top-right, 260x260 px at (790, 250), France outline,
# the featured département filled in red, exact location pin. Never overlaps the chip, title or text.
MAP_BOX = (790, 250, 260)            # x, y, size  (chip must end before x=770; bottom text starts at y=1100)
FR_BOUNDS = (-5.2, 9.6, 41.3, 51.1)  # metropolitan France + Corsica

def require_map_fields(s):
    """A cover cannot be built without a correct map: lat/lon inside France and the département code."""
    miss = [k for k in ('lat', 'lon', 'dept_code') if s.get(k) in (None, '')]
    if miss: raise SystemExit(f"COVER REFUSED ({s.get('out')}): map fields missing {miss} – the map is mandatory on every Reel cover")
    lo0, lo1, la0, la1 = FR_BOUNDS
    if not (lo0 <= float(s['lon']) <= lo1 and la0 <= float(s['lat']) <= la1):
        raise SystemExit(f"COVER REFUSED ({s.get('out')}): {s['lat']},{s['lon']} is outside the map area")
    codes = {f['properties']['code'] for f in M.load('departements.geojson')['features']}
    if str(s['dept_code']) not in codes:
        raise SystemExit(f"COVER REFUSED ({s.get('out')}): unknown département code {s['dept_code']}")

def mini_map(img, s):
    x0, y0, sz = MAP_BOX
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sz, sz); ctx = cairo.Context(surf)
    # discreet backing disc so the map stays readable on bright photos
    ctx.arc(sz / 2, sz / 2, sz / 2 - 2, 0, 2 * math.pi); ctx.set_source_rgba(0.03, 0.06, 0.12, 0.28); ctx.fill()
    P = M.Proj(*FR_BOUNDS, (26, 26, sz - 26, sz - 26))
    for f in M.load('metropole.geojson')['features']: M.poly_path(ctx, P, M.rings(f['geometry']))
    ctx.set_source_rgba(1, 1, 1, 0.18); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.set_line_width(3); ctx.stroke()
    for f in M.load('departements.geojson')['features']:          # the featured area
        if f['properties']['code'] == str(s['dept_code']):
            M.poly_path(ctx, P, M.rings(f['geometry'])); ctx.set_source_rgba(*M.RED, 0.75); ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(1.5); ctx.stroke()
    x, y = P(float(s['lon']), float(s['lat']))
    ctx.arc(x, y, 18, 0, 2 * math.pi); ctx.set_source_rgba(*M.RED, 0.35); ctx.fill()
    ctx.arc(x, y, 9, 0, 2 * math.pi); ctx.set_source_rgb(*M.RED); ctx.fill()
    ctx.arc(x, y, 9, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(3); ctx.stroke()
    mp = M.surface_to_pil(surf); img.paste(mp, (x0, y0), mp)

def cover(s):
    require_map_fields(s)
    photo = Image.open(s['photo']).convert('RGB')
    if s.get('crop'): photo = photo.crop(tuple(s['crop']))
    photo = ImageOps.fit(photo, (W, PH), centering=(0.5, s.get('focus_y', 0.5)))
    img = Image.new('RGB', (W, H), tuple(int(v * 255) for v in NIGHT)); img.paste(photo, (0, 0))
    # soft fade photo -> night (bottom 420 px of the photo)
    fade = Image.new('L', (1, 420)); [fade.putpixel((0, i), int(255 * (i / 419) ** 1.6)) for i in range(420)]
    night = Image.new('RGB', (W, 420), tuple(int(v * 255) for v in NIGHT))
    img.paste(night, (0, PH - 420), fade.resize((W, 420)))
    # top shade for the pill/map legibility
    top = Image.new('L', (1, 520)); [top.putpixel((0, i), int(150 * (1 - i / 519) ** 2)) for i in range(520)]
    img.paste(Image.new('RGB', (W, 520), (8, 14, 26)), (0, 0), top.resize((W, 520)))
    # MANDATORY mini map (RULE 22/12: every Reel cover, every category) – drawn by the shared component below
    mini_map(img, s)
    d = ImageDraw.Draw(img, 'RGBA')
    # IFYS chip + location pill (top left) – the brand must be on every cover
    brand_chip(d, s['loc'])
    # bottom block (inside the grid crop: y < 1680)
    lab = f"{s.get('part', '')}  ·  {SLOTS[s['slot']]}".strip(' ·')
    M.text_c(d, (W / 2, 1150), lab, M.font('Montserrat.ttf', 34, 'ExtraBold'), (255, 255, 255, 210))
    d.line([W / 2 - 40, 1185, W / 2 + 40, 1185], fill=M.rgb(M.RED), width=4)
    tf = fit_font(d, s['fr'], 'Playfair.ttf', 'Black', 112, W - 110)
    M.text_c(d, (W / 2, 1290), s['fr'], tf, CREAM)
    if s.get('say'):
        M.text_c(d, (W / 2, 1395), '/ ' + s['say'] + ' /', fit_font(d, '/ ' + s['say'] + ' /', 'Montserrat.ttf', 'Medium', 38, W - 140, 28), (255, 205, 196, 255))
    M.text_c(d, (W / 2, 1480), s['en'], fit_font(d, s['en'], 'NotoSans.ttf', 'SemiBold', 40, W - 140, 28), (255, 255, 255, 235))
    M.text_c(d, (W / 2, 1540), s['gr'], fit_font(d, s['gr'], 'NotoSans.ttf', 'Medium', 36, W - 140, 26), (255, 255, 255, 185))
    M.text_c(d, (W / 2, 1625), 'IFYS · @ifys_nicosia', M.font('Montserrat.ttf', 26, 'Bold'), (255, 255, 255, 130))
    img.save(s['out'], quality=92)
    return s['out']

if __name__ == '__main__':
    sp = json.load(open(sys.argv[1]))
    for s in (sp if isinstance(sp, list) else [sp]): print(cover(s))
