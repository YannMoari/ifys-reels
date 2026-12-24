#!/usr/bin/env python3
"""Record ONE publication confirmed by the publishing tool (never a generated file that was not published).
  python3 tools/log_pub.py DATE SLOT DEST CAT PLATFORM STATUS [--id ID] [--url URL] [--error TEXT] [--name ITEM ...]
STATUS: published | failed | deleted.  With STATUS=published and --name, the items move to destinations.json « published »."""
import sys, os, json, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = argparse.ArgumentParser()
for k in ('date', 'slot', 'dest', 'cat', 'platform', 'status'): a.add_argument(k)
a.add_argument('--id'); a.add_argument('--url'); a.add_argument('--error'); a.add_argument('--name', nargs='*', default=[])
o = a.parse_args()
if o.status not in ('published', 'failed', 'deleted'): sys.exit('status invalide')
if o.status == 'published' and not (o.id or o.url): sys.exit('refusé : une publication « published » doit avoir l\'id ou l\'URL renvoyé par l\'outil')
if o.cat == 'promo' and o.date >= '2026-12-24' and o.slot in ('21:00', '21:15'):   # promo is at 20:30 since 24/12: never log the old time
    print(f'heure corrigée : {o.slot} -> 20:30 (RULES § 2)'); o.slot = '20:30'
P = os.path.join(ROOT, 'data/publications.json'); pub = json.load(open(P))
item = {k: v for k, v in dict(date=o.date, slot=o.slot, dest=o.dest, cat=o.cat, platform=o.platform, id=o.id, url=o.url, status=o.status, error=o.error).items() if v}
if any(all(x.get(k) == item.get(k) for k in ('date', 'slot', 'platform', 'id')) for x in pub['items']): print('déjà enregistré'); sys.exit(0)
pub['items'].append(item); json.dump(pub, open(P, 'w'), ensure_ascii=False, indent=1)
if o.status == 'published' and o.name:
    D = os.path.join(ROOT, 'data/destinations.json'); db = json.load(open(D))
    d = next(x for x in db['destinations'] if x['id'] == o.dest)
    lst = d.setdefault('published', {}).setdefault(o.cat, [])
    for n in o.name:
        if not any(e['name'] == n for e in lst): lst.append({'name': n, 'proof': o.url or o.id})
    prog = d.get('programmed', {}).get(o.cat, [])
    d.get('programmed', {})[o.cat] = [x for x in prog if x not in o.name] if prog else prog
    json.dump(db, open(D, 'w'), ensure_ascii=False, indent=1)
print('ok', item)
