# Projet 6 · Génération et reconstruction 3D

Le projet compare un VAE conditionnel pour générer des formes en voxels et deux variantes de Gaussian Splatting pour reconstruire la voiture Valiant. Qwen sert à la relecture qualitative des rendus via Ollama en local.

## Relancer

Installer les dépendances avec `pip install -r requirements.txt`. Télécharger [Brush v0.3.0](https://github.com/ArthurBrussee/brush/releases/tag/v0.3.0). Dans les commandes, adapter le chemin du binaire Brush au système.

```powershell
python data/download_valiant.py ../data --archive chemin/valiant_colmap.zip
python src/prepare_valiant.py ../data/valiant ../valiant_prepare
python src/train_splats.py chemin/brush_app.exe ../valiant_prepare compact
python src/evaluate_splats.py ../valiant_prepare results
python data/download_modelnet.py ../data/modelnet
python src/train_voxels.py ../data/modelnet results/voxels
python demo/create_video.py ../valiant_prepare results demo/valiant.mp4
python demo/qwen_review.py results/reconstruction.png results/qwen_review.md
```

Lancer `brush_app.exe --with-viewer results/valiant_compact/export_7000.ply` pour explorer librement la scène. La planche et la vidéo montrent uniquement des rendus du modèle compact sur des vues réservées. Le script Qwen utilise l'API locale d'Ollama et le modèle `qwen3.5:9b`.

## Données et résultats

Les chiffres de référence standard sont conservés dans les résultats JSON. Le dépôt présente les rendus et la démonstration du modèle compact.

- **Valiant.** 529 JPEGs, 189 groupes de prise de vue, 165 représentants pour l'entraînement et 24 pour l'évaluation. Les deux variantes utilisent les mêmes images, le même nombre d'itérations et la même résolution maximale de 800 px.
- **ModelNet10.** 600 maillages de chaises et de tables, dont 500 d'entraînement et 100 réservés, convertis en voxels de surface 16³. Le VAE génère 32 exemples par catégorie.
- [Mesures de reconstruction](results/reconstruction_metrics.json), [chronométrage](results/evaluation_speed.json), [mesures de génération](results/voxels/metrics.json) et [rapport](report/Rapport_Projet6.pdf).

Les photos et les poids restent hors de Git. Les sorties d'apprentissage sont disponibles dans le dossier local. La reconstruction a été exécutée sous Windows sur une RTX 5070 Ti Laptop. Le notebook 03 documente le parcours Colab/Kaggle. Le moteur nécessite un GPU visible par Vulkan sur Linux.

L'énoncé demande une capture propre à l'équipe. Cette version utilise la séquence publique Valiant, conformément au choix du projet. L'acceptation de cette substitution relève de l'enseignant.
