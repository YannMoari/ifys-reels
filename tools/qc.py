#!/usr/bin/env python3
"""IFYS quality control – run BEFORE scheduling anything. Exit code 1 = do NOT publish.
  python3 tools/qc.py --date 2026-12-21 [--carnet DIR] [--urls COMMIT]
Checks the day's files in the repo: Carnet config (16–18 cards, licences, sources, info links, verified excursions),
premium cover (3 candidates + chosen), Reel specs (word length, music licence), captions (format, hashtags, forbidden words),
rendered Carnet (text overflow, Story text above its box) and, with --urls, that every public file answers 200."""
import sys, os, re, json, glob, argparse, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OK_LIC = ('Unsplash License', 'Pexels License', 'Pixabay Content License', 'CC0', 'CC BY', 'CC BY-SA', 'Public domain')
BAD_WORDS = ('partage', 'partagez', 'share this', 'eleni', 'institut français', 'école', 'school', 'inscris', 'cours de français')
errors, warns = [], []
def E(m): errors.append(m)
def W(m): warns.append(m)

def check_carnet(cfg_path, outdir=None):
    cfg = json.load(open(cfg_path)); cards = cfg['cards']; n = len(cards) + 1
    if not 16 <= n <= 18: E(f'Carnet: {n} cartes (attendu 16–18)')
    for i, c in enumerate(cards, 2):
        if 'map' in c: continue
        for k in ('img', 'license', 'info_url', 'sources', 'title', 'fr', 'en', 'gr'):
            if not c.get(k): E(f'Carte {i:02d}: champ manquant « {k} »')
        if c.get('license') and not c['license'].startswith(OK_LIC): E(f'Carte {i:02d}: licence non acceptée « {c["license"]} »')
        for d in c.get('drives', []):
            if not (d.get('km') and d.get('min') and d.get('source')): E(f'Carte {i:02d}: trajet sans km/min/source vérifiée')
    cov = cfg.get('cover_spec')
    if not cov: E('Carnet: pas de couverture premium (cover_spec)')
    else:
        cs = json.load(open(os.path.join(ROOT, cov)))
        if len(cs.get('candidates', [])) < 3: E('Couverture: moins de 3 candidates comparées')
        if not cs.get('chosen'): E('Couverture: aucun choix motivé (« chosen »)')
        if cs.get('photo') not in cs.get('candidates', []): E('Couverture: la photo choisie ne fait pas partie des candidates')
    if outdir:
        rep = os.path.join(outdir, 'report.json')
        if os.path.exists(rep):
            r = json.load(open(rep))
            for fn, y in r.get('tall', []): E(f'{fn}: texte qui déborde (y={y})')
            c = r.get('cover', {})
            if c.get('story_text_bottom', 0) > 1920 - 470 - 20: E('Story 20h00: le texte touche le cadre rouge')
        n_files = len(glob.glob(os.path.join(outdir, 'carousel-0900-*.jpg')))
        if n_files != n: E(f'Carnet: {n_files} images rendues pour {n} cartes')
        if not os.path.exists(os.path.join(outdir, 'cover-2000.jpg')): E('Story 20h00: cover-2000.jpg absente')

def check_reels(date):
    lic = open(os.path.join(ROOT, 'assets/music/LICENSES.md')).read()
    specs = sorted(glob.glob(os.path.join(ROOT, f'reel-template/specs/{date}*.json')))
    if not specs: W(f'Aucun Reel trouvé pour {date}')
    for p in specs:
        s = json.load(open(p)); name = os.path.basename(p)
        m = s.get('music', '')
        if not m: E(f'{name}: pas de musique')
        elif os.path.basename(m) not in lic: E(f'{name}: musique {os.path.basename(m)} absente de LICENSES.md')
        for it in s.get('items', []):
            # since 21/12 reel.py never breaks inside a word; only a single word too wide for the line is a risk
            longw = max(it['fr'].split(), key=len)
            if len(longw) > 14: E(f'{name}: mot « {longw} » trop long pour une ligne (« {it["fr"]} »)')
            # specs rendered before the 21/12 template fix (reel.py letters()) may contain cut words
            if name < '2026-12-22' and len(it['fr']) > 14: W(f'{name}: rendu avec l\'ancien gabarit – vérifier la coupure de « {it["fr"]} »')
            for k in ('say', 'en', 'gr'):
                if not it.get(k): E(f'{name}: « {it["fr"]} » sans {k}')
        if s.get('mode') == 'story':   # 21/12 « le voyage d'abord »
            sc = s.get('scenes', []); ex = [x['expr'] for x in sc if x.get('expr')]
            if not 4 <= len(sc) <= 9: W(f'{name}: {len(sc)} scènes (une histoire tient en 4 à 9 scènes)')
            if not 1 <= len(ex) <= 3: E(f'{name}: {len(ex)} expressions FR (il en faut 1 à 3, intégrées au récit)')
            for x in sc:
                t = x.get('text', '')
                if not t: E(f'{name}: scène sans texte')
                elif max(len(w) for w in t.split()) > 14: E(f'{name}: mot trop long pour une ligne dans « {t} »')
                if len(t) > 70: E(f'{name}: texte trop long sur l\'image ({len(t)} car.) « {t} » – une phrase brève')
                if not x.get('sub'): E(f'{name}: « {t} » sans traduction EN · GR')
                if x.get('expr'):
                    for k in ('fr', 'say', 'en', 'gr'):
                        if not x['expr'].get(k): E(f'{name}: expression sans {k}')
            continue
        if len(s.get('items', [])) < 5: W(f'{name}: seulement {len(s.get("items", []))} découvertes (objectif TOP 10 si les faits vérifiés le permettent)')

BANKS = re.compile(r'unsplash|pexels|pixabay|wikimedia|wikipedia commons|shutterstock|istock|adobe stock|getty|freepik|📷', re.I)
def check_no_image_bank(date):
    """RULE 22/12: never show an image bank's name in an IG/FB caption (the source lives in data/image-sources.json)."""
    for f in sorted(glob.glob(os.path.join(ROOT, f'captions/{date}*'))) + sorted(glob.glob(os.path.join(ROOT, f'captions/{date}/*.txt'))):
        if os.path.isdir(f): continue
        for n, l in enumerate(open(f), 1):
            if BANKS.search(l): E(f'{os.path.relpath(f, ROOT)}:{n}: nom de banque d\'images interdit dans une légende → « {l.strip()} »')

def check_captions(date):
    check_no_image_bank(date)
    p = os.path.join(ROOT, f'captions/{date}.md')
    if not os.path.exists(p): E(f'Légendes absentes: captions/{date}.md'); return
    for sec in re.split(r'^=== ', open(p).read(), flags=re.M)[1:]:
        head, body = sec.split('\n', 1); head = head.strip(' =')
        lines = [l for l in body.strip().split('\n') if l.strip()]
        if not lines[0].startswith('📍 '): E(f'Légende {head}: la 1re ligne doit commencer par « 📍 »')
        tags = [t for l in lines if l.startswith('#') for t in l.split()]
        if len(tags) > 5: E(f'Légende {head}: {len(tags)} hashtags (max 5)')
        if not any(t.startswith('#IFYS') and t not in ('#IFYSLieux', '#IFYSActivites', '#IFYSSaveurs', '#IFYSCarnet') for t in tags): E(f'Légende {head}: #IFYS{{Lieu}} manquant')
        if not any(t in ('#IFYSLieux', '#IFYSActivites', '#IFYSSaveurs', '#IFYSCarnet') for t in tags): E(f'Légende {head}: #IFYS{{Catégorie}} manquant')
        low = body.lower()
        for w in BAD_WORDS:
            if w in low: E(f'Légende {head}: mot interdit « {w} »')
        if '?' not in lines[-1] and not any('?' in l for l in lines[-6:]): W(f'Légende {head}: pas de question finale')

PROMO = lambda date: '2030' if date >= '2026-12-25' else '2100'   # promo moved to 20:30 on 24/12 (older files keep their names)

def check_urls(commit, date, carnet_dir):
    import urllib.request
    paths = [f'{date}-{s}.mp4' for s in ('0600', '1400', '1800', PROMO(date) + '-promo')] + [f'covers/{date}-{s}.jpg' for s in ('0600', '1400', '1800', PROMO(date))]
    if carnet_dir: paths += [f'stories/{date}/{os.path.basename(f)}' for f in glob.glob(os.path.join(carnet_dir, 'carousel-0900-*.jpg'))] + [f'stories/{date}/cover-2000.jpg']
    for p in paths:
        u = f'https://raw.githubusercontent.com/YannMoari/ifys-reels/{commit}/{p}'
        try:
            code = urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=20).status
        except Exception as e: code = getattr(e, 'code', str(e))
        if code != 200: E(f'URL {p}: {code}')

def check_covers(date):
    """RULE 22/12: every Reel cover carries the mini map (top-right, featured département + pin).
    covers/{date}-covers.json lists the cover specs; each needs lat/lon/dept_code and its file must exist."""
    p = os.path.join(ROOT, f'covers/{date}-covers.json')
    if not os.path.exists(p): E(f'covers/{date}-covers.json absent : impossible de vérifier la carte sur les couvertures'); return
    specs = json.load(open(p)); slots = {os.path.basename(c['out'])[11:15] for c in specs}
    for need in ('0600', '1400', '1800', PROMO(date)):
        if need not in slots: E(f'couverture {date}-{need} absente (toutes les couvertures de Reels, promo comprise, ont la carte)')
    for c in specs:
        miss = [k for k in ('lat', 'lon', 'dept_code') if c.get(k) in (None, '')]
        if miss: E(f'{c["out"]}: champs carte manquants {miss}')
        if not os.path.exists(os.path.join(ROOT, c['out'])): E(f'{c["out"]}: fichier absent')
        if c.get('dest'):   # covers v2 (24/12): source + licence kept internally, one identity per day
            for k in ('sub', 'fr', 'en', 'photo_url', 'licence'):
                if not c.get(k): E(f'{c["out"]}: champ manquant « {k} »')
            if c.get('series') and c.get('part'):
                E(f'{c["out"]}: une série (jeu–dim) n\'est jamais numérotée {c["part"]}')
            if not c.get('series') and c.get('slot') != 'carnet' and c.get('part') not in ('1/3', '2/3', '3/3'):
                E(f'{c["out"]}: épisode de destination sans numéro 1/3, 2/3 ou 3/3')
            if c.get('licence') and not c['licence'].startswith(OK_LIC): E(f'{c["out"]}: licence non acceptée « {c["licence"]} »')
            if re.match(r'CC[ -]BY', c.get('licence') or ''): E(f'{c["out"]}: licence avec crédit public obligatoire, incompatible avec les couvertures IFYS')
    v2 = [c for c in specs if c.get('dest')]
    if len({(c['dest'], c.get('sub'), c.get('series')) for c in v2}) > 1: W('couvertures : plusieurs destinations/séries le même jour – normal seulement pour L’INSOLITE')
    ph = [c.get('photo_url') for c in v2 if c.get('photo_url')]
    if len(ph) != len(set(ph)): E('couvertures : la même photo est utilisée deux fois le même jour')

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--date', required=True); a.add_argument('--carnet-config'); a.add_argument('--carnet')
    a.add_argument('--urls'); a.add_argument('--skip-reels', action='store_true'); a.add_argument('--skip-captions', action='store_true')
    o = a.parse_args()
    if o.carnet_config: check_carnet(o.carnet_config, o.carnet)
    if not o.skip_reels: check_reels(o.date); check_covers(o.date)
    if not o.skip_captions: check_captions(o.date)
    if o.urls: check_urls(o.urls, o.date, o.carnet)
    print(json.dumps({'result': 'FAIL' if errors else 'PASS', 'errors': errors, 'warnings': warns}, ensure_ascii=False, indent=1))
    sys.exit(1 if errors else 0)
