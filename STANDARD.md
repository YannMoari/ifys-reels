# IFYS – LE STANDARD DU FUTUR (17/12/2026)

Checklist that EVERY daily builder follows before publishing on @ifys_nicosia and the Facebook Page
« IFYS institute Nicosia ». It sits on top of RULES-IFYS.md (17/12): if the two disagree, RULES-IFYS.md wins
(e.g. Reels end on their Carnet, music Mon/Wed/Sat). Old posts: keep everything, delete nothing, archive nothing.
Audience: English- and Greek-speaking people, under 30, who love France. French first + EN + ΕΛ.
Never: Eleni (or any AI character), share requests (« partage… »), hard selling, enrolment pitches.

## 0. The 5 lessons from the past (data 14–17/12, Windsor.ai)
1. REELS ONLY CARRY REACH. IG Reels averaged ~50 accounts reached (8 Reels) vs ~11 for photos/carousels (×5);
   FB Reels ~160 vs ~4 for photos/albums (×40). → Reels are the shop window; carousels are the library
   (judge carousels by saves, not reach). Every carousel's first card must be as strong as a Reel cover.
2. IMAGE FIRST, NO RIDDLE FIRST. Reels that opened on one famous image (Mont-Saint-Michel morning, skip 65%;
   Monroe, skip 68%) were watched; Reels that opened with a riddle card « Devine le sport / d'où vient ce
   festin » were skipped 96–100%. → Second 0 = the most iconic moving image + place name (≤3 words).
   The quiz goes at the END.
3. A HUMAN FACE WINS. The Monroe music Reel = best IG reach (119), best watch time (7.1 s), the only Reel
   with likes (5). → Show a real person in the first 3 s when possible (artisan, chef, singer, market seller).
4. SHORT LISTS BEAT LONG LISTS. TOP 12 / TOP 8 Reels had the worst skip (96–100%); average watch time is
   only 4–10 s. → Max 5–6 places per Reel, the best one FIRST (not saved for the end), a new shot every 1.5–2 s.
5. ONE EASY QUESTION, NOT A CTA PILE. 31 posts, many A/B/C quizzes + share requests + « link in bio »:
   0 comments, 0 Instagram shares. → One single, easy, opinion question (« Salé ou sucré ? 🍰/🧀 »),
   no share requests, no more than one CTA per caption.
(Small sample: 4 days, 13 IG / 2 FB followers. Re-check every Sunday with Windsor and update this list.)

## 1. Grid (Instagram profile)
- [ ] From 19/12 the grid of a day = 06:00 LIEUX · 09:00 the ONE Carnet · 14:00 ACTIVITÉS · 18:00 SAVEURS (1/3, 2/3, 3/3 Mon–Wed only)
      (+ music on Mon/Wed/Sat). The 20:30 Carnet promo Reel goes to the Reels tab ONLY (share_to_feed=false).
- [ ] Music Reel (Mon/Wed/Sat 21:00, always the last publication of the day) must not break the rows: publish it to the Reels tab only (not in the
      grid) when the tool allows it; otherwise warn Stephanie in the review email.
- [ ] Never publish the same content twice (Reel + identical carousel with the same caption).
- [ ] Every cover uses the same template (cover-template/): same font, same position, same IFYS badge.

## 2. Covers (v2, 24/12 – see cover-template/README.md)
- [ ] One authentic, high-resolution photo of the exact subject; it stays the main attraction. No collage.
- [ ] Destination name big, same place, same wording on the 3 episodes and the Grand Carnet.
- [ ] Solid navy map disc top-right on every geographical cover. None on ordinary music covers.
- [ ] Mon–Wed: LIEUX 1/3 · ACTIVITÉS 2/3 · SAVEURS 3/3 + progress bar. Grand Carnet = cream band, no number.
- [ ] Thursday: red tag QUARTIER DE FRANCE, city name big, no number, no progress bar.
- [ ] Fri–Sun: red tag L’INSOLITE / AU MARCHÉ / EN FAMILLE + « RENDEZ-VOUS HEBDOMADAIRE ». Never 1/3, 2/3, 3/3.
- [ ] Day accent right (Mon–Wed blue, Thu burgundy, Fri ochre, Sat green, Sun purple), on shapes only, never on text.
- [ ] French title + one short English line. No Greek, no pronunciation, no photo credit.
- [ ] Readable at real grid size: `python3 cover-template/tile.py grid OUT.jpg …` (3 columns, 130 px, 3:4).

## 3. Reels
- [ ] 0.0 s: moving iconic image + place name. No title card, no logo intro, no riddle.
- [ ] By 3 s: the strongest discovery. A real person if possible.
- [ ] 5–6 shots max, best first, 1.5–2 s per shot, total 40–60 s (reel-template).
- [ ] Prefer vertical VIDEO clips (Pexels/Pixabay video, official tourism accounts) over still photos;
      never a stretched or pixelated horizontal photo; 1080×1920.
- [ ] On-screen text: one short French line, large; EN + ΕΛ in smaller text below; never more than 2 lines.
- [ ] Map moment (« image first » Reels with the map): the pin on La carte IFYS appears just before the end card.
- [ ] End card = the Carnet (RULES-IFYS §12) + the easy question.

## 4. Carnets (feed carousels 4:5)
- [ ] Card 1 = a cover as strong as the Reel cover (lesson 1); card 2 = the best photo; useful info after.
- [ ] Each card: one idea, one photo, FR title + EN/ΕΛ lines, a practical fact (where, how far, when).
- [ ] Last card: « Ce lieu sur La carte IFYS » + the map pin visual (the map link lives in the bio).
- [ ] Instagram: first 10 cards must work alone; Facebook: full Carnet.

## 5. Captions (Instagram and Facebook)
- [ ] Line 1 (≤125 characters, visible before « … plus »): 📍 place + what you will feel/see. No question first.
- [ ] Then 3 short lines: 🇫🇷 FR · 🇬🇧 EN · 🇬🇷 ΕΛ (one sentence each).
- [ ] One easy question (lesson 5). No « partage », no « link in bio » on Reels except « 🗺️ La carte IFYS → bio ».
- [ ] Max 5 hashtags, at the very end, + tag the official tourism account of the place.
- [ ] Credits (📷 🎵) on the last line, short.
- [ ] Facebook: same caption, but the map link is clickable: https://claude.ai/artifact/6KqsGr5dYAJ4EJjzDojyYM
      (never the old ifys.nanocorp.app link).

## 6. La carte IFYS
- [ ] https://claude.ai/artifact/6KqsGr5dYAJ4EJjzDojyYM is the ONE link everywhere: Instagram bio link,
      🗺️ Highlight, pinned post, Facebook button « En savoir plus », Facebook website field, Facebook captions,
      Carnet last card. Reels themselves point to their Carnet (RULES-IFYS §12).
- [ ] The day's pin is added every day (map-template/) and confirmed in the review email.

## 7. Music
- [ ] Royalty-free / CC BY tracks credited, or the original song added by Stephanie by hand on music days.
- [ ] Music Reel: open on the singer's face (lesson 3), song title on screen, one question about the song.

## 8. Facebook Page
- [ ] Publish Reels as Reels (they get ×40 the reach of photos on the Page).
- [ ] Never publish empty posts (albums or shares without a message).
- [ ] Same caption rules; map link clickable; no Eleni, no share requests.

## 9. Before publishing – final check (30 s)
- [ ] Grid preview: does today's row look like ONE place? Covers aligned?
- [ ] First second of each Reel = image, not text?  [ ] ≤6 shots?  [ ] One question only?
- [ ] FR + EN + ΕΛ present and correct?  [ ] No Eleni, no « partage », no selling?
- [ ] Map pin added? Links working?
