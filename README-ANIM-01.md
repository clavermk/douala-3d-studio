# ANIM-01 / Marche V1 — Kams
Module réutilisable pour l'interface `makeActor(style, character)` existante (Papatchè et Huncho). Destinataire : Muse et Astra.
Ne recrée aucun modèle ; ajoute simplement `src/walk.mjs`, `src/walk-preview.jsx` et `test-walk.mjs` au dossier `characters/` extrait de Douala-3D-Studio-Public.zip.

```js
import {makeActor} from './src/actor.mjs';
import {walkPose} from './src/walk.mjs';
const actor = makeActor({}, 'Huncho');
walkPose(actor, timeSeconds, {x: 0, z: 0, yaw: Math.PI / 2});
```
Le déplacement du root est déterministe ; +Z avant, Y vertical. Les pivots rigides existants restent intacts. Le pied en appui est maintenu fixe dans l'espace monde, les genoux et hanches suivent une cinématique inverse analytique. Le pied reste à plat et les bras balancent à contretemps. Défauts : pas de transfert dynamique d'équilibre complet, pas d'animation des orteils, pas de cycle de course/assis. La marche peut être utilisée à vitesse fixe ; transitions vers arrêt/course à ajouter. Les paramètres hors portée lèvent une erreur.

## Vérification
```sh
npm ci
node test-walk.mjs
npx remotion render src/walk-preview.jsx WalkDemo out/Walk-Demo.mp4 --gl=swangle --concurrency=2 --muted
```
Tests : 2 personnages, 3 orientations, 241 frames à 60 Hz par orientation, deux pieds (2 892 échantillons). Erreur de hauteur en appui < 1e-7 unité ; déplacement entre deux appuis consécutifs < 1e-7 unité ; angle du pied stable. Il s'agit de tests de cinématique des pivots, pas d'une simulation physique de collisions des vêtements. Pour des modèles Muse avec proportions différentes, définir un rig d'adaptation et mesurer les longueurs de cuisse/tibia, hauteur de la semelle et pelvis ; ces valeurs sont pour notre acteur commun.
