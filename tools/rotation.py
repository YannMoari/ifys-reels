#!/usr/bin/env python3
"""Destination rotation (RULES-IFYS.md § 3 ter, Stephanie 29/12/2026). Run BEFORE preparing any new destination episode.
  python3 tools/rotation.py --date 2026-12-31                                     -> last six episodes + categories to prefer
  python3 tools/rotation.py --date D --id ID --category CAT --region REGION --famous yes|no [--reason "…"]
Exit 1 = REFUSED: choose another destination. Exit 2 = JUSTIFY: allowed, with an editorial reason that answers the warnings."""
import json, os, sys, argparse, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = {'mediterranee': 'Mediterranean coast', 'atlantique-manche': 'Atlantic and Channel coast', 'montagne': 'Mountains', 'lacs-rivieres': 'Lakes and rivers',
        'villes-villages-historiques': 'Historic towns and villages', 'grandes-villes': 'Major French cities', 'campagne-nature': 'Countryside, forests and natural parks', 'iles-insolite': 'Islands and unusual destinations'}
def episodes():
    """Published, programmed or approved episodes, oldest first. Reserves and ideas have no date or no category."""
    return sorted((x for x in json.load(open(ROOT + '/data/destinations.json'))['destinations'] if x.get('date') and x.get('category') and x.get('status') not in ('reserve', 'idee', 'abandonne')), key=lambda x: x['date'])
def check(date, id, category, region, famous=None):
    """Refused: unknown category, destination already used, or Monday to Wednesday without contrast. Everything else is judged on editorial merit: the warnings need a reason."""
    E = episodes(); before = [x for x in E if x['date'][:10] < date and x['id'] != id]; near = [x for x in E if x['date'][:10] > date and x['id'] != id][:1]; last = before[-6:]; bad, warn = [], []
    if category not in CATS: bad.append(f'unknown category « {category} » (use: {", ".join(CATS)})')
    if any(x['id'] == id for x in E if x['date'][:10] != date): bad.append('destination already used')
    d = dt.date.fromisoformat(date); mon = d - dt.timedelta(days=d.weekday())
    if d.weekday() < 3:   # Monday, Tuesday, Wednesday: three contrasting destinations
        for x in E:
            y = dt.date.fromisoformat(x['date'][:10])
            if y != d and mon <= y <= mon + dt.timedelta(days=2):
                if x['category'] == category: bad.append(f"Monday to Wednesday must contrast: same category as {x['id']} ({y})")
                if x['region'] == region: bad.append(f"Monday to Wednesday must contrast: same region as {x['id']} ({y})")
    for x in last[-1:] + near:
        if x['category'] == category: warn.append(f"same category as the neighbouring episode {x['id']} ({x['date'][:10]})")
    r = [x['id'] for x in last if x['region'] == region]
    if r: warn.append(f"region {region} used in the last six episodes ({', '.join(r)})")
    if sum(x['category'] == category for x in last) >= 2: warn.append('category already used twice in the last six episodes')
    if famous == 'yes' and len(last) >= 2 and all(x.get('famous') == 'yes' for x in last[-2:]): warn.append('third famous destination in a row: consider a lesser-known town or village')
    return last, bad, warn
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--date', required=True); a.add_argument('--id', default=''); a.add_argument('--category'); a.add_argument('--region', default=''); a.add_argument('--famous', choices=['yes', 'no']); a.add_argument('--reason', default=''); o = a.parse_args()
    last, bad, warn = check(o.date, o.id, o.category or 'montagne', o.region, o.famous)
    print('Last six episodes:'); [print(f"  {x['date'][:10]}  {x['id']:<22} {CATS[x['category']]:<40} {x['region']:<28} famous: {x.get('famous', '?')}") for x in last]
    if not o.category:
        n = {c: sum(x['category'] == c for x in last) for c in CATS}; prev = last[-1]['category'] if last else ''
        print('Categories to prefer:', ', '.join(c for c in sorted(CATS, key=n.get) if c != prev and n[c] == min(v for k, v in n.items() if k != prev))); print('Regions seen recently:', ', '.join(dict.fromkeys(x['region'] for x in last))); sys.exit(0)
    if not o.id or not o.region or not o.famous: bad.append('--id, --region and --famous are required')
    [print('REFUSED:', b) for b in bad]; [print('WARNING:', w) for w in warn]; need = bool(warn) and len(o.reason.strip()) < 25
    print('RESULT:', 'REFUSED' if bad else 'JUSTIFY (--reason, one real sentence)' if need else 'OK'); sys.exit(1 if bad else 2 if need else 0)
