# Tableau de production — V1
Coordinateur provisoire : Kams ; Astra reprend la supervision dès retour du quota.
Muse : atelier Blender, pas de régénération des assets existants.
Chaque lot est indépendant ; aucune génération payante ni rendu d'épisode complet.

| ID | Responsable fonctionnel | Branche | État |
|---|---|---|---|
| CHAR-01 | Agent personnages / Muse | assets/characters | À démarrer |
| CITY-01 | Agent décors / Muse | assets/city | À démarrer |
| VEH-01 | Agent véhicules / Muse | assets/vehicles | À démarrer |
| ANIM-01 | Agent animation | assets/animations | À démarrer |
| QA-01 | Astra / Kams | integration/qa | Après livraison des lots |
| INT-01 | Kams | integration/studio | Après QA |

## CHAR-01 — personnages
- Reprendre les silhouettes, coiffures, vêtements et couleurs du casting existant (`episode/src/cast-douala.ts`). Ne pas toucher Papatchè/Huncho.
- Pokam : perruque blanche, robe noire, marteau rose. Miracle : cheveux roses en deux chignons, salopette violette, anneaux. Créer 4 PNJ distincts : vendeuse de beignets, taximan, élève, commerçant.
- Fournir GLB avec pivots articulés compatibles, .blend ou script de reconstruction, PNG face/3-4/profil/dos, manifeste, petit test d'expression et mouvement. Aucun visage générique ni vêtements modifiés. Les références du casting sont la source de vérité.
- Contrôler proportions et contact au sol contre Papatchè/Huncho. Ne pas reproduire de personnages tiers.

## CITY-01 — décors Douala
- Créer une base modulaire de carrefour animé, un rond-point, une maison, trois commerces/étals et un marché. Ciel nuageux lumineux, enseignes fictives, palmiers, trottoirs, textures cohérentes.
- Géométries réutilisables, pivot bas-centre, échelle commune, GLB et source. La route est praticable par taxis et vélos. Ne pas placer les piétons au milieu de trajectoires de voitures.
- Livrer une vue de jour et une vue de soirée, 3 cadrages, dimensions et positions d'ancrage dans le manifeste.

## VEH-01 — circulation
- Trois taxis jaunes distincts, voiture rouge, voiture bleue, moto et vélo. Même monde, arêtes adoucies, roues orientables, pivot de rotation, séparation roue/carrosserie.
- Plaques/panneaux décoratifs noirs à l'arrière, écrit blanc effet craie : « Faut savoir se lever tôt », « Jésus est le plus hight », « Satan tu es un jambon ». Ne pas imiter une plaque administrative réelle.
- Fournir GLB, source, vues face/arrière/profil ; prouver que les roues tournent, que les véhicules avancent sans glisser latéralement et restent sur la route.

## ANIM-01 — actions
- Base actuelle : `characters/src/actor.mjs`, `huncho.mjs`, `Actor.jsx`. Ne pas remplacer l'API existante.
- Ajouter des cycles réutilisables : marche, course, assis, se lever, pointer, lever la main, réaction de surprise et sourire. Pivots rigides, pose déterministe par temps, reset propre et vitesse calée sur les foulées. Aucun glissement des pieds.
- Livrer module de poses, plages temporelles / paramètres, tests et démo silencieuse de 3 à 5 s. Prévoir expressions indépendantes, 30 fps. Les tests doivent fonctionner avec les deux acteurs actuels.

## QA-01 — contrôle
- Vérifier GLB importables, textures intégrées, joints présents, mêmes proportions/couleurs, matériaux et axes, pivots, absence de géométrie parasite, pieds/roues au sol, noms stables, droits des ressources.
- Tester un carrefour avec deux personnages et deux véhicules ; trois angles et clip court. Contrôler ombres, intersections, fluidité, rythme. Noter les problèmes et demander correction au lot concerné.

## INT-01 — intégration Kams
- Merge des lots validés, mise à jour du manifeste, bibliothèque commune, composition de test et montage des futurs épisodes (voix fournie séparément).
- Aucun rendu long sans scénario, voix et storyboard approuvés. Préparer en 540p/30 fps puis master 1080p natif/30 fps, 4K native uniquement après benchmark ; 4K agrandie clairement identifiée.
