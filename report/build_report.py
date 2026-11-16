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
        p("Une première expérience apprend à générer des chaises et des tables sous forme de voxels. Une deuxième reconstruit un spécimen de roche à partir de photographies multi-vues, puis limite les gaussiennes et simplifie leur apparence pour alléger le modèle."),
        table([["Expérience", "Résultat principal"],
               ["Génération", "64 échantillons : 32 chaises et 32 tables"],
               ["Reconstruction", f"{standard['views']} vues réservées et {saved:.1f} % de stockage économisé"],
               ["Évaluation chronométrée", f"Lot compact {timed_change}"]],
              [69 * mm, 101 * mm]),
        Spacer(1, 8 * mm),
        p("La reconstruction a été exécutée sur le GPU du portable sous Windows. Une démonstration interactive permet de parcourir la scène et une vidéo montre le modèle compact sur des vues réservées."),
        PageBreak(),
        title("1. Données et protocole"),
        section("Reconstruction d'un spécimen de roche"),
        p("La collection publique OpsiClear NGS fournit un scan d'un spécimen de roche opaque et texturé, photographié devant un fond clair par six caméras. Les 90 clichés sélectionnés couvrent des angles variés. L'inspection de la planche n'a révélé ni personne ni matériau transparent."),
        p("Quinze clichés sont prélevés à intervalles réguliers dans la séquence de chaque caméra. Deux par caméra sont réservés à l'évaluation. Les images sont ramenées à 800 px sur le plus grand côté et les paramètres intrinsèques sont ajustés à cette résolution."),
        table([["Entrée", "Apprentissage", "Évaluation"],
               ["90 photos, 6 caméras", "78 photos", "12 photos"]],
              [66 * mm, 53 * mm, 51 * mm]),
        p("Les 11 628 points initiaux ont au moins deux observations dans les vues d'apprentissage et une erreur de reprojection inférieure à deux pixels. Le SfM fourni a été estimé sur le scan complet. L'évaluation porte sur des vues réservées à poses connues."),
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
        p("Les deux entraînements partent du même nuage et utilisent 7 000 pas, une résolution maximale de 800 px, une graine de 42 et la même réserve de 12 vues. La variante compacte limite la densification à 12 000 gaussiennes et utilise des harmoniques sphériques de degré 1. La référence utilise un plafond de 350 000 et le degré 3."),
        figure(RESULTS / "reconstruction.png", 168 * mm),
        p("Vues réservées rendues avec le modèle compact. Données source : OpsiClear NGS (CC BY 4.0)."),
        PageBreak(),
        title("4. Compression et chronométrage"),
        p("La taille est celle du PLY exporté. Le PSNR et le SSIM sont calculés en RGB contre les photographies réservées, mises à la résolution des rendus. Chaque statistique agrège les mêmes 12 vues pour les deux variantes."),
        table([["Mesure", "Standard", "Compact"],
               ["Gaussiennes", str(standard["gaussians"]), str(compact["gaussians"])],
               ["Taille PLY (Mo décimaux)", f"{standard['bytes']/1e6:.2f}", f"{compact['bytes']/1e6:.2f}"],
               ["PSNR (dB)", f"{standard['psnr']:.2f}", f"{compact['psnr']:.2f}"],
               ["SSIM", f"{standard['ssim']:.3f}", f"{compact['ssim']:.3f}"],
               ["Temps médian du lot (s)", f"{speed['full']:.2f}", f"{speed['compact']:.2f}"]],
              [79 * mm, 45 * mm, 46 * mm]),
        section("Protocole de vitesse"),
        p("Trois répétitions mesurées après une exécution de chauffe par modèle. Chaque répétition inclut le lancement de Brush, le chargement du PLY, un pas à taux d'apprentissage négligeable, l'évaluation des 12 vues et l'export PLY. L'ordre des modèles alterne. Le chronométrage mesure le temps de bout en bout du lot."),
        section("Interprétation"),
        p(f"La variante compacte réduit le poids de {saved:.1f} %. Le lot compact est {timed_change} selon le temps médian. Les temps individuels se recouvrent sur trois essais. La différence de médiane reste indicative. Le PSNR et le SSIM mesurent le compromis sur les vues réservées. La planche permet d'examiner le contour du spécimen, la texture et les ombres. Le résultat est spécifique à la scène, au matériel et aux deux configurations mesurées."),
        PageBreak(),
        title("5. Démonstration et reproductibilité"),
        section("Démonstration locale"),
        p("Le PLY compact s'ouvre dans Brush en mode visionneuse. Le jury peut tourner autour du spécimen, zoomer sur ses arêtes et examiner sa texture. La vidéo MP4 montre le modèle compact sur une suite de vues réservées."),
        section("Qwen local"),
        p("Le script Ollama envoie une planche des résultats au modèle Qwen installé sur le portable. Son commentaire sert à orienter l'inspection des rendus. Les mesures chiffrées sont calculées séparément par le script d'évaluation avec les photographies correspondantes."),
        section("Organisation du dépôt"),
        p("Le README décrit l'installation et l'exécution. Les notebooks 01 à 05 couvrent les données, les références, les modèles, l'évaluation et la démonstration. Les scripts, configurations, manifestes et figures sont versionnables. Les maillages, les JPEG et les poids restent dans le dossier de travail local."),
        section("Budget de calcul"),
        p("Les reconstructions ont été exécutées sous Windows sur une RTX 5070 Ti Laptop d'environ 12 Go de VRAM, avec un plafond de 800 px et un contrôle de la densification. Le VAE a été entraîné sur CPU. Le notebook 03 fournit un parcours Linux Colab/Kaggle. Ce parcours reste à vérifier dans un environnement distant disposant d'un GPU visible par Vulkan."),
        PageBreak(),
        title("6. Limites, conclusion et références"),
        section("Limites"),
        p("Le protocole suppose des poses connues. Une évaluation de bout en bout demanderait une reconstruction SfM à partir des seules vues d'entraînement puis la localisation distincte des caméras réservées. Les variations de couleur et d'ombre du fond peuvent influencer les scores calculés sur l'image complète."),
        p("La génération porte sur deux catégories et des voxels 16³. Des détails sont perdus à cette résolution. L'IoU avec l'objet d'entraînement le plus proche est une mesure indicative qui ne suffit pas à établir la nouveauté perceptuelle des échantillons."),
        section("Conclusion"),
        p("Le projet montre une chaîne complète de génération en voxels et de reconstruction d'une scène à partir de vues multiples. Limiter les gaussiennes et le degré des harmoniques réduit le poids du PLY. Le stockage et le temps observés sont présentés avec les mesures de qualité. Le choix d'une variante dépend des détails que la démonstration doit préserver."),
        section("Références"),
        p("Wu et al. <i>3D ShapeNets: A Deep Representation for Volumetric Shapes</i>, CVPR 2015. <link href='https://modelnet.cs.princeton.edu/download.html' color='#0d766e'>ModelNet</link>."),
        p("Kerbl et al. <i>3D Gaussian Splatting for Real-Time Radiance Field Rendering</i>, 2023. <link href='https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/' color='#0d766e'>Projet INRIA</link>."),
        p("El Hakie et al. <i>Fix False Transparency by Noise Guided Splatting</i>, NeurIPS 2025. <link href='https://huggingface.co/datasets/OpsiClear/NGS' color='#0d766e'>OpsiClear NGS</link>, CC BY 4.0."),
        p("Arthur Brussee. <link href='https://github.com/ArthurBrussee/brush' color='#0d766e'>Brush v0.3.0</link>. Qwen utilisé localement via <link href='https://ollama.com/library/qwen3.5' color='#0d766e'>Ollama</link>."),
    ]
    campus.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    main()
