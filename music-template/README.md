# IFYS – « Le Rendez-vous musical » (validated by Stephanie, 16/12/2026)
Music days: Monday, Wednesday, Saturday (changed 17/12). Build the day BEFORE, email before 17:00.
- 12:00 Reel (27 s, silent): Stephanie adds the song in the Instagram app and schedules it there (Programmer).
- 12:05 Story, 5 cards, published automatically on Instagram + Facebook Page (instagram_create_story / facebook_organic_create_photo_story).
- Song = the artist's MOST SUCCESSFUL song (most YouTube views, verified). Card 5 = his/her newest song or tour news (verified).
- Never quote lyrics, never re-upload the official clip, no photos of the artist in the cards.
Build: copy spec-2026-12-17.json, change every text (all facts verified with a web search), then
`python3 music.py spec-YYYY-MM-DD.json OUT` → OUT/reel-1200.mp4 + OUT/12h05-01…05.jpg.
Put the jpgs in stories/YYYY-MM-DD/12h05-0N.jpg, commit, push, use commit-pinned jsDelivr URLs.
Fonts: DM Serif Display (SIL OFL) in fonts/, Inter from the system.

## Couverture (24/12/2026)
La couverture du Rendez-vous musical a son propre gabarit : `cover-template/music_cover.py` (voir `cover-template/README.md`).
Photo de l'artiste seulement si son identité et sa licence sont vérifiées. Le contenu du Reel ne change pas.
