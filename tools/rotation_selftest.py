#!/usr/bin/env python3
"""Proves the rotation rules of RULES § 3 ter on a fixed example."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rotation as R
X = lambda d, i, c, r, f='yes': dict(date=d, id=i, category=c, region=r, famous=f)
base = [X('2026-12-28', 'bordeaux', 'grandes-villes', 'Nouvelle-Aquitaine'), X('2026-12-31', 'quartier', 'grandes-villes', 'Île-de-France'), X('2027-01-03', 'chamonix', 'montagne', 'Auvergne-Rhône-Alpes'), X('2027-01-04', 'lundi', 'atlantique-manche', 'Normandie', 'no')]
R.episodes = lambda: sorted(base, key=lambda x: x['date']); ok = True
def T(n, c):
    global ok; ok &= bool(c); print('OK  ' if c else 'FAIL', n)
_, b, w = R.check('2027-01-05', 'a', 'atlantique-manche', 'Bretagne', 'no'); T('Mon-Wed: same category refused', b)
_, b, w = R.check('2027-01-05', 'a', 'campagne-nature', 'Normandie', 'no'); T('Mon-Wed: same region refused', b)
_, b, w = R.check('2027-01-05', 'a', 'lacs-rivieres', 'Centre-Val de Loire', 'no'); T('Mon-Wed: contrast accepted', not b and not w)
_, b, w = R.check('2027-01-06', 'a', 'grandes-villes', 'Hauts-de-France', 'no'); T('Wednesday big city before a Thursday quarter allowed', not b)
_, b, w = R.check('2027-01-01', 'a', 'grandes-villes', 'Occitanie', 'no'); T('recent category: justify, not refused', not b and w)
_, b, w = R.check('2027-01-02', 'bordeaux', 'iles-insolite', 'Corse', 'no'); T('destination already used refused', b)
_, b, w = R.check('2027-01-02', 'a', 'plage', 'Corse', 'no'); T('unknown category refused', b)
print('ALL PASSED' if ok else 'FAILURES'); sys.exit(not ok)
