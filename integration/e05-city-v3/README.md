# E05 / CITY-V3 — avenue dense, skyline et SOCADEL

Variante approuvée par Clavs le 31/12/2026 en vue aérienne. Base : rue pilote/mairie et staging E05 PR #18, conservés. Une extension originale au sud ajoute une avenue asphalte, passages piétons, bâtiments à étages/fenêtres, boutiques à enseignes, agence fictive SOCADEL, trois taxis avec slogans, deux motos-taxis statiques, deux voitures et six PNJ supplémentaires issus des GLB publics de Leo. `build_city.py` crée V2 avec QA séparée ; `bright_city.py` crée V3 jour avec huit tours héritées détaillées (1664 vitrages en batch, matériaux pastel, 3 lumières jour), en conservant toutes les anciennes positions du casting. Les variantes ne remplacent aucun modèle original. Les trois caméras city (aérien, rue, SOCADEL) complètent les huit caméras E05. Les lumières de jour sont à désactiver pour les plans coupure/soirée : la scène n'est pas un master narratif.

## Reproduction
Depuis ce dossier, `python3 fetch_city_assets.py` vérifie les 12 GLB épinglés ; construire au préalable le staging PR18 depuis `integration/e05-stage`, ou utiliser le .blend livré à Clavs. Puis :
```
E05_STAGE_BLEND=/chemin/Ekiee-E05-Stage.blend E05_SKIP_RENDER=1 blender -b -t 2 --python-exit-code 1 --python build_city.py
E05_CITY_V2_BLEND=/chemin/Ekiee-E05-City-V2.blend blender -b -t 2 --python-exit-code 1 --python bright_city.py
```
Préparer une caméra et des stills avant tout rendu en série. `city-qa.json` et `qa-v3.json` documentent les structures et positions. Terrain chaussée .16, trottoirs .18, plateau mairie .68. Les 15 emplacements d'origine ne bougent pas ; les 13 nouvelles entités n'ont pas d'intersection AABB > .02 au repos. Pas de validation de trajectoires animées, conducteurs ou collisions au mouvement. Les motos sont des accessoires statiques garés. La fermeture du lot alternatif PR21 ne change pas cette variante. Aucun média utilisateur ni musique dans cette branche.
