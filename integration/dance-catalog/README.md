# Catalogue des chorégraphies Ekiee City

Identifiants stables pour toutes les saisons. Une variante de vitesse est rangée sous le même ID. Le conteur/architecte sélectionne le pas dans le plan, Terra adapte aux personnages, Kams assemble et contrôle. Les cinq mouvements Huncho FAST2/V2 ont été approuvés par Clavs ; les deux essais Miracle sont conservés.

| ID | Geste | Durée source | Usage proposé |
|---|---|---:|---|
| **D01** | Rebond et bras — Huncho | 0.933 s (28 f/30 fps) | Jalousait — départ de foule, plans moyens |
| **D02** | Squat et transfert — Huncho | 1.067 s (32 f/30 fps) | Jalousait — accent bas, Huncho en vedette |
| **D03** | Épaules et bassin — Huncho | 1.600 s (48 f/30 fps) | Groupe, réactions et alternance bras/épaules |
| **D04** | Pas latéral alterné — Huncho | 1.800 s (54 f/30 fps) | Foule — déplacement de groupe, plan large |
| **D05** | Tap avant et accent — Huncho | 1.600 s (48 f/30 fps) | Déclencheur musical, gros plan des pieds, final |
| **D06** | Pas croisés de Miracle — Miracle | 5.958 s (143 f/24 fps) | Deux œufs spaghetti — variation de groupe / réserve |
| **D07** | Swing latéral de Miracle — Miracle | 6.333 s (152 f/24 fps) | Deux œufs spaghetti — mouvement prioritaire du final |

## Appel dans les plans

Exemple : `scene=DEUX_OEUFS_DANSE_FINALE ; actor=CELESTE ; dance=D07 ; variant=Corrigée 2 ; offset=cue_checked ; repeat=2` (uniquement après adaptation validée pour ce personnage).

## Affectations provisoires E05
- **QUARTIER_JALOUSAIT** : D01, D02, D03, D04 — Huncho en tête ; autres personnages après adaptation ; variantes déphasées.
- **DISCOURS_HOMMAGE** : aucun — Respect : aucun pas pendant hommage.
- **COUPURE_GENERATEUR** : D05 — Premier tap des pieds, après reprise musique ; pas pendant coupure.
- **DEUX_OEUFS_DANSE_FINALE** : D07, D03, D04, D05, D02 — D07 prioritaire, autres en alternance après retarget sur les protagonistes ; choix final sur temps forts audio et voix.

## Règles à respecter
- D01/D02/D03 sont ancrés ; D04/D05 déplacent ou lèvent les pieds. D06/D07 sont à 24 fps, ne pas interpoler la vidéo : adapter la vraie animation et contrôler les appuis avant une version 30 fps.
- Chaque rig a ses longueurs. Retarget relatif à la pose de base + IK jambes ; tester talon/pointe des deux côtés et les transitions, pas de simple copie de transformations absolues.
- Entre D01 et D02, largeur d’appui différente : coupe ou transition IK. Les autres fondus doivent être validés en double appui.
- D07 = le deuxième ancien pas Miracle, préféré lors de la première comparaison. Pas de nouvelle validation implicite des personnages autres que le rig source.
- Les sources et vidéos sont conservées en Library privée. Les timings de morceaux ne sont pas inclus dans le dépôt. Le calage définitif part des marqueurs de voix et audio approuvés.
