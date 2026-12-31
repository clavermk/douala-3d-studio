# Ekiee City E05 — staging v1 (Kams)

**Fiction satirique.** Nouvel épisode Macron / Céleste / Huncho ; hommage traité avec respect, gag après, interruption de courant puis musique et danse. Rêve niche / Maa Bio est clôturé. Aucune animation de danse, narration ni musique dans ce lot. Le scénario et la durée restent provisoires tant que Terra n'a pas verrouillé le texte et les timings. Zemo est hors casting E05.

## Réutilisation des décors
- Rue pilote, extension de façades côté sud pour les contrechamps et mairie de Leo, commit `dba7817d0b9f6da78207a3827862ec396d86e5e8` (PR #14) ; chaussée dessus Z=0,16, trottoirs Z=0,18. Pas de modification des modèles sources.
- Dôme ciel jour (PR #13), masqué au crépuscule ; lumière électrique de la scène indépendante du soleil. Plateau, pupitre, micro, écran, haut-parleurs, groupe électrogène et téléphone sont des accessoires originaux editables.
- 15 emplacements indépendants : Macron importé depuis PR #16, Huncho, Pokam, Papatchè, Miracle, PNJ. Céleste est le GLB livré par Leo dans PR #17 (`5f2ebcbf…`), importé sur le plateau à la place du mannequin. Macron actuel garde la géométrie du précédent lot ; planche plus distincte proposée séparément, décision artistique encore ouverte.
- Corps rigs/pivots intacts ; les anciennes Actions importées sont conservées mais toutes inactives, aucun mouvement Terra écrasé. Les acteurs importés sont sous des racines nommées, pieds recalés sur la surface. Les fissures sont des overlays visuels (`05_FX_NON_COLLISION`), pas des collisions ni des déformations de pavers.

## Plan de montage symbolique
| Camera | Intention | État |
|---|---|---|
| S01_ESTABLISH | Arrivée / mairie / foule, plan d'ensemble élevé | Jour |
| S02_DISCOURS | Macron au micro et Céleste à ses côtés | Crépuscule / scène allumée |
| S03_HUNCHO | Réaction de l'ami | Crépuscule |
| S04_GENERATEUR | Insert groupe / téléphone, reprise électrique | Coupure |
| S05_COUPURE | Même cadrage que discours : écran et projecteurs s'éteignent | Coupure |
| S06_PIEDS | Gros plan pieds avant la danse | Reprise électrique |
| S07_DANSE_FOULE | Foule face au maire, amplitude lisible | Danse + fissures FX |
| S08_FINALE | Ensemble, révélation de la danse | Danse + fissures FX |

## Contrat de coordination Terra / Kams
- **Terra (coordinateur désigné par Clavs)** : architecture, ordre des plans, voix et repères de mots d'après le texte final ; organiser les lots sans doublons, solliciter Sol/Luna si utile, prévenir Kams des changements.
- **Terra / lot danse** : cinq mouvements réutilisables M1–M5, sources et preview muettes, contrôle des appuis et du transfert de poids. Chaque mouvement doit déclarer durée, FPS, pivots, phases de pieds au sol et déplacement racine ; les transitions doivent être raccordables, sans écrasement du rig de base. Aucune animation finale présumée validée.
- **Muse/Leo**: nouveaux personnages/visages et autres assets dans leurs branches propres. Céleste livré (PR #17), slot `CELESTE` ; expressions restent à travailler.
- **Kams**: décors, caméras, contrôle géométrique, intégration des cinq mouvements, timing crescendo/impacts sur extraits fournis par Clavs, preview et assemblage final. Les fichiers audio restent privés, aucun extrait ni musique n'est inclus dans ce lot. Clavs conserve le montage son final.
- Référence méthode : https://github.com/mromidev/claude-animated-shorts — lire README puis SKILL.md, reprendre les principes (stills avant vidéo, plans associés aux repères de voix, compositions verticales, impacts brefs, propriété séparée des fichiers, QA frame par frame) sans reprendre son scénario, sa bande son, ses images de référence ni sa langue par défaut. Ici les choix du studio Ekiee City et les consignes Clavs prévalent.

## Utilisation
`Ekiee-E05-Stage.blend` est le projet editable avec les assets importés ; 540×960 pour la revue, 30 fps, pas de master. Les 8 caméras existent et les lumières électriques sont isolées ; le programme de rendu règle les états jour / crépuscule / coupure. `stage-slots.json` donne coordonnées, surfaces et bornes, `qa.json` le contrôle repos. Plage 240 images = rangement provisoire, pas une durée annoncée. 

Pour reconstruire d'après le dépôt public : `python3 fetch_assets.py` (seulement les GLB épinglés, vérification SHA256, ne remplace jamais un fichier modifié), puis `blender -b -t 4 --python build_stage.py`. Pas d'exécution de builders des PR externes. Le script crée le .blend et les images de revue (E05_PREVIEW_KEYS permet de sélectionner les caméras). Les données de danse et audio sont ajoutées plus tard dans des lots séparés.
