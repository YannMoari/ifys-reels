#!/usr/bin/env python3
"""IFYS Reel cover: photo on top, navy band with the place, so the Instagram grid reads like a catalogue.
   python3 cover-template/cover.py spec.json   (spec: see README.md)"""
import json, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'map-template'))
import mapcard as M
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageOps

SLOTS = {'lieux': ('LIEUX', (0.965, 0.937, 0.890), M.NAVY), 'activites': ('ACTIVITÉS', M.TEAL, (1, 1, 1)),
         'saveurs': ('SAVEURS', M.RED, (1, 1, 1)), 'marche': ('LE MARCHÉ', (0.788, 0.604, 0.18), M.NAVY),
         'famille': ('EN FAMILLE', (0.11, 0.55, 0.45), (1, 1, 1)), 'insolite': ('INSOLITE', (0.5, 0.3, 0.7), (1, 1, 1))}
W, H, BAND = 1080, 1920, 1150

def cover(spec):
    photo = Image.open(spec['photo']).convert('RGB')
    if spec.get('crop'): photo = photo.crop(tuple(spec['crop']))
    photo = ImageOps.fit(photo, (W, BAND), centering=(0.5, spec.get('focus_y', 0.5)))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    ctx.set_source_rgb(*M.NAVY); ctx.paint()
    # mini France with the pin (right of the first band row)
    P = M.Proj(-5.2, 9.6, 41.3, 51.1, (800, BAND + 40, 1030, BAND + 250))
    ctx.new_path()
    for f in M.load('metropole.geojson')['features']: M.poly_path(ctx, P, M.rings(f['geometry']))
    ctx.set_source_rgba(1, 1, 1, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(2.5); ctx.stroke()
    x, y = P(spec['lon'], spec['lat'])
    ctx.arc(x, y, 22, 0, 2 * math.pi); ctx.set_source_rgba(*M.RED, 0.35); ctx.fill()
    ctx.arc(x, y, 11, 0, 2 * math.pi); ctx.set_source_rgb(*M.RED); ctx.fill()
    ctx.arc(x, y, 11, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(3); ctx.stroke()
    img = M.surface_to_pil(surf).convert('RGB'); img.paste(photo, (0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, BAND - 8, W, BAND], fill=M.rgb(M.RED))
    label, bg, fg = SLOTS[spec['slot']]
    if spec.get('part'): label = f"{label} · {spec['part']}"
    M.tag(d, 70, BAND + 115, label, M.font('Montserrat.ttf', 44, 'Black'), M.rgb(bg), M.rgb(fg), pad=(30, 16), anchor='left')
    if spec.get('date_label'):
        d.text((72, BAND + 200), spec['date_label'], font=M.font('Montserrat.ttf', 34, 'SemiBold'), fill=(255, 255, 255, 190), anchor='lm')
    name = spec['place']; size = 120
    while size > 60 and d.textlength(name, font=M.font('Playfair.ttf', size, 'Black')) > W - 120: size -= 4
    M.text_c(d, (W / 2, BAND + 345), name, M.font('Playfair.ttf', size, 'Black'), (255, 255, 255, 255))
    sub = spec.get('sub', '')
    f = M.font('Montserrat.ttf', 38, 'Bold'); tw = d.textlength(sub, font=f); x0 = W / 2 - (tw + 46) / 2
    d.ellipse([x0, BAND + 432, x0 + 26, BAND + 458], fill=M.rgb(M.RED))
    d.text((x0 + 46, BAND + 445), sub, font=f, fill=M.rgb((0.965, 0.937, 0.890)), anchor='lm')
    d.text((W / 2, BAND + 690), 'IFYS · @ifys_nicosia', font=M.font('Montserrat.ttf', 28, 'Bold'), fill=(255, 255, 255, 150), anchor='mm')
    img.save(spec['out'], quality=92)
    return spec['out']

if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    for s in (specs if isinstance(specs, list) else [specs]): print(cover(s))
