# Projet 6 · Génération et reconstruction 3D

**Un portrait du British Museum reconstruit en 3D et des formes de mobilier générées en voxels.**

[Rapport PDF · 7 pages](report/Rapport_Projet6.pdf) · [Vidéo de démonstration](demo/alexander.mp4) · [Notebook Colab exécuté](https://colab.research.google.com/drive/1BDi79vROO19HbeyHB48lW2V9iLVWL5V8) · [Soutenance · 10 minutes](report/Soutenance_10_min.md)

![Vue frontale du portrait d’Alexandre le Grand, affichée dans la visionneuse 3DGS compacte](demo/Alexandre_apercu.png)

*Portrait d’Alexandre le Grand. Capture de la visionneuse interactive avec le modèle compact. Photographies de Daniel Pett, British Museum, CC BY-NC-SA 4.0.*

## Résultats

| Reconstruction d’Alexandre | 3DGS standard | 3DGS compact |
| --- | ---: | ---: |
| Taille du modèle PLY | 9,85 Mo | **2,76 Mo** |
| Nombre de gaussiennes | 41 724 | **30 000** |
| Temps médian d’évaluation | 1,97 s | **1,48 s** |
| PSNR ↑ | 23,69 dB | 22,82 dB |
| SSIM ↑ | 0,916 | 0,907 |

Le modèle compact gagne **72 %** sur la taille du fichier. Les deux modèles ont été évalués sur les **7 mêmes vues réservées**. Le temps est mesuré de bout en bout sur le portable, avec démarrage, chargement, évaluation et export. [Métriques par vue](results/reconstruction_metrics.json) · [Protocole et chronométrages](results/evaluation_speed.json)

<table>
<tr>
<td width="50%" valign="top">
<strong>Reconstruction compacte</strong><br>
<a href="results/reconstruction.png"><img src="results/reconstruction.png" alt="Rendus compacts du portrait vus de face, de profil et de dos" width="100%"></a><br>
Vues réservées du portrait, rendues par le modèle compact.
</td>
<td width="50%" valign="top">
<strong>Génération en voxels</strong><br>
<a href="results/voxels/generation.png"><img src="results/voxels/generation.png" alt="Échantillons de chaises et de tables générés par le VAE conditionnel" width="100%"></a><br>
64 formes générées par un VAE conditionnel, 32 chaises et 32 tables.
</td>
</tr>
</table>

## Validation GPU sur Colab

Les deux variantes 3DGS et le VAE se sont exécutés sur un **NVIDIA Tesla T4**. Le pic échantillonné le plus élevé a été de **1 026 MiB**, sous le plafond de 12 Go. Le tableau de la capture provient de la réexécution complète du notebook corrigé.

<details>
<summary>Voir la capture du run Colab</summary>

![Colab affiche les trois exécutions réussies et leurs pics VRAM](results/colab_notebook_fixed.jpg)

</details>

[Notebook de reproduction](notebooks/06_colab.ipynb) · [Mesures de la validation initiale](results/colab_validation.json)

## Données et méthode

- **Reconstruction.** Les 57 photos publiques et les masques du British Museum permettent d’isoler le portrait. COLMAP a enregistré 53 vues. Brush entraîne les deux variantes sur 46 vues, avec 7 réservées à l’évaluation. [Jeu de données](https://github.com/BritishMuseumDH/alexanderTheGreat) · [Découpage](results/alexander_split.json)
- **Génération.** 600 maillages ModelNet10 de chaises et de tables sont convertis en grilles de voxels de 16³. Le VAE conditionnel utilise 500 objets pour l’entraînement et 100 pour le test. [Métriques du VAE](results/voxels/metrics.json)
- **Relecture visuelle.** Qwen, exécuté localement via Ollama, commente les rendus compacts. Les scores du tableau proviennent de l’évaluation d’image. [Relecture Qwen](results/qwen_review.md)

Le projet utilise les photos publiques du British Museum à la place d’une capture par l’équipe. Les données et poids restent hors du dépôt. [Provenance, licences et limites](docs/donnees_modeles_ethique.md)

## Reproduire le projet

- **Colab** — ouvrir le [notebook de reproduction](notebooks/06_colab.ipynb). Il décrit la préparation de l’archive, l’activation du GPU et la mesure de la VRAM.
- **Visionneuse en local** — générer le fichier HTML à partir du modèle compact, puis l’ouvrir dans Chrome ou Edge. [Instructions de la visionneuse](demo/viewer/README.md)
- **Parcourir les notebooks** — [données](notebooks/01_donnees.ipynb) · [références](notebooks/02_references.ipynb) · [modèles](notebooks/03_modeles.ipynb) · [évaluation](notebooks/04_evaluation.ipynb) · [démo](notebooks/05_demo.ipynb).

<details>
<summary>Commandes pour reproduire les entraînements sous Windows</summary>

Installer les dépendances avec `pip install -r requirements.txt` et télécharger [Brush v0.3.0](https://github.com/ArthurBrussee/brush/releases/tag/v0.3.0). Adapter le chemin du binaire Brush.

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

</details>
