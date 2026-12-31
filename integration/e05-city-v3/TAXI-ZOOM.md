# S_TAXI_SLOGAN_ZOOM

Plan court demandé par Clavs : zoom optique sur la vraie plaque Taxi03 (« SATAN TU ES / UN JAMBON ») côté gauche. Le texte est le maillage original livré dans VEH-01, jamais recréé. Caméra enfant de TAXI_V2_3 pour pouvoir suivre sa trajectoire ; focale 14→28 mm sur 30 images puis maintien jusqu'à 42, 30 fps. Les deux lignes restent à l'intérieur du cadre (marge finale ≥7,6 % de largeur) ; rayon centre touche le panneau Taxi03. Plan 02a provisoire du catalogue de scènes, timing à verrouiller sur narration. La trajectoire du véhicule n'est pas animée dans ce prototype. 

```
E05_CITY_BLEND=/chemin/Ekiee-E05-City-V3-Day.blend blender -b -t 2 --python-exit-code 1 --python taxi_zoom.py
```
Variante indépendante, pas de modification des modèles originaux. QA structure/cadrage dans taxi-zoom-qa.json. Ne pas publier des médias privés.
