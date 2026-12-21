#!/usr/bin/env python3
"""IFYS – ONE Carnet per destination, 4:5 (1080x1350), from a JSON config.
Usage: python3 carnet-template/build_carnet.py carnet-template/configs/{date}.json OUT_DIR
Config: {"date","dest","story_title","cover":{...card...}, "cards":[{...}|{"map": "path.png"}], "story": {...}}
Card: {"cat":"LIEUX|ACTIVITÉS|SAVEURS|CONSEILS|<DEST>", "img":"https://images.unsplash.com/photo-…", "license":"Unsplash License",
       "place","title","fr","en","gr","cx","cy","angle","info_domain","info_url","sources":[urls]}
Downloads every photo once into $IFYS_CACHE (default /tmp/ifys-img), builds carousel-0900-NN.jpg, a contact sheet,
links.txt, and cover-2000.jpg (the 20:00 Story) from the approved cover card."""
import sys, os, json, hashlib, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CACHE = os.environ.get('IFYS_CACHE', '/tmp/ifys-img') + '/'; os.makedirs(CACHE, exist_ok=True)
os.environ.setdefault('IFYS_IMG_PREFIX', CACHE)
import carnet45 as K
import carnet2 as K2
from carnet import Image, ImageDraw, cardo, fira, RED, SOFT, R as RR
K.C.D = CACHE; K2.C.D = CACHE

def fetch(url):
    if os.path.exists(url): return url
    name = hashlib.sha1(url.encode()).hexdigest()[:16] + '.jpg'
    if not os.path.exists(CACHE + name):
        u = url if 'w=' in url else url + ('&' if '?' in url else '?') + 'fm=jpg&q=86&w=1600'
        urllib.request.urlretrieve(u, CACHE + name)
    return name

def card(c, out):
    if 'map' in c:
        if not os.path.exists(c['map']) and c.get('map_config'):   # regenerate from the committed map config
            import subprocess
            subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), 'map-template', 'mapcard.py'), c['map_config']],
                           cwd=os.path.join(os.path.dirname(HERE), 'map-template'), check=True)
        Image.open(c['map']).convert('RGB').resize((1080, 1350)).save(out, quality=90); return 0
    img, y = K.page('CARNET · ' + c['cat'], fetch(c['img']), c['place'], c['title'], c['fr'], c['en'], c['gr'],
                    c.get('cx', .5), c.get('cy', .5), c.get('angle', 0), 'Infos → ' + c['info_domain'])
    img.save(out, quality=90); return y

def story(cfg, out):
    c = cfg['cover']; s = cfg.get('story', {})
    def hdr(d, n, total, place):
        d.text((80, 196), K2.TITLE[0], font=fira('ExtraBold', 30), fill=RED)
        f = fira('SemiBold', 30); d.text((RR - d.textlength(place, font=f), 196), place, font=f, fill=SOFT)
        d.line((80, 246, RR, 246), fill=(214, 204, 186), width=2)
    K2.C.header = hdr; K2.TITLE[0] = 'CARNET · ' + c['cat']
    im, y = K2.C.page(fetch(c['img']), 1, 1, c['place'], c['title'], c['fr'], s.get('en', c['en']), s.get('gr', c['gr']),
                      c.get('cx', .5), c.get('cy', .5), c.get('angle', 0), None)
    d = ImageDraw.Draw(im); y0 = 1480; d.rectangle((0, y0, 1080, 1920), fill=(245, 239, 227))
    d.rounded_rectangle((60, y0 + 20, 1020, 1880), 36, fill=RED); yy = y0 + 60
    for tx, f, col in [("Envie d'en découvrir plus ?", cardo('Bold', 54), (255, 255, 255)),
                       ("Retrouvez le Carnet complet", cardo('Bold', 50), (255, 255, 255)),
                       ("Want more? The full Carnet is on our profile", cardo('Italic', 34), (255, 232, 225)),
                       ("Θέλεις κι άλλο; Όλο το Carnet στο προφίλ μας", cardo('Italic', 34), (255, 232, 225)),
                       ("→ sur notre profil @ifys_nicosia", fira('ExtraBold', 40), (255, 255, 255))]:
        w = d.textlength(tx, font=f); d.text(((1080 - w) / 2, yy), tx, font=f, fill=col); yy += f.size + 22
    im.save(out, quality=90); return y, yy

def build(cfg, outdir):
    import cv2, numpy as np
    os.makedirs(outdir, exist_ok=True); report = {'cards': [], 'tall': []}
    files = []
    if 'cover_spec' in cfg:   # premium magazine cover (carnet_cover.py) = card 1 + the 20:00 Story
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(HERE, 'carnet_cover.py'), 'render', cfg['cover_spec'], outdir],
                           capture_output=True, text=True, check=True)
        report['cover'] = json.loads(r.stdout.strip().splitlines()[-1])
        os.replace(os.path.join(outdir, 'cover-4x5.jpg'), os.path.join(outdir, 'carousel-0900-01.jpg'))
        cards = [{'info_url': json.load(open(cfg['cover_spec'])).get('info_url', '(couverture)')}] + cfg['cards']; files.append('carousel-0900-01.jpg'); start = 2
    else:
        cards = [cfg['cover']] + cfg['cards']; start = 1
        sy, syy = story(cfg, os.path.join(outdir, 'cover-2000.jpg')); report.update(story_text_bottom=sy, story_box_bottom=syy)
    for n, c in enumerate(cards[start - 1:], start):
        fn = f'carousel-0900-{n:02d}.jpg'; y = card(c, os.path.join(outdir, fn)); files.append(fn)
        if y > 1320: report['tall'].append((fn, y))
    report['n'] = len(files)
    t = [cv2.resize(cv2.imread(os.path.join(outdir, f)), (270, 338), interpolation=cv2.INTER_AREA) for f in files]
    blank = np.full((338, 270, 3), 255, np.uint8)
    rows = [np.hstack(t[i:i + 9] + [blank] * (9 - len(t[i:i + 9]))) for i in range(0, len(t), 9)]
    cv2.imwrite(os.path.join(outdir, 'contact-sheet.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
    with open(os.path.join(outdir, 'links.txt'), 'w') as f:
        for n, c in enumerate(cards, 1): f.write(f"{n:02d} {c.get('info_url', '(carte)')}\n")
    json.dump(report, open(os.path.join(outdir, 'report.json'), 'w'), ensure_ascii=False)
    return report

if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1])); print(json.dumps(build(cfg, sys.argv[2]), ensure_ascii=False))
