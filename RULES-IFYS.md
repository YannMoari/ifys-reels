# IFYS – RÈGLES UNIFIÉES (version du 21/12/2026, mise à jour le 21/12 au soir)

Source unique des règles. Elle remplace la version du 17/12 (archivée dans `ops/archive/RULES-IFYS-2026-12-17.md`)
et les notes éparses. Elle reprend le « MASTER EDITORIAL STRATEGY », les précisions de Stephanie du 21/12 et la
« NEW EDITORIAL AND CONTENT PRODUCTION RULES » (valables pour toute destination à partir du mercredi 23/12 ;
Colmar 22/12 reste dans l'ancien format et n'est pas modifié).
STANDARD.md (17/12) reste une liste de contrôle visuelle. En cas de désaccord, ce fichier l'emporte.

## 0. Principes
- La qualité passe avant la fréquence. Un contenu qui échoue au contrôle (`tools/qc.py`) n'est PAS publié.
- « Généré » ≠ « publié ». Une publication n'existe que si l'outil a renvoyé un id. Elle est alors notée dans
  `data/publications.json` avec `tools/log_pub.py`.
- On ne supprime jamais d'anciens posts. On ne régénère jamais d'anciens contenus.
- Toute nouvelle opération réelle de publication ou de programmation doit d'abord être autorisée par Stephanie.
  Cela ne s'applique pas à la routine quotidienne une fois qu'elle l'a réactivée.


## 0 bis. Stratégie consolidée (22/12) – document de référence
`ops/strategy/MASTER-STRATEGY-2026-12-22.md` est LA référence (programme, positionnement, identité visuelle en 3 niveaux,
authenticité des images, récit 30 s+, week-end « social-first », Carnets, analyse, 5 étapes de développement).
Points qui s'ajoutent ou précisent ce fichier :
- Ne jamais changer horaires, légendes, vidéos, automatisations, rappels ou engagements éditoriaux, ni publier /
  reprogrammer / supprimer / remplacer un contenu programmé, sans son accord explicite.
- Image non vérifiable → on la retire (ou on retire l'élément) et on le signale ; jamais de substitution silencieuse.
  Toute substitution d'une image déjà validée ou programmée lui est demandée avant.
- Avant chaque nouveau Reel : 3 accroches (curiosité · surprise visuelle · humaine/émotionnelle/interactive), on choisit
  la plus forte et on la note dans le plan. Récit avec petites récompenses tout au long et une vraie chute.
- Samedi / dimanche : relire au moins les 12 publications précédentes de la série (sujet, lieu, idée, angle, accroche,
  format, visuel, participation) ; un nouveau lieu ne suffit pas à rendre un épisode original.
- Vendredi : distinguer clairement faits documentés et légendes.
- Journal des changements : `ops/CHANGELOG.md` (fait / proposé / en attente d'accord).
- Tests : un ou deux changements à la fois, sur 4 semaines, à partir d'une base réelle ; une technique gagnante ne
  devient permanente qu'après accord si elle change un engagement établi.

## 1. Identité et ton
- IFYS est une plateforme de découverte de la France, avec un peu de français. Le public est international.
- Le français est au centre, avec l'anglais et le grec (FR + EN + GR).
- Pas de discours commercial. Jamais « partagez ».
- Ne jamais mentionner d'école, l'Institut français ni de concurrents.
- Pas d'avatar (Eleni est abandonnée).
- Une destination, trois façons de la découvrir : LIEUX · ACTIVITÉS (y compris l'artisanat local non alimentaire)
  · SAVEURS. S'y ajoute la MUSIQUE.

## 2. Programme
**Semaine**
| Jour | Contenu |
|---|---|
| Lun–Mer | Une destination (ville, village, site naturel, vallée… et ses environs réellement proches) |
| Jeu | QUARTIER DE FRANCE – un quartier de Paris, Lyon ou Marseille (vie de rue, ambiance, architecture, habitants, surprises). Le 24/12 = Paris ép. 2 (place des Vosges), déjà annoncé |
| Ven | La France insolite + grand quiz |
| Sam | Samedi au marché |
| Dim | Dimanche en famille + « Le Carnet de la semaine » à 12:00 |

**Journée (heure de Chypre) – horaire définitif approuvé le 24/12/2026, identique tous les jours**
| Heure | Publication |
|---|---|
| 06:00 | Reel LIEUX |
| 09:00 | UN Carnet en carrousel (Instagram : 10 premières cartes · Facebook : toutes) |
| 14:00 | Reel ACTIVITÉS |
| 18:00 | Reel SAVEURS |
| 20:00 | Story de couverture du Grand Carnet, Instagram + Facebook Stories |
| 20:30 | Reel promo « Le Carnet s'ouvre », tous les jours, dimanche compris. Instagram : share_to_feed=false |
| 21:00 | Rendez-vous musical (lun/mer/sam) : TOUJOURS la dernière publication du jour. Reel uniquement, préparé et publié À LA MAIN par Stephanie. La veille (dim/mar/ven 14:19), un e-mail de rappel avec la vidéo. Aucune Story, aucune programmation ni publication automatique (21/12) |

- Rien n'est publié après 21:00. La promo du Carnet passe toujours avant la musique.
- Dimanche seulement : « Le Carnet de la semaine » à **12:00** (approuvé le 24/12). Ce jour-là : 06:00, 09:00, 12:00, 14:00, 18:00, 20:00, 20:30.
- **L'heure affichée est toujours l'heure réelle** (demande de Stephanie, 24/12) : e-mails « Publié ✅ », légendes, registre
  (`log_pub.py`) et rappels utilisent l'heure à laquelle la tâche est réellement programmée. Si le texte d'une tâche ou le nom d'un
  fichier porte une ancienne heure (ex. « 21:00 » ou « 2100 » pour la promo), écrire l'heure réelle : promo = 20:30.
- Heure de préparation ≠ heure de publication : préparation J+1 à 10:00 ; contrôle du programme J+1 à 12:10 ; musique la veille à 14:19 ; carte à 21:47.
- La Story automatique de 09:02 est SUPPRIMÉE. Le Carnet de 09:00 reste un post distinct.
- Musique : la préparation quotidienne ne touche jamais au Rendez-vous musical.
- Préparation quotidienne à **10:00** : elle construit le jour J+1. Les publications 06:00/09:00 du jour sont
  déjà parties. Elle doit se terminer avant 12:00, pour ne pas bloquer le rappel de 14:00
  (une seule session : un tour long retarde les rappels).

## 3. Contenu
- TOP 10 par catégorie = objectif éditorial, PAS une obligation. On ne complète jamais avec des informations faibles
  ou non vérifiées. 6 à 8 excellents éléments valent mieux que 10 moyens. qc.py avertit sous 5 éléments.
- Jamais deux fois la même destination, le même arrondissement ou la même découverte présentée comme nouvelle.
  Vérifier dans `data/destinations.json`.
- Vérifier les lieux, distances, artisans et produits avec des sources fiables. Ne jamais inventer d'horaires,
  d'adresses, de prix ou de trajets. Garder les URL sources.
- À partir du 23/12, chaque Reel RACONTE UNE HISTOIRE (plus de diaporama-liste). Voir section 3 bis.
  L'ancien format jeu (Devine → quiz → N°1…N°8) et le Reel Gavarnie ne sont plus la référence.
- Le Reel commence par sa couverture (`tools/coverfirst.sh`). Sinon, les vignettes Facebook sont noires.
- Les mots ne se coupent jamais en deux. reel.py groupe chaque mot (correctif du 21/12). Un élément FR
  fait ≤ 14 caractères par mot long, sinon qc.py le signale.
- Photos libres uniquement : Unsplash, Pexels, Pixabay, Wikimedia. Jamais de paroles.
  Photos d'artistes : uniquement sur la couverture du Rendez-vous musical, avec identité et licence vérifiées (§ 5 bis).
- **Règle définitive (22/12) : JAMAIS le nom d'une banque d'images (Unsplash, Pexels, Pixabay, Wikimedia, etc.) ni de
  ligne « 📷 … » dans une légende Instagram ou Facebook.** Source, lien, licence et vérification de chaque image vont
  dans le journal interne `data/image-sources.json` (`python3 tools/image_log.py {date}`). `tools/qc.py` échoue si
  une légende cite une banque d'images. La priorité : qualité, authenticité et pertinence des images. (Une photo
  sous licence exigeant une attribution publique – CC BY / BY-SA – n'est donc pas utilisée.) Le crédit musique
  « 🎵 Music: Kevin MacLeod – … (CC BY) » reste, car la licence l'exige.
- Fidélité des photos de plats (21/12, après l'erreur du cassoulet) : un mot-clé de recherche ne suffit pas.
  Avant d'utiliser une photo de spécialité, la comparer à la description de référence du plat (récipient,
  ingrédients visibles, aspect) ; ex. cassoulet = cassole en terre cuite, croûte dorée, haricots blancs, saucisse
  ou confit. Si aucune photo libre n'est fidèle, chercher sur Wikimedia (licence CC BY / CC0) ou retirer le plat
  du Reel – jamais une photo « approchante » présentée comme le plat.

## 3 bis. Nouvelle ligne éditoriale (à partir du 23/12)
IFYS devient une expérience de découverte et de voyage en France : lieux, histoire, géographie, traditions,
expériences authentiques, gastronomie régionale (restaurants, recettes, producteurs) ; le français s'apprend
naturellement, sans leçon. Chaque contenu a une vraie valeur éditoriale.

**Principe « le voyage d'abord » (21/12)** – Promesse : *Discover France. Experience its culture. Remember its
language.* Le but est de donner envie de voyager en France. Le voyage est l'histoire principale ; le français
s'y glisse naturellement. Référence : documentaire de voyage + beau magazine + découverte personnelle.
- Chaque Reel : accroche qui crée curiosité ou émotion → beauté, atmosphère, personnalité du lieu → une vraie
  histoire, un fait surprenant ou une expérience authentique → une raison de s'imaginer sur place → 1 à 3 mots ou
  expressions FR utiles, intégrés au récit et rendus mémorables par l'image (on n'arrête jamais la vidéo pour une
  leçon) → une conclusion satisfaisante ou une invitation.
- À éviter : effet salle de classe, listes de vocabulaire scène après scène, définitions et exercices de
  prononciation répétés, trop de texte sur les belles images, listes touristiques sans histoire, contenu
  éducatif qui oublie de donner envie de voyager.
- Texte à l'écran : court (une phrase brève par scène au maximum), images d'abord ; la prononciation n'apparaît
  que pour les 1 à 3 expressions clés.

**Les trois Reels (chacun avec un concept éditorial défini AVANT la production)**
- LIEUX – Découvrir la France : monuments, architecture, lieux célèbres ou méconnus, anecdotes historiques,
  géographie, UNESCO, traditions, faits inattendus. Le spectateur comprend ce qui rend le lieu unique.
- ACTIVITÉS – Vivre la France : excursions, balades, sorties en plein air, bateau, expériences culturelles,
  marchés, festivals, famille, saison, insolite. Expliquer : en quoi ça consiste, où, pourquoi c'est intéressant,
  ce qu'il faut savoir. Pas de simple liste.
- SAVEURS – Goûter la France (catégorie élargie) : recettes, techniques, préparation, spécialités, restaurants,
  boulangeries/pâtisseries, producteurs, marchés, ingrédients, traditions, « quoi commander ». Choisir
  explicitement l'angle : restaurant, recette, spécialité, marché ou tradition. Restaurants, recettes, horaires et
  prix : toujours vérifiés (source officielle), sinon on ne les donne pas.

**Structure narrative** : 1 ACCROCHE (curiosité immédiate) → 2 CONTEXTE → 3 HISTOIRE (détails, origine)
→ 4 VALEUR (info utile, savoir, expérience) → 5 CONCLUSION (ce qu'on retient) → 6 APPEL (« découvre le Carnet »).
La durée suit l'histoire, sans rallonger. Les images servent le récit. Le vocabulaire français vient naturellement.

**Processus de production (économie de crédits)**
1. RECHERCHE : lieux, histoires, activités réelles, recettes, restaurants, visuels, infos pratiques ; vérifier faits
   et licences.
2. PLAN ÉDITORIAL : les 3 concepts ensemble (titre, idée, accroche, script, scènes, faits + sources, visuels, mots
   FR, appel) + plan du Carnet. Fichier `ops/plans/{date}-{destination}.md`.
3. REVUE INTERNE : intéressant ? histoire cohérente ? éducatif ? visuel ? 3 catégories bien distinctes ? SAVEURS
   au-delà du diaporama ? Carnet utile ? sources fiables ? images disponibles et sous licence ?
4. **Pas de validation de routine (décision de Stephanie, 21/12 16:00)** : Claude décide seul des choix éditoriaux,
   créatifs et techniques habituels (destination, angle SAVEURS, images, gabarit) et enchaîne directement sur
   la production. Le plan reste écrit dans `ops/plans/` (trace + revue interne) et il est envoyé pour information.
   Une question n'est posée que pour une information personnelle inconnue, une dépense ou un engagement externe,
   ou un risque important impossible à résoudre autrement.
5. PRODUCTION : une seule version, sauf raison claire. On ne régénère pas un élément approuvé sans problème
   précis (qualité ou fait).
6. VALIDATION : `tools/qc.py` + contrôle éditorial ; signaler tout manque. Jamais de substitution silencieuse
   (image inadaptée, info non vérifiée).

**Autonomie durable (21/12)**
- Destination : choix selon l'intérêt touristique, culturel et gastronomique, sans répétition, et toujours dans les règles de rotation du § 3 ter.
- SAVEURS : Claude choisit l'angle le plus intéressant (producteur, spécialité, recette, restaurant, marché,
  tradition).
- Images : qualité + licence clairement vérifiée ; si une licence est trop contraignante (ex. CC BY-SA sur une
  vidéo), choisir une autre image ou adapter la scène. Ne jamais demander de choisir entre des images.
- Incertitude (fait, licence, horaire) : vérifier la source officielle, adapter ou écarter. Jamais présenter une
  information non vérifiée comme un fait.
- Avant chaque production : programme complet + contrôles, puis production conforme. Pas de régénération inutile.
  Ne jamais toucher aux contenus déjà programmés.

**Performances** : analyser Instagram et Facebook séparément chaque semaine (catégories, horaires, portée, vues,
partages, enregistrements, commentaires, visites). Ce sont des indicateurs, pas des conclusions : on ne change pas
toute la stratégie sur une semaine.

## 3 ter. Diversité et rotation des destinations (Stephanie, 29/12/2026)
But : un voyage choisi avec soin à travers TOUTE la France, où chaque épisode offre une expérience différente. Ce n'est pas un tirage au
sort. S'applique à tout NOUVEL épisode ; rien de déjà approuvé ou programmé n'est modifié sans l'accord de Stephanie. Horaires, identité
visuelle, qualité et approbation ne changent pas.
- **Huit catégories** (champ `category`) : `mediterranee` · `atlantique-manche` · `montagne` (Alpes, Pyrénées, Jura, Vosges, Massif central) ·
  `lacs-rivieres` · `villes-villages-historiques` · `grandes-villes` · `campagne-nature` (campagne, forêts, parcs naturels) · `iles-insolite`.
  La catégorie est celle du paysage dominant de l'épisode. Un quartier du jeudi = `grandes-villes` ; un TOP insolite sur plusieurs régions = `iles-insolite`.
- **Priorité à la diversité** géographique et des paysages, en regardant les six derniers épisodes. Chaque destination est jugée sur ses propres
  mérites éditoriaux : une catégorie récente ne suffit PAS à l'écarter.
- **Lundi, mardi, mercredi** : trois destinations françaises différentes, aux environnements et expériences nettement contrastés.
  `tools/rotation.py` refuse (code 1) la même catégorie ou la même région deux fois dans ces trois jours, ainsi qu'une destination déjà utilisée.
- **À justifier** (code 2, `--reason`) : catégorie du voisin immédiat, région vue dans les six derniers épisodes, catégorie déjà présente deux fois,
  troisième lieu célèbre de suite. C'est permis si la raison éditoriale est réelle.
- Le QUARTIER DE FRANCE du jeudi n'impose aucune restriction automatique aux autres jours.
- Lieux célèbres ET villes ou villages moins connus. Toute la France, îles et outre-mer compris quand c'est pertinent.
- **Saison réelle de publication** : hiver = villages de montagne, marchés de Noël (seulement s'ils sont encore ouverts), gastronomie d'hiver,
  littoral d'hiver · printemps = jardins, campagne, marchés, villes historiques · été = plages, îles, lacs, festivals, plein air ·
  automne = vignobles, forêts, récoltes, produits régionaux. Vérifier que les activités montrées existent à cette date. La saison ne passe
  jamais avant l'exactitude des faits ni les autres règles.
- **Avant de préparer un épisode** : 1) les six derniers épisodes ; 2) leurs régions et catégories ; 3) la variété apportée ; 4) assez de lieux,
  d'activités et de saveurs, avec photos vérifiées, pour le format IFYS. Trop pauvre, ou sans vraie raison → choisir une autre destination.
- **Trace** : `category`, `region`, `famous` (yes/no) et `selection_reason` dans `data/destinations.json`, et une ligne dans l'onglet
  « Destination rotation » du Sheet éditorial https://claude.ai/artifact/24RHub2Av2GfV7Ft7j1iU2 (catégorie, région, raison du choix).

## 3 quater. Images CC0 et domaine public (accord du 29/12/2026)
- Acceptées seulement si `tools/licence_check.py` a vérifié CHAQUE image sur sa page d'origine Wikimedia Commons. La preuve (`evidence` : page, licence,
  auteur, date, sha1) reste dans `data/image-sources.json`. L'auteur est toujours noté.
- Refusées : licence absente, floue ou contestée, page introuvable, image payante ou sur abonnement, licence exigeant un crédit public (CC BY, BY-SA).
  Sans réponse de Wikimedia : pas de preuve, donc pas d'image. Aucun autre contrôle n'est assoupli.

## 4. Carnet (09:00)
- Le Carnet est un MINI-GUIDE PRATIQUE qui complète les Reels sans les répéter : lieux à visiter, itinéraires,
  distances et proximité, transports et accès, restaurants et recommandations, budget estimé si fiable, infos
  pratiques, conseils de saison, liens officiels. Les Reels donnent envie ; le Carnet aide à préparer le voyage.
- Carnet professionnel de **16 à 18 cartes** quand le contenu le justifie. Ordonner les cartes pour que les
  10 premières (Instagram) se suffisent.
- Les excursions sont organisées géographiquement. Les distances et temps de route sont vérifiés et sourcés
  (champ `drives: [{km, min, source}]`). Pas de trajet fictif.
- Construction : `python3 carnet-template/build_carnet.py configs/{date}-{dest}.json OUT`.

## 4 bis. Stories et promo
- La Story de 20:00 et le Reel promo de 20:30 mettent en valeur la destination, invitent à interagir et renvoient
  vers le Carnet. Ils complètent les Reels sans les dupliquer.

## 5. Couverture (qualité magazine)
- `carnet_cover.py candidates` produit TROIS candidates. On les compare à l'œil sur la composition, la lisibilité
  sur mobile, l'identité IFYS et l'atmosphère. Le score technique n'est qu'une aide.
- Le choix est noté dans la config (`"chosen"`). La couverture approuvée sert à trois endroits :
  - la carte 1 du Carnet ;
  - la Story de 20:00 (`cover-2000.jpg`) ;
  - le Reel promo de 20:30.

## 5 bis. Design des couvertures v2 (24/12) – référence : `cover-template/README.md`
- **Textes** : titre français très lisible + une courte ligne anglaise. Ni grec ni prononciation sur les couvertures ;
  ils restent obligatoires dans les Reels et les légendes.
- **Destination** : nom en grand, toujours au même endroit et identique sur les trois Reels du jour et le
  GRAND CARNET DE VOYAGE (bande crème, sans numéro : guide général, pas un 4e épisode).
- **Carte obligatoire** (règle permanente du 22/12, nouveau style) : disque marine plein en haut à droite, 260 px à
  (790, 250), sur TOUTES les couvertures géographiques, Grands Carnets et promo compris. Jamais déplacée ni remplacée.
- **Numéros 1/3, 2/3, 3/3 et barre de progression : destinations lun–mer uniquement**, sans étiquette rouge.
- **Séries** (étiquette rouge, jamais de numéro) : jeudi QUARTIER DE FRANCE, ville en grand et quartier dessous ; vendredi
  L’INSOLITE, samedi AU MARCHÉ, dimanche EN FAMILLE avec « RENDEZ-VOUS HEBDOMADAIRE », sans LIEUX / ACTIVITÉS / SAVEURS.
- **Accent du jour**, sur les éléments secondaires seulement : lun–mer bleu #397FAE · jeu bordeaux #A8325E · ven ocre #E8A32B ·
  sam vert #39866F · dim violet #8069A8 · musique or champagne. Le marine IFYS reste la couleur principale.
- **RENDEZ-VOUS MUSICAL** : gabarit séparé (`music_cover.py`) : artiste, titre exact, photo authentique. Pas de carte.
- **Imposé par le code** : `cover.py` refuse une couverture sans destination, carte, titre lisible ou photo ;
  `music_cover.py` refuse une photo d'artiste sans identité et licence vérifiées. `covers/{date}-covers.json` garde les
  specs du jour, avec `photo_url` et `licence` ; `tools/qc.py` les contrôle.

## 6. Légendes (bibliothèque de profil)
- 1re ligne : « 📍 {Lieu} · {Dept} — {LIEUX|ACTIVITÉS|SAVEURS} n/3 » (lun–mer ; jeudi sans numéro ; ven–dim : « — L’INSOLITE / AU MARCHÉ / EN FAMILLE · {titre} »), ou « … — LE GRAND CARNET DE VOYAGE ».
- ≤ 5 hashtags, toujours #IFYS{Lieu} + #IFYS{Lieux|Activites|Saveurs|Carnet}.
- Ordre de fin : une question, puis la ligne Carnet, puis la ligne carte.
- Crédit musique : « 🎵 Music: Kevin MacLeod – {titre} (CC BY 4.0) ». Les fichiers et licences sont dans
  `assets/music/LICENSES.md`.
- Les URL ne sont pas cliquables dans une légende de Reel Instagram : ne jamais promettre de lien cliquable.

## 7. La carte IFYS
- (22/12) Plus de silhouette de Chypre ni de comparaison « Cyprus » sur les cartes « Où sommes-nous ? » (Carnet, Reels) : seulement la France, Paris et le lieu, avec « … km from Paris ».
- Ajouter aussi les restaurants, activités et points d'intérêt recommandés ; cohérence géographique entre Reels,
  Carnet et carte.
- Chaque nouveau lieu reçoit son épingle LE JOUR MÊME, juste après le Reel de 06:00.
- Procédure : `places.json` de l'artefact `2b1f3246-24f1-42c9-8659-6a80ea77722a` (edit_version, path places.json,
  shared_live "public", artifact_title « La carte IFYS »).
- On ajoute ensuite le Carnet et les Reels comme liens.
- C'est l'index du profil (lien en bio).

## 8. Contrôle qualité (bloquant)
1. Lancer `python3 tools/qc.py --date D --carnet-config C --carnet OUT --urls COMMIT`. Code 1 = ne pas publier.
2. En cas d'échec : e-mail « ⚠️ IFYS – échec contrôle qualité {date} » avec la liste des erreurs, et
   SendUserMessage. Aucune programmation de l'élément fautif.
3. En cas d'échec d'une publication : e-mail URGENT « ⚠️ URGENT – IFYS {slot} ({dd/mm}) non publié » avec les
   fichiers. On note l'échec avec `log_pub.py ... failed`.

### 8 bis. Clarté de la voix (règle permanente, Stephanie, 02/01/2027)
Valable pour toute vidéo IFYS avec narration, sur toutes les plateformes. Aujourd'hui : YouTube et TikTok. Les Reels Instagram et
Facebook n'ont pas de voix ; la règle s'y applique dès qu'une narration y est activée. Détail : `autopilot/README.md` (branche autopilot).
1. Deux contrôles, tous deux enregistrés : à la fabrication et juste avant la publication.
2. On vérifie d'abord la transcription : ouverture présente, rien de sauté, rien d'inventé. Si elle n'est pas fiable, sa note ne compte
   ni pour refuser ni pour accepter.
3. Transcription non fiable, ou écart de plus de 0,10 entre les deux contrôles : vérification supplémentaire (autre réglage, puis autre modèle).
4. Toujours pas réglé : NEEDS MANUAL REVIEW. La vidéo reste bloquée jusqu'à l'approbation écrite de Stephanie (point 6).
5. Résultats : VOICE CLARITY FAILED, TRANSCRIPTION UNRELIABLE, VALIDATION INCONSISTENT, NEEDS MANUAL REVIEW, VALIDATION PASSED.
   Les minimums (0,80 pour la vidéo, 0,85 par phrase) ne baissent pas.
6. Exception d'approbation manuelle (Stephanie, 02/01/2027). Une vidéo n'est publiée que dans deux cas : VALIDATION PASSED, ou
   approbation écrite de Stephanie après écoute du fichier final.
   - Seulement si la validation est incertaine (TRANSCRIPTION UNRELIABLE ou VALIDATION INCONSISTENT). Jamais pour VOICE CLARITY FAILED
     ni pour un autre refus (photo, licence, musique, format, doublon).
   - L'approbation vaut pour ce fichier exact (empreinte sha256) et cette plateforme. Vidéo modifiée ou refaite : approbation
     annulée, validation complète à refaire.
   - Ses mots, la version et la raison sont notés dans `data/manual-approvals.json` (branche autopilot).

## 9. Communication avec Stephanie (pas de validation depuis le 21/12)
- Avant 17:00 : e-mail « IFYS – Programme de demain {jour dd/mm} », pour information.
- Après chaque publication confirmée : message et e-mail « Publié ✅ » avec le permalien et l'heure réelle de publication (§ 2).
- Si une connexion Windsor est invalide : envoyer immédiatement par e-mail les liens de reconnexion.

## 10. Données
- `data/destinations.json` : statut de chaque découverte.
  - publiée (avec preuve)
  - programmée
  - identifiée mais non publiée
  - réservée pour plus tard
  - futures destinations
- `data/publications.json` : historique des publications confirmées par les outils.
- `captions/{date}.md` : les légendes.
- `reel-template/specs/`, `carnet-template/configs/` : les sources de chaque contenu.

## 11. Technique
- Dépôt YannMoari/ifys-reels. Les URL jsDelivr sont figées au commit et peuvent renvoyer 429 juste après un push :
  utiliser raw.githubusercontent.com en secours. Limite de 50 Mo par commit sur jsDelivr : retirer les mp4
  publiés.
- Limites de Windsor :
  - pas de suppression de média Instagram ;
  - pas de commentaire Instagram (connexion Facebook Login) ;
  - facebook_organic_update_post ne fonctionne pas sur les Reels ;
  - 10 éléments maximum par carrousel Instagram ;
  - pas de sticker lien dans les Stories.

## 12. Marque média et futurs partenariats (21/12)
Ambition : faire d'IFYS une marque média reconnue (voyage, culture, art de vivre français) que l'on suit par plaisir,
puis un partenaire créatif rémunéré pour les offices de tourisme, hôtels, restaurants, producteurs, sites culturels
et marques françaises.
- **Crédibilité d'abord** : storytelling de qualité, formats originaux et reconnaissables, identité visuelle
  constante, recherche fiable, découvertes authentiques, infos utiles, communauté engagée. Jamais d'effet
  « catalogue publicitaire ». Confiance du public et indépendance éditoriale avant tout.
- **Signature** : la promesse « Discover France. Experience its culture. Remember its language. » ; petite ligne
  de fin des Reels : « IFYS · Discover France ».
- **Repérage des partenaires** : à chaque destination, noter dans `data/partners.json` 3 à 6 partenaires potentiels
  rencontrés pendant la recherche (office de tourisme, agence de développement, hébergement, restaurant, domaine,
  producteur, musée/site, prestataire d'activités, marque régionale, transport), avec leur site officiel, ce qu'ils
  font déjà en marketing (seulement ce qui est vérifiable) et la valeur qu'IFYS pourrait leur apporter.
  Statut « identifié ». **Aucun contact, aucune négociation, aucune offre acceptée, aucun engagement financier sans
  l'autorisation explicite de Stephanie.**
- **Contenus qui montrent la valeur** : rendre une destination désirable, raconter un producteur ou une maison,
  présenter un hôtel/restaurant/expérience, des traditions et produits, des vidéos courtes, des guides utiles.
  Une recommandation éditoriale reste indépendante et non payée ; ne jamais offrir de travail gratuit
  automatiquement. Distinguer : inspiration éditoriale / recommandation indépendante / collaboration commerciale.
- **Contenu sponsorisé** (le jour où il y en aura) : toujours signalé clairement (mention « Partenariat rémunéré
  avec … » + outil « partenariat rémunéré » d'Instagram/Facebook) et conforme aux règles de publicité applicables ;
  mêmes standards éditoriaux.
- **Portfolio** : `data/portfolio.json`, mis à jour chaque lundi avec les VRAIES statistiques des plateformes
  (portée, vues, partages, enregistrements, commentaires, visites, croissance) : meilleurs Reels, Carnets les plus
  enregistrés, meilleurs exemples de récit, couverture de destinations et d'entreprises, études de cas. Jamais de
  chiffre inventé ni d'estimation présentée comme un résultat.
- **Kit média** : à préparer quand le portfolio a assez de données réelles (présentation, positionnement, audience
  si disponible, portée/engagement, meilleurs contenus, capacités de production, formats de partenariat, contact).
- **Formats possibles** à étudier (valeur, coût de production, livrables, obligations de transparence) avant toute
  recommandation : Reel destination sponsorisé, hébergement, restaurant/gastronomie, producteur, guide sponsorisé,
  campagne de destination, partenariat régional multi-publications, création de contenus pour un office de tourisme.
- **Qualité d'audience > nombre d'abonnés** : viser des gens qui veulent voyager en France, enregistrent les guides,
  partagent, posent des questions, s'intéressent aux lieux et commerces, font confiance à IFYS.
- **Opportunités entrantes** : garder un moyen de contact professionnel et le portfolio à jour ; signaler à
  Stephanie quand IFYS semble prêt à approcher une organisation précise (recommandation seulement).
