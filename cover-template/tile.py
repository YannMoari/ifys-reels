#!/usr/bin/env python3
"""IFYS covers v2 (approved principles 24/12/2026) – the ONE design engine for every cover.
Everything is drawn in a 1080x1440 « tile » = exactly what the Instagram grid shows (3:4). The tile is then placed:
  - on a Reel cover (1080x1920): the grid shows y 240–1680, so the tile sits at y=240;
  - on a Carnet card 1 (1080x1350, 4:5): the grid crops the sides, so the tile is scaled to 1012x1350 at x=34.
Result: plate, map, title are at the SAME place in the grid for the three episodes and their Grand Carnet."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'map-template'))
import mapcard as M
import cairocffi as cairo
from PIL import Image, ImageChops, ImageDraw, ImageOps

NAVY = (18, 33, 59); CREAM = (246, 239, 227); WHITE = (255, 255, 255); GOLD = (224, 180, 90); CHAMPAGNE = (230, 203, 143)
RED = tuple(int(v * 255) for v in M.RED)
TW, TH = 1080, 1440
PANEL = 940                       # photo above, navy title panel below: the photo keeps 62 % of the tile
PLATE = (30, 18, 768, 200)        # destination plate, fixed
MAP_BOX = (790, 10, 260)          # x, y, size – fixed (= 790, 250 on a Reel cover, as before)
FR_BOUNDS = (-5.2, 9.6, 41.3, 51.1)
SLOTS = {'lieux': 'LIEUX', 'activites': 'ACTIVITÉS', 'saveurs': 'SAVEURS', 'culture': 'CULTURE',
         'marche': 'LE MARCHÉ', 'famille': 'EN FAMILLE', 'insolite': 'INSOLITE', 'carnet': 'GRAND CARNET DE VOYAGE', 'saviez': 'LE SAVIEZ-VOUS ?'}
SERIES = {'quartier': 'QUARTIER DE FRANCE', 'insolite': 'L’INSOLITE', 'marche': 'AU MARCHÉ', 'famille': 'EN FAMILLE'}
# Day accents (24/12): secondary shapes only (rule above the title panel, plate divider, progress bar, underline). Never text.
ACCENTS = {None: (0x39, 0x7F, 0xAE), 'quartier': (0xA8, 0x32, 0x5E), 'insolite': (0xE8, 0xA3, 0x2B),
           'marche': (0x39, 0x86, 0x6F), 'famille': (0x80, 0x69, 0xA8)}
def accent(s): return ACCENTS[s.get('series') or None]
RULE = (896, 952)                 # accent line, full width: 56 units = about 7 px on a phone grid (130 px tiles). Same on every cover
BAR = 14                          # progress bar and underline: one thickness everywhere
WEEKLY = ('insolite', 'marche', 'famille')      # Fri–Sun: recurring rendez-vous
WEEKLY_LABEL = 'RENDEZ-VOUS HEBDOMADAIRE'
MIN_TITLE = 92                    # below this the title is not readable in the grid

def refuse(s, why): raise SystemExit(f"COVER REFUSED ({s.get('out', s.get('dest', '?'))}): {why}")
def F(n, size, w): return M.font(n + '.ttf', size, w)
def XB(size): return F('Montserrat', size, 'ExtraBold')
def SERIF(size): return F('Playfair', size, 'Black')

def fit(d, text, mk, size, maxw, lo):
    while size > lo and d.textlength(text, font=mk(size)) > maxw: size -= 2
    return size if d.textlength(text, font=mk(size)) <= maxw else None

# ---------------------------------------------------------------- checks
def check_geo(s):
    miss = [k for k in ('dest', 'sub', 'lat', 'lon', 'dept_code', 'fr', 'en') if s.get(k) in (None, '')]
    if miss: refuse(s, f'missing fields {miss} (destination, map, French title and English line are mandatory)')
    lo0, lo1, la0, la1 = FR_BOUNDS
    if not (lo0 <= float(s['lon']) <= lo1 and la0 <= float(s['lat']) <= la1): refuse(s, 'coordinates outside the map')
    if str(s['dept_code']) not in {f['properties']['code'] for f in M.load('departements.geojson')['features']}:
        refuse(s, f"unknown département code {s['dept_code']}")
    if s.get('series') and s['series'] not in SERIES: refuse(s, f"unknown series {s['series']} (use {list(SERIES)})")

def open_photo(s, minw=1080):
    """High resolution only. An unavailable photo stops the build: it is reported, never replaced by another one."""
    p = s.get('photo')
    if not p or not os.path.exists(p): refuse(s, f'photo not found ({p}) – report it to Stephanie, never substitute')
    im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    if s.get('crop'): im = im.crop(tuple(s['crop']))
    if im.width < minw or im.height < 900: refuse(s, f'photo too small ({im.width}x{im.height})')
    return im

# ---------------------------------------------------------------- components
def ifys(d, x, y, size=50):
    f = XB(size); d.text((x, y), 'IFY', font=f, fill=WHITE, anchor='lm')
    d.text((x + d.textlength('IFY', font=f), y), 'S', font=f, fill=RED, anchor='lm')

def plate(d, s):
    x, y, x2, y2 = PLATE
    d.rounded_rectangle(PLATE, radius=16, fill=NAVY); ifys(d, x + 24, y + 91, 46)
    d.rectangle((x + 149, y + 20, x + 162, y2 - 20), fill=accent(s))
    n = fit(d, s['dest'], SERIF, 92, 544, 46)
    if not n: refuse(s, f"destination « {s['dest']} » too long for the plate")
    d.text((x + 176, y + (50 if '|' in s['sub'] else 66)), s['dest'], font=SERIF(n), fill=WHITE, anchor='lm')
    big = 50 if s.get('series') == 'quartier' else 40          # Thursday: city on line 1, neighbourhood on line 2
    ls = s['sub'].upper().split('|')                            # « | » = second line, for long « département ·|région »
    n = min(fit(d, l, XB, big if len(ls) == 1 else 34, 548, 32) or 0 for l in ls)
    if not n or len(ls) > 2: refuse(s, f"« {s['sub']} » too long for the plate")
    for l, yy in zip(ls, [141] if len(ls) == 1 else [121, 156]): d.text((x + 178, y + yy), l, font=XB(n), fill=CREAM, anchor='lm')
    if s.get('series'):
        t = SERIES[s['series']]; f = XB(42); w = d.textlength(t, font=f)
        d.rounded_rectangle((x, y2 + 14, x + w + 52, y2 + 90), radius=12, fill=RED)
        d.text((x + 26, y2 + 52), t, font=f, fill=WHITE, anchor='lm')

def minimap(img, s):
    """Permanent IFYS signature: solid navy disc, cream France, département in red, exact pin. Never moved or resized."""
    x0, y0, z = MAP_BOX
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, z, z); c = cairo.Context(sf)
    c.arc(z / 2, z / 2, z / 2 - 3, 0, 2 * math.pi); c.set_source_rgb(*[v / 255 for v in NAVY]); c.fill_preserve()
    c.set_source_rgb(1, 1, 1); c.set_line_width(4); c.stroke()
    P = M.Proj(*FR_BOUNDS, (38, 40, 206, 208))
    for f in M.load('metropole.geojson')['features']: M.poly_path(c, P, M.rings(f['geometry']))
    c.set_source_rgb(*[v / 255 for v in CREAM]); c.fill()
    for f in M.load('departements.geojson')['features']:
        if f['properties']['code'] == str(s['dept_code']):
            M.poly_path(c, P, M.rings(f['geometry'])); c.set_source_rgb(*M.RED); c.fill()
    x, y = P(float(s['lon']), float(s['lat'])); c.arc(x, y, 14, 0, 2 * math.pi)
    c.set_source_rgb(*M.RED); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.stroke()
    p = M.surface_to_pil(sf); img.paste(p, (x0, y0), p)

def split2(d, t):
    """Best balanced two-line split; French « ! ? » stay attached to their word."""
    w = t.replace(' !', '\u00a0!').replace(' ?', '\u00a0?').split(' ')
    if len(w) < 2: return [t]
    return min(([' '.join(w[:i]), ' '.join(w[i:])] for i in range(1, len(w))),
               key=lambda p: max(d.textlength(x, font=SERIF(100)) for x in p))

def title(d, s, top, bottom):
    """One big line when it fits, otherwise two. Refused when it would be unreadable in the grid."""
    t = s['fr']; mid = (top + bottom) / 2
    if '|' in t: ls = t.split('|')
    else: ls = [t] if fit(d, t, SERIF, 146, 960, 118) else split2(d, t)
    n = min((fit(d, l, SERIF, 146 if len(ls) == 1 else 122, 960, MIN_TITLE) or 0) for l in ls)
    if not n: refuse(s, f'title « {t} » too long: shorten it (unreadable in the grid)')
    ys = [mid] if len(ls) == 1 else [mid - n * .53, mid + n * .53]
    for l, y in zip(ls, ys): d.text((TW / 2, y), l, font=SERIF(n), fill=CREAM, anchor='mm')
    m = fit(d, s['en'], lambda k: F('Montserrat', k, 'Bold'), 56, 980, 44)
    if not m: refuse(s, f"English line « {s['en']} » too long: shorten it")
    d.text((TW / 2, 1378), s['en'], font=F('Montserrat', m, 'Bold'), fill=WHITE, anchor='mm')

def panel(img, d, fade=True):
    if fade:                                                      # soft shade just above the accent line
        a = Image.new('L', (1, 110)); [a.putpixel((0, i), int(255 * (i / 109) ** 1.5)) for i in range(110)]
        img.paste(Image.new('RGBA', (TW, 110), NAVY + (255,)), (0, RULE[0] - 110), a.resize((TW, 110)))
    d.rectangle((0, PANEL, TW, TH), fill=NAVY)

# ---------------------------------------------------------------- tiles
def geo_tile(s):
    check_geo(s); img = Image.new('RGBA', (TW, TH), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    carnet = s.get('slot') == 'carnet'; panel(img, d, fade=not carnet)
    if s.get('series') and s.get('part'):
        refuse(s, f"{SERIES[s['series']]} is never numbered: 1/3, 2/3, 3/3 belong to Monday–Wednesday destinations (remove « part »)")
    d.rectangle((0, RULE[0], TW, RULE[1] - 1), fill=accent(s))
    if carnet:                                                    # cream band = Grand Carnet only
        d.rectangle((0, RULE[1], TW, PANEL + 112), fill=CREAM)
        d.text((TW / 2, 1002), SLOTS['carnet'], font=XB(60), fill=NAVY, anchor='mm'); title(d, s, 1062, 1306)
    elif s.get('series') in WEEKLY:                               # weekly rendez-vous: no number, no progress bar, no category
        d.text((TW / 2, 995), WEEKLY_LABEL, font=F('Montserrat', 42, 'Bold'), fill=CREAM, anchor='mm')
        d.rectangle((TW / 2 - 70, 1032, TW / 2 + 70, 1032 + BAR), fill=accent(s)); title(d, s, 1062, 1306)
    else:
        if s.get('slot') not in SLOTS: refuse(s, f"unknown slot {s.get('slot')}")
        part = str(s.get('part') or ''); lab = SLOTS[s['slot']] + (f'  {part}' if part else '')
        if part and part not in ('1/3', '2/3', '3/3'): refuse(s, f'part must be 1/3, 2/3 or 3/3, not {part}')
        d.text((TW / 2, 993), lab, font=XB(58), fill=WHITE, anchor='mm')
        for i in range(3 if part else 0):
            a = TW / 2 - 159 + i * 110
            d.rounded_rectangle((a, 1032, a + 98, 1032 + BAR), radius=6, fill=accent(s) if i < int(part[0]) else (80, 93, 117))
        if not part: d.rectangle((TW / 2 - 70, 1032, TW / 2 + 70, 1032 + BAR), fill=accent(s))     # Thursday: category, no number
        title(d, s, 1062, 1306)
    plate(d, s); minimap(img, s); return img

def music_tile(s):
    """RENDEZ-VOUS MUSICAL: full-width red band, artist name, exact song title in gold, record grooves. No map, no plate."""
    miss = [k for k in ('artist', 'song') if not s.get(k)]
    if miss: refuse(s, f'missing {miss}')
    img = Image.new('RGBA', (TW, TH), (0, 0, 0, 0)); d = ImageDraw.Draw(img); panel(img, d, fade=False)
    sc = 3; g = Image.new('L', (TW * sc, 500 * sc), 0); gd = ImageDraw.Draw(g)     # record rising from the bottom
    for r in range(300, 760, 46):
        gd.ellipse([(540 - r) * sc, (640 - r) * sc, (540 + r) * sc, (640 + r) * sc], outline=46, width=3 * sc)
    g = g.resize((TW, 500), Image.LANCZOS)                        # grooves fade out towards the bottom
    k = Image.new('L', (1, 500)); [k.putpixel((0, i), max(0, 255 - int(255 * i / 470))) for i in range(500)]
    img.paste(Image.new('RGBA', (TW, 500), GOLD + (255,)), (0, PANEL), ImageChops.multiply(g, k.resize((TW, 500))))
    d = ImageDraw.Draw(img)
    d.rectangle((0, RULE[0], TW, RULE[1] - 1), fill=CHAMPAGNE)     # music accent: paler than Friday's ochre
    d.rectangle((0, RULE[1], TW, PANEL + 112), fill=RED)
    d.text((TW / 2, 1002), 'RENDEZ-VOUS MUSICAL', font=XB(66), fill=WHITE, anchor='mm')
    n = fit(d, s['artist'], SERIF, 128, 980, 80)
    if not n: refuse(s, f"artist « {s['artist']} » too long")
    d.text((TW / 2, 1158), s['artist'], font=SERIF(n), fill=CREAM, anchor='mm')
    it = lambda k: M.ImageFont.truetype(os.path.join(ROOT, 'music-template', 'fonts', 'DMSerif-italic.ttf'), k)
    t = f"« {s['song']} »"; n = fit(d, t, it, 96, 980, 60)
    if not n: refuse(s, f"song « {s['song']} » too long")
    d.text((TW / 2, 1310), t, font=it(n), fill=GOLD, anchor='mm')
    d.rounded_rectangle((30, 18, 216, 118), radius=16, fill=NAVY); ifys(d, 54, 69, 46)
    return img

# ---------------------------------------------------------------- placement
def reel(photo, tile, focus=(.5, .5), PH=None):
    """1080x1920 Reel cover. The photo fills down to the panel; below the tile everything stays navy."""
    out = Image.new('RGB', (1080, 1920), NAVY); ph = 240 + PANEL
    out.paste(ImageOps.fit(photo, (1080, ph), Image.LANCZOS, centering=focus), (0, 0)); out.paste(tile, (0, 240), tile); return out

def feed45(photo, tile, focus=(.5, .5), H=1350, y0=0):
    """1080x1350 Carnet card 1 (or, with H=1920 and y0=130, the 20:00 Story)."""
    k = 1350 / TH; w = round(TW * k); x = (1080 - w) // 2; ph = y0 + round(PANEL * k)
    out = Image.new('RGB', (1080, H), NAVY); out.paste(ImageOps.fit(photo, (1080, ph), Image.LANCZOS, centering=focus), (0, 0))
    t = tile.resize((w, 1350), Image.LANCZOS)
    top = round(RULE[0] * k) + 1                                    # carry the accent line and the panel colours to the edges
    for side, sx in ((0, 1), (x + w, w - 2)):
        strip = t.crop((sx, top, sx + 1, 1350)).resize((x if side == 0 else 1080 - x - w, 1350 - top))
        out.paste(strip.convert('RGB'), (side, y0 + top))
    out.paste(t, (x, y0), t); return out

def grid(paths, out, cols=3, cw=130, gap=2):
    """What a phone shows: 3 columns, 3:4 tiles."""
    ch = round(cw * 4 / 3); rows = (len(paths) + cols - 1) // cols
    S = Image.new('RGB', (cols * (cw + gap) - gap, rows * (ch + gap) - gap), 'white')
    for i, p in enumerate(paths):
        S.paste(ImageOps.fit(Image.open(p).convert('RGB'), (cw, ch), Image.LANCZOS), ((i % cols) * (cw + gap), (i // cols) * (ch + gap)))
    S.save(out, quality=93); return out

if __name__ == '__main__':   # python3 cover-template/tile.py grid OUT.jpg a.jpg b.jpg …
    if len(sys.argv) > 3 and sys.argv[1] == 'grid': print(grid(sys.argv[3:], sys.argv[2]))
