# IFYS Reel template v2 – OpenMontage / HyperFrames (validated by Stephanie, 16/12/2026)
From 18/12/2026, EVERY Reel (06:00 lieux, 14:00 activités, 18:00 saveurs) is built with this template,
in "extreme quality": HyperFrames (the render engine of OpenMontage) – kinetic letter-by-letter titles,
cinematic transitions between every scene (zoom-through, whip pans with motion blur, light leaks, white flash, focus pull, film burn), cinema letterbox opening and closing, camera shake on the answer, motion-blur streak on each word, slow Ken Burns on every photo, Story-style progress bar,
film grain + vignette, quiz cards that slide in, « RÉPONSE X ✓ » stamp, « On y va ? » end card.
Structure (same game as before): hook « Devine… » → quiz A/B/C → N°1 = the answer → N°2…N°7 → « On y va ? ».
One French word per screen + EN + ΕΛ, each screen ≥ 3.3 s. Total ≈ 30–37 s.

Build:  python3 reel.py spec.json "OUT/IFYS dd-mm hhhmm Reel xxx.mp4"   (≈ 4 min; Node ≥ 22, ffmpeg, Pillow)
Spec:   see example-2026-12-17-1400.json (Saint-Germain, activités). 5–7 items.
Photos: only sharp, high-resolution (≥ 1600 px) free photos – Unsplash (images.unsplash.com/photo-…?fm=jpg&q=88&w=2000),
        Pexels, Wikimedia Commons – whose description names the exact place/subject. LOOK at each photo first.
Music:  local audio file (royalty-free, matching the region; credit it in the caption). Optional.
Check:  the script prints the contact sheet path – LOOK at it (text readable, nothing cut off, subject visible)
        before using the Reel; fix the spec and rebuild if needed.

## Vocabulary screens « image first » (Stephanie, 16/12 22:35 – replaces the old N° screen)
Goal: someone who does not care about French must want to travel. The PHOTO dominates.
- Each item: 1 s of almost bare photo, then a small signature: « N°n » + « 📍 exact place on the photo », the French word with
  its article colour-coded by gender (le/un = blue ♂, la/une = red ♀, les/des = gold), one line « / pronunciation for English speakers / »,
  one line « English · Greek ». Then the text folds away (meta disappears, block shrinks) so the photo ends bare.
- The text goes automatically into the calmest band of the photo (sky/water → top, busy top → bottom) – override with "zone":"top"|"low".
- Item fields: fr (with article), say (« luh POHN »), en, gr (with article), place (short!), fact, phrase/phrase_en/phrase_gr
  (fact and phrase are NOT shown on screen – put them in the caption: « 💬 On se retrouve sur le pont ? = Meet me on the bridge? »).
- Items last 4.4 s (first 4.8 s). Example: example-2026-12-17-1400.json.

## Activités: « Pour les enfants / Pour les grands » (Stephanie, 17/12)
- Activities Reels alternate kids and grown-ups (4 + 4): item field "who": "enfants" (red chip) or "grands" (cream chip).
- Words of 10+ letters get a smaller size automatically (no broken word like « balançoir/e »).
- Avoid promoting one single café or brand twice in a day (17/12: no Café de Flore after the morning Reel).
- Map cards: never show a café/brand as a spot; use landmarks, gardens, museums (map-template/configs/2026-12-17-paris-6e-v2.json).

## End card → Carnet (Stephanie's rules of 17/12, see /RULES-IFYS.md)
- The end card (6 s) now adds « Pour aller plus loin… découvrez notre Carnet ! » + EN/ΕΛ + « 📖 {end.carnet} · @ifys_nicosia ».
  Spec field end.carnet = « Carnet Lieux à 09:00 » / « Carnet Activités à 16:00 » / « Carnet Saveurs à 19:30 ».
- end.small = « Découvre la France chaque jour · IFYS » (international audience, no « Learn French in Nicosia »).
- Reels last about 40–60 s (8 items + map card ≈ 50 s). Never promise a clickable link in a Reel.
