#!/usr/bin/env python3
"""Journal interne des images (RULE 22/12) : source, lien, licence de chaque image utilisée un jour donné.
Les légendes ne nomment JAMAIS la banque d'images ; tout est ici.
   python3 tools/image_log.py 2026-12-23   → met à jour data/image-sources.json (idempotent)"""
import json, os, re, sys, glob
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LIC = [('unsplash.com', 'Unsplash', 'Unsplash License – https://unsplash.com/license'),
       ('pexels.com', 'Pexels', 'Pexels License – https://www.pexels.com/license/'),
       ('pixabay.com', 'Pixabay', 'Pixabay Content License – https://pixabay.com/service/license-summary/'),
       ('wikimedia.org', 'Wikimedia Commons', 'voir la page du fichier (CC0 / CC BY / domaine public uniquement)')]
def entries(date):
    files = glob.glob(os.path.join(ROOT, f'reel-template/specs/{date}*.json')) + glob.glob(os.path.join(ROOT, f'carnet-template/configs/{date}*.json')) \
          + glob.glob(os.path.join(ROOT, f'promo-template/specs/{date}*.json')) \
          + glob.glob(os.path.join(ROOT, f'covers/{date}-covers.json'))
    out = {}
    for f in files:
        for u in re.findall(r'https://[^"\s]+', open(f).read()):
            for dom, src, lic in LIC:
                if dom in u:
                    key = re.sub(r'\?.*', '', u)
                    out.setdefault(key, {'date': date, 'source': src, 'url': u, 'licence': lic, 'used_in': []})
                    rel = os.path.relpath(f, ROOT)
                    if rel not in out[key]['used_in']: out[key]['used_in'].append(rel)
    return out
if __name__ == '__main__':
    d = sys.argv[1]; p = os.path.join(ROOT, 'data/image-sources.json')
    log = json.load(open(p)) if os.path.exists(p) else {'_doc': 'Journal interne des images IFYS : source, lien, licence, vérification. Jamais affiché dans les légendes.', 'images': {}}
    new = entries(d)
    for k, v in new.items():
        old = log['images'].get(k, {}); v.update({x: old[x] for x in ('verified', 'note', 'page', 'evidence', 'licence_refused') if x in old}); v.update({'licence': old['licence']} if old.get('licence') and 'wikimedia.org' in k else {}); log['images'][k] = v
    json.dump(log, open(p, 'w'), ensure_ascii=False, indent=1); print(len(new), 'images', d)
