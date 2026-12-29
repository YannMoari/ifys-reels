# Préparation quotidienne IFYS – texte du rappel (version du 21/12 soir : plan validé AVANT production)

> **À LIRE D'ABORD (24/12, décisions de Stephanie) – ceci prime sur le texte de la tâche si elle dit autre chose :**
> 1. **Vendredi 25/12 est terminé** (Strasbourg, 6 rappels programmés). Ne rien produire ni programmer pour le 25/12, pas de santons, même si le texte de la tâche demande de vérifier sa réponse à ce sujet.
> 2. **Dimanche 27/12 : Carnet de la semaine 12:00, promo 20:30.** Les heures 20:30 (Carnet) et 21:15 (promo) sont obsolètes : ne pas les recopier dans la tâche du 26/12 à 10:00.

Réactivée le 21/12. Depuis le 21/12 16:00, Stephanie a donné l'AUTONOMIE : plus de validation de routine.
A. 10:00 : recherche + plan éditorial + revue interne (écrit, envoyé pour information) ;
B. enchaîner directement : production, contrôle qualité, programmation (RULES-IFYS.md § 3 bis).

**Heure : 10:00 (Asia/Nicosia).**
- 10:00 tombe après les publications de 06:00 et 09:00, et avant 12:00.
- Aucune tâche concurrente : les tâches cloud récurrentes tournent à 09:47 le lundi (stats), à 12:10 (contrôle du programme J+1, lecture seule
  du dépôt), à 14:19 dim/mar/ven (musique) et à 21:47 (carte).
- Si la construction dépasse 11:50, on s'arrête : on programme ce qui a passé le contrôle qualité, sinon on envoie
  l'e-mail d'échec. Il ne faut pas retarder les rappels de 14:00, qui partagent la même session.

---

DAILY BUILDER {JOUR dd/mm} (préparer J+1). La seule référence est RULES-IFYS.md (§ 3 bis en particulier), à lire
en premier après `git pull --rebase` dans /home/claude/ifys-reels.

### Temps A – plan (10:00, sans aucune image ni vidéo finale)
1. **Sujet** : programme hebdomadaire (§ 2) ; vérifier `data/destinations.json` (jamais deux fois la même
   destination ou découverte ; réutiliser d'abord les « identified »/« reserved » après nouvelle vérification).
1 bis. **Rotation (obligatoire, RULES § 3 ter)** : `python3 tools/rotation.py --date {J+1}` montre les six derniers épisodes et les catégories à
   préférer. Proposer 2 ou 3 destinations, puis lancer `python3 tools/rotation.py --date {J+1} --id … --category … --region "…" --famous yes|no`.
   REFUSED → autre destination, jamais de contournement. JUSTIFY → permis avec `--reason` et une vraie raison éditoriale. Lun–mer : trois
   destinations nettement contrastées. Image CC0 / domaine public : `python3 tools/licence_check.py --date {J+1}` ; sans preuve, ne pas l'utiliser. Vérifier la saison réelle et assez de matière pour les trois Reels et le Carnet.
   Dès le choix fait : `category`, `region`, `famous`, `selection_reason` dans `data/destinations.json`, et une ligne dans l'onglet
   « Destination rotation » du Sheet éditorial (connecteur Claude Docs ; s'il manque, le dire dans l'e-mail). Dans le plan et l'e-mail du
   programme : catégorie, région et raison du choix. Un jour déjà approuvé ou programmé n'est pas changé.
2. **Recherche** : lieux, histoires, activités réelles, recettes, restaurants (horaires/prix sur source officielle),
   infos pratiques. Chaque fait a une URL. Vérifier la disponibilité et la licence des visuels (planche-contact à
   basse résolution seulement).
3. **Plan éditorial** dans `ops/plans/{date}-{destination}.md` : pour LIEUX, ACTIVITÉS, SAVEURS → titre, idée,
   accroche, script scène par scène (texte FR + EN + GR), faits + sources, visuels choisis (id + licence) ou
   manquants, mots FR, appel final ; angle SAVEURS choisi explicitement ; plan du Carnet (mini-guide pratique,
   16–18 cartes, sans répéter les Reels) ; Story 20:00 et promo 20:30.
3 bis. **Accroches** : pour chaque Reel, 3 accroches (curiosité, surprise visuelle, humaine/interactive) ; noter la
   retenue. Sam/dim : relire les 12 publications précédentes de la série (anti-répétition, RULES § 0 bis).
4. **Revue interne** (checklist § 3 bis + les 10 points de `ops/strategy/MASTER-STRATEGY-2026-12-22.md` § 11) notée en fin de plan, avec les limites et les manques.
5. Commit/push du plan (pas d'attente : le plan part pour information avec l'e-mail du programme, étape 9).

### Temps B – production (enchaîner sans attendre)
6. Produire UNE version selon le plan : 3 Reels en mode histoire (`reel-template/reel.py`, spec `"mode":"story"`
   + `tools/coverfirst.sh`), couvertures (`cover-template`, specs dans `covers/{date}-covers.json` avec lat/lon/dept_code – carte obligatoire, promo 20:30 comprise avec slot "carnet"), Carnet (`carnet_cover.py candidates` → regarder →
   `build_carnet.py`), Story 20:00, promo 20:30, légendes `captions/{date}.md` + `captions/{date}/cap-*.txt`.
   Regarder chaque planche-contact.
6 bis. `python3 tools/image_log.py {date}` (journal interne des images ; aucune banque d'images dans les légendes).
7. Pousser (retirer d'abord les mp4 publiés), puis `python3 tools/qc.py --date … --carnet-config … --carnet …
   --urls {commit}`. Échec → corriger ou ne pas programmer l'élément + e-mail « ⚠️ IFYS – échec contrôle qualité ».
8. **Programmer** (send_later, contenus validés seulement) : 06:00 Reel LIEUX (+ carte IFYS le jour même),
   09:00 Carnet (IG 10 premières / FB toutes, pas de Story 09:02), 14:00 ACTIVITÉS, 18:00 SAVEURS, 20:00 Story
   couverture (IG + FB), 20:30 promo (share_to_feed=false, cover_url = covers/{date}-2030.jpg, vidéo {date}-2030-promo.mp4 ; dimanche aussi à 20:30).
   Ne RIEN programmer à 21:00 ni après : 21:00 est réservé à la musique, dernière publication du jour.
   Dimanche : ajouter le « Carnet de la semaine » à 12:00. Chaque rappel : « Publié ✅ »
   message + e-mail, `tools/log_pub.py`, e-mail URGENT si échec, toujours avec l'heure réelle du rappel (RULES § 2).
8 bis. **Contrôle avant échéance** : list_triggers → exactement un rappel par créneau (06:00, 09:00, 14:00, 18:00, 20:00, 20:30 ; dimanche aussi 12:00), aucun doublon,
   rien à 21:00 ; chaque fichier répond 200 ; légendes, traductions EN/GR et visuels vérifiés. Chaque rappel revérifie ses fichiers
   (200) juste avant de publier ; sinon e-mail URGENT, jamais de remplacement silencieux.
9. E-mail « IFYS – Programme de demain {jour dd/mm} » (information ; y signaler toute image retirée faute de
   photo vérifiée – jamais de substitution silencieuse) dès que tout est programmé.
10. **Musique** : ne rien faire (Rendez-vous musical manuel, rappel e-mail séparé dim/mar/ven 14:19).
11. `data/destinations.json` (statut « programmed ») + `data/partners.json` (3–6 partenaires potentiels de la
    destination, statut « identifié », jamais contactés – RULES § 12) + commit/push.
    Le lundi : mettre à jour `data/portfolio.json` avec les vraies statistiques Windsor (get_data Instagram et
    Facebook séparément) de la semaine écoulée.
12. **Préparation suivante** : send_later {demain}T10:00:00[Asia/Nicosia] « DAILY BUILDER {date}: follow
    ops/daily-builder-prompt.md » avec le thème du jour suivant et l'horaire de RULES § 2 (jamais une ancienne heure).

Garder des tours courts : si un travail tourne encore 10 min avant un rappel de publication (14:00, 18:00…),
faire une pause pour ne pas le retarder, puis reprendre.
