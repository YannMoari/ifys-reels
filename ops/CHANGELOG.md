# Journal des changements IFYS
Légende : ✅ fait · 💡 proposé (attend son accord) · ⏳ en attente

## 25/12/2026 (10:59) — Samedi 26/12 : « Les secrets des marchés provençaux »
- ✅ Décision de Stephanie : épisode Au marché sur la culture des marchés provençaux, Uzès reste en réserve. 3 Reels, Carnet 16 cartes, Story, promo ; photos libres vérifiées, photos sans lieu vérifié seulement illustratives (jamais étiquetées comme un marché précis). Aucune autre publication modifiée.
- ✅ promo.py : texte de l'encadré « Conseils pratiques » paramétrable (cons_fr/cons_en) ; par défaut inchangé.

## 25/12/2026 (10:52) — Samedi 26/12 : Uzès mis en réserve
- ✅ Décision de Stephanie : pas d'épisode le 26/12. Uzès (recherche, faits, sources, 3 concepts) gardé dans ops/plans/2026-12-26-uzes.md, statut « reserve » dans data/destinations.json, pour un futur samedi avec photos authentiques vérifiées uniquement. Aucune autre publication modifiée.

## 24/12/2026 (13:50) — Vendredi 25/12 : Strasbourg remplace les santons
- Décision de Stephanie (12:47) : santons mis en réserve (visuels non vérifiables). Épisode « Strasbourg, le vent du diable » produit, contrôle qualité PASS, version e6dfdd61.
- 6 rappels créés pour le 25/12 : 06:00 trig_017XqcJMz8iJUgxWjDLMDtpj · 09:00 trig_019KrAUH2KCFxJ4S8nVjmXAJ · 14:00 trig_019R2RQFCMzE9HN6x6BRtGAD · 18:00 trig_016XkAvDyFe7QPNMQE3oqGgv · 20:00 trig_014TLFk8GmuxHGGv8CSwenph · 20:30 trig_01PVPb4doggLzkkiy8t6Qg6G. Ne pas en créer d'autres.
- La tâche de 17:05 garde un ancien texte (santons ; dimanche 20:30/21:15) qui ne peut pas être modifié à distance : ce sont RULES § 2 et ops/plans/2026-12-25-santons.md qui font foi (dimanche : Carnet de la semaine 12:00, promo 20:30). Contrôle à 17:35.

## 24/12/2026
- ✅ Horaire définitif approuvé : 06:00 · 09:00 · 14:00 · 18:00 · 20:00 Story · **20:30 promo** (au lieu de 21:00, dimanche 21:15) · **21:00 musique**
  (lun/mer/sam), toujours en dernier. Documents, qc.py et tâches mis à jour ; publications passées inchangées.
- ✅ Dimanche : « Carnet de la semaine » à 12:00 (approuvé). E-mails, légendes et registre affichent l'heure réelle ; `log_pub.py` corrige
  l'ancienne heure de la promo. Contrôle quotidien du programme à 12:10.
- ✅ Couvertures v2 (approuvées par Stephanie le 24/12, fusionnées dans `main`) : moteur commun `cover-template/tile.py`, épisodes,
  Grand Carnet et Story de couverture, quatre séries, Rendez-vous musical. Contrôles ajoutés à `tools/qc.py` ; règles et README mis à jour.
  S'applique aux futures couvertures, à partir de L’INSOLITE du 25/12 (ocre). Les couvertures publiées ou programmées restent telles quelles.
- ✅ Ajustements demandés (24/12) : ven–dim jamais numérotés, mention « RENDEZ-VOUS HEBDOMADAIRE » ; région et ligne anglaise agrandies.
- ✅ Ligne or champagne sur la couverture musicale.
- ✅ Accents par jour (24/12), renforcés le même jour (ligne d'environ 7 px sur téléphone, bordeaux et ocre ajustés) : bleu, bordeaux, ocre, vert, violet ; jeudi sans numéro ni barre de progression.
- Rien de changé : horaires, contenu des Reels, publications programmées, automatisations.

## 22/12/2026
- ✅ Règle permanente : mini-carte obligatoire sur toutes les couvertures (cover.py la refuse sans lat/lon/dept_code ; qc.py contrôle).
- ✅ (accord 07:13) Couverture avec carte pour le promo 21:00 de Colmar ; vidéo, légende, heure inchangées.
- ✅ (accord 07:13) 18:00 SAVEURS Colmar : photo de tarte flambée remplacée par une photo fidèle (Pixabay 2796419 :
  pâte fine, crème, oignons, lardons) ; hook et carte du plat. Légende et heure inchangées.
- ✅ Stratégie consolidée enregistrée (ops/strategy/MASTER-STRATEGY-2026-12-22.md) ; RULES § 0 bis ; builder : 3 accroches, anti-répétition week-end, images retirées signalées.
- ✅ Règle définitive : aucun nom de banque d'images dans les légendes IG/FB. Ligne « 📷 Unsplash » retirée des légendes
  pas encore publiées du 22/12 (09:00, 14:00, 18:00) – rien d'autre changé. Journal interne data/image-sources.json
  (tools/image_log.py), contrôle bloquant dans qc.py.
- ⏳ Le Reel 06:00 du 22/12 et les publications antérieures gardent « 📷 Unsplash » (déjà publiés ; non modifiés).
- ✅ Cartes « Où sommes-nous ? » : silhouette de Chypre et comparaisons « Cyprus » retirées pour les prochains contenus (mapcard.py). Rien de déjà publié ou programmé n'est modifié.
- ✅ 21:00 promo Colmar publié avec la couverture carte (accord 07:13).

## 26/12 (builder) — Dimanche 27/12 produit
- FAIT : Chamonix-Mont-Blanc EN FAMILLE (3 Reels, Grand Carnet 16 cartes, Story, promo) + premier « Carnet de la semaine » (12:00, 8 slides, nouveau script carnet-template/weekly/build_weekly.py). Plan : ops/plans/2026-12-27-chamonix.md.
- Horaires RULES § 2 inchangés. Aucune autre publication modifiée.

## 27/12 (builder) — Lundi 28/12 produit : Bordeaux & alentours
- FAIT : 3 Reels, Grand Carnet 16 cartes, Story, promo. SAVEURS = vignoble (canelé/huîtres écartés faute de photo vérifiable). Plan : ops/plans/2026-12-28-bordeaux.md.
- 27/12 : les rappels du dimanche pointaient vers f137d9a (avant les corrections approuvées c592b23) ; 06:00 et 09:00 publiés en ancienne version ; 12:00 publié en version corrigée ; 14:00–20:30 publieront depuis c592b23.
- ⚠️ ERREUR 27/12 : le « Carnet de la semaine » a été publié vers 10:05 (heure de Chypre) au lieu de 12:00 — j'ai lu l'heure du conteneur comme UTC. Publication non retirée (aucune action sans accord de Stephanie). Le registre porte le créneau 12:00 ; heure réelle ≈ 10:05. Leçon : toujours prendre l'heure via mcp current_time / le champ "now" du serveur, jamais `date` seul.

## 28/12 (builder) — Mardi 29/12 NON programmé
- Pas de photos de plats vérifiables (Bretagne, Nice, Lyon, Pays basque). Plan et faits vérifiés pour Saint-Malo : ops/plans/2026-12-29-saint-malo.md. Options A–D envoyées à Stephanie par email. Rien n'a été programmé pour le 29/12.

## 28/12 (builder) — Mardi 29/12 produit : Saint-Malo (option A approuvée 28/12 10:14)
- FAIT : 06:00 LIEUX 1/3, 09:00 Grand Carnet 16 cartes (cartes SAVEURS remplacées par « LE SAVIEZ-VOUS ? »), 14:00 ACTIVITÉS 2/3, 18:00 « LE SAVIEZ-VOUS ? » 3/3 (remplace SAVEURS, sur accord), 20:00 Story, 20:30 promo. Rien à 21:00. Horaires RULES § 2 inchangés.
- Technique (pas de règle éditoriale) : ajout du libellé de couverture 'saviez' = « LE SAVIEZ-VOUS ? » dans cover-template/tile.py, et option "cat3_label" dans promo.py (défaut SAVEURS inchangé) pour la pastille de la promo.
- Images : 9 photos Unsplash, pages vérifiées (lieu Saint-Malo/Cancale indiqué). Le fort sur l'îlot n'est pas nommé sur sa page → légendé « Saint-Malo », jamais « Fort National ». Faits non vérifiés (donjon 1424, musée, 12e s.) retirés des textes avant rendu.
- ⚠️ Portée de l'accord : l'option A (« LE SAVIEZ-VOUS ? » à la place de SAVEURS) vaut pour mardi 29/12 uniquement. Le builder du 30/12 ne doit pas l'étendre à mercredi sans nouvel accord de Stephanie (à lui demander si SAVEURS reste impossible).

## 29/12 (builder) — Mercredi 30/12 : Nice PRÉPARÉ mais NON PROGRAMMÉ
- Pas de photo libre vérifiable pour les plats niçois → SAVEURS impossible. L'accord option A du 28/12 ne valait que pour mardi : je ne l'étends pas.
- PRÉPARÉ (en attente d'accord) : 3 Reels, Carnet 16 cartes, couvertures, carte, promo, légendes ; 18:00 = « LE SAVIEZ-VOUS ? ». Plan : ops/plans/2026-12-30-nice.md.
- PROPOSÉ à Stephanie : A (même formule que mardi) / B (ses photos) / D (pas de publication).

## 29/12 (12:14) — Mercredi 30/12 : Nice APPROUVÉ, SAVEURS remplace « LE SAVIEZ-VOUS ? » à 18:00
- Accord explicite de Stephanie (autre conversation) : journée complète. Reel 18:00 « Six saveurs de Nice », couverture et légendes remplacés ; QC PASS. Rien d'autre modifié.
- Les 6 rappels du 30/12 existent déjà : les contrôles de 19:05 et 05:10 n'ont rien à créer.

## 29/12 — Rotation géographique des destinations (demande de Stephanie)
- ✅ RULES § 3 ter, étape 1 bis du builder, contrôle `tools/rotation.py`, catégories ajoutées aux épisodes passés, onglet « Destination rotation » du Sheet éditorial.
- S'applique au premier épisode pas encore préparé (31/12). Nice 30/12, déjà approuvé et programmé, n'est pas modifié.
- ✅ 29/12 (soir, accord) : rotation affinée (catégorie récente = à justifier, plus de refus ; aucun effet du jeudi ; lun–mer contrastés). Images CC0 / domaine public acceptées avec preuve individuelle (`tools/licence_check.py`, RULES § 3 quater).

## 30/12 (builder) — Jeudi 31/12 : QUARTIER DE FRANCE ép. 3 · Lyon, Vieux-Lyon — PROGRAMMÉ
- FAIT : 3 Reels (LIEUX, ACTIVITÉS, SAVEURS, sans numéro), Grand Carnet 16 cartes, Story, promo. SAVEURS normal (photos de plats vérifiées : CC0 / domaine public avec preuve licence_check). Plan : ops/plans/2026-12-31-vieux-lyon.md.
- Rotation : grandes-villes / Auvergne-Rhône-Alpes, raison notée (rotation.py OK), ligne ajoutée au Sheet « Destination rotation ».
- Rien à 21:00. Horaires inchangés.
- Diffusion YouTube / TikTok des Reels 06:00, 14:00, 18:00 : gérée par le flux de distribution (autre conversation) ; non programmée ici.

## 31/12 (préparation quotidienne) – vendredi 01/01/2027
- FAIT : L'INSOLITE « L'Aiguille creuse », Étretat (Seine-Maritime, Normandie). 3 Reels, Grand Carnet 16 images, Story, promo. QC PASS (commit e1984c98). 6 rappels programmés (06:00, 09:00, 14:00, 18:00, 20:00, 20:30), rien à 21:00.
- Rotation : JUSTIFY (3e lieu célèbre de suite) avec raison ; ligne 17 de l'onglet « Destination rotation » (révision 73).
- Lac du Der gardé en réserve (« identified ») : pas de photo libre vérifiée de l'église de Champaubert ni des grues.
- Rappel du builder du samedi 02/01 : 01/01 10:00 (Nicosie).

## 01/01 (préparation quotidienne) – samedi 02/01/2027
- FAIT : AU MARCHÉ « Un marché dans une église », Sarlat (Dordogne). 3 Reels, Grand Carnet 16 images, Story, promo. QC PASS (commit bf9977ed). 6 rappels programmés ; rien à 21:00 (Rendez-vous musical manuel de Stephanie).
- Rotation : JUSTIFY (lieu célèbre, Nouvelle-Aquitaine déjà vue le 28/12) avec raison ; ligne 18 de l'onglet « Destination rotation » (révision 74) ; ligne 17 (Étretat) passée à « Scheduled ».
- Écartés : Lalbenque (même département que Rocamadour, pas de photo libre) ; Pézenas gardé en idée (trop peu de photos vérifiées).

## 02/01 – builder du dimanche 03/01 (Chambord, En famille)
- Fait : plan, 2 Reels (06:00, 14:00), Grand Carnet 16 images, Carnet de la semaine 8 images, Story, promo ; 6 rappels programmés ; ligne 19 du Sheet « Destination rotation » ; destinations.json (chambord programmé, gérardmer identifié) ; partners.json (3 identifiés, non contactés).
- En attente d'accord : 18:00 SAVEURS tarte Tatin, aucune photo vérifiée (options A–D envoyées par e-mail). Rien programmé à 18:00.
- Proposé : rien d'autre.
