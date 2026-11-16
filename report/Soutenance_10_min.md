# Soutenance · 10 minutes

| Temps | Argument et support |
|---|---|
| 0:00–1:00 | Présenter les deux branches du projet et la question : peut-on générer des formes et reconstruire le portrait d’Alexandre sur une machine de 12 Go ? |
| 1:00–2:15 | Justifier les choix de données. Expliquer les 57 photos, le masquage, les 53 poses enregistrées et la provenance publique. Montrer des rendus compacts. |
| 2:15–4:00 | Expliquer la voxelisation et le VAE conditionnel. Montrer les chaises et les tables générées, puis comparer l'IoU de reconstruction au gabarit. |
| 4:00–5:45 | Expliquer la calibration COLMAP et la représentation 3DGS. Montrer le rendu compact d'une vue réservée. |
| 5:45–7:15 | Comparer poids, PSNR, SSIM et temps d'évaluation. Préciser ce que mesure le chronométrage. |
| 7:15–8:45 | Ouvrir la visionneuse HTML avec le PLY compact et tourner autour du portrait. Utiliser la vidéo locale si la démonstration ne s'ouvre pas. |
| 8:45–10:00 | Exposer la limite de l'initialisation SfM commune, l'effet des ombres et la faible résolution des voxels. Conclure sur le compromis qualité–taille. |

Question probable : pourquoi PSNR et SSIM ne suivent-ils pas la même tendance ? Le PSNR pénalise les écarts pixel à pixel. Le SSIM prend en compte la structure locale. Montrer la planche et la dispersion par vue avant de tirer une conclusion.
