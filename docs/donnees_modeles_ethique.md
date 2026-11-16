# Données, modèle et éthique

## Spécimen de roche OpsiClear

Source : El Hakie et al., [OpsiClear NGS](https://huggingface.co/datasets/OpsiClear/NGS), scan `stones/scan_20250416_093245`, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0). Sélection régulière de 15 vues par caméra sur six caméras. Deux vues par caméra sont réservées, soit 78 vues d'entraînement et 12 d'évaluation. La planche de contrôle montre un spécimen opaque et texturé, un fond clair simple et aucune personne visible. Les 90 photos et leurs références COLMAP sont les seules données téléchargées. Le manifeste enregistre les noms et les partitions. Les points d'initialisation sont observés au moins deux fois dans le sous-ensemble d'entraînement. Les poses et le nuage source sont fournis par l'auteur et ont été estimés sur le scan complet.

## ModelNet10

Source : Zhirong Wu et al., [3D ShapeNets / Princeton ModelNet](https://modelnet.cs.princeton.edu/download.html), via le [miroir ModelNet10](https://huggingface.co/datasets/naderalfares/ModelNet10). Deux classes, chaises et tables. Découpages d'origine respectés, échantillon déterministe de 250+50 objets par classe. Les maillages restent hors de Git. Le corpus est utilisé pour l'exercice académique. Se référer aux conditions Princeton avant toute redistribution des maillages.

## Modèles

VAE conditionnel PyTorch, latent gaussien de 16 dimensions, surface voxelisée à 16³. L'entraînement minimise une perte de reconstruction binaire pondérée et une pénalité KL. Le décodeur échantillonne des formes par classe. Les formes ne sont pas des CAD utilisables pour la fabrication. Les petits éléments peuvent disparaître avec la voxelisation.

Reconstruction Gaussian Splatting Brush v0.3.0, [outil amont et licence](https://github.com/ArthurBrussee/brush). La reconstruction représente aussi une partie de l'arrière-plan. Les ombres et la variation de teinte du fond peuvent dégrader la cohérence entre vues. Le modèle compact utilise une limite de densification plus basse et des harmoniques sphériques de degré 1 au lieu de 3.

## Relecture Qwen

Qwen analyse une planche de comparaison par l'API locale d'Ollama. Son commentaire est une observation subjective à confronter aux rendus. La qualité chiffrée provient des calculs PSNR et SSIM. Aucun service externe de vision ne reçoit les images.
