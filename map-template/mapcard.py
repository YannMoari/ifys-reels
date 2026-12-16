#!/usr/bin/env python3
"""IFYS map card generator.

Usage:
  python3 mapcard.py config.json            -> PNG cards (story 1080x1920 + feed 1080x1350)
  python3 mapcard.py config.json --video    -> also a 3 s pin-drop MP4 for the Reel opener

Config (France mode):
  {"mode":"france","place":"Gavarnie","lat":42.733,"lon":-0.009,
   "dept_code":"65","region":"Occitanie",
   "facts":["2h from Toulouse","Spain is next door"], "mystery":false, "out":"out/gavarnie"}
Config (Paris mode):
  {"mode":"paris","arr":6,"title":"Saint-Germain-des-Prés","subtitle":"Odéon",
   "spots":[{"name":"Café de Flore","lat":48.854,"lon":2.3325}],
   "facts":["Rive gauche, south of the Seine"], "out":"out/paris-6e"}
"""
import json, math, os, sys, subprocess, shutil
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda f: os.path.join(HERE, 'data', f)
F = lambda f: os.path.join(HERE, 'fonts', f)

CREAM = (0.965, 0.937, 0.890)
LAND = (0.905, 0.867, 0.795)
NAVY = (0.122, 0.227, 0.373)
RED = (0.824, 0.271, 0.231)
WATER = (0.50, 0.66, 0.80)
GREY = (0.45, 0.45, 0.48)
TEAL = (0.11, 0.55, 0.45)
PARIS = (48.8566, 2.3522)
CYPRUS_LEN_KM = 225  # Cape Andreas -> Paphos, straight line

def rgb(c, a=255): return tuple(int(v * 255) for v in c) + (a,)

def font(name, size, weight='Regular'):
    f = ImageFont.truetype(F(name), size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f

def load(f): return json.load(open(D(f)))

def rings(geom):
    if geom['type'] == 'Polygon': return [geom['coordinates']]
    if geom['type'] == 'MultiPolygon': return geom['coordinates']
    return []

def lines(geom):
    if geom['type'] == 'LineString': return [geom['coordinates']]
    if geom['type'] == 'MultiLineString': return geom['coordinates']
    return []

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))

class Proj:
    def __init__(self, lon0, lon1, lat0, lat1, box):
        self.k = math.cos(math.radians((lat0 + lat1) / 2))
        x0, y0, x1, y1 = box
        w, h = (lon1 - lon0) * self.k, (lat1 - lat0)
        self.s = min((x1 - x0) / w, (y1 - y0) / h)
        self.ox = x0 + ((x1 - x0) - w * self.s) / 2 - lon0 * self.k * self.s
        self.oy = y0 + ((y1 - y0) - h * self.s) / 2 + lat1 * self.s
    def __call__(self, lon, lat):
        return self.ox + lon * self.k * self.s, self.oy - lat * self.s
    def px_per_km(self): return self.s / 111.2

def poly_path(ctx, P, polys):
    for poly in polys:
        for ring in poly:
            for i, (lo, la) in enumerate(ring):
                x, y = P(lo, la)
                (ctx.move_to if i == 0 else ctx.line_to)(x, y)
            ctx.close_path()

def centroid(polys):
    A = cx = cy = 0
    for poly in polys:
        r = poly[0]
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            c = x1 * y2 - x2 * y1; A += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
    return (cx / (3 * A), cy / (3 * A)) if A else r[0]

def draw_pin(ctx, x, y, size, alpha=1.0, mark=None):
    """Teardrop pin with its tip at (x, y)."""
    r = size * 0.42
    cy = y - size * 0.95
    ctx.save()
    # soft shadow
    ctx.set_source_rgba(0, 0, 0, 0.18 * alpha)
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.35); ctx.arc(0, 0, r * 0.8, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.move_to(x, y)
    ctx.curve_to(x - r * 0.35, cy + r * 1.2, x - r, cy + r * 0.55, x - r, cy)
    ctx.arc(x, cy, r, math.pi, 0)
    ctx.curve_to(x + r, cy + r * 0.55, x + r * 0.35, cy + r * 1.2, x, y)
    ctx.close_path()
    ctx.set_source_rgba(*RED, alpha); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, alpha); ctx.set_line_width(size * 0.06); ctx.stroke()
    ctx.arc(x, cy, r * 0.42, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, alpha); ctx.fill()
    ctx.restore()
    return (x, cy, r)

def surface_to_pil(surf):
    surf.flush()
    w, h = surf.get_width(), surf.get_height()
    return Image.frombuffer('RGBA', (w, h), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).copy()

def text_c(d, xy, s, f, fill, anchor='mm'): d.text(xy, s, font=f, fill=fill, anchor=anchor)

def tag(d, x, y, s, f, bg, fg, pad=(22, 12), anchor='center'):
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    x0 = x - w / 2 if anchor == 'center' else x
    d.rounded_rectangle([x0, y - h / 2, x0 + w, y + h / 2], radius=h / 2, fill=bg)
    d.text((x0 + w / 2, y), s, font=f, fill=fg, anchor='mm')

# ---------------------------------------------------------------- layouts
LAYOUTS = {
    'story': dict(W=1080, H=1920, head=150, map=(50, 290, 1030, 1260), panel=1330, foot=1840),
    'feed':  dict(W=1080, H=1350, head=95, map=(70, 190, 1010, 900), panel=950, foot=1300),
}

def header(d, L, fr, en_gr):
    text_c(d, (L['W'] / 2, L['head']), fr, font('Montserrat.ttf', 46, 'ExtraBold'), rgb(NAVY))
    text_c(d, (L['W'] / 2, L['head'] + 58), en_gr, font('NotoSans.ttf', 32, 'Regular'), rgb(GREY))

def footer(d, L):
    text_c(d, (L['W'] / 2, L['foot']), 'IFYS · French Institute Nicosia · @ifys_nicosia',
           font('Montserrat.ttf', 26, 'SemiBold'), rgb(NAVY, 170))

def bullets(d, L, y, facts, size=36, gap=56):
    f = font('Montserrat.ttf', size, 'Medium')
    for s in facts:
        w = d.textlength(s, font=f)
        x = L['W'] / 2 - (w + 34) / 2
        d.ellipse([x, y - 9, x + 18, y + 9], fill=rgb(RED))
        d.text((x + 34, y), s, font=f, fill=rgb(NAVY), anchor='lm')
        y += gap
    return y

# ---------------------------------------------------------------- France
def france_base(cfg, L):
    W, H = L['W'], L['H']
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*CREAM); ctx.paint()
    P = Proj(-5.4, 9.8, 41.2, 51.2, L['map'])
    depts = load('departements.geojson')['features']
    hl = str(cfg.get('dept_code', '')) if not cfg.get('mystery') else ''
    for f in depts:
        poly_path(ctx, P, rings(f['geometry']))
        on = f['properties']['code'] == hl
        ctx.set_source_rgba(*(RED if on else LAND), 0.38 if on else 1); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(1.4); ctx.stroke()
    for f in load('metropole.geojson')['features']:
        poly_path(ctx, P, rings(f['geometry']))
        ctx.set_source_rgba(*NAVY, 0.9); ctx.set_line_width(3.2); ctx.stroke()
    if hl:
        for f in depts:
            if f['properties']['code'] == hl:
                poly_path(ctx, P, rings(f['geometry']))
                ctx.set_source_rgba(*RED, 1); ctx.set_line_width(3); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.save(); ctx.new_path()
    for f in load('metropole.geojson')['features']: poly_path(ctx, P, rings(f['geometry']))
    ctx.clip()
    for f in load('rivers.geojson')['features']:
        if f['properties']['name'] == 'Rhine': continue
        for ln in lines(f['geometry']):
            ctx.new_path()
            for i, (lo, la) in enumerate(ln):
                (ctx.move_to if i == 0 else ctx.line_to)(*P(lo, la))
            ctx.set_source_rgba(*WATER, 0.9); ctx.set_line_width(2.6); ctx.stroke()
    ctx.restore()
    # Cyprus at the same scale, in the Bay of Biscay
    clat, clon = 35.1, 33.4
    ppk = P.px_per_km()
    ax, ay = P(-3.9, 45.4)
    ctx.new_path()
    for poly in rings(load('cyprus.geojson')['features'][0]['geometry']):
        for i, (lo, la) in enumerate(poly[0]):
            x = ax + (lo - clon) * 111.2 * math.cos(math.radians(la)) * ppk
            y = ay - (la - clat) * 111.2 * ppk
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        ctx.close_path()
    ctx.set_source_rgba(*TEAL, 0.9); ctx.fill_preserve()
    ctx.set_source_rgba(*TEAL, 0.9); ctx.set_line_width(1.5); ctx.stroke()
    surf.flush()
    return surf, P, (ax, ay)

def france_card(cfg, L, pin_t=1.0, text_t=1.0, base=None):
    surf, P, cyp_xy = base or france_base(cfg, L)
    W, H = L['W'], L['H']
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(out); ctx.set_source_surface(surf); ctx.paint()
    px, py = P(PARIS[1], PARIS[0])
    tx, ty = P(cfg['lon'], cfg['lat'])
    mystery = cfg.get('mystery')
    # dashed Paris -> place line
    if not mystery and pin_t > 0.6:
        a = min(1, (pin_t - 0.6) / 0.4)
        ctx.set_dash([10, 10]); ctx.set_line_width(3)
        ctx.set_source_rgba(*RED, 0.85 * a)
        ctx.move_to(px, py); ctx.line_to(px + (tx - px) * a, py + (ty - py) * a); ctx.stroke(); ctx.set_dash([])
    ctx.arc(px, py, 9, 0, 2 * math.pi); ctx.set_source_rgb(*NAVY); ctx.fill()
    ctx.arc(px, py, 9, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(3); ctx.stroke()
    # pulse rings + pin (drop with bounce)
    if pin_t > 0:
        t = min(pin_t, 1.0)
        drop = 1 - t
        bounce = abs(math.sin(t * math.pi * 2.2)) * (1 - t) * 0.3
        y = ty - (drop * 380 + bounce * 80)
        if t >= 0.92:
            for k in range(3):
                rr = 16 + ((t - 0.92) / 0.08 * 60 + k * 26) % 78
                ctx.arc(tx, ty, rr, 0, 2 * math.pi)
                ctx.set_source_rgba(*RED, max(0, 0.55 - rr / 160)); ctx.set_line_width(4); ctx.stroke()
        draw_pin(ctx, tx, y, 92, alpha=min(1, t * 3))
    img = surface_to_pil(out)
    d = ImageDraw.Draw(img)
    header(d, L, 'OÙ SOMMES-NOUS ?', 'Where are we?  ·  Πού είμαστε;')
    d.text((px + 18, py - 4), 'Paris', font=font('Montserrat.ttf', 30, 'Bold'), fill=rgb(NAVY), anchor='lm')
    d.text((cyp_xy[0], cyp_xy[1] + 72), 'Cyprus, same scale', font=font('Montserrat.ttf', 22, 'SemiBold'),
           fill=rgb(TEAL), anchor='mm')
    d.text((cyp_xy[0], cyp_xy[1] + 100), 'Κύπρος', font=font('NotoSans.ttf', 22, 'Medium'), fill=rgb(TEAL), anchor='mm')
    if mystery and pin_t >= 1:
        text_c(d, (tx, ty - 87), '?', font('Montserrat.ttf', 44, 'Black'), rgb(RED))
    # panel
    if text_t > 0:
        a = int(255 * min(1, text_t))
        y = L['panel']
        dist = km(PARIS, (cfg['lat'], cfg['lon']))
        if mystery:
            text_c(d, (W / 2, y + 40), 'Devine où on est ?', font('Playfair.ttf', 92, 'Black'), rgb(NAVY, a))
            text_c(d, (W / 2, y + 125), 'Guess where we are  ·  Μάντεψε πού είμαστε', font('NotoSans.ttf', 32), rgb(GREY, a))
            facts = (['Right in the heart of Paris'] if dist < 15 else [f'{round(dist, -1):.0f} km from Paris']) + cfg.get('clues', [])
        else:
            name_f = font('Playfair.ttf', 112 if len(cfg['place']) < 13 else 84, 'Black')
            text_c(d, (W / 2, y + 40), cfg['place'], name_f, rgb(NAVY, a))
            sub = cfg.get('dept_name') or ''
            if cfg.get('dept_code'): sub = f"{sub} ({cfg['dept_code']})".strip()
            if cfg.get('region'): sub = f"{sub}  ·  {cfg['region']}"
            text_c(d, (W / 2, y + 135), sub, font('Montserrat.ttf', 36, 'SemiBold'), rgb(RED, a))
            n = dist / CYPRUS_LEN_KM
            ruler = (f'≈ crossing Cyprus {round(n)} times' if n >= 1.5 else
                     'about the length of Cyprus' if n >= 0.7 else 'less than Nicosia → Limassol')
            facts = [f'{round(dist, -1):.0f} km from Paris  ({ruler})'] + cfg.get('facts', [])
        if L['H'] < 1500: facts = facts[:3]
        bullets(d, L, y + (215 if L['H'] > 1500 else 205), facts, size=34 if L['H'] > 1500 else 30,
                gap=58 if L['H'] > 1500 else 48)
    footer(d, L)
    return img

# ---------------------------------------------------------------- Paris
LANDMARKS = [("Tour Eiffel", 48.8584, 2.2945), ("Notre-Dame", 48.8530, 2.3499),
             ("Sacré-Cœur", 48.8867, 2.3431), ("Arc de Triomphe", 48.8738, 2.2950)]
# Seine centreline through Paris (east -> west), hand-traced
SEINE = [(2.4160, 48.8205), (2.4020, 48.8290), (2.3880, 48.8355), (2.3760, 48.8410), (2.3660, 48.8460),
         (2.3570, 48.8500), (2.3500, 48.8540), (2.3420, 48.8572), (2.3330, 48.8598), (2.3230, 48.8627),
         (2.3135, 48.8640), (2.3010, 48.8640), (2.2935, 48.8597), (2.2875, 48.8552), (2.2800, 48.8505),
         (2.2735, 48.8460), (2.2690, 48.8400), (2.2600, 48.8360), (2.2530, 48.8340)]

def seine(ctx, P, width):
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path()
    for i, (lo, la) in enumerate(SEINE):
        (ctx.move_to if i == 0 else ctx.line_to)(*P(lo, la))
    ctx.set_source_rgba(*WATER, 1); ctx.set_line_width(width); ctx.stroke(); ctx.restore()

def arr_polys(arrs, n): return [p for f in arrs if f['properties']['num'] == n for p in rings(f['geometry'])]

def paris_base(cfg, L):
    W, H = L['W'], L['H']
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*CREAM); ctx.paint()
    arrs = load('paris_arr.geojson')['features']
    hl = cfg['arr'] if isinstance(cfg['arr'], list) else [cfg['arr']]
    P = Proj(2.222, 2.472, 48.812, 48.904, L['map'])
    for f in arrs:
        poly_path(ctx, P, rings(f['geometry']))
        on = f['properties']['num'] in hl
        ctx.set_source_rgba(*(RED if on else LAND), 1); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, 1); ctx.set_line_width(3); ctx.stroke()
    ctx.save(); ctx.new_path()
    for f in arrs: poly_path(ctx, P, rings(f['geometry']))
    ctx.clip(); seine(ctx, P, 14); ctx.restore()
    for n in hl:   # redraw highlight above the river, semi-transparent so the Seine shows
        poly_path(ctx, P, arr_polys(arrs, n)); ctx.set_source_rgba(*RED, 0.55); ctx.fill()
    zoom = None
    if L.get('zoom'):
        # mini France
        fx0, fy0, fx1, fy1 = L['france']
        IP = Proj(-5.2, 9.6, 41.3, 51.1, L['france'])
        ctx.new_path()
        for f in load('metropole.geojson')['features']: poly_path(ctx, IP, rings(f['geometry']))
        ctx.set_source_rgba(*LAND, 1); ctx.fill_preserve()
        ctx.set_source_rgba(*NAVY, 0.85); ctx.set_line_width(2.5); ctx.stroke()
        ipx, ipy = IP(PARIS[1], PARIS[0])
        ctx.arc(ipx, ipy, 11, 0, 2 * math.pi); ctx.set_source_rgb(*RED); ctx.fill()
        ctx.arc(ipx, ipy, 11, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(3); ctx.stroke()
        # zoom box on the district
        zx0, zy0, zx1, zy1 = L['zoom']
        pts = [pt for poly in sum((arr_polys(arrs, n) for n in hl), []) for pt in poly[0]]
        lo0, lo1 = min(p[0] for p in pts), max(p[0] for p in pts)
        la0, la1 = min(p[1] for p in pts), max(p[1] for p in pts)
        pl, pa = (lo1 - lo0) * 0.18, (la1 - la0) * 0.18
        ZP = Proj(lo0 - pl, lo1 + pl, la0 - pa, la1 + pa, (zx0 + 20, zy0 + 20, zx1 - 20, zy1 - 20))
        # connector lines from the district on the big map to the zoom box
        bx0, by1 = P(lo0, la0); bx1, _ = P(lo1, la0)
        ctx.set_source_rgba(*RED, 0.6); ctx.set_line_width(2.5); ctx.set_dash([8, 8])
        ctx.move_to(bx0, by1); ctx.line_to(zx0 + 30, zy0); ctx.move_to(bx1, by1); ctx.line_to(zx1 - 30, zy0)
        ctx.stroke(); ctx.set_dash([])
        ctx.save()
        rr = 28
        ctx.new_path(); ctx.arc(zx0 + rr, zy0 + rr, rr, math.pi, 1.5 * math.pi); ctx.arc(zx1 - rr, zy0 + rr, rr, 1.5 * math.pi, 0)
        ctx.arc(zx1 - rr, zy1 - rr, rr, 0, 0.5 * math.pi); ctx.arc(zx0 + rr, zy1 - rr, rr, 0.5 * math.pi, math.pi); ctx.close_path()
        ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); ctx.clip_preserve()
        ctx.new_path()
        for f in arrs:
            poly_path(ctx, ZP, rings(f['geometry']))
            on = f['properties']['num'] in hl
            ctx.set_source_rgba(*(RED if on else LAND), 0.22 if on else 0.6); ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 1); ctx.set_line_width(5); ctx.stroke()
        seine(ctx, ZP, 46)
        for n in hl:
            poly_path(ctx, ZP, arr_polys(arrs, n)); ctx.set_source_rgba(*RED, 1); ctx.set_line_width(6); ctx.stroke()
        ctx.restore()
        ctx.new_path(); ctx.arc(zx0 + rr, zy0 + rr, rr, math.pi, 1.5 * math.pi); ctx.arc(zx1 - rr, zy0 + rr, rr, 1.5 * math.pi, 0)
        ctx.arc(zx1 - rr, zy1 - rr, rr, 0, 0.5 * math.pi); ctx.arc(zx0 + rr, zy1 - rr, rr, 0.5 * math.pi, math.pi); ctx.close_path()
        ctx.set_source_rgba(*RED, 1); ctx.set_line_width(4); ctx.stroke()
        zoom = (ZP, (ipx, ipy))
    surf.flush()
    return surf, P, arrs, zoom

def paris_card(cfg, L, pin_t=1.0, text_t=1.0, base=None):
    surf, P, arrs, zoom = base or paris_base(cfg, L)
    W, H = L['W'], L['H']
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(out); ctx.set_source_surface(surf); ctx.paint()
    hl = cfg['arr'] if isinstance(cfg['arr'], list) else [cfg['arr']]
    for name, la, lo in LANDMARKS:
        x, y = P(lo, la)
        ctx.arc(x, y, 8, 0, 2 * math.pi); ctx.set_source_rgb(*NAVY); ctx.fill()
        ctx.arc(x, y, 8, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(3); ctx.stroke()
    spots = cfg.get('spots', []) if zoom else []
    def spot_t(i): return max(0, min(1, pin_t * (len(spots) + 1) - i))
    for i, s in enumerate(spots):
        t = spot_t(i)
        if t <= 0: continue
        x, y = zoom[0](s['lon'], s['lat'])
        draw_pin(ctx, x, y - (1 - t) * 140, 54, alpha=t)
    img = surface_to_pil(out)
    d = ImageDraw.Draw(img)
    header(d, L, 'PARIS, QUARTIER PAR QUARTIER', 'Paris, district by district  ·  Παρίσι, γειτονιά-γειτονιά')
    fnum = font('Montserrat.ttf', 26, 'Bold'); fbig = font('Montserrat.ttf', 50, 'Black')
    for f in arrs:
        n = f['properties']['num']
        x, y = P(*centroid(rings(f['geometry'])))
        if n in hl: text_c(d, (x, y), f'{n}e' if n > 1 else '1er', fbig, (255, 255, 255, 255))
        elif n > 4: text_c(d, (x, y), f'{n}e', fnum, rgb(NAVY, 110))
    fl = font('Montserrat.ttf', 22, 'Bold')
    for name, la, lo in LANDMARKS:
        x, y = P(lo, la)
        tag(d, x, y - 30, name, fl, (255, 255, 255, 235), rgb(NAVY), pad=(12, 6))
    text_c(d, (P(2.392, 48.8325)[0] + 30, P(2.392, 48.8325)[1] + 24), 'la Seine',
           font('Playfair.ttf', 26, 'Bold'), rgb((0.25, 0.45, 0.65)))
    if zoom:
        fs = font('Montserrat.ttf', 26, 'Bold')
        for i, s in enumerate(spots):
            if spot_t(i) < 1: continue
            x, y = zoom[0](s['lon'], s['lat'])
            tag(d, x + s.get('dx', 0), y + 34 + s.get('dy', 0), s['name'], fs, rgb(RED), (255, 255, 255, 255), pad=(14, 7))
        fx0, fy0, fx1, fy1 = L['france']
        ipx, ipy = zoom[1]
        d.text((ipx + 18, ipy), 'Paris', font=font('Montserrat.ttf', 26, 'ExtraBold'), fill=rgb(RED), anchor='lm')
        text_c(d, ((fx0 + fx1) / 2, fy1 + 26), 'FRANCE', font('Montserrat.ttf', 24, 'ExtraBold'), rgb(NAVY, 170))
    if text_t > 0:
        a = int(255 * min(1, text_t))
        y = L['panel']
        n0 = hl[0]
        text_c(d, (W / 2, y + 20), f"{n0}{'er' if n0 == 1 else 'e'} arrondissement",
               font('Montserrat.ttf', 40, 'ExtraBold'), rgb(RED, a))
        tf = font('Playfair.ttf', 96 if len(cfg['title']) < 16 else 78, 'Black')
        text_c(d, (W / 2, y + 102), cfg['title'], tf, rgb(NAVY, a))
        if cfg.get('subtitle'):
            text_c(d, (W / 2, y + 174), cfg['subtitle'], font('Playfair.ttf', 46, 'Bold'), rgb(NAVY, a))
        clo, cla = centroid(arr_polys(arrs, n0))
        nd = km((cla, clo), (48.8530, 2.3499))
        facts = list(cfg.get('facts', []))
        if nd > 0.4: facts.append(f'{max(5, round(nd / 5 * 60 / 5) * 5)} min walk to Notre-Dame')
        big = L['H'] > 1500
        if not big: facts = facts[:2]
        bullets(d, L, y + (255 if big else 235), facts, size=32 if big else 30, gap=54 if big else 46)
    footer(d, L)
    return img

LAYOUTS_P = {
    'story': dict(W=1080, H=1920, head=150, map=(40, 270, 1040, 770),
                  france=(50, 900, 300, 1150), zoom=(350, 830, 1040, 1300), panel=1350, foot=1850),
    'feed':  dict(W=1080, H=1350, head=95, map=(50, 200, 1030, 870), panel=905, foot=1300),
}

# ---------------------------------------------------------------- main
def render(cfg, video=False):
    out = cfg.get('out', 'out/card')
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    paris = cfg['mode'] == 'paris'
    files = []
    for kind in ('story', 'feed'):
        L = (LAYOUTS_P if paris else LAYOUTS)[kind]
        base = paris_base(cfg, L) if paris else france_base(cfg, L)
        card = paris_card if paris else france_card
        img = card(cfg, L, base=base)
        fn = f'{out}-{kind}.png'
        img.convert('RGB').save(fn); files.append(fn)
        if video and kind == 'story':
            tmp = out + '-frames'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
            fps, total = 30, 105  # 3.5 s
            for i in range(total):
                t = i / fps
                pin_t = max(0, min(1, (t - 0.3) / 1.1))
                text_t = max(0, min(1, (t - 1.3) / 0.5))
                ease = 1 - (1 - pin_t) ** 3
                card(cfg, L, pin_t=ease if not paris else pin_t, text_t=text_t, base=base) \
                    .convert('RGB').save(f'{tmp}/f{i:04d}.jpg', quality=92)
            fn = f'{out}-reel-opener.mp4'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{tmp}/f%04d.jpg',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', fn], check=True)
            shutil.rmtree(tmp); files.append(fn)
    return files

if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1]))
    for f in render(cfg, video='--video' in sys.argv): print(f)
