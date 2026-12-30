# Contrat technique et artistique — V1
## Référentiel et interfaces
- Three.js/glTF : système droit, Y vers le haut, +Z avant. Blender : convertir à l'export glTF correctement, appliquer les transforms, garder une racine d'objet stable.
- Échelle : utiliser Papatchè/Huncho comme étalon ; hauteur du modèle adulte autour de 3,5 unités. Ne pas présumer que 1 unité = 1 mètre. Pieds/roues à Y=0, origine de personnage au sol entre les pieds, pivot des objets au sol dans leur centre. Déclarer dimensions mesh et échelle dans le manifeste.
- Pivots existants : Pelvis, Spine, Neck, Head ; ShoulderL/R, ElbowL/R, WristL/R, HipL/R, KneeL/R, AnkleL/R. L/R désignent les côtés du personnage. Articulations rigides, ne pas annoncer un rig skinning si absent. Animer par temps en secondes, poses déterministes via makeActor et pose.
- GLB principal (textures embarquées), source .blend ou script Python/JS versionné, PNG multi-angles. FBX optionnel. PNG n'est jamais un remplacement du modèle 3D. Ne pas ajouter de gros rendus au Git.
- Nom de fichier ascii, minuscules pour le dossier, noms stables par objet. Références de fichiers relatives, textes et matériaux originaux. Toute nouvelle ressource externe doit être autorisée pour réutilisation et accompagnée de provenance/licence.

## Style
Personnages bloc/cartoon en volume, arêtes adoucies, couleurs solides, proportions du casting, expressions lisibles, vêtements cohérents. Douala identifiable : taxis jaunes, commerces, marchés, circulation, végétation, ciel nuageux. Pas de rendu photoréaliste, ni de mannequins sans visage. Aucune référence externe ou voix privée ne doit être publiée.

## Format de livraison
```text
assets/<categorie>/<id>/
  <id>.glb
  preview.png
  source.blend ou build.py / build.mjs
  asset.json
```
Métadonnées asset.json : id, category, version, status (draft/review/validated), path, preview, source, up_axis, front_axis, origin, dimensions [x,y,z], rig_type, animation_ids, licence/provenance, vérifications et known_limits. Les assets validés sont ajoutés au manifeste par Kams. Pour les animations : module JS et README précisant actions, paramètres, durée, fps et points de contact. Pour une PR, joindre une courte preuve de rendu et liste des tests ; déposer les gros MP4 hors dépôt.

## Contrôle
GLB v2 valide, import Three.js et Blender si disponible. Visuel sous trois angles, matériaux cohérents. Contact pieds/sol et roues/route, pas de collision ou disparition. Aucune clé, token, voix privée, fichier d'environnement, cache ou média non autorisé dans Git. Branche indépendante par lot ; intégration uniquement après contrôle.
