# Données, modèle et éthique

## Portrait d’Alexandre le Grand

Photos et masques de Daniel Pett, British Museum, droits Trustees of the British Museum. Source : [BritishMuseumDH/alexanderTheGreat](https://github.com/BritishMuseumDH/alexanderTheGreat), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Les rendus dérivés du portrait sont distribués sous cette même licence. Les photos, les masques et les entrées préparées sont documentés dans le [guide des données](../data/alexander/README.md). Le modèle de référence du musée reste disponible dans le dépôt du British Museum.

Les 57 images sont des photos réelles. Les masques officiels excluent les visiteurs, les autres œuvres et le décor de la galerie. Les masques sont mis dans la même orientation que les photos. Le fond gris uniforme est ajouté avant l'étalonnage COLMAP. Un seul modèle a enregistré 53 photos, dont 46 d'entraînement et 7 réservées. Les quatre vues non enregistrées sont exclues des expériences. Le SfM utilise toutes les vues enregistrées. L'initialisation de 3DGS retient des points ayant au moins deux observations dans les vues d'entraînement. Les scores mesurent donc le rendu de vues réservées dont les poses sont connues.

## ModelNet10

Source : Zhirong Wu et al., [3D ShapeNets / Princeton ModelNet](https://modelnet.cs.princeton.edu/download.html), via le [miroir ModelNet10](https://huggingface.co/datasets/naderalfares/ModelNet10). Deux classes, chaises et tables. Découpages d'origine respectés, échantillon déterministe de 250+50 objets par classe. Les maillages restent hors de Git. Le corpus est utilisé pour l'exercice académique. Se référer aux conditions Princeton avant toute redistribution des maillages.

## Modèles

VAE conditionnel PyTorch, latent gaussien de 16 dimensions, surface voxelisée à 16³. L'entraînement minimise une perte de reconstruction binaire pondérée et une pénalité KL. Le décodeur échantillonne des formes par classe. Les formes ne sont pas des CAD utilisables pour la fabrication. Les petits éléments peuvent disparaître avec la voxelisation.

Reconstruction Gaussian Splatting Brush v0.3.0, [outil amont et licence](https://github.com/ArthurBrussee/brush). La reconstruction représente aussi une partie de l'arrière-plan. La face arrière est nettement plus sombre sur plusieurs captures. La couleur et la texture sont évaluées par rapport au jeu de photographies masquées. Le modèle compact utilise une limite de densification plus basse et des harmoniques sphériques de degré 1 au lieu de 3.

## Relecture Qwen

Qwen analyse une planche de comparaison par l'API locale d'Ollama. Son commentaire est une observation subjective à confronter aux rendus. La qualité chiffrée provient des calculs PSNR et SSIM. Aucun service externe de vision ne reçoit les images.
