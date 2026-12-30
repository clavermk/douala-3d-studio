# Livraison CHAR-01 / VEH-01 / CITY-01 — atelier Blender (Muse)

Statut : **draft** pour tous les assets. Aucun asset existant (Papatchè, Huncho) n'a été touché. Rien n'a été poussé dans Git — intégration par Kams après contrôle.

## Méthode
- Blender 4.2.3 headless, construction 100 % procédurale par scripts Python (`tools/studio_lib.py`, `tools/build_all.py`), aucune génération payante, aucun rendu long (previews en workbench 520×650).
- Chaque asset : `assets/<categorie>/<id>/` avec `<id>.glb`, `source.blend`, `build.py` (relance la construction), `asset.json`, `view_face/troisquart/profil/dos.png` et `preview.png` (grille 2×2). Re-rendre les vues : `tools/render_previews.py`.
- Contrat V1 appliqué : Y up / +Z avant à l'export glTF (avant Blender = −Y), adulte ≈ 3,5 unités, origines au sol, articulations **rigides** (hiérarchie de pivots, pas de skinning).

## CHAR-01 — personnages (assets/characters/)
Pivots nommés exactement : Pelvis, Spine, Neck, Head, ShoulderL/R, ElbowL/R, WristL/R, HipL/R, KneeL/R, AnkleL/R — vérifiés présents dans les GLB exportés.
Couleurs converties depuis `episode/src/cast-douala.ts` et `douala-assets.ts` (sRGB → linéaire).

| id | casting |
|---|---|
| pokam | stout, robe #25252e, perruque bouclée 3 tons (#e9e3dc/#f6f1e8/#c7c1bd), **barbe sombre #2a2029** en U, jabot #fbf4e8, marteau rose #ed4d94/#f162ad/#f483bb + `expression_test.png` (tête tournée, bras du marteau levé) |
| miracle | adult (plus fine), skin #a96640, chignons roses #d3277f + reflets #ec4d9d, frange tressée #ec429b/#d82a83, boucles d'oreilles #ffd56a, salopette #7046ad (poche #8159b8, boutons #eec45d), top #ef58a6, baskets #ffe8eb |
| pnj_vendeuse_beignets | NPCS[0] : robe #1e9e9a, haut #e5b348, tablier #f6e8d4, plateau #b07544 + beignets #e1a446 (main droite) |
| pnj_taximan | NPCS[1] : #94b24d / #3c4655, casquette #45485b, badge #eedaa4 |
| pnj_eleve | NPCS[2] Étudiante : #d66a9a / #524591, sac #535184 + sangle #e6bf58, échelle 0,95 |
| pnj_commercant | NPCS[3] : #de8448 / #426075, stout, panier #cd984c |

## VEH-01 — véhicules (assets/vehicles/)
Carrosserie et roues séparées ; pivots `WheelFL/FR/RL/RR` (avant orientables). **Bug corrigé pendant le lot** : l'essieu des roues était aligné sur la longueur (roues « en rouleau ») — corrigé (essieu = X, rotation YXZ, composante Z = roulement) et prouvé par `assets/vehicles/taxi_01/roues_test.png` (direction 0,45 rad + roulement, contact sol OK).

| id | détail |
|---|---|
| taxi_01 | berline jaune, proverbe arrière + plaques latérales craie « FAUT SAVOIR / SE LEVER TÔT » |
| taxi_02 | jaune, galerie de toit, « JÉSUS EST / LE PLUS HIGHT » |
| taxi_03 | break jaune, « SATAN TU ES / UN JAMBON » |
| voiture_rouge / voiture_bleue | berlines sans proverbe (bleue avec galerie) |
| moto / velo | roues à pivots séparés ; vélo : cadre tubes + jantes torus |

Proverbes : panneau décoratif **noir à l'arrière** (demande utilisateur) en 2 lignes blanc craie, reprenant `TAXI_PHRASES` de `douala-assets.ts` ; les plaques latérales façon `addChalkPlate` sont aussi présentes. Aucune plaque administrative réelle.

## CITY-01 — décors (assets/city/)
Échelle commune, pivot sol centre.
- `carrefour_douala` : base modulaire 64×64 — routes croisées, rond-point + îlot + monument doré, trottoirs, marquages, passages piétons, lampadaires, 4 palmiers.
- `maison_douala` : murs orangés, toit conique, porte/fenêtres, terrasse.
- `commerce_etal_beignets` (« BEIGNETS CHAUDS »), `commerce_boutique` (« BOUTIQUE ESPOIR »), `commerce_coiffure` (« COIFFURE STAR ») : étals modulaires à enseignes fictives lisibles.
- `marche_douala` : 3 étals enseignés (BEIGNETS / FRUITS / POISSON), caisses, palmiers.

## Limites connues (détail par asset dans chaque asset.json)
- Previews en workbench (éclairage studio neutre, couleurs fidèles mais rendu plat) ; pas de rendu Eevee « hero » pour respecter « pas de rendu long ». Le ciel nuageux est un world Blender, non exporté en GLB.
- Palmiers : frondes en cônes aplatis, silhouette simple.
- Taxis : pas d'arches de roues (bas de caisse couvre le haut des roues) ; les véhicules sont longs (9 unités) et stylisés.
- Expressions faciales fixes dans ce lot (le test d'expression de Pokam passe par les rotations de pivots).
- Hauteurs mesurées : adultes 3,61–3,92 unités avec coiffures/accessoires (cœur du corps ≈ 3,5).
- L'ancien dossier `~/workspace/douala-3d-blender/` (premier brief, échelle différente, Papatchè commencé puis abandonné sur instruction) est **superseded** par ce dépôt ; il n'a pas été intégré.
