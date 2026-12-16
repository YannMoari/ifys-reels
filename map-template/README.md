# IFYS map card – « Où sommes-nous ? »

Shows foreigners WHERE in France the day's place is, in a clever way:
France map + pin + Paris as anchor + **Cyprus drawn at the same scale** + distance as "≈ crossing Cyprus N times".
Paris days: the 20 arrondissements, the district lit in red, 4 landmarks (Tour Eiffel, Notre-Dame, Sacré-Cœur, Arc de Triomphe),
a zoom box with the spots of the day, a mini France, and "N min walk to Notre-Dame".
Texts in French + English + Greek. Validated by Stephanie on 16/12/2026.

## Run
    pip install --break-system-packages cairocffi pillow
    python3 map-template/mapcard.py map-template/configs/SPEC.json --video
Outputs `{out}-story.png` (1080×1920), `{out}-feed.png` (1080×1350, 4:5) and with `--video` `{out}-reel-opener.mp4` (3.5 s pin drop, 1080×1920, no sound).
Takes ~6 s. LOOK at the PNG before using it (labels must not overlap; move a spot label with "dx"/"dy" in px).

## Spec
France (Mon–Wed départements, Fri, Sat, Sun):
    {"mode":"france","place":"Gavarnie","lat":42.733,"lon":-0.010,"dept_code":"65","dept_name":"Hautes-Pyrénées",
     "region":"Occitanie","facts":["2h drive from Toulouse","Spain is just over the mountain"],"out":"out/gavarnie"}
  - lat/lon = the main place of the day (verify). dept_code lights the département. 2 facts max, short, in English:
    anchors foreigners know (nearest big city, Spain/Italy/Switzerland/the sea, "1h from Bordeaux").
  - "mystery": true → no name, no highlight, pin with "?", title « Devine où on est ? » and "clues" instead of facts.
Paris (Thursday « Paris, quartier par quartier »):
    {"mode":"paris","arr":6,"title":"Saint-Germain-des-Prés","subtitle":"& Odéon",
     "spots":[{"name":"Café de Flore","lat":48.8541,"lon":2.3326,"dx":-140,"dy":-10}, ...],
     "facts":["Rive gauche, the Left Bank of the Seine", "..."],"out":"out/paris-6e"}
  - spots = 3–5 places of the day's carnet (same names as the cards), labels moved with dx/dy until none overlap.

## Where it goes (rule for every daily pack)
- STORY: the story PNG is the FIRST card of the 09:00 carnet (file `09h00-00.jpg`, published before 09h00-01), so every day starts with « Où sommes-nous ? ».
- REELS: the Reel keeps its « Devine… » hook in the first 2–3 s (never put the map first). Put the MYSTERY map card (or the opener mp4 made with "mystery": true) right after the hook as a clue screen, and the full map card (pin + name) at the answer screen.
- FEED carousels (Sunday « Carnet de la semaine »): the feed PNG as slide 2.
- Captions: first line after the hook = « 📍 {place} · {département or arrondissement} · {anchor} ».
