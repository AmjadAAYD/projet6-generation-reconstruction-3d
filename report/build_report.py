"""Build the French seven-page report from the recorded experimental results."""
import json
from pathlib import Path

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image as Figure, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
NAVY = colors.HexColor("#122638")
TEAL = colors.HexColor("#0d766e")
LIGHT = colors.HexColor("#ecf4f5")
styles = getSampleStyleSheet()
for key in ("Title", "Heading1", "Heading2", "BodyText"):
    styles[key].textColor = NAVY
styles["BodyText"].fontSize = 11
styles["BodyText"].leading = 16
styles["BodyText"].spaceAfter = 9
styles["Heading2"].textColor = TEAL
styles["Heading2"].spaceBefore = 12


def load(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8-sig"))


def title(text):
    return Paragraph(text, styles["Heading1"])


def section(text):
    return Paragraph(text, styles["Heading2"])


def p(text):
    return Paragraph(text, styles["BodyText"])


def figure(path, width):
    with Image.open(path) as image:
        ratio = image.height / image.width
    return Figure(str(path), width=width, height=width * ratio)


def table(rows, widths):
    obj = Table(rows, colWidths=widths, hAlign="LEFT")
    obj.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT, colors.white]),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    return obj


def footer(canvas, document):
    canvas.setFillColor(TEAL)
    canvas.rect(19 * mm, 281 * mm, 172 * mm, 1.2 * mm, fill=1, stroke=0)
    canvas.setFillColor(NAVY)
    canvas.setFont("Helvetica", 9)
    canvas.drawString(19 * mm, 14 * mm, "Projet 6  /  IA générative visuelle")
    canvas.drawRightString(191 * mm, 14 * mm, f"{document.page} / 7")


def main():
    recon = load("reconstruction_metrics.json")["summary"]
    vox = load("voxels/metrics.json")
    speed = load("evaluation_speed.json")["median_seconds"]
    colab = load("colab_validation.json")
    standard, compact = recon["full"], recon["compact"]
    stats = vox["statistics"]
    saved = recon["reduction_bytes_pct"]
    quicker = 100 * (1 - speed["compact"] / speed["full"])
    timed_change = (f"{quicker:.1f} % plus rapide" if quicker >= 0
                    else f"{-quicker:.1f} % plus lent")
    french = {"chair": "Chaises", "table": "Tables"}
    campus = SimpleDocTemplate(str(ROOT / "report/Rapport_Projet6.pdf"), pagesize=A4,
                               leftMargin=19 * mm, rightMargin=19 * mm,
                               topMargin=24 * mm, bottomMargin=23 * mm,
                               title="Projet 6 - Génération et reconstruction 3D", author="Amjad AAYD")
    story = [
        Spacer(1, 12 * mm), Paragraph("Génération et<br/>reconstruction 3D", styles["Title"]),
        Spacer(1, 7 * mm), p("<b>Projet 6 · IA générative visuelle</b><br/>Amjad AAYD · Novembre 2026"),
        Spacer(1, 9 * mm),
        section("Résumé"),
        p("Une première expérience apprend à générer des chaises et des tables sous forme de voxels. Une deuxième reconstruit le portrait d’Alexandre le Grand à partir de photographies multi-vues, puis limite les gaussiennes et simplifie leur apparence pour alléger le modèle."),
        table([["Expérience", "Résultat principal"],
               ["Génération", "64 échantillons : 32 chaises et 32 tables"],
               ["Reconstruction", f"{standard['views']} vues réservées et {saved:.1f} % de stockage économisé"],
               ["Évaluation chronométrée", f"Lot compact {timed_change}"]],
              [69 * mm, 101 * mm]),
        Spacer(1, 8 * mm),
        p("La reconstruction a été exécutée sur le GPU du portable sous Windows. Une démonstration interactive permet de parcourir la scène et une vidéo montre le modèle compact sur des vues réservées."),
        PageBreak(),
        title("1. Données et protocole"),
        section("Reconstruction d'le portrait d’Alexandre le Grand"),
        p("Le British Museum a publié 57 photos du portrait antique en marbre d’Alexandre le Grand. Les prises de vue couvrent la face, les profils, l’arrière et le dessus. Les masques du musée ont isolé le portrait et exclu les visiteurs et le décor."),
        p("COLMAP a enregistré 53 des 57 images avec une erreur moyenne de 0,43 pixel à la résolution d’étalonnage. Quatre photos sont exclues. Sept vues réparties sur la séquence sont réservées. Les images d’apprentissage sont corrigées de la distorsion et ramenées à 800 px."),
        table([["Entrée", "Apprentissage", "Évaluation"],
               ["57 photos, 53 enregistrées", "46 photos", "7 photos"]],
              [66 * mm, 53 * mm, 51 * mm]),
        p("Les 20 000 points initiaux ont au moins deux observations dans les vues d'apprentissage et une erreur de reprojection inférieure à deux pixels. Le SfM a été calculé sur l’ensemble des vues enregistrées. L'évaluation porte sur des vues réservées à poses connues."),
        section("Génération de mobilier"),
        p("ModelNet10 fournit les maillages OFF. Les chaises et les tables comptent chacune 250 objets d'entraînement et 50 objets de test choisis dans les découpages d'origine. Le manifeste et les identifiants sont enregistrés avec les résultats."),
        p("Le projet utilise une scène publique existante à la demande de l'étudiant. Cette provenance remplace la prise de vue propre à l'équipe demandée dans l'énoncé."),
        PageBreak(),
        title("2. Génération de formes en voxels"),
        p("Pour chaque maillage, 12 000 points sont échantillonnés sur la surface. Après centrage et mise à l'échelle isotrope, leurs positions définissent une grille d'occupation 16 × 16 × 16. Ce procédé conserve les grandes structures et perd une partie des détails fins, par exemple les barreaux et les pieds très minces."),
        p("Le VAE concatène le code de classe avec l'entrée et avec le vecteur latent. L'encodeur estime la moyenne et la variance d'un espace gaussien à 16 dimensions. Le décodeur produit une probabilité d'occupation par voxel. La perte combine une entropie croisée pondérée et une pénalité KL. L'entraînement utilise AdamW, 75 époques et des lots de 32."),
        figure(RESULTS / "voxels/generation.png", 168 * mm),
        p("Échantillons issus directement du décodeur. Le seuil d'occupation est fixé à 0,5."),
        table([["Classe", "IoU VAE", "IoU gabarit", "IoU entre générations"],
               *[[french[k], f"{v['heldout_vae_iou']:.3f}", f"{v['heldout_template_iou']:.3f}",
                  f"{v['generated_mean_pairwise_iou']:.3f}"] for k, v in stats.items()]],
              [43 * mm, 39 * mm, 39 * mm, 49 * mm]),
        p("L'IoU VAE et celle du gabarit sont mesurées sur les maillages réservés. Le gabarit représente les voxels fréquents de chaque classe. L'IoU entre générations décrit la diversité de l'occupation et doit être lue avec la planche visuelle."),
        PageBreak(),
        title("3. Reconstruction par Gaussian Splatting"),
        p("Les poses COLMAP sont converties en transformations caméra-vers-monde pour Brush v0.3.0. À partir du nuage épars, l'optimisation ajuste la position, l'échelle, la rotation, l'opacité et l'apparence de chaque gaussienne. Les projections sont compositées dans le plan image et la densification ajoute des primitives dans les régions où le modèle en a besoin."),
        p("Les deux entraînements partent du même nuage et utilisent 7 000 pas, une résolution maximale de 800 px, une graine de 42 et la même réserve de 7 vues. La variante compacte limite la densification à 30 000 gaussiennes et utilise des harmoniques sphériques de degré 1. La référence utilise un plafond de 350 000 et le degré 3."),
        figure(RESULTS / "reconstruction.png", 168 * mm),
        p("Vues réservées rendues avec le modèle compact. Données source : Daniel Pett, British Museum (CC BY-NC-SA 4.0)."),
        PageBreak(),
        title("4. Compression et chronométrage"),
        p("La taille est celle du PLY exporté. Le PSNR et le SSIM sont calculés en RGB contre les photographies réservées, mises à la résolution des rendus. Chaque statistique agrège les mêmes 7 vues pour les deux variantes."),
        table([["Mesure", "Standard", "Compact"],
               ["Gaussiennes", str(standard["gaussians"]), str(compact["gaussians"])],
               ["Taille PLY (Mo décimaux)", f"{standard['bytes']/1e6:.2f}", f"{compact['bytes']/1e6:.2f}"],
               ["PSNR (dB)", f"{standard['psnr']:.2f}", f"{compact['psnr']:.2f}"],
               ["SSIM", f"{standard['ssim']:.3f}", f"{compact['ssim']:.3f}"],
               ["Temps médian du lot (s)", f"{speed['full']:.2f}", f"{speed['compact']:.2f}"]],
              [79 * mm, 45 * mm, 46 * mm]),
        section("Protocole de vitesse"),
        p("Trois répétitions mesurées après une exécution de chauffe par modèle. Chaque répétition inclut le lancement de Brush, le chargement du PLY, un pas à taux d'apprentissage négligeable, l'évaluation des 7 vues et l'export PLY. L'ordre des modèles alterne. Le chronométrage mesure le temps de bout en bout du lot."),
        section("Interprétation"),
        p(f"La variante compacte réduit le poids de {saved:.1f} %. Le lot compact est {timed_change} selon le temps médian. Le chronométrage ne comprend que trois essais mesurés par modèle. L’écart observé reste propre à cette machine et à ce protocole. Le PSNR et le SSIM mesurent le compromis sur les vues réservées. La planche permet d'examiner le contour du portrait, la texture et les ombres. Le résultat est spécifique à la scène, au matériel et aux deux configurations mesurées."),
        PageBreak(),
        title("5. Démonstration et reproductibilité"),
        section("Démonstration locale"),
        p("La visionneuse HTML locale ouvre le PLY compact sur une vue frontale cadrée. Le jury peut tourner autour du portrait, zoomer sur le visage et sélectionner un angle calibré. La vidéo MP4 montre le modèle compact sur une suite de vues réservées."),
        section("Qwen local"),
        p("Le script Ollama envoie une planche des résultats au modèle Qwen installé sur le portable. Son commentaire sert à orienter l'inspection des rendus. Les mesures chiffrées sont calculées séparément par le script d'évaluation avec les photographies correspondantes."),
        section("Organisation du dépôt"),
        p("Le README décrit l'installation et l'exécution. Les notebooks 01 à 05 couvrent les données, les références, les modèles, l'évaluation et la démonstration. Le dépôt contient les photos du portrait, les masques, le découpage, le modèle compact, la visionneuse et la vidéo. Le script de génération télécharge séparément les maillages ModelNet10."),
        section("Budget de calcul"),
        p("Les mesures des sections précédentes proviennent du portable. La validation Colab a reproduit les deux entraînements 3DGS et le VAE sur un NVIDIA Tesla T4. La mémoire totale utilisée sur le GPU a été échantillonnée toutes les 200 ms."),
        table([["Expérience Colab", "Pic VRAM (MiB)", "Durée (s)"],
               *[[label, str(colab["vram"][key]["peak_mib"]),
                  f"{colab['vram'][key]['seconds']:.1f}"]
                 for key, label in (("compact", "3DGS compact"), ("full", "3DGS standard"),
                                    ("voxels", "VAE en voxels"))]], [70 * mm, 50 * mm, 50 * mm]),
        p("Le pic mesuré sur les trois exécutions respecte le budget de 12 Go. Le notebook 06 documente la reproduction. Les métriques Colab sont fournies séparément des résultats du portable."),
        PageBreak(),
        title("6. Limites, conclusion et références"),
        section("Limites"),
        p("Le protocole suppose des poses connues. Une évaluation de bout en bout demanderait une reconstruction SfM à partir des seules vues d'entraînement puis la localisation distincte des caméras réservées. Les vues arrière plus sombres limitent la fidélité des détails. Le fond gris uniforme peut améliorer artificiellement les scores globaux ; il faut les lire avec les rendus."),
        p("La génération porte sur deux catégories et des voxels 16³. Des détails sont perdus à cette résolution. L'IoU avec l'objet d'entraînement le plus proche est une mesure indicative qui ne suffit pas à établir la nouveauté perceptuelle des échantillons."),
        section("Conclusion"),
        p("Le projet montre une chaîne complète de génération en voxels et de reconstruction d'une scène à partir de vues multiples. Limiter les gaussiennes et le degré des harmoniques réduit le poids du PLY. Le stockage et le temps observés sont présentés avec les mesures de qualité. Le choix d'une variante dépend des détails que la démonstration doit préserver."),
        section("Références"),
        p("Wu et al. <i>3D ShapeNets: A Deep Representation for Volumetric Shapes</i>, CVPR 2015. <link href='https://modelnet.cs.princeton.edu/download.html' color='#0d766e'>ModelNet</link>."),
        p("Kerbl et al. <i>3D Gaussian Splatting for Real-Time Radiance Field Rendering</i>, 2023. <link href='https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/' color='#0d766e'>Projet INRIA</link>."),
        p("Daniel Pett, British Museum. <link href='https://github.com/BritishMuseumDH/alexanderTheGreat' color='#0d766e'>Portrait d’Alexandre le Grand</link>, CC BY-NC-SA 4.0."),
        p("Arthur Brussee. <link href='https://github.com/ArthurBrussee/brush' color='#0d766e'>Brush v0.3.0</link>. Qwen utilisé localement via <link href='https://ollama.com/library/qwen3.5' color='#0d766e'>Ollama</link>."),
    ]
    campus.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    main()
