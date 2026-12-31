# E05 — insert taxi, plaque arrière

Correction validée le 31/12/2026. Cette variante remplace l'insert de côté, sans supprimer les variantes ni modifier le fichier de ville V3. Les trois taxis portent uniquement leur slogan sur une plaque compacte centrée au pare-chocs arrière (1,11 × 0,336 unité monde). Les plaques latérales sont masquées. La caméra montre le taxi entier de trois quarts arrière puis avance jusqu'au texte, lisible sur deux lignes. Une voiture rouge est déplacée dans l'autre voie pour dégager la caméra dans ce plan spécifique.

```sh
E05_CITY_BLEND=/chemin/Ekiee-E05-City-V3-Day.blend blender -b -t 2 --python-exit-code 1 --python taxi_rear.py
```

Produit `E05-City-Taxi-Rear.blend` et `qa-rear.json`. `taxi-rear-qa.json` contient les résultats : trois plaques à l'arrière, rayons caméra vers la plaque non obstrués aux quatre images de contrôle, cadre complet au départ. Aperçu natif de 48 images à 30 fps (1,6 s) vérifié et validé par Clavs. Conserver cette variante comme insert court, non comme master narratif ; pas de trajectoires du trafic animées ni d'audio à ce stade.
