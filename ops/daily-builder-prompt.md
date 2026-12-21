# Préparation quotidienne IFYS – texte du rappel (version du 21/12 soir : plan validé AVANT production)

Réactivée le 21/12 avec l'accord de Stephanie. À partir du 23/12, elle se fait en DEUX TEMPS (RULES-IFYS.md § 3 bis) :
A. 10:00 : recherche + plan éditorial + revue interne → plan envoyé à Stephanie → ON S'ARRÊTE.
B. Après son accord (message dans cette conversation) : production, contrôle qualité, programmation.

**Heure : 10:00 (Asia/Nicosia).**
- 10:00 tombe après les publications de 06:00 et 09:00, et avant 12:00.
- Aucune tâche concurrente : les tâches cloud récurrentes tournent à 09:47 le lundi (stats), à 14:19 dim/mar/ven
  (musique) et à 21:47 (carte).
- Si la construction dépasse 11:50, on s'arrête : on programme ce qui a passé le contrôle qualité, sinon on envoie
  l'e-mail d'échec. Il ne faut pas retarder les rappels de 14:00, qui partagent la même session.

---

DAILY BUILDER {JOUR dd/mm} (préparer J+1). La seule référence est RULES-IFYS.md (§ 3 bis en particulier), à lire
en premier après `git pull --rebase` dans /home/claude/ifys-reels.

### Temps A – plan (10:00, sans aucune image ni vidéo finale)
1. **Sujet** : programme hebdomadaire (§ 2) ; vérifier `data/destinations.json` (jamais deux fois la même
   destination ou découverte ; réutiliser d'abord les « identified »/« reserved » après nouvelle vérification).
2. **Recherche** : lieux, histoires, activités réelles, recettes, restaurants (horaires/prix sur source officielle),
   infos pratiques. Chaque fait a une URL. Vérifier la disponibilité et la licence des visuels (planche-contact à
   basse résolution seulement).
3. **Plan éditorial** dans `ops/plans/{date}-{destination}.md` : pour LIEUX, ACTIVITÉS, SAVEURS → titre, idée,
   accroche, script scène par scène (texte FR + EN + GR), faits + sources, visuels choisis (id + licence) ou
   manquants, mots FR, appel final ; angle SAVEURS choisi explicitement ; plan du Carnet (mini-guide pratique,
   16–18 cartes, sans répéter les Reels) ; Story 20:00 et promo 21:00.
4. **Revue interne** (checklist § 3 bis) notée en fin de plan, avec les limites et les manques.
5. **Envoyer le plan** : e-mail « IFYS – Plan éditorial {jour dd/mm} · {destination} (à valider) » + SendUserMessage
   court. Commit/push du plan. **STOP : ne rien produire ni programmer sans son accord.**
   Si aucun accord n'est arrivé à 16:00, rappeler une fois par e-mail que rien ne sera publié J+1 sans réponse.

### Temps B – production (après l'accord de Stephanie)
6. Produire UNE version selon le plan approuvé (corrections demandées incluses) : 3 Reels (`reel-template/reel.py`
   + `tools/coverfirst.sh`), couvertures (`cover-template`), Carnet (`carnet_cover.py candidates` → regarder →
   `build_carnet.py`), Story 20:00, promo 21:00, légendes `captions/{date}.md` + `captions/{date}/cap-*.txt`.
   Regarder chaque planche-contact.
7. Pousser (retirer d'abord les mp4 publiés), puis `python3 tools/qc.py --date … --carnet-config … --carnet …
   --urls {commit}`. Échec → corriger ou ne pas programmer l'élément + e-mail « ⚠️ IFYS – échec contrôle qualité ».
8. **Programmer** (send_later, contenus validés seulement) : 06:00 Reel LIEUX (+ carte IFYS le jour même),
   09:00 Carnet (IG 10 premières / FB toutes, pas de Story 09:02), 14:00 ACTIVITÉS, 18:00 SAVEURS, 20:00 Story
   couverture (IG + FB), 21:00 promo (share_to_feed=false ; dimanche 21:15). Chaque rappel : « Publié ✅ »
   message + e-mail, `tools/log_pub.py`, e-mail URGENT si échec.
9. E-mail « IFYS – Programme de demain {jour dd/mm} » (information) dès que tout est programmé.
10. **Musique** : ne rien faire (Rendez-vous musical manuel, rappel e-mail séparé dim/mar/ven 14:19).
11. `data/destinations.json` (statut « programmed ») + commit/push.
12. **Préparation suivante** : send_later {demain}T10:00:00[Asia/Nicosia] « DAILY BUILDER {date}: follow
    ops/daily-builder-prompt.md » avec le thème du jour suivant.

Garder des tours courts : si un travail tourne encore 10 min avant un rappel de publication (14:00, 18:00…),
faire une pause pour ne pas le retarder, puis reprendre.
