#!/usr/bin/env python3
"""IFYS Reel covers v2 (LIEUX / ACTIVITÉS / SAVEURS, weekly series, Grand Carnet promo). See README.md.
   python3 cover-template/cover.py spec.json        (one object or a list)
French title + one short English line. Greek and pronunciation live in the Reel and the caption, never on the cover."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tile as T

def cover(s):
    t = T.geo_tile(s); ph = T.open_photo(s)
    T.reel(ph, t, (s.get('focus_x', .5), s.get('focus_y', .5))).save(s['out'], quality=93); return s['out']

if __name__ == '__main__':
    sp = json.load(open(sys.argv[1]))
    for s in (sp if isinstance(sp, list) else [sp]): print(cover(s))
