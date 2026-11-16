# Visionneuse locale

La visionneuse s’ouvre dans Chrome ou Edge et contient le PLY compact. Elle démarre sur un portrait de face et propose quatre angles issus des poses COLMAP. Faire glisser pour tourner et utiliser la molette pour régler le zoom.

Depuis la racine du dépôt, après entraînement du modèle compact :

```powershell
npm --prefix demo/viewer install
npm --prefix demo/viewer run build
python demo/viewer/build_viewer.py ../alexander_prepare results/alexander_compact/export_7000.ply demo/viewer/viewer.bundle.js demo/Alexandre_3D.html
```

Ouvrir `demo/Alexandre_3D.html` en local. Le fichier est autonome et contient le poids du modèle, donc il est généré hors de Git. Les images du British Museum et les rendus dérivés sont sous CC BY-NC-SA 4.0. Les bibliothèques du visualiseur sont sous licence MIT.
