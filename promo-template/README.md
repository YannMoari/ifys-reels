# IFYS – « Le Carnet s'ouvre » : the Carnet promo Reel (validated by Stephanie, 17/12/2026)

A separate, additional format. It does NOT replace or change the PLACES / ACTIVITIES / FLAVOURS Reels,
the Carnet card design, the covers or the map. It reuses them.

When: every day from Saturday 19/12/2026, 20:30 Cyprus time since 24/12/2026, Sunday included (before: 21:00). Always after the 20:00 Story and before the 21:00 music Reel.
Where: Instagram @ifys_nicosia as a Reel in the REELS TAB ONLY (instagram_create_video_post with share_to_feed=false,
so the grid stays the day's 3 Reels + the Carnet) and the Facebook Page as a Reel (facebook_organic_create_reel).
If share_to_feed=false is refused, publish to the Reels tab with share_to_feed=true and warn Stephanie.

Length 16.4 s, 1080×1920, 30 fps. Six beats, built only from the day's real files:
1. 0–2.2 s  THE PLACE – the day's best photo, full bleed, IFYS pill + « {Lieu} / & ses merveilles » (no logo intro, no riddle).
2. 2.2–4 s  IT BECOMES A CARNET – the photo shrinks into the Carnet's polaroid on the cream page:
            « Votre carnet de voyage » + « le carnet » / luh kar-NAY / + EN · ΕΛ.
3. 4–9.4 s  FLIP THROUGH – real Carnet cards flick past (2 LIEUX, 1–2 ACTIVITÉS, 2 SAVEURS), chips light up;
            headline « Tout pour préparer votre escapade ! ». Too fast to read: curiosity, not a copy of the guide.
4. 9.4–11.4 s USEFUL FOR REAL – the « Le conseil IFYS » practical card + « CONSEILS PRATIQUES » box.
5. 11.4–13.2 s ON THE MAP – the Carnet's existing map card.
6. 13.2–16.4 s GO FIND IT – mini profile grid with the Carnet tile glowing + red box « Le Carnet complet → sur notre profil ».

Build:  python3 promo-template/promo.py spec.json "OUT/{date}-2030-promo.mp4"   (≈ 20 s, Pillow + ffmpeg)
Spec:   example-2026-12-17.json. Fields: loc (pill text), title_l1 (place, short), title_l2 (« & ses merveilles »),
        carnet_label (top-right of the cream page), hero (the day's best photo WITHOUT text, URL or path),
        hero_focus_y (0–1), cards {lieux[2], activites[1–2], saveurs[2], conseils, carte, grid_cover}
        = the day's 4:5 Carnet carousel JPEGs (grid_cover = card 1), music (optional local file, credited).
Check:  LOOK at the printed contact sheet (title not cut, cards readable as cards, CTA box complete) before use.

Caption (FR first, EN + ΕΛ, max 5 hashtags):
📍 {Lieu} : tout pour préparer votre escapade, dans un seul Carnet 📖
🇫🇷 Lieux · activités · saveurs · conseils pratiques : le Carnet complet est sur notre profil.
🇬🇧 Places, things to do, food and practical tips: the full Carnet is on our profile.
🇬🇷 Μέρη, δραστηριότητες, γεύσεις και πρακτικές συμβουλές: ολόκληρο το Carnet είναι στο προφίλ μας.
💬 le carnet = the travel notebook · το σημειωματάριο
One easy question (e.g. « Vous partiriez en été ou en hiver ? »). No share request, no clickable-link promise on Instagram.
Facebook: same caption + « 📖 Le Carnet : {permalink of the day's Carnet post} » (clickable on Facebook).
