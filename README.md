# Projet 6 · Génération et reconstruction 3D

**Alexandre le Grand en Gaussian Splatting et génération de mobilier en voxels**

[Télécharger la démonstration (MP4, 9 s)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/demonstration.mp4) · [Colab exécuté](https://colab.research.google.com/drive/1BDi79vROO19HbeyHB48lW2V9iLVWL5V8) · [Soutenance](report/Soutenance_10_min.md)

![Aperçu animé du mouvement de caméra autour du modèle 3DGS compact](demo/demonstration.gif)

*Trajectoire de caméra rendue avec le modèle compact. Photographies de Daniel Pett, British Museum, CC BY-NC-SA 4.0. [Capture fixe](demo/Alexandre_apercu.png).*

## Accès rapide

| Objectif | Fichier ou dossier |
| --- | --- |
| Examiner les données | [57 photos originales](data/alexander/originals/) · [57 masques](data/alexander/masks/) · [53 images préparées](data/alexander/prepared/images/) |
| Comprendre la provenance et le découpage | [Guide des données](data/alexander/README.md) · [Manifeste des fichiers](data/alexander/manifest.csv) |
| Démonstration en MP4 | [Télécharger la démonstration (MP4, 9 s)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/demonstration.mp4) |
| Ouvrir la scène 3D | [Télécharger la visionneuse hors ligne (ZIP)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/Alexandre_3D_offline.zip), extraire l’archive, puis ouvrir `Alexandre_3D.html` dans Chrome ou Edge. |
| Télécharger le modèle ou voir les rendus | [Télécharger le modèle compact (PLY)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/export_7000.ply) · [7 rendus d’évaluation](results/alexander_compact/eval_7000/) |
| Relancer sur Colab | [Télécharger les entrées Colab (ZIP)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/projet6_colab_inputs.zip), puis charger cette archive lorsque le [notebook Colab](https://colab.research.google.com/drive/1BDi79vROO19HbeyHB48lW2V9iLVWL5V8) la demande. |

## Sommaire

1. [Sujet et objectifs](#1-sujet-et-objectifs)
2. [Choix du sujet et essais](#2-choix-du-sujet-et-essais)
3. [Reconstruction finale d’Alexandre](#3-reconstruction-finale-dalexandre)
4. [Génération de formes ModelNet10](#4-génération-de-formes-modelnet10)
5. [Validation sur Google Colab](#5-validation-sur-google-colab)
6. [Sources de chaque visuel publié](#6-sources-de-chaque-visuel-publié)
7. [Outils, code et reproduction](#7-outils-code-et-reproduction)

## 1. Sujet et objectifs

Le sujet est le **Projet 6 « Génération et reconstruction 3D »** du document de cours fourni, `Projet_etudiant_IA_generative_visuelle.pdf`, page 9. Le projet comporte deux expériences.

1. Générer des formes 3D simples en voxels ou en nuages de points. Le sujet conseille 500 à 2 000 objets et 2 à 4 catégories, par exemple ModelNet10 ou ShapeNetCore.
2. Reconstruire un objet réel à partir de vues qui se recouvrent, avec Gaussian Splatting. Le sujet conseille 50 à 100 photos d’un objet immobile, sous un éclairage satisfaisant et sur fond simple. Il demande aussi de réduire la taille du modèle et de mesurer la vitesse.

Les consignes générales demandent un dépôt organisé et un suivi hebdomadaire, des résultats chiffrés et visuels, une démonstration interactive, un rapport de 6 à 8 pages, une soutenance de 10 minutes et une exécution sur Colab ou Kaggle dans un budget de 12 Go de VRAM.

**Exception choisie pour le projet.** Amjad a demandé d’utiliser un jeu public à la place des photos prises par l’équipe. Le dépôt documente cette provenance. Une éventuelle validation par l’enseignant reste distincte de cette décision. Le rapport PDF de sept pages a été produit et vérifié, puis retiré de la branche principale à la demande d’Amjad. Le présent dossier est le document de référence dans le dépôt.

## 2. Choix du sujet et essais

| Étape | Travail et observations |
| --- | --- |
| Recherche initiale | CO3D et uCO3D ont été examinés pour les captures multi-vues. La séquence TUM du teddy bear a été envisagée comme test, puis écartée pour le sujet de démonstration. Le corpus CO3Dv2 complet n’a pas été téléchargé. [CO3D](https://github.com/facebookresearch/co3d) · [uCO3D](https://github.com/facebookresearch/uco3d) · [TUM RGB-D](https://webshare.cvg.cit.tum.de/g/rgbd/dataset/) |
| Premier pilote | L’archive Valiant de NVIDIA PPISP contenait 529 photos avec poses et point cloud. Un regroupement des expositions a donné 189 groupes, avec 165 représentants d’entraînement et 24 d’évaluation. Le run local a donné 44,24 → 21,24 Mo et 7,14 → 5,96 s. La carrosserie et les vitres compliquaient la reconstruction, et le nombre de vues dépassait la recommandation du PDF. [NVIDIA PPISP](https://huggingface.co/datasets/nvidia/PhysicalAI-NuRec-PPISP) |
| Deuxième pilote | Un scan OpsiClear d’une roche a fourni 90 vues sur fond clair, avec 78 d’entraînement et 12 d’évaluation. Résultats locaux : 2,84 → 1,10 Mo et 1,80 → 1,74 s. Les temps individuels se recouvraient. La caméra par défaut de Brush cadrait mal la roche, qui apparaissait comme un point. Un visualiseur cadré sur le sujet a été prototypé. [OpsiClear NGS](https://huggingface.co/datasets/OpsiClear/NGS) |
| Choix final | Le portrait antique en marbre d’Alexandre le Grand a été choisi pour sa forme reconnaissable, ses détails et la disponibilité de photos et de masques. Le chapiteau du British Museum et le pot décoratif ont aussi été considérés. [Alexandre](https://github.com/BritishMuseumDH/alexanderTheGreat) · [Chapiteau](https://github.com/BritishMuseumDH/architecturalElement) · [Pot](https://github.com/natowi/dataset_flowerpot) |

Les chiffres des pilotes décrivent des scènes et des protocoles différents. Les résultats finaux suivants portent sur Alexandre et ModelNet10.

## 3. Reconstruction finale d’Alexandre

### Données et préparation

- **Source.** Les 57 JPEG et les 57 masques proviennent de Daniel Pett, British Museum. Le dépôt source a été fixé à la révision `76cf74fef0cd62a8e92a34df7926d3faa47d790f`, sous **CC BY-NC-SA 4.0**. [Source versionnée](https://github.com/BritishMuseumDH/alexanderTheGreat/tree/76cf74fef0cd62a8e92a34df7926d3faa47d790f) · [Licence](data/alexander/LICENSE.md)
- **Inspection.** Les vues couvrent la face, les profils, l’arrière et le dessus. Certaines photos originales montrent des visiteurs et le décor du musée. Les masques publiés isolent le buste et permettent de remplacer le fond par un gris uniforme.
- **Calibration.** Les photos et masques ont été réorientés ensemble. Une calibration locale pyCOLMAP sur les vues masquées a enregistré **53 vues sur 57**, avec **24 109 points SfM** et **0,43 pixel** d’erreur moyenne de reprojection au format de calibration. Quatre photos n’ont pas été enregistrées. Un essai auxiliaire de renforcement du contraste a été exploré, puis les résultats finaux ont utilisé la calibration de base.
- **Préparation.** Correction de la distorsion, export à **800 px maximum**, conversion des poses en matrices caméra-vers-monde et extraction de **20 000 points initiaux**, chacun avec au moins deux observations d’entraînement et une erreur de reprojection inférieure à 2 pixels.
- **Partition.** **46 vues d’entraînement et 7 vues d’évaluation**. Le SfM a utilisé l’ensemble des vues enregistrées. L’évaluation mesure la synthèse de vues connues et réservées au niveau de l’entraînement 3DGS.
- **Fichiers.** [Guide des données](data/alexander/README.md) · [Manifeste et SHA-256](data/alexander/manifest.csv) · [Photos originales](data/alexander/originals/) · [Masques](data/alexander/masks/) · [Images préparées](data/alexander/prepared/images/) · [Détail du découpage](data/alexander/prepared/split.json) · [Poses train](data/alexander/prepared/transforms_train.json) · [Poses test](data/alexander/prepared/transforms_test.json) · [Télécharger le nuage initial (PLY)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/init.ply).

### Entraînement et résultats du portable

Les deux variantes ont été entraînées avec Brush v0.3.0 sous Windows, sur une **RTX 5070 Ti Laptop GPU**, pendant **7 000 itérations**, avec la même graine 42, les mêmes images et le même nuage initial. Le modèle compact utilise des harmoniques sphériques de degré 1 et un plafond de 30 000 gaussiennes. Le standard utilise le degré 3 et un plafond de 350 000. Un essai compact à 18 000 a été écarté, car ce réglage était inférieur aux 20 000 points initiaux et le fichier obtenu dépassait le plafond demandé.

| Sur 7 vues réservées | Standard | Compact |
| --- | ---: | ---: |
| Gaussiennes | 41 724 | 30 000 |
| Taille PLY | 9 848 414 octets | 2 760 651 octets |
| PSNR moyen | 23,69 dB | 22,82 dB |
| SSIM moyen | 0,916 | 0,907 |
| Temps médian d’évaluation | 1,97 s | 1,48 s |

Le fichier compact est **71,97 % plus petit**. Le test de vitesse comprend le démarrage, le chargement, un pas à taux négligeable, l’évaluation et l’export. Trois essais sont mesurés après un essai de chauffe par modèle. Les chiffres représentent ce protocole sur ce portable. Le modèle compact conserve le visage, les profils et les cheveux sculptés avec une légère baisse des scores. Les vues arrière plus sombres limitent la fidélité des détails, et le fond gris contribue aux scores sur image entière. [Métriques par vue](results/reconstruction_metrics.json) · [Temps bruts et protocole](results/evaluation_speed.json) · [Configuration](configs/experiment.json) · [Télécharger le modèle compact (PLY)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/export_7000.ply)

### Démonstration

La visionneuse locale ouvre le modèle compact sur une vue frontale cadrée, avec rotation, zoom et quatre angles calibrés. Elle a été vérifiée dans Chrome. Le **MP4 de 9 secondes** est un mouvement de caméra autour du modèle entraîné. La caméra virtuelle a rendu **60 nouvelles images**, ensuite encodées avec FFmpeg. Les entrées d’entraînement sont les JPEG du musée. La vidéo est une sortie du projet.

[Télécharger la démonstration (MP4, 9 s)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/demonstration.mp4) · [Télécharger la visionneuse hors ligne (ZIP)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/Alexandre_3D_offline.zip) · [Construction de la visionneuse](demo/viewer/README.md) · [Rendus compacts](results/alexander_compact/eval_7000/)

## 4. Génération de formes ModelNet10

Le jeu comporte **600 maillages** de deux catégories, chaises et tables, avec **250 objets d’entraînement et 50 objets de test par catégorie**. Les fichiers OFF sont récupérés par un script déterministe. Pour chaque objet, 12 000 points sont échantillonnés sur sa surface, puis convertis en une grille de surface **16 × 16 × 16**. Un VAE conditionnel complet est entraîné en **75 époques**. Il a produit **64 formes**, réparties en 32 chaises et 32 tables. L’IoU mesure le recouvrement des voxels de surface occupés.

| Catégorie | Gabarit de référence, IoU test | VAE local, IoU test | VAE Colab, IoU test |
| --- | ---: | ---: | ---: |
| Chaise | 0,313 | 0,536 | 0,543 |
| Table | 0,332 | 0,661 | 0,674 |

Le VAE améliore l’IoU sur les objets de test par rapport au gabarit de classe. La grille grossière restitue la structure globale et perd une partie des détails fins. Les maillages sont récupérés depuis le miroir indiqué par le script. [Princeton ModelNet](https://modelnet.cs.princeton.edu/download.html) · [Miroir ModelNet10](https://huggingface.co/datasets/naderalfares/ModelNet10) · [Script de téléchargement](data/download_modelnet.py) · [Entraînement](src/train_voxels.py) · [Métriques locales et identifiants](results/voxels/metrics.json)

## 5. Validation sur Google Colab

Les trois entraînements ont été exécutés sur un **NVIDIA Tesla T4**. Le premier essai du chargeur Vulkan GLX a échoué, et une piste CUDA gsplat a rencontré une incompatibilité de compilation. Brush a ensuite fonctionné avec le **pilote NVIDIA EGL Vulkan** correspondant au runtime. Les anciennes cellules de diagnostic et la dépendance à l’historique de commandes ont été retirées. Un second **Run all** a exécuté les cinq cellules du notebook corrigé sans traceback.

| Exécution | Premier pic VRAM | Pic du rerun propre | Durée du rerun propre |
| --- | ---: | ---: | ---: |
| 3DGS compact | 1 017 MiB | 978 MiB | 109,7 s |
| 3DGS standard | 1 026 MiB | 1 026 MiB | 117,1 s |
| VAE voxel | 386 MiB | 386 MiB | 39,9 s |

La VRAM totale utilisée est échantillonnée toutes les **200 ms**. Le premier run Colab a donné **25,57 dB / 0,933 SSIM** pour le standard et **22,78 dB / 0,909 SSIM** pour le compact sur les mêmes sept vues. Le PLY compact était **71,77 % plus petit** lors du premier run et **71,87 %** lors du rerun propre. Le pic observé reste inférieur à 12 Go.

[Notebook exécuté](https://colab.research.google.com/drive/1BDi79vROO19HbeyHB48lW2V9iLVWL5V8) · [Notebook de reproduction](notebooks/06_colab.ipynb) · [Télécharger les entrées Colab (ZIP)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/projet6_colab_inputs.zip) · [Mesures du premier run](results/colab_validation.json) · [Issue de validation sur GitHub](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/issues/1)

### Galerie et preuve d’exécution

| Rendus 3DGS compacts | Formes produites par le VAE |
| --- | --- |
| ![Vues réservées rendues par le modèle compact](results/reconstruction.png) | ![Exemples de chaises et de tables générées](results/voxels/generation.png) |

<details>
<summary>Capture de la validation complète sur Colab</summary>

![Résultats des trois entraînements sur le T4](results/colab_notebook_fixed.jpg)

</details>

## 6. Sources de chaque visuel publié

La collection de **photos d’entrée et ses masques** est créditée en une seule entrée en section 3. Le [manifeste](data/alexander/manifest.csv) permet d’identifier chaque fichier et son rôle.

| Visuel | Provenance |
| --- | --- |
| [Capture de la visionneuse, vue frontale](demo/Alexandre_apercu.png) | Capture du visualiseur du projet, calculée avec le PLY compact entraîné sur les photos de Daniel Pett. |
| [Planche des vues réservées](results/reconstruction.png) | Rendus du modèle 3DGS compact du projet, exportés avec Brush, puis mis en planche par [le script d’évaluation](src/evaluate_splats.py). |
| [DSC05087](results/alexander_compact/eval_7000/DSC05087.png), [DSC05093](results/alexander_compact/eval_7000/DSC05093.png), [DSC05100](results/alexander_compact/eval_7000/DSC05100.png), [DSC05107](results/alexander_compact/eval_7000/DSC05107.png), [DSC05116](results/alexander_compact/eval_7000/DSC05116.png), [DSC05124](results/alexander_compact/eval_7000/DSC05124.png), [DSC05132](results/alexander_compact/eval_7000/DSC05132.png) | Les sept rendus individuels Brush, issus du PLY compact et des poses réservées correspondantes. Les noms des JPEG d’origine identifient les caméras. |
| [Galerie de mobilier](results/voxels/generation.png) | Visualisation des échantillons de sortie du VAE de ce projet, entraîné sur les chaises et tables ModelNet10. |
| [Capture Colab initiale](results/colab_validation.jpg) | Capture du notebook de ce projet après les trois premiers runs mesurés. |
| [Capture Colab corrigée](results/colab_notebook_fixed.jpg) | Capture du résultat de **Run all** après remplacement des cellules de diagnostic. |
| [Télécharger la démonstration (MP4, 9 s)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/demonstration.mp4) | 60 frames nouvelles rendues par la visionneuse avec le PLY compact. Encodage FFmpeg. Photos sources British Museum, CC BY-NC-SA 4.0. |
| [Aperçu animé dans le README](demo/demonstration.gif) | GIF encodé à partir du MP4 de démonstration. Il montre le même mouvement de caméra autour du modèle compact. |
| [Télécharger la séquence des vues réservées (MP4)](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/releases/download/v1.0.0/alexander.mp4) | Montage des rendus fixes du PLY compact sur les sept vues réservées par [le script vidéo](demo/create_video.py). |

## 7. Outils, code et reproduction

- **Reconstruction.** [COLMAP](https://colmap.github.io/) · [Gaussian Splatting, Kerbl et al.](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) · [Brush 0.3.0](https://github.com/ArthurBrussee/brush/releases/tag/v0.3.0) · [Calibration](src/calibrate_alexander.py) · [Préparation](src/prepare_alexander.py) · [Entraînement](src/train_splats.py) · [Évaluation](src/evaluate_splats.py) · [Mesure du temps](src/benchmark_splats.py).
- **Génération.** [Dépendances Python](requirements.txt) · [PyTorch](https://pytorch.org/) · [Script du VAE](src/train_voxels.py) · [Sorties générées](results/voxels/).
- **Visionneuse et encodage.** [GaussianSplats3D](https://github.com/mkkellogg/GaussianSplats3D) · [Three.js](https://threejs.org/) · [FFmpeg](https://ffmpeg.org/) · [Code et guide](demo/viewer/README.md).
- **Relecture qualitative.** [Qwen 3.5 via Ollama](https://ollama.com/library/qwen3.5) a été exécuté localement sur la planche de rendus compacts. Son commentaire est un avis visuel. [Script](demo/qwen_review.py) · [Relecture obtenue](results/qwen_review.md).
- **Relancer étape par étape.** [Données](notebooks/01_donnees.ipynb) · [Références](notebooks/02_references.ipynb) · [Modèles](notebooks/03_modeles.ipynb) · [Évaluation](notebooks/04_evaluation.ipynb) · [Démo](notebooks/05_demo.ipynb) · [Colab](notebooks/06_colab.ipynb).
- **Suivi.** [Provenance, licences et limites](docs/donnees_modeles_ethique.md) · [Issue de provenance](https://github.com/AmjadAAYD/projet6-generation-reconstruction-3d/issues/2) · [Soutenance](report/Soutenance_10_min.md). L’historique Git documente les livraisons. Une cadence hebdomadaire et la soutenance en personne ne peuvent être attestées que lorsqu’elles ont eu lieu.

<details>
<summary>Commandes pour reproduire les entraînements sous Windows</summary>

Installer les dépendances avec `pip install -r requirements.txt` et télécharger [Brush v0.3.0](https://github.com/ArthurBrussee/brush/releases/tag/v0.3.0). Adapter le chemin du binaire Brush. Les trois premières commandes recalculent la préparation à partir de la source. Pour utiliser les données prêtes fournies dans le dépôt, commencer à la commande d’entraînement. Les commandes suivantes utilisent ces données fournies.

```powershell
python data/download_alexander.py ../data/alexander
python src/calibrate_alexander.py ../data/alexander ../data/alexander_colmap
python src/prepare_alexander.py ../data/alexander_colmap ../alexander_prepare
python src/train_splats.py chemin/brush_app.exe data/alexander/prepared compact
python src/evaluate_splats.py data/alexander/prepared results
python data/download_modelnet.py ../data/modelnet
python src/train_voxels.py ../data/modelnet results/voxels
python demo/create_video.py data/alexander/prepared results demo/alexander.mp4
python demo/qwen_review.py results/reconstruction.png results/qwen_review.md
```

</details>
