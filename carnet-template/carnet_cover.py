#!/usr/bin/env python3
"""IFYS – premium Carnet cover (travel-magazine style), from ONE approved photo.
  python3 carnet-template/carnet_cover.py candidates spec.json OUT_DIR   → renders the cover with each of the 3 candidate
        photos (spec["candidates"]), scores them (resolution, sharpness, title-zone contrast) and writes candidates.jpg + scores.json
  python3 carnet-template/carnet_cover.py render spec.json OUT_DIR       → with spec["photo"] (the approved one):
        cover-4x5.jpg (card 1 of the carousel) + cover-2000.jpg (the 20:00 Story, same photo & layout + call to action)
Spec: {"photo", "candidates":[3 urls|paths], "focus_x", "focus_y", "dest":"Carcassonne", "region":"Aude · Occitanie",
       "lat", "lon", "dept_code", "fr":"Tout Carcassonne", "en":"The complete Carcassonne guide",
       "series" (weekly series only: quartier|insolite|marche|famille), "plate_sub" (Thursday: the neighbourhood)}"""
import sys, os, json, hashlib, urllib.request
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'map-template')); import mapcard as M
sys.path.insert(0, os.path.join(ROOT, 'cover-template')); import tile as T
DMS = os.path.join(ROOT, 'music-template', 'fonts', 'DMSerif-normal.ttf')
DMI = os.path.join(ROOT, 'music-template', 'fonts', 'DMSerif-italic.ttf')
CACHE = os.environ.get('IFYS_CACHE', '/tmp/ifys-img') + '/'; os.makedirs(CACHE, exist_ok=True)
FIRA = '/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-{}.ttf'
def fira(w, n): return ImageFont.truetype(FIRA.format(w), n)
NAVY = (18, 32, 58); RED = (196, 56, 44); CREAM = (246, 239, 227)

def fetch(src):
    if os.path.exists(src): return src
    p = CACHE + hashlib.sha1(src.encode()).hexdigest()[:16] + '-big.jpg'
    if not os.path.exists(p):
        u = src.split('?')[0] + '?fm=jpg&q=90&w=2400' if 'unsplash' in src else src
        urllib.request.urlretrieve(u, p)
    return p

def draw(s, photo, W, H, story=False):
    """v2 (24/12): same plate, map and title position as the three episodes, plus the cream « GRAND CARNET DE VOYAGE » band.
    No Greek, no pronunciation on the cover (they stay in the Reels and captions). The Story keeps its call to action."""
    c = dict(s, slot='carnet', sub=s.get('plate_sub') or s['region'], fr=s.get('fr') or s['dest'], en=s.get('en') or 'The complete travel guide')
    t = T.geo_tile(c); ph = Image.open(photo).convert('RGB'); foc = (s.get('focus_x', .5), s.get('focus_y', .5))
    if min(ph.size) < 1080: T.refuse(c, f'photo too small {ph.size}')
    if not story: return T.feed45(ph, t, foc), 1300
    im = T.feed45(ph, t, foc, H=H, y0=130); d = ImageDraw.Draw(im); y = 1450
    y0 = H - 436; d.rounded_rectangle((60, y0, W - 60, H - 66), 36, fill=RED); yy = y0 + 44
    for tx, f, col in [("Envie d'en découvrir plus ?", ImageFont.truetype(DMS, 64), 'white'),
                       ("Retrouvez le Carnet complet sur notre profil", M.font('Montserrat.ttf', 34, 'Bold'), 'white'),
                       ("Want more? The full Carnet is on our profile", M.font('Montserrat.ttf', 28, 'SemiBold'), (255, 230, 222)),
                       ("Θέλεις κι άλλο; Όλο το Carnet στο προφίλ μας", fira('Medium', 30), (255, 230, 222)),
                       ("@ifys_nicosia", M.font('Montserrat.ttf', 36, 'ExtraBold'), 'white')]:
        tw = d.textlength(tx, font=f); d.text(((W - tw) / 2, yy), tx, font=f, fill=col); yy += f.size + 26
    return im, y

def score(photo, s):
    img = cv2.imread(photo); h, w = img.shape[:2]
    g = cv2.cvtColor(cv2.resize(img, (1080, int(1080 * h / w))), cv2.COLOR_BGR2GRAY)
    sharp = cv2.Laplacian(g, cv2.CV_64F).var()
    res_ok = min(w, h) >= 1350
    zone = g[int(g.shape[0] * .55):, :]; busy = float(zone.std())          # busy title zone = harder to read
    s_res = 3 if res_ok else 0; s_sharp = min(sharp / 3000, 1) * 3; s_calm = max(0, 1 - busy / 80) * 4
    return dict(width=w, height=h, res_ok=bool(res_ok), sharpness=round(float(sharp), 1), title_zone_busy=round(busy, 1),
                score=round(s_res + s_sharp + s_calm, 2), note='technical score only - the final choice is made by LOOKING at candidates.jpg')

if __name__ == '__main__':
    mode, spec, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]; os.makedirs(out, exist_ok=True)
    if mode == 'candidates':
        tiles, scores = [], []
        for i, c in enumerate(spec['candidates'][:3], 1):
            p = fetch(c); im, _ = draw(spec, p, 1080, 1350); im.save(f'{out}/candidate-{i}.jpg', quality=88)
            sc = score(p, spec); sc['src'] = c; scores.append(sc); tiles.append(im.resize((432, 540)))
        sheet = Image.new('RGB', (432 * 3 + 40, 600), 'white'); d = ImageDraw.Draw(sheet)
        for i, t in enumerate(tiles):
            sheet.paste(t, (i * 452, 0)); d.text((i * 452 + 8, 552), f"{i+1} · score {scores[i]['score']} · {scores[i]['width']}x{scores[i]['height']}", fill='black')
        sheet.save(f'{out}/candidates.jpg', quality=85); json.dump(scores, open(f'{out}/scores.json', 'w'), indent=1); print(json.dumps(scores))
    else:
        p = fetch(spec['photo'])
        a, ya = draw(spec, p, 1080, 1350); a.save(f'{out}/cover-4x5.jpg', quality=92)
        b, yb = draw(spec, p, 1080, 1920, story=True); b.save(f'{out}/cover-2000.jpg', quality=92)
        print(json.dumps({'cover_text_bottom': ya, 'story_text_bottom': yb}))
