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
