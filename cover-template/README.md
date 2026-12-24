# Couvertures IFYS v2 (règles de Stephanie, 24/12/2026)

Référence unique pour le design des couvertures. Ne concerne que les couvertures : ni horaires, ni contenu des Reels,
ni publications programmées, ni automatisations.

## Fichiers
| Fichier | Rôle |
|---|---|
| `tile.py` | Le moteur commun : tuile 1080x1440 = ce que montre la grille Instagram |
| `cover.py` | Reels LIEUX / ACTIVITÉS / SAVEURS, séries de la semaine, promo du Carnet |
| `music_cover.py` | RENDEZ-VOUS MUSICAL (gabarit séparé) |
| `../carnet-template/carnet_cover.py` | Carte 1 du Grand Carnet (4:5) et Story de couverture |
| `examples/` | Specs et planche de référence |

    python3 cover-template/cover.py covers/{date}-covers.json
    python3 cover-template/music_cover.py spec.json            # --model = maquette sans photo, jamais publiée
    python3 cover-template/tile.py grid /tmp/grid.jpg a.jpg b.jpg …   # aperçu à la taille réelle d'un téléphone

## Textes
- **Français** : le titre, très grand, court (une ou deux lignes ; `|` force la coupure).
- **Anglais** : une courte traduction dessous, plus petite.
- **Jamais de grec ni de prononciation sur une couverture.** Ils restent dans les Reels et les légendes.
- Pas de crédit photo, pas de texte supplémentaire. Un titre trop long est refusé, pas rétréci.

## Couvertures de destination
Même place, même taille, même style partout (dans la grille, la tuile du Carnet est alignée sur celle des Reels) :
- plaque marine en haut à gauche : IFYS, nom de la destination, département · région ;
- **carte ronde marine en haut à droite**, 260 px à (790, 250) : France crème, département rouge, repère exact ;
- photo dominante (62 % de la tuile), puis bandeau marine ;
- LIEUX 1/3 · ACTIVITÉS 2/3 · SAVEURS 3/3, avec la barre de progression 1-2-3 ;
- **GRAND CARNET DE VOYAGE** : même plaque, même carte, bande crème, photo panoramique, aucun numéro.
  C'est le guide général, pas un 4e épisode.

Le nom de la destination est identique sur les quatre couvertures (« Colmar », jamais « Choucroute · Alsace »).

## Une couleur par jour, trois familles
| Jour | `series` | Étiquette rouge | Sous la photo | Accent |
|---|---|---|---|---|
| Lun–Mer | aucune | aucune | LIEUX 1/3 · ACTIVITÉS 2/3 · SAVEURS 3/3 + barre 1-2-3 | bleu français `#397FAE` |
| Jeudi | `quartier` | QUARTIER DE FRANCE | LIEUX · ACTIVITÉS · SAVEURS, sans numéro ni barre | bordeaux `#A8325E` |
| Vendredi | `insolite` | L’INSOLITE | RENDEZ-VOUS HEBDOMADAIRE | ocre `#E8A32B` |
| Samedi | `marche` | AU MARCHÉ | RENDEZ-VOUS HEBDOMADAIRE | vert `#39866F` |
| Dimanche | `famille` | EN FAMILLE | RENDEZ-VOUS HEBDOMADAIRE | violet `#8069A8` |
| Musique | gabarit séparé | bande rouge RENDEZ-VOUS MUSICAL | artiste + titre exact | or champagne `#E6CB8F` (ligne) |

- **Numéros et barre de progression : lundi à mercredi seulement.** `cover.py` et `tools/qc.py` refusent `part` du jeudi au dimanche.
- **Vendredi à dimanche** : pas de LIEUX / ACTIVITÉS / SAVEURS ; ne pas mettre `part`, et `slot` sert seulement pour `carnet`.
- **Plaque** : le lieu réel en grand. Le jeudi, `dest` = la ville (Paris, Lyon, Marseille) et `sub` = le quartier.
- **Reconnaître le jour sans lire** : la ligne d'accent fait environ 7 px sur la grille d'un téléphone (56 unités de la tuile),
  à la même place et de la même épaisseur sur tous les Reels et Grands Carnets.
- **Accents** : seulement la ligne sous la photo, le trait de la plaque, la barre de progression et le soulignement.
  Jamais sur le texte. Le marine IFYS reste la couleur principale ; le logo, la carte et les étiquettes rouges ne changent pas.
- Le Grand Carnet prend l'accent de son jour et garde sa bande crème.
- La couleur est choisie par le code à partir de `series` : rien à écrire dans la spec.

## Spec d'une couverture de Reel
```json
{"dest": "Colmar", "sub": "Haut-Rhin · Alsace", "lat": 48.0777, "lon": 7.358, "dept_code": "68",
 "series": null, "slot": "lieux", "part": "1/3", "fr": "Un conte de fées", "en": "A fairy tale",
 "photo": "/chemin/photo.jpg", "photo_url": "https://…", "licence": "Unsplash License",
 "focus_x": 0.5, "focus_y": 0.5, "out": "covers/2026-12-22-0600.jpg"}
```
Promo du Carnet : `"slot": "carnet"`, sans `part`. Les anciens champs `loc`, `say`, `gr` ne sont plus utilisés ici.
Config de couverture du Carnet : ajouter `lat`, `lon`, `dept_code`, `fr`, `en` (et `series`, `plate_sub` le jeudi).

## RENDEZ-VOUS MUSICAL
Bande rouge pleine largeur, nom de l'artiste, titre exact de la chanson en doré, sillons de disque. Pas de carte ni de
plaque de destination. La photo de l'artiste est obligatoire et doit être authentique :
```json
{"artist": "…", "song": "…", "photo": "…", "out": "…",
 "photo_rights": {"identity_verified": true, "source_url": "…", "licence": "…", "proof": "accord écrit, dossier de presse…"}}
```
- Identité ou licence non vérifiée = couverture refusée. On le signale à Stephanie, on ne remplace jamais par une autre photo.
- Les licences CC BY / CC BY-SA exigent un crédit public : incompatibles avec la règle « aucun crédit photo ».
  Sources utilisables : accord écrit de l'artiste, du label ou du photographe ; dossier de presse qui autorise cet usage ; CC0.

## Images
Photos authentiques, haute résolution (1080 px minimum), fidèles au lieu, au plat ou à l'artiste. Source et licence dans la
spec, puis `tools/image_log.py` ; jamais sur la couverture ni dans la légende. Photo introuvable = signalée, jamais remplacée.

## Contrôle avant toute utilisation
- [ ] Chaque couverture regardée seule
- [ ] Toutes les couvertures du jour ensemble
- [ ] Les trois épisodes avec leur Grand Carnet
- [ ] La transition avec la destination précédente
- [ ] La série ou la musique avec ses éditions précédentes
- [ ] Carte identique partout ; lisible avec `tile.py grid` (130 px de large)
