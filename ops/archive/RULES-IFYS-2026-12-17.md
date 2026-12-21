# IFYS – RÈGLES ÉDITORIALES ET D'AUTOMATISATION (version du 17/12/2026, validée par Stephanie)

These rules come from Stephanie's document « IFYS — Complete editorial, content and automation instructions »
(17/12/2026) and her answers the same day. They UPDATE the existing system; they do not redesign it.
Everything not changed here stays as before: IFYS identity, Reel template (reel-template/), Carnet card design,
timetable, France map (« La carte IFYS »), automation architecture, content history and rotation,
review before publication, music instructions (music-template/).
When this file and /home/claude/ifys-rules.md disagree, THIS FILE WINS. Copy every rule below into
/home/claude/ifys-rules.md (replace the older rules it overrides, keep everything else).

## 0. UPDATE 17/12/2026 16:00 – ONE CARNET + CARNET PROMO REEL (validated by Stephanie, applies from SATURDAY 19/12)
This section overrides sections 5, 9, 10, 11 and 12 wherever they differ. 18/12 stays exactly as already built.
- DAILY TIMETABLE from 19/12 (Cyprus time): 06:00 PLACES Reel · 09:00 THE CARNET carousel (ONE per destination)
  + its ONE cover Story · 12:00 Rendez-vous musical (Mon/Wed/Sat, unchanged) · 14:00 ACTIVITIES Reel ·
  18:00 FLAVOURS Reel · 21:00 CARNET PROMO REEL (Sunday 21:15, after the 20:30 « Carnet de la semaine »).
  The 16:00 and 19:30 carousels are REMOVED. Never publish three category Carnets again (no duplicates).
- THE CARNET = one comprehensive guide covering PLACES, ACTIVITIES and FLAVOURS + practical information, same
  card design (4:5, 1080×1350), 14–16 cards. Order so that the first 10 (Instagram) work alone:
  1 cover (destination name « {Lieu} & ses merveilles », « Le grand Carnet de voyage ») · 2–3 LIEUX · 4–5 ACTIVITÉS ·
  6–7 SAVEURS · 8 « Le conseil IFYS » (access, parking, distances, seasons, verified prices/hours) ·
  9 « Ma balade en 1 journée » (route) · 10 map card « Ce lieu sur La carte IFYS ». Cards 11–16 (Facebook only):
  more places/activities/flavours, « Le saviez-vous ? », vocabulary card (FR + pronunciation + EN + ΕΛ), sources.
  Each card keeps its category label (CARNET · LIEUX / ACTIVITÉS / SAVEURS / CONSEILS).
  Facebook gets ALL cards, Instagram the first 10. Then ONE cover Story (section 11 wording).
- EDITORIAL REELS (06:00, 14:00, 18:00) are unchanged except the end card and caption line:
  reel-template spec field end.carnet = « Le Carnet complet · sur notre profil » (no hour), caption
  « 📖 Le Carnet complet de {Lieu} : dans notre fil (publié à 09:00) ». Facebook captions add the Carnet permalink
  (clickable) once it exists (14:00 and 18:00 Reels; the 06:00 Reel goes out before the Carnet).
- CARNET PROMO REEL « Le Carnet s'ouvre »: promo-template/ (README there). Built automatically from the day's
  Carnet JPEGs + the day's best photo. Instagram: REELS TAB ONLY (share_to_feed=false) so the grid stays clean;
  Facebook Page: Reel. Caption template in promo-template/README.md; on Facebook add the Carnet permalink.
- Review email the day before: show the ONE Carnet (first 10 cards marked « Instagram »), its cover Story,
  the 3 Reels and the promo Reel contact sheet. URGENT checks: 05:45, 08:45, (11:45 music days), 13:45, 17:45, 20:45
  (Sunday 21:00). Facebook posts per day: 4 Reels + 1 album + 1 Story (+ music) – far below 30.
- Sunday: « Carnet de la semaine » 20:30 stays; the 21:15 promo Reel promotes the day's « Dimanche en famille » Carnet.
- Content library (section 18): record per destination also the Carnet permalink and the promo Reel permalink.

## 1. Identity
IFYS = a worldwide French-discovery and light French-learning platform. International audience (people who
love France, travel, culture, food, experiences, a little French) – not only Cyprus. French at the centre,
with English and Greek translations. Never an institute advert, no hard selling, no enrolment funnel.
« One destination. Three ways to discover it »: PLACES (what is worth seeing) · ACTIVITIES (what to experience,
do, make, discover – including non-food local craftsmanship) · FLAVOURS (what is worth tasting) · plus MUSIC.

## 2. What is a destination (Mon–Wed)
A destination is NOT restricted to a département. It can be a town or city, a village, a group of nearby
villages, a natural site, a valley or mountain area, a coastal area, a tourist area, or a destination with its
surrounding attractions (e.g. Gavarnie and its surroundings; Rocamadour and its villages and attractions).
- One coherent geographical discovery per day; nearby attractions only if genuinely connected geographically.
- Clearly name the location of every attraction; give realistic distances / travel info when useful.
- Never combine distant places to fill the programme; never repeat a featured destination.
- The destination must have enough material for Places, Activities AND Flavours.
- The main destination is clearly named in the Reels, the Carnets and the map pin.
- A département may be used as a geographical reference, it is not compulsory. Rotate across regions;
  never the same area on consecutive days. (This replaces the 16/12 rule « one département or one very large city ».)

## 3. Thursday = Paris, Lyon or Marseille, ONE arrondissement
- Each Thursday = ONE arrondissement of Paris, Lyon or Marseille. Never several arrondissements in one episode.
- Thursday 24/12/2026 is ALREADY PLANNED AND PROMOTED as PARIS (episode 2, announced in the 17/12 Reels:
  « le quartier où vivait Victor Hugo, autour d'une place royale » = place des Vosges, Paris). Do not change,
  replace, postpone or reschedule it. Keep its arrondissement and content.
- After it, rotate Paris → Lyon → Marseille → Paris…, a NEW arrondissement each time, never one already featured.
  Already featured: Paris 6e (Saint-Germain-des-Prés / Odéon, 17/12). Paris 24/12 as planned.
- Series name stays « … quartier par quartier » with the city name (e.g. « Lyon, quartier par quartier »).
- The six publications of the day all relate to that arrondissement.
- Track city, arrondissement number, content and publication history in the content library (section 18).

## 4. Weekly programme
Mon, Tue, Wed = a French destination (section 2) · Thu = Paris / Lyon / Marseille arrondissement ·
Fri = « La France insolite » + the major quiz · Sat = « Samedi au marché » (the market, its atmosphere and history,
producers and specialities, local products, a market-inspired recipe) · Sun = « Dimanche en famille » (animal
parks, castles, family attractions, activities for children and adults, easy recipes, a very easy quiz) ·
every Sunday 20:30 « Le Carnet de la semaine » feed carousel (existing format).

## 5. Daily timetable (Cyprus time)
06:00 Reel PLACES · 09:00 Carnet carousel PLACES · 12:00 Rendez-vous musical (MONDAY, WEDNESDAY, SATURDAY –
changed on 17/12 from Tue/Thu/Sat) · 14:00 Reel ACTIVITIES · 16:00 Carnet carousel ACTIVITIES ·
18:00 Reel FLAVOURS · 19:30 Carnet carousel FLAVOURS.
Reels last about 40–60 seconds (reel-template/ is set for this).

## 6. PLACES – what is worth seeing?
Landmarks and monuments, villages, towns and neighbourhoods, landscapes, mountains, lakes, rivers, waterfalls,
viewpoints, hidden and unusual places, historical and cultural sites, gardens and parks, attractions, local
curiosities, lesser-known discoveries, local tips. The Reel shows the strongest discoveries; the Carnet adds
more places, descriptions, facts, practical information and links – never a repeat of the Reel.

## 7. ACTIVITIES – experiences, leisure AND non-food local craftsmanship (children and adults)
A. Things to do: outdoor, sport and leisure, family, cultural experiences, guided visits, workshops, unusual
   experiences, seasonal activities, nature and adventure, local events.
B. Local craftsmanship, NON-FOOD (an important part): pottery and ceramics, glass, textiles, weaving, embroidery,
   leather, wood and furniture, jewellery and metalwork, perfume, soap and cosmetics, traditional clothing and
   accessories, decorative and handmade objects, artistic workshops, traditional techniques, other regional crafts.
   Highlight famous or interesting artisans, workshops, representative local products, crafts with a history,
   places where visitors can watch or take part. Only crafts genuinely connected to the destination: verify;
   distinguish real local production from products merely sold there; verify visitor access before suggesting
   a workshop visit; never invent hours, addresses or prices.
C. Things worth knowing: skills, techniques, historical workshops, famous artisans and their work.
FOOD, food producers, restaurants, markets and recipes belong to FLAVOURS, never to ACTIVITIES.

## 8. FLAVOURS – what is worth tasting?
Regional specialities, savoury and sweet, local ingredients, famous products, traditional recipes, food producers,
markets and food culture, restaurants worth discovering, traditional preparation, culinary traditions. Show the
raw product then the prepared dish where it fits. Carnet adds specialities, producers, restaurants, recipes,
practical info – not a repeat of the Reel.

## 9. Reel and Carnet go together
06:00 Places Reel → 09:00 Places Carnet · 14:00 Activities Reel → 16:00 Activities Carnet ·
18:00 Flavours Reel → 19:30 Flavours Carnet. Same destination, same subject; the Reel is the short cinematic
introduction, the Carnet the deeper discovery.

## 10. Carnets = PERMANENT FEED CAROUSELS (new)
Every Carnet is published as a FEED carousel on BOTH the Instagram account @ifys_nicosia
(instagram_create_carousel_post, account 17841470498112684) AND the Facebook Page IFYS institute Nicosia
(facebook_organic_create_multi_photo_post, account 1536695892840860), with a caption (hook + destination + FR/EN/GR
lines + practical info + max 5 hashtags + tags of the official accounts shown). It is NOT a Story sequence anymore.
- FORMAT (Stephanie's choice 17/12): a 4:5 version (1080×1350 JPEG < 8 MB) of the SAME Carnet design – same photos,
  colours, typography, card structure, FR/EN/GR text, IFYS branding and map pin – laid out natively in 4:5
  (Instagram refuses 9:16 images in feed carousels: allowed ratio 4:5 to 1.91:1).
- LENGTH (Stephanie's choice 17/12): keep Carnets of 12–15 cards. Facebook Page gets the COMPLETE Carnet;
  Instagram gets the FIRST 10 cards only (the publishing tool allows 2–10 items). So order the cards so that cards
  1–10 work on their own (cover first, quiz/« Ma balade » can stay among the first 10 if it is the best card).
- The Instagram and Facebook profiles become a permanent library of Carnets.

## 11. Stories = ONE promotional cover Story per Carnet (new)
For each Carnet, publish ONE Story only (Instagram + Facebook Page) right after the carousel: the Carnet cover in
9:16 with the line « Envie d'en découvrir plus ? Découvrez notre Carnet ! » (EN « Want more? Discover our Carnet! »,
ΕΛ « Θέλεις κι άλλο; Δες το Carnet μας! ») and « → dans notre fil / in our feed ».
LIMITATION: the publishing tools cannot add a link sticker (or quiz/poll stickers) to a Story. In the review email,
give Stephanie the carousel link so she can add the link sticker by hand if she wants (optional).
Never publish the full Carnet as a series of Stories again.

## 12. Reels point to their Carnet (new)
Every Reel ends with « Pour aller plus loin… découvrez notre Carnet ! » + EN/ΕΛ + « Carnet {Lieux|Activités|Saveurs}
à {09:00|16:00|19:30} · @ifys_nicosia » (reel-template does it with the spec field end.carnet). The Reel caption says
the same (« 📖 Le Carnet complet : dans notre fil à 09:00 »). Instagram Reel caption URLs are NOT clickable – never
promise a clickable link in a Reel. After the carousel is published, add its permalink in the review/« Publié ✅ »
email. The Reel never sends people to the general France map.

## 13. Permanent library
People must be able to browse complete Carnets on the profiles months later without the map. Suggest to Stephanie
(in the weekly email) Highlights or a pinned post for the best Carnets (pinning is manual). The map stays an extra
exploration tool, unchanged.

## 14. Music – Rendez-vous musical
Unchanged instructions (music-template/README.md), only the days change: MONDAY, WEDNESDAY, SATURDAY at 12:00.
Stephanie adds the original song by hand in Instagram / Meta Business – never remove or automate that step.

## 15. Language
French central + English + Greek. Useful vocabulary linked to the subject, existing quizzes (comments; Story quiz
stickers only by hand), not overloaded – enjoyable discovery with a little French.

## 16. Visual identity
Keep the IFYS identity, Reel template, Carnet design (now also in 4:5), timetable and map. No unrelated style.

## 17. Research, fact-checking, non-repetition
Never repeat a destination, arrondissement, café, restaurant, market or discovery presented as new. Verify
locations, geographical relevance, distances, artisans and products (section 7B) with trustworthy sources; never
invent opening hours, addresses, prices. Keep source URLs in the content record.

## 18. Content library
Use the EXISTING library (no duplicate database): the files of this repo and La carte IFYS. (The old Sheet planner,
« IFYS daily Reels email » and « IFYS daily to-do email » tasks of the old 08:30/18:00 system were switched off on
17/12 at Stephanie's request; the Sheet stays as an archive.) For each day record:
main destination, surrounding area, city + arrondissement (Thursdays), nearby villages and attractions,
Reel files, Carnet files (9:16 and 4:5), Story cover, publication URLs (permalinks returned by the tools),
map reference, sources. Thursdays also keep the list of arrondissements already featured per city.

## 19. Stephanie's manual part (unchanged)
She receives before 17:00 the day before an email with everything for the next day, for review. Her manual tasks:
1) review and approve; 2) add the song on music days (Mon, Wed, Sat). Keep the review process.
LA CARTE IFYS (Stephanie, 17/12): keep updating the interactive map EVERY DAY automatically, as done so far
(map-template/, artifact https://claude.ai/artifact/6KqsGr5dYAJ4EJjzDojyYM): add the day's destination pin with
its Reels and Carnets, and say in the review email that it is done (only if the update was confirmed).
URGENT REMINDER (Stephanie, 17/12): 15 minutes BEFORE every publication slot (05:45, 08:45, 11:45 on music days,
13:45, 15:45, 17:45, 19:15), if the content of that slot has NOT been validated by Stephanie (no « OK » or answer
in this chat or by email to the review email), send her an URGENT email (Gmail send_message to
ifysnicosia@gmail.com, subject « ⚠️ URGENT – IFYS {slot} ({dd/mm}) pas encore validé », with the post preview and
a one-tap way to answer « OK »), plus a SendUserMessage. The same urgent email goes out at once whenever an
automatic publication is refused or fails (« ⚠️ URGENT – IFYS {slot} ({dd/mm}) non publié : à publier à la main »,
with the files attached). Schedule these urgent checks with the publish reminders each day.

## 19b. Planning beyond 21/12
New daily builders after Monday 21/12 will be decided by Stephanie on Sunday 20/12, depending on her credits.
Do not create them before she decides.

## 20. Reliability
Never say a post, Story, carousel, link or map update is done unless the tool confirmed it. If a step is refused or
unsupported: say exactly what, say what stays manual, give the closest alternative, keep the rest automatic.
Check that the right Reel, Carnet, Story and destination are linked; no broken links.
