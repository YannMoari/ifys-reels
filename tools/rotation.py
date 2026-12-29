#!/usr/bin/env python3
"""Destination rotation (RULES-IFYS.md § 3 ter, Stephanie 29/12/2026). Run BEFORE preparing any new destination episode.
  python3 tools/rotation.py --date 2026-12-31                                     -> last six episodes + categories to prefer
  python3 tools/rotation.py --date D --id ID --category CAT --region REGION [--famous yes|no]
Exit 1 = REFUSED: choose another destination. Warnings must be answered in the « reason »."""
import json, os, sys, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = {'mediterranee': 'Mediterranean coast', 'atlantique-manche': 'Atlantic and Channel coast', 'montagne': 'Mountains', 'lacs-rivieres': 'Lakes and rivers',
        'villes-villages-historiques': 'Historic towns and villages', 'grandes-villes': 'Major French cities', 'campagne-nature': 'Countryside, forests and natural parks', 'iles-insolite': 'Islands and unusual destinations'}
def episodes():
    """Published, programmed or approved episodes, oldest first. Reserves and ideas have no date or no category."""
    return sorted((x for x in json.load(open(ROOT + '/data/destinations.json'))['destinations'] if x.get('date') and x.get('category') and x.get('status') not in ('reserve', 'idee', 'abandonne')), key=lambda x: x['date'])
def check(date, id, category, region, famous=None):
    E = episodes(); before = [x for x in E if x['date'][:10] < date and x['id'] != id]; after = [x for x in E if x['date'][:10] > date and x['id'] != id]; last = before[-6:]; bad, warn = [], []
    if category not in CATS: bad.append(f'unknown category « {category} » (use: {", ".join(CATS)})')
    if any(x['id'] == id for x in before + after): bad.append('destination already used')
    if last and last[-1]['category'] == category: bad.append(f"same category as the previous episode ({last[-1]['id']}, {last[-1]['date'][:10]})")
    if after and after[0]['category'] == category: bad.append(f"same category as the next programmed episode ({after[0]['id']}, {after[0]['date'][:10]})")
    near = [x['id'] for x in last[-3:] if x['region'] == region]; far = [x['id'] for x in last[:-3] if x['region'] == region]
    if near: bad.append(f"region {region} already used in the last three episodes ({', '.join(near)})")
    if far: warn.append(f"region {region} used in the last six episodes ({', '.join(far)})")
    if sum(x['category'] == category for x in last) >= 2: warn.append('category already used twice in the last six episodes')
    if famous == 'yes' and len(last) >= 2 and all(x.get('famous') == 'yes' for x in last[-2:]): warn.append('third famous destination in a row: prefer a lesser-known town or village')
    return last, bad, warn
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--date', required=True); a.add_argument('--id', default=''); a.add_argument('--category'); a.add_argument('--region', default=''); a.add_argument('--famous', choices=['yes', 'no']); o = a.parse_args()
    last, bad, warn = check(o.date, o.id, o.category or 'montagne', o.region, o.famous)
    print('Last six episodes:'); [print(f"  {x['date'][:10]}  {x['id']:<22} {CATS[x['category']]:<40} {x['region']:<28} famous: {x.get('famous', '?')}") for x in last]
    if not o.category:
        n = {c: sum(x['category'] == c for x in last) for c in CATS}; prev = last[-1]['category'] if last else ''
        print('Categories to prefer:', ', '.join(c for c in sorted(CATS, key=n.get) if c != prev and n[c] == min(v for k, v in n.items() if k != prev))); print('Regions to avoid (last three):', ', '.join(dict.fromkeys(x['region'] for x in last[-3:]))); sys.exit(0)
    if not o.id or not o.region or not o.famous: bad.append('--id, --region and --famous are required')
    [print('REFUSED:', b) for b in bad]; [print('WARNING:', w) for w in warn]; print('RESULT:', 'REFUSED' if bad else 'OK'); sys.exit(1 if bad else 0)
