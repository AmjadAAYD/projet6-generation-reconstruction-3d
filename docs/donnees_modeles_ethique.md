# Données, modèle et éthique

## Valiant

Source : NVIDIA Corporation, [PhysicalAI NuRec PPISP](https://huggingface.co/datasets/nvidia/PhysicalAI-NuRec-PPISP), 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). La voiture est l'objet central d'une scène extérieure. Les illustrations dérivées créditent NVIDIA. Les JPEGs ne sont pas copiés dans Git. La préparation groupe les clichés voisins d'une même caméra selon leur horodatage EXIF (6 s) et leur centre optique (0,06 unité COLMAP). Le représentant est choisi selon la durée d'exposition parmi les JPEGs du groupe. Le manifeste conserve la composition des groupes. Les poses et la géométrie source proviennent du calcul SfM NVIDIA sur la séquence complète. Les points d'initialisation ont au moins trois observations dans l'ensemble d'entraînement, mais la mesure reste une évaluation de vues avec poses connues et SfM partagé.

## ModelNet10

Source : Zhirong Wu et al., [3D ShapeNets / Princeton ModelNet](https://modelnet.cs.princeton.edu/download.html), via le [miroir ModelNet10](https://huggingface.co/datasets/naderalfares/ModelNet10). Deux classes, chaises et tables. Découpages d'origine respectés, échantillon déterministe de 250+50 objets par classe. Les maillages restent hors de Git. Le corpus est utilisé pour l'exercice académique. Se référer aux conditions Princeton avant toute redistribution des maillages.

## Modèles

VAE conditionnel PyTorch, latent gaussien de 16 dimensions, surface voxelisée à 16³. L'entraînement minimise une perte de reconstruction binaire pondérée et une pénalité KL. Le décodeur échantillonne des formes par classe. Les formes ne sont pas des CAD utilisables pour la fabrication. Les petits éléments peuvent disparaître avec la voxelisation.

Reconstruction Gaussian Splatting Brush v0.3.0, [outil amont et licence](https://github.com/ArthurBrussee/brush). La reconstruction représente aussi une partie de l'arrière-plan. Les reflets de la carrosserie, le verre et la variation d'exposition peuvent dégrader la cohérence entre vues. Le modèle compact utilise une limite de densification plus basse.

## Relecture Qwen

Qwen analyse une planche de comparaison par l'API locale d'Ollama. Son commentaire est une observation subjective à confronter aux rendus. La qualité chiffrée provient des calculs PSNR et SSIM. Aucun service externe de vision ne reçoit les images.
