# Projet 6 · Génération et reconstruction 3D

Le projet compare un VAE conditionnel pour générer des formes en voxels et deux variantes de Gaussian Splatting pour reconstruire le portrait antique en marbre d’Alexandre le Grand. Qwen sert à la relecture qualitative des rendus via Ollama en local.

## Relancer

Installer les dépendances avec `pip install -r requirements.txt`. Télécharger [Brush v0.3.0](https://github.com/ArthurBrussee/brush/releases/tag/v0.3.0). Dans les commandes, adapter le chemin du binaire Brush au système.

```powershell
python data/download_alexander.py ../data/alexander
python src/calibrate_alexander.py ../data/alexander ../data/alexander_colmap
python src/prepare_alexander.py ../data/alexander_colmap ../alexander_prepare
python src/train_splats.py chemin/brush_app.exe ../alexander_prepare compact
python src/evaluate_splats.py ../alexander_prepare results
python data/download_modelnet.py ../data/modelnet
python src/train_voxels.py ../data/modelnet results/voxels
python demo/create_video.py ../alexander_prepare results demo/alexander.mp4
python demo/qwen_review.py results/reconstruction.png results/qwen_review.md
```

Ouvrir la visionneuse HTML locale `demo/Alexandre_3D.html` dans Chrome ou Edge pour explorer la scène. La procédure de génération figure dans `demo/viewer/README.md`. La planche et la vidéo montrent uniquement des rendus du modèle compact sur des vues réservées. Le script Qwen utilise l'API locale d'Ollama et le modèle `qwen3.5:9b`.

## Données et résultats

Les chiffres de référence standard sont conservés dans les résultats JSON. Le dépôt présente les rendus et la démonstration du modèle compact.

- **Alexandre le Grand.** 57 photos publiques du British Museum sous CC BY-NC-SA 4.0. Après masquage du musée et étalonnage COLMAP, 53 vues ont été enregistrées, dont 46 d'entraînement et 7 réservées à l'évaluation. Les deux variantes utilisent les mêmes images, le même nombre d'itérations et la même résolution maximale de 800 px.
- **ModelNet10.** 600 maillages de chaises et de tables, dont 500 d'entraînement et 100 réservés, convertis en voxels de surface 16³. Le VAE génère 32 exemples par catégorie.
- [Mesures de reconstruction](results/reconstruction_metrics.json), [chronométrage](results/evaluation_speed.json), [mesures de génération](results/voxels/metrics.json) et [rapport](report/Rapport_Projet6.pdf).

Les photos et les poids restent hors de Git. Les sorties d'apprentissage sont disponibles dans le dossier local. La reconstruction a été exécutée sous Windows sur une RTX 5070 Ti Laptop. La validation Colab a reproduit les deux modèles 3DGS et le VAE sur un NVIDIA Tesla T4. Le maximum observé était de **1 026 MiB** avec un échantillonnage toutes les 200 ms. Le notebook configure le pilote NVIDIA EGL Vulkan du runtime et utilise le même découpage que la reconstruction locale.

[Notebook Colab exécuté](https://colab.research.google.com/drive/1BDi79vROO19HbeyHB48lW2V9iLVWL5V8) · [Notebook de reproduction](notebooks/06_colab.ipynb) · [Mesures Colab](results/colab_validation.json).

L'énoncé demande une capture propre à l'équipe. Cette version utilise le jeu public du British Museum et ses masques, conformément au choix du projet. L'acceptation de cette substitution relève de l'enseignant.
