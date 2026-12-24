#!/usr/bin/env python3
"""IFYS « RENDEZ-VOUS MUSICAL » cover (1080x1920), separate from the travel covers.
   python3 cover-template/music_cover.py spec.json              → real cover, only with a verified, licensed artist photo
   python3 cover-template/music_cover.py spec.json --model      → layout model WITHOUT photo, marked « MODÈLE » (never publish)
Spec: {"artist", "song" (exact title), "photo", "focus_x", "focus_y", "out",
       "photo_rights": {"identity_verified": true, "source_url", "licence", "proof"}}
No verified photo = no cover: report it to Stephanie, never use another or approximate image."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tile as T
from PIL import Image, ImageDraw

def check_rights(s):
    r = s.get('photo_rights') or {}
    if r.get('identity_verified') is not True: T.refuse(s, 'artist identity not verified on this photo')
    miss = [k for k in ('source_url', 'licence', 'proof') if not r.get(k)]
    if miss: T.refuse(s, f'image licence not documented: {miss}')
    l = r['licence'].upper()
    if 'CC' in l and 'BY' in l:
        T.refuse(s, f"{r['licence']} requires a public credit, but IFYS never shows photo credits: get written permission instead")

def model_photo():
    im = Image.new('RGB', (1080, 1180), (46, 62, 92)); d = ImageDraw.Draw(im)
    for i in range(1180): d.line((0, i, 1080, i), fill=(40 + i // 40, 56 + i // 40, 88 + i // 36))
    d.multiline_text((540, 690), 'PHOTO OFFICIELLE\nDE L’ARTISTE\n(licence vérifiée)', font=T.XB(58), fill=(196, 206, 224), anchor='mm', align='center', spacing=18)
    d.text((1040, 312), 'MODÈLE', font=T.XB(44), fill=(196, 206, 224), anchor='rm'); return im

if __name__ == '__main__':
    s = json.load(open(sys.argv[1])); model = '--model' in sys.argv
    t = T.music_tile(s)
    if model: ph = model_photo()
    else: check_rights(s); ph = T.open_photo(s)
    T.reel(ph, t, (s.get('focus_x', .5), s.get('focus_y', .5))).save(s['out'], quality=93); print(s['out'])
