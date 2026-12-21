# Préparation quotidienne IFYS – texte du rappel (version du 21/12, NON ACTIVÉE)

Ce texte remplacera celui de la tâche « IFYS – construire et programmer demain », trig_01RPMjhb6roaHdJGh9W2VJ78.
Cette tâche est en pause depuis le 21/12, et n'est réactivée qu'avec l'accord de Stephanie.

**Heure : 10:00 (Asia/Nicosia).**
- 10:00 tombe après les publications de 06:00 et 09:00, et avant 12:00.
- Aucune tâche concurrente : les tâches cloud récurrentes tournent à 09:47 le lundi (stats), à 14:19 dim/mar/ven
  (musique) et à 21:47 (carte).
- Si la construction dépasse 11:50, on s'arrête : on programme ce qui a passé le contrôle qualité, sinon on envoie
  l'e-mail d'échec. Il ne faut pas retarder les rappels de 14:00, qui partagent la même session.

---

DAILY BUILDER {JOUR dd/mm} (préparer J+1). La seule référence est RULES-IFYS.md, à lire en premier après
`git pull --rebase` dans /home/claude/ifys-reels.

1. **Choisir le sujet du jour.** Suivre le programme hebdomadaire (section 2).
   - Vérifier dans `data/destinations.json` que la destination et les découvertes n'ont jamais été publiées.
   - Réutiliser d'abord les entrées « identified » ou « reserved » pertinentes, après une nouvelle vérification.
2. **Rechercher et vérifier les faits.** Chaque élément a une source (URL).
   - TOP 10 = objectif : on garde seulement ce qui est solide (6 à 8 éléments bien vérifiés si nécessaire).
   - Distances et temps de route sourcés (`drives`).
   - Photos libres uniquement.
3. **Construire les fichiers :**
   - les 3 Reels (`reel-template/specs/{date}-{0600,1400,1800}.json`, `reel.py`, puis `tools/coverfirst.sh`) ;
   - la config Carnet de 16 à 18 cartes (`carnet-template/configs/{date}-{dest}.json`) ;
   - la couverture : `carnet_cover.py candidates` → REGARDER les 3 candidates, noter « chosen » → `build_carnet.py` ;
   - le Reel promo de 21:00 avec la couverture approuvée ;
   - les légendes `captions/{date}.md` (règles de la section 6).
   Regarder chaque planche-contact (aucun mot coupé, aucun texte débordant).
4. **Pousser les fichiers** (retirer d'abord les mp4 déjà publiés, limite de 50 Mo). Puis lancer :
   `python3 tools/qc.py --date {date} --carnet-config ... --carnet ... --urls {commit}`.
   - Si qc.py renvoie 1 : corriger si c'est possible avant 11:50. Sinon, ne PAS programmer l'élément fautif et
     envoyer l'e-mail « ⚠️ IFYS – échec contrôle qualité {date} » avec les erreurs, plus un SendUserMessage.
   - Ne jamais programmer un contenu en échec.
5. **Programmer** les rappels send_later de J+1 (contenus validés par qc.py seulement) :
   - 06:00 Reel LIEUX, puis la carte IFYS mise à jour ;
   - 09:00 carrousel Carnet (Instagram : 10 premières cartes · Facebook : toutes). PAS de Story à 09:02 ;
   - 14:00 Reel ACTIVITÉS ;
   - 18:00 Reel SAVEURS ;
   - **20:00 Story de couverture** `stories/{date}/cover-2000.jpg`, sur instagram_create_story ET
     facebook_organic_create_photo_story ;
   - 21:00 promo (share_to_feed=false ; dimanche 21:15).
   Chaque rappel, après publication :
   - envoie « Publié ✅ » (message + e-mail) ;
   - exécute `python3 tools/log_pub.py {date} {slot} {dest} {cat} {platform} published --id ... --url ... --name ...` ;
   - en cas d'échec : e-mail URGENT et `log_pub.py ... failed --error ...`.
6. **E-mail « IFYS – Programme de demain {jour dd/mm} »** avant 17:00, pour information. Il contient :
   - les couvertures ;
   - la planche du Carnet ;
   - la Story de 20:00 ;
   - le Reel promo ;
   - les légendes ;
   - le résultat de qc.py.
7. **Musique.** Ne rien faire : le Rendez-vous musical est géré à la main par Stephanie (rappel e-mail séparé,
   dim/mar/ven 14:19). Jamais de Story musique ni de programmation musicale.
8. **Mettre à jour** `data/destinations.json` (statut « programmed ») puis commit/push.
9. **Programmer la préparation du lendemain :** send_later {demain}T10:00:00[Asia/Nicosia] avec ce même texte,
   adapté au jour suivant.
