# Données du portrait d’Alexandre

Les fichiers de cette page permettent de vérifier la provenance des photos et de relancer l’expérience avec le même jeu préparé.

| Fichiers | Contenu |
| --- | --- |
| [originaux](originals/) | Les 57 photographies JPEG de Daniel Pett, British Museum |
| [masques](masks/) | Les 57 masques correspondants, dans l’orientation originale du capteur |
| [images préparées](prepared/images/) | Les 53 images masquées, corrigées de la distorsion et redimensionnées |
| [manifest.csv](manifest.csv) | Correspondance photo–masque, partition et SHA-256 de chaque original |
| [poses d’entraînement](prepared/transforms_train.json) et [poses d’évaluation](prepared/transforms_test.json) | Calibration COLMAP de 46 vues d’entraînement et 7 vues réservées |
| [Télécharger le nuage initial (PLY)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/init.ply) | Points SfM utilisés pour initialiser Gaussian Splatting |
| [découpage](prepared/split.json) | Détails de l’enregistrement COLMAP, des vues et de la source |
| [rendus compacts](../../results/alexander_compact/eval_7000/) | Les sept images rendues par le modèle compact sur les vues réservées |

La colonne `split` du manifeste indique `train`, `test` ou `unregistered`. Les quatre photos non enregistrées par COLMAP restent disponibles avec leurs masques.

Les photographies et masques sont crédités à Daniel Pett et aux Trustees of the British Museum. Les fichiers préparés et les rendus dérivent de ces photographies. [Source British Museum](https://github.com/BritishMuseumDH/alexanderTheGreat/tree/76cf74fef0cd62a8e92a34df7926d3faa47d790f) · [Licence CC BY-NC-SA 4.0](LICENSE.md).
