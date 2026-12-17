#!/usr/bin/env python3
"""« La carte IFYS » promo visuals v2 (17/12/2026): France without Cyprus, numbered pins,
and the three big cities (Paris, Lyon, Marseille) drawn as zoom bubbles with their arrondissements,
like the interactive map (tap a city -> its arrondissements -> tap a pin).
   python3 carte/promo2.py places.json cities.json      (outputs carte-v2-*.jpg next to this file)"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'map-template'))
import mapcard as M
import cairocffi as cairo
from PIL import Image, ImageDraw

places = json.load(open(sys.argv[1])); cities = json.load(open(sys.argv[2]))
CITY = {'paris': ('Paris', 48.8566, 2.3522, 20), 'lyon': ('Lyon', 45.764, 4.8357, 9), 'marseille': ('Marseille', 43.2965, 5.3698, 16)}
ORD = lambda n: '1er' if n == 1 else f'{n}e'
seen_arr = {(p['city'], p['arr']) for p in places if p.get('city')}
seen_dept = {p['dept_code'] for p in places if p.get('dept_code')}

def draw(W, H, box, bubbles):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    ctx.set_source_rgb(*M.CREAM); ctx.paint()
    P = M.Proj(-5.4, 9.8, 41.2, 51.2, box)
    for f in M.load('departements.geojson')['features']:
        M.poly_path(ctx, P, M.rings(f['geometry'])); on = f['properties']['code'] in seen_dept
        ctx.set_source_rgba(*(M.RED if on else M.LAND), 0.45 if on else 1); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, .9); ctx.set_line_width(1.4); ctx.stroke()
    for f in M.load('metropole.geojson')['features']:
        M.poly_path(ctx, P, M.rings(f['geometry'])); ctx.set_source_rgba(*M.NAVY, .9); ctx.set_line_width(3); ctx.stroke()
    # bubbles: dashed leader from the city to its bubble, then the city's own map
    for cid, (bx, by, br) in bubbles.items():
        name, lat, lon, _ = CITY[cid]; x, y = P(lon, lat)
        ctx.save(); ctx.set_dash([7, 7]); ctx.set_source_rgba(*M.NAVY, .55); ctx.set_line_width(2.5)
        ctx.move_to(x, y); ctx.line_to(bx - br * math.cos(math.atan2(by - y, bx - x)), by - br * math.sin(math.atan2(by - y, bx - x))); ctx.stroke(); ctx.restore()
        ctx.arc(x, y, 9, 0, 2 * math.pi); ctx.set_source_rgb(*M.NAVY); ctx.fill_preserve(); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(3); ctx.stroke()
        ctx.arc(bx, by, br + 6, 0, 2 * math.pi); ctx.set_source_rgb(*M.NAVY); ctx.fill()
        ctx.arc(bx, by, br, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill()
        feats = [f for f in cities['features'] if f['properties']['city'] == cid]
        lons = [c[0] for f in feats for poly in M.rings(f['geometry']) for ring in poly for c in ring]
        lats = [c[1] for f in feats for poly in M.rings(f['geometry']) for ring in poly for c in ring]
        ctx.save(); ctx.arc(bx, by, br, 0, 2 * math.pi); ctx.clip()
        k = br * 0.80
        Q = M.Proj(min(lons), max(lons), min(lats), max(lats), (bx - k, by - k, bx + k, by + k))
        for f in feats:
            n = f['properties']['n']; on = (cid, n) in seen_arr
            M.poly_path(ctx, Q, M.rings(f['geometry']))
            ctx.set_source_rgb(*(M.RED if on else M.LAND)); ctx.fill_preserve()
            ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(2); ctx.stroke()
            if on:
                cx, cy = Q(*M.centroid(M.rings(f['geometry']))); M.draw_pin(ctx, cx, cy + 2, 40)
        ctx.restore()
    pins = []
    for i, p in enumerate(places):
        if p.get('city'): pins.append((None, None, i + 1, p)); continue
        x, y = P(p['lon'], p['lat']); M.draw_pin(ctx, x, y, 84); pins.append((x, y, i + 1, p))
    img = M.surface_to_pil(surf); d = ImageDraw.Draw(img)
    for x, y, n, p in pins:
        if x is None: continue
        M.text_c(d, (x, y - 80), str(n), M.font('Montserrat.ttf', 30, 'Black'), M.rgb(M.RED))
        M.tag(d, x, y + 30, p['name'], M.font('Montserrat.ttf', 26, 'Bold'), (255, 255, 255, 240), M.rgb(M.NAVY), pad=(14, 7))
    for cid, (bx, by, br) in bubbles.items():
        name, _, _, total = CITY[cid]
        here = [(n, p) for n, p in ((i + 1, p) for i, p in enumerate(places)) if p.get('city') == cid]
        M.text_c(d, (bx, by + br + 30), name, M.font('Playfair.ttf', 40, 'Black'), M.rgb(M.NAVY))
        sub = ' · '.join(f'N°{n} {ORD(p["arr"])}' for n, p in here) if here else f'{total} arrondissements'
        M.text_c(d, (bx, by + br + 64), sub, M.font('Montserrat.ttf', 24, 'Bold'), M.rgb(M.RED if here else M.GREY))
    return img, d

def titles(d, W, y0, big):
    M.text_c(d, (W / 2, y0), 'La carte IFYS', M.font('Playfair.ttf', big, 'Black'), M.rgb(M.NAVY))
    M.text_c(d, (W / 2, y0 + 90), 'La France, pin après pin', M.font('Montserrat.ttf', 38, 'Bold'), M.rgb(M.RED))
    M.text_c(d, (W / 2, y0 + 140), 'France, pin by pin  ·  Η Γαλλία, πινέζα-πινέζα', M.font('NotoSans.ttf', 30), M.rgb(M.GREY))

def how(d, W, y):
    M.text_c(d, (W / 2, y), 'Paris, Lyon, Marseille : touchez la ville, puis l\'arrondissement', M.font('Montserrat.ttf', 30, 'Bold'), M.rgb(M.NAVY))
    M.text_c(d, (W / 2, y + 42), 'Tap a city, then a district  ·  Πάτησε μια πόλη, μετά μια συνοικία', M.font('NotoSans.ttf', 26, 'Medium'), M.rgb(M.GREY))

BUB_F = {'paris': (875, 400, 100), 'lyon': (875, 675, 88), 'marseille': (875, 945, 88)}
for kind, cta, cta2 in (('ig', 'La carte interactive → lien dans la bio', 'Interactive map: link in bio  ·  Χάρτης: link in bio'),
                        ('fb', 'La carte interactive → clique sur le lien', 'Interactive map: click the link  ·  Πάτησε τον σύνδεσμο')):
    img, d = draw(1080, 1350, (30, 300, 690, 1110), BUB_F)
    titles(d, 1080, 100, 100)
    how(d, 1080, 1185)
    M.tag(d, 540, 1282, cta, M.font('Montserrat.ttf', 34, 'ExtraBold'), M.rgb(M.NAVY), (255, 255, 255, 255), pad=(26, 14))
    img.convert('RGB').save(os.path.join(HERE, f'carte-v2-post-{kind}.jpg'), quality=93)

img, d = draw(1080, 1920, (10, 320, 720, 1270), {'paris': (885, 460, 112), 'lyon': (885, 780, 100), 'marseille': (885, 1080, 100)})
titles(d, 1080, 140, 110)
how(d, 1080, 1320)
M.text_c(d, (540, 1430), 'Touche le lien', M.font('Montserrat.ttf', 56, 'ExtraBold'), M.rgb(M.RED))
M.text_c(d, (540, 1494), 'Tap the link  ·  Πάτησε τον σύνδεσμο', M.font('NotoSans.ttf', 34, 'Medium'), M.rgb(M.NAVY))
d.rounded_rectangle([190, 1550, 890, 1690], radius=34, outline=M.rgb(M.RED), width=5)
M.footer(d, dict(W=1080, foot=1840))
img.convert('RGB').save(os.path.join(HERE, 'carte-v2-story.jpg'), quality=93)
print('ok')
