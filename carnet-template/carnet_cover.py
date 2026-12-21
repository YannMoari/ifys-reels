#!/usr/bin/env python3
"""IFYS – premium Carnet cover (travel-magazine style), from ONE approved photo.
  python3 carnet-template/carnet_cover.py candidates spec.json OUT_DIR   → renders the cover with each of the 3 candidate
        photos (spec["candidates"]), scores them (resolution, sharpness, title-zone contrast) and writes candidates.jpg + scores.json
  python3 carnet-template/carnet_cover.py render spec.json OUT_DIR       → with spec["photo"] (the approved one):
        cover-4x5.jpg (card 1 of the carousel) + cover-2000.jpg (the 20:00 Story, same photo & layout + call to action)
Spec: {"photo", "candidates":[3 urls|paths], "focus_y", "dest":"Carcassonne", "sub":"& ses merveilles",
       "region":"Aude · Occitanie", "word":{"fr","say","en","gr"}}"""
import sys, os, json, hashlib, urllib.request
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'map-template')); import mapcard as M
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

def crop(path, W, H, fy=.5):
    im = Image.open(path).convert('RGB'); iw, ih = im.size; s = max(W / iw, H / ih)
    im = im.resize((round(iw * s), round(ih * s)), Image.LANCZOS); iw, ih = im.size
    x = (iw - W) // 2; y = int(min(max(fy * ih - H / 2, 0), ih - H)); return im.crop((x, y, x + W, y + H))

def fit(d, text, path, size, maxw, minsize=60):
    while size > minsize and d.textlength(text, font=ImageFont.truetype(path, size)) > maxw: size -= 4
    return ImageFont.truetype(path, size)

def draw(s, photo, W, H, story=False):
    im = crop(photo, W, H, s.get('focus_y', .5)).convert('RGBA')
    # soft top + strong bottom gradient for legibility
    g = np.zeros((H, W, 4), np.uint8); ys = np.linspace(0, 1, H)[:, None]
    st = .30 if story else .42
    a = np.clip((ys - st) / (1 - st), 0, 1) ** (1.0 if story else 1.3) * 240 + np.clip((.16 - ys) / .16, 0, 1) * 120
    g[..., :3] = NAVY; g[..., 3] = a.astype(np.uint8); im = Image.alpha_composite(im, Image.fromarray(g, 'RGBA'))
    d = ImageDraw.Draw(im); L = 72
    fb = M.font('Montserrat.ttf', 30, 'ExtraBold'); fl = M.font('Montserrat.ttf', 26, 'Bold')
    d.rounded_rectangle((L, 64, L + 118, 112), 12, fill=NAVY); d.text((L + 18, 88), 'IFY', font=fb, fill='white', anchor='lm')
    d.text((L + 18 + d.textlength('IFY', font=fb), 88), 'S', font=fb, fill=RED, anchor='lm')
    d.text((L + 140, 88), 'LE GRAND CARNET DE VOYAGE', font=fl, fill='white', anchor='lm')
    base = H - (640 if story else 150)
    reg = M.font('Montserrat.ttf', 30, 'Bold'); w = s['word']
    ft = fit(d, s['dest'], DMS, 190, W - 2 * L); fs = ImageFont.truetype(DMI, 70)
    y = base - 330
    d.text((L, y), s['region'].upper(), font=reg, fill=(255, 214, 170)); y += 50
    d.text((L, y), s['dest'], font=ft, fill='white'); y += ft.size + 4
    d.text((L, y), s.get('sub', '& ses merveilles'), font=fs, fill=(255, 226, 190)); y += 96
    d.line((L, y, L + 90, y), fill=RED, width=5); y += 22
    fw = M.font('Montserrat.ttf', 34, 'Bold'); fsm = fira('Medium', 30)
    d.text((L, y), f"« {w['fr']} »  /{w['say']}/", font=fw, fill='white'); y += 48
    d.text((L, y), f"{w['en']} · {w['gr']}", font=fsm, fill=(225, 230, 240)); y += 44
    if story:
        y0 = H - 470; d.rounded_rectangle((60, y0, W - 60, H - 90), 36, fill=RED); yy = y0 + 44
        for tx, f, col in [("Envie d'en découvrir plus ?", ImageFont.truetype(DMS, 64), 'white'),
                           ("Retrouvez le Carnet complet sur notre profil", M.font('Montserrat.ttf', 34, 'Bold'), 'white'),
                           ("Want more? The full Carnet is on our profile", M.font('Montserrat.ttf', 28, 'SemiBold'), (255, 230, 222)),
                           ("Θέλεις κι άλλο; Όλο το Carnet στο προφίλ μας", fira('Medium', 30), (255, 230, 222)),
                           ("@ifys_nicosia", M.font('Montserrat.ttf', 36, 'ExtraBold'), 'white')]:
            tw = d.textlength(tx, font=f); d.text(((W - tw) / 2, yy), tx, font=f, fill=col); yy += f.size + 26
    return im.convert('RGB'), y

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
