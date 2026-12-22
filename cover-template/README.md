# IFYS Reel cover – the grid as a catalogue

Every Reel gets a custom « rêve » cover (Instagram instagram_create_video_post → cover_url, a public JPEG): the photo fades into night blue; top: location pill + mini France with the pin; bottom: « 1/3 · LIEUX », ONE French dream phrase that sells the place AND teaches (« Un café au Flore », « Un macaron, s’il vous plaît »), its pronunciation for English speakers / uhn ka-FAY oh FLOR /, then English and natural Greek. Fields: fr, say, en, gr, loc, part, slot, lat, lon, photo.
photo on top, navy band with the slot label (LIEUX / ACTIVITÉS / SAVEURS / LE MARCHÉ / EN FAMILLE / INSOLITE),
the series line, the place name, « ● département · anchor », and a mini France with the red pin.
The band sits inside the grid's 3:4 crop, so on the profile grid each day = one row of 3 tiles of the same place.
Validated by Stephanie on 16/12/2026 (« la grille doit être un jeu d'enfant »).

    python3 cover-template/cover.py spec.json     # spec = one object or a list, see example-2026-12-17.json
- photo: the Reel's best photo WITHOUT text (the original photo, not a frame with captions); "crop" optional; "focus_y" 0–1.
- part: « 1/3 » (06:00), « 2/3 » (14:00), « 3/3 » (18:00) – the 3 Reels of a day are one numbered set; caption first line « 📍 {place} · {département} — {SLOT} {part} ».
- slot: lieux | activites | saveurs | marche | famille | insolite
- place (short official name), sub (« Hautes-Pyrénées · 65 » or « Paris 6e · Rive gauche »), lat/lon, date_label = series line
  (« Départements · Hautes-Pyrénées », « Paris, quartier par quartier · 2 », « Samedi au marché · 1 »…).
Save to covers/{date}-{HHMM}.jpg, commit, use the commit-pinned jsDelivr URL as cover_url. LOOK at the cover before use.
Music Reels: no IFYS cover (Stephanie posts them in the app).

## Carte obligatoire (règle permanente du 22/12/2026)
Chaque couverture contient la mini-carte (haut droite, 260 px à (790, 250), département en rouge + repère).
Champs OBLIGATOIRES dans chaque spec : `lat`, `lon`, `dept_code` (ex. "68"). Sans eux, `cover.py` refuse.
Slots : lieux, activites, saveurs, culture, marche, famille, insolite, carnet (promo 21:00), musique.
