"""Generate the French academic report from the current project artifacts."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT

import config as C


ROOT = Path(".")
REPORT_PATH = ROOT / "rapport.docx"
LABELS = C.GESTURES + ["aucune_main"]
TESTERS = ("connu", "inconnu")
CONDITIONS = ("normal", "rotation", "distance", "eclairage", "nouveau_fond",
              "sans_main")
GESTURE_TEXT = {
    "fist": "Poing fermé",
    "one_finger": "Index levé",
    "two_fingers": "Index et majeur levés",
    "open_hand": "Main ouverte, doigts écartés",
    "thumbs_up": "Pouce levé",
    "aucune_main": "Absence de main",
}
CONDITION_TEXT = {
    "normal": "Normale",
    "rotation": "Rotation",
    "distance": "Distance",
    "eclairage": "Éclairage",
    "nouveau_fond": "Nouveau fond",
    "sans_main": "Sans main",
}


def load_json(path):
    path = Path(path)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def read_trials(path):
    path = Path(path)
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"testeur", "condition", "attendu", "reconnu"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Colonnes manquantes dans {path} : {sorted(required)}")
        rows = list(reader)
    for number, row in enumerate(rows, start=2):
        if (row["testeur"] not in TESTERS or row["condition"] not in CONDITIONS
                or row["attendu"] not in LABELS or row["reconnu"] not in LABELS):
            raise ValueError(f"Essai invalide à la ligne {number} de {path} : {row}")
    return rows


def set_cell_shading(cell, fill):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shading)


def set_repeat_table_header(row):
    properties = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    properties.append(header)


def add_hyperlink(paragraph, text, url):
    relationship_id = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)
    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(underline)
    run.append(properties)
    content = OxmlElement("w:t")
    content.text = text
    run.append(content)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run("Page ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def add_table(doc, rows, font_size=9):
    if not rows:
        return None
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.autofit = True
    for row_index, values in enumerate(rows):
        for column_index, value in enumerate(values):
            cell = table.cell(row_index, column_index)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell.text = str(value)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(2)
                for run in paragraph.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(font_size)
                    if row_index == 0:
                        run.bold = True
            if row_index == 0:
                set_cell_shading(cell, "D9EAF7")
        if row_index == 0:
            set_repeat_table_header(table.rows[0])
    doc.add_paragraph()
    return table


def add_figure(doc, path, caption, width=15):
    path = Path(path)
    if not path.exists():
        paragraph = doc.add_paragraph(f"Figure non disponible : {path}")
        paragraph.italic = True
        paragraph.runs[0].font.color.rgb = RGBColor(0x99, 0x33, 0x00)
        return False
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(path), width=Cm(width))
    caption_paragraph = doc.add_paragraph(caption, style="Caption")
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return True


def add_bullets(doc, items):
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def fmt_percent(value):
    return f"{value * 100:.2f} %".replace(".", ",")


def build_report():
    info = load_json("infos.json") or {}
    metrics = load_json("results/metrics.json")
    dataset = load_json("results/dataset.json")
    confusions = load_json("results/confusions.json")
    fps = load_json("results/fps.json")
    trials = read_trials("results/tests.csv")
    historical_trials = read_trials("results/tests_ancien_1.csv")
    missing = []
    dataset_total = dataset["total"] if dataset else None
    test_count = (
        metrics.get("_meta", {}).get("n_test")
        if metrics else None
    )
    if test_count is None and dataset:
        test_count = sum(dataset["detail"]["participant_03"][g] for g in C.GESTURES)
    train_count = dataset_total - test_count if dataset_total and test_count else None
    total_text = f"{dataset_total:,}".replace(",", " ") if dataset_total else "—"
    train_text = f"{train_count:,}".replace(",", " ") if train_count else "—"
    test_text = f"{test_count:,}".replace(",", " ") if test_count else "—"
    m2_accuracy = fmt_percent(metrics["M2"]["accuracy"]) if metrics else "—"
    m2_f1 = fmt_percent(metrics["M2"]["f1"]) if metrics else "—"
    m4_accuracy = fmt_percent(metrics["M4"]["accuracy"]) if metrics else "—"
    m4_f1 = fmt_percent(metrics["M4"]["f1"]) if metrics else "—"

    doc = Document()
    cover_section = doc.sections[0]
    cover_section.page_width = Cm(21)
    cover_section.page_height = Cm(29.7)
    cover_section.top_margin = Cm(0)
    cover_section.bottom_margin = Cm(0)
    cover_section.left_margin = Cm(0)
    cover_section.right_margin = Cm(0)
    cover_section.header_distance = Cm(0)
    cover_section.footer_distance = Cm(0)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for style_name, size in (("Title", 24), ("Heading 1", 16),
                             ("Heading 2", 13), ("Heading 3", 11)):
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = style_name != "Title"
        style.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
        style.paragraph_format.keep_with_next = True

    cover_image = Path("assets/cover_template.png")
    if cover_image.exists():
        cover_paragraph = doc.add_paragraph()
        cover_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cover_paragraph.paragraph_format.space_before = Pt(0)
        cover_paragraph.paragraph_format.space_after = Pt(0)
        cover_paragraph.paragraph_format.line_spacing = 1
        cover_paragraph.add_run().add_picture(str(cover_image), width=Cm(20.9))
    else:
        missing.append("image du modèle de page de garde (assets/cover_template.png)")
        cover_paragraph = doc.add_paragraph()
        cover_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cover_paragraph.add_run("RAPPORT DE MINI PROJET").bold = True
        doc.add_heading("Reconnaissance de gestes de la main en temps réel", 0)
        details = doc.add_paragraph(
            "Encadré par : Monsieur Ali El Habchi\n"
            "Réalisé par : Alae Hmimina & Douae Lamrini\n"
            "Année universitaire 2026 / 2027"
        )
        details.alignment = WD_ALIGN_PARAGRAPH.CENTER

    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(1)
    section.footer_distance = Cm(1)
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False

    header = section.header.paragraphs[0]
    header.text = "ENIAD  |  S7  |  Vision"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    add_page_number(section.footer.paragraphs[0])

    def heading(text, level=1):
        doc.add_heading(text, level=level)

    def paragraph(text="", bold_prefix=None):
        p = doc.add_paragraph()
        if bold_prefix and text.startswith(bold_prefix):
            p.add_run(bold_prefix).bold = True
            p.add_run(text[len(bold_prefix):])
        else:
            p.add_run(text)
        return p

    # Abstracts
    heading("Résumé", 1)
    paragraph(
        "Ce mini-projet porte sur la reconnaissance de cinq gestes de la main à partir d’une "
        "webcam, sans réseau de neurones profond ni détecteur préentraîné. La main est isolée "
        "dans une région d’intérêt par soustraction d’un fond calibré, puis la silhouette est "
        "normalisée en 64 × 64 pixels. Deux représentations, les pixels bruts et HOG, sont "
        "comparées avec k plus proches voisins (k-NN) et une machine à vecteurs de support (SVM). "
        f"Le corpus comprend {total_text} images de trois participants : les participants 01 "
        f"et 02 fournissent {train_text} images d’apprentissage et le participant 03 un test "
        f"indépendant de {test_text} images. Sur ce test, M2 (Pixels + SVM) atteint "
        f"{m2_accuracy} d’accuracy et {m2_f1} de F1 macro ; M4 (HOG + SVM), configuration "
        f"finale du projet, atteint {m4_accuracy} et {m4_f1}. "
        "Le journal webcam actuel enregistre 61 réussites sur 62 ; une série antérieure en "
        "comptait 53 sur 65. Ces résultats sont descriptifs et limités par le faible nombre de "
        "participants et de répétitions en direct."
    )
    paragraph("Mots-clés : vision artificielle, reconnaissance gestuelle, soustraction de fond, "
              "silhouette binaire, HOG, k-NN, SVM, webcam.")
    heading("Abstract", 1)
    paragraph(
        "This project implements real-time recognition of five hand gestures from a webcam, "
        "without deep neural networks or pretrained detectors. A calibrated background is "
        "subtracted inside a fixed region of interest; the resulting hand silhouette is normalized "
        "to 64 × 64 pixels. Raw pixels and HOG descriptors are evaluated with k-nearest neighbors "
        "and an RBF support vector machine. The dataset contains "
        f"{dataset_total if dataset_total else '—'} images from three participants. "
        f"Participants 01 and 02 provide {train_count if train_count else '—'} training images, "
        f"while participant 03 is held out for an independent {test_count if test_count else '—'}-image test. "
        f"Pixel-SVM (M2) reaches {m2_accuracy} accuracy and {m2_f1} macro-F1; the project’s "
        f"final configuration, HOG-SVM (M4), reaches {m4_accuracy} and {m4_f1}. "
        "The current webcam log records 61/62 correct outcomes, compared with 53/65 "
        "in an earlier log. These descriptive "
        "results are limited by the small number of participants and live repetitions."
    )
    paragraph("Keywords: computer vision, hand gesture recognition, background subtraction, "
              "HOG, k-NN, SVM.")
    doc.add_page_break()

    # Dynamic Word table of contents
    heading("Sommaire", 1)
    toc = OxmlElement("w:fldSimple")
    toc.set(qn("w:instr"), 'TOC \\o "1-2" \\h \\z \\u')
    run = OxmlElement("w:r")
    text = OxmlElement("w:t")
    text.text = "Ouvrir dans Word et actualiser le champ (F9) pour afficher les numéros de page."
    run.append(text)
    toc.append(run)
    doc.add_paragraph()._p.append(toc)
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    doc.settings._element.append(update_fields)
    doc.add_page_break()

    # 1. Introduction
    heading("1. Introduction", 1)
    heading("1.1 Contexte et problématique", 2)
    paragraph(
        "L’interaction gestuelle permet de commander une interface sans contact. Elle est "
        "toutefois sensible aux variations de position, d’éclairage et d’arrière-plan. Le projet "
        "étudie une chaîne classique et explicable : isoler une main par comparaison avec un fond "
        "calibré, décrire sa silhouette, puis attribuer l’une des cinq classes de gestes."
    )
    heading("1.2 Objectifs", 2)
    add_bullets(doc, [
        "Construire un protocole de collecte réparti entre participants et sessions.",
        "Comparer une représentation de référence par pixels à une représentation HOG.",
        "Comparer k-NN et SVM sur une séparation par participant, sans mélanger les images d’une même personne entre apprentissage et test.",
        "Intégrer la reconnaissance stabilisée dans une démonstration de diaporama pilotée par gestes.",
        "Mesurer séparément la classification sur un test indépendant et les essais webcam en direct.",
    ])
    heading("1.3 Périmètre", 2)
    paragraph(
        "Le système vise cinq gestes statiques — poing, index levé, deux doigts, main ouverte "
        "et pouce levé — ainsi qu’un état « aucune main ». Cet état est produit par la chaîne de "
        "segmentation lorsque aucun contour admissible n’est trouvé ; il ne s’agit pas d’une "
        "sixième classe apprise par le SVM."
    )

    # 2. Foundations
    heading("2. Fondements théoriques", 1)
    heading("2.1 Soustraction d’arrière-plan", 2)
    paragraph(
        "Après conversion en niveaux de gris et filtrage gaussien, l’image courante est comparée "
        "au fond mémorisé. La différence absolue met en évidence les changements locaux. Un "
        "seuil transforme cette différence en masque binaire. Cette approche est légère et "
        "adaptée à une caméra fixe, mais réagit aussi aux ombres, aux mouvements du fond et à "
        "l’auto-exposition."
    )
    heading("2.2 Description HOG", 2)
    paragraph(
        "HOG (Histogram of Oriented Gradients) résume les orientations locales des gradients. "
        "Les gradients sont agrégés dans des cellules, puis normalisés dans des blocs pour "
        "réduire la sensibilité aux variations locales de contraste [1]. Pour une image de "
        "64 × 64, des cellules de 8 × 8 et des blocs de 2 × 2 donnent 7 × 7 positions de bloc, "
        "4 cellules par bloc et 9 orientations, soit 7 × 7 × 4 × 9 = 1 764 composantes."
    )
    heading("2.3 k plus proches voisins et SVM", 2)
    paragraph(
        "k-NN classe un exemple selon les étiquettes de ses voisins les plus proches [2]. "
        "Ici, k = 5 et la distance euclidienne par défaut de scikit-learn est utilisée. Le SVM "
        "construit une frontière de décision à marge maximale ; le noyau RBF permet une frontière "
        "non linéaire [3]. Les hyperparamètres retenus sont C = 10 et gamma = scale."
    )

    # 3. Method
    heading("3. Méthodologie et conception du système", 1)
    heading("3.1 Architecture fonctionnelle", 2)
    paragraph(
        "Acquisition webcam → redimensionnement et miroir → extraction de la ROI → niveaux de "
        "gris et flou gaussien → différence avec le fond → seuil binaire → ouverture/fermeture "
        "morphologique → plus grand contour → silhouette recadrée → normalisation 64 × 64 → "
        "Pixels ou HOG → k-NN ou SVM → stabilisation temporelle → commande du diaporama."
    )
    heading("3.2 Paramètres de prétraitement", 2)
    add_table(doc, [
        ["Étape", "Configuration", "Rôle"],
        ["Image webcam", "640 × 480, effet miroir", "Format commun à la collecte et à l’inférence"],
        ["ROI", "x = 320–620, y = 90–390 ; 300 × 300", "Limiter l’analyse à la zone d’interaction"],
        ["Prétraitement", "Gris, flou gaussien 5 × 5", "Réduire le bruit local avant différence"],
        ["Segmentation", "Différence absolue, seuil T = 30", "Produire le masque binaire main/fond"],
        ["Morphologie", "Ouverture puis fermeture, ellipse 3 × 3", "Réduire petits bruits et consolider la forme"],
        ["Filtrage du contour", "Contour externe maximal, aire ≥ 3 000 px", "Écarter les petites régions parasites"],
        ["Normalisation", "64 × 64, proportions conservées, INTER_NEAREST", "Uniformiser les entrées des classificateurs"],
    ])
    paragraph(
        "Le fond est calibré par l’opérateur avec une ROI vide. La même opération de prétraitement "
        "est appliquée au fond et aux images courantes, afin de comparer des représentations "
        "compatibles. Une seule main est supposée dans la ROI."
    )
    heading("3.3 Captures des étapes de traitement", 2)
    processing_figures = [
        ("captures/1_roi.png", "Figure 1 — ROI extraite avant annotation.", 8),
        ("captures/2_difference.png", "Figure 2 — Différence absolue entre l’image et le fond.", 8),
        ("captures/3_masque_avant.png", "Figure 3 — Masque binaire avant morphologie.", 8),
        ("captures/4_masque_apres.png", "Figure 4 — Masque après ouverture et fermeture.", 8),
        ("captures/5_contour.png", "Figure 5 — Contour externe retenu dans la ROI.", 8),
        ("captures/6_silhouette_64.png", "Figure 6 — Silhouette normalisée à 64 × 64.", 8),
        ("captures/comparaison_seuil_gauss.png",
         "Figure 7 — Comparaison visuelle des seuils T = 15, 30, 50 et des noyaux gaussiens 3 × 3 / 5 × 5.", 16),
        ("captures/comparaison_morphologie.png",
         "Figure 8 — Comparaison du masque avant morphologie et des noyaux morphologiques 3 × 3 / 5 × 5.", 16),
    ]
    for path, caption, width in processing_figures:
        add_figure(doc, path, caption, width)
    paragraph(
        "Ces planches sont des exemples visuels du pipeline, et non une étude statistique "
        "d’optimisation des paramètres. Les valeurs T = 15, 30, 50 et les noyaux 3 × 3 / 5 × 5 "
        "sont comparés visuellement ; la configuration retenue reste celle déclarée dans config.py."
    )
    heading("3.4 Acquisition et contrôle du corpus", 2)
    paragraph(
        "Les images sont enregistrées par participant, geste et session. La collecte évite une "
        "capture automatique quasi identique à la précédente lorsque moins de 3 % des pixels "
        "diffèrent. Les silhouettes sont contrôlées comme des images binaires de 64 × 64 pixels. "
        "Le contrôle du corpus signale les classes sous le seuil de 50 images ou les participants "
        "ayant moins de deux sessions."
    )
    heading("3.5 Descripteurs et configurations", 2)
    add_table(doc, [
        ["Modèle", "Descripteur", "Classifieur", "Paramètres principaux"],
        ["M1", "Pixels (4 096 valeurs [0,1])", "k-NN", "k = 5"],
        ["M2", "Pixels (4 096 valeurs [0,1])", "SVM RBF", "C = 10 ; gamma = scale"],
        ["M3", "HOG (1 764 valeurs)", "k-NN", "k = 5"],
        ["M4", "HOG (1 764 valeurs)", "SVM RBF", "C = 10 ; gamma = scale"],
    ])
    paragraph(
        "Les descripteurs et estimateurs sont implémentés avec scikit-image et scikit-learn "
        "[4–7]."
    )
    paragraph(
        "Chaque fichier joblib contient l’estimateur entraîné, le nom du descripteur utilisé, "
        "le nom du modèle et ses paramètres (classifieur, configuration HOG et taille d’entrée). "
        "Le bundle models/final.joblib est une copie de la configuration finale M4."
    )

    # 4. Dataset
    heading("4. Dataset et protocole expérimental", 1)
    if dataset:
        detail = dataset["detail"]
        rows = [["Participant"] + [GESTURE_TEXT[g] for g in C.GESTURES]
                + ["Sessions", "Total"]]
        for participant, counts in detail.items():
            total = sum(counts[g] for g in C.GESTURES)
            rows.append([participant] + [counts[g] for g in C.GESTURES]
                        + [counts["sessions"], total])
        add_table(doc, rows)
        paragraph(
            f"Le corpus analysé compte {dataset['total']} silhouettes. Les participants 01 et "
            f"02 représentent {sum(sum(detail[p][g] for g in C.GESTURES) for p in ('participant_01', 'participant_02'))} "
            f"images d’apprentissage ; le participant 03 fournit "
            f"{sum(detail['participant_03'][g] for g in C.GESTURES)} images de test."
        )
        if dataset.get("avertissements"):
            paragraph("Avertissements du contrôle du corpus : " + "; ".join(dataset["avertissements"]))
        else:
            paragraph("Le contrôle automatique ne signale aucun effectif ou nombre de sessions insuffisant.")
    else:
        paragraph("Fichier results/dataset.json absent : les effectifs sont à recalculer.")
    add_table(doc, [
        ["Partition", "Participants", "Images", "Usage"],
        ["Apprentissage", "01 et 02", train_text, "Ajustement des quatre modèles"],
        ["Test indépendant", "03", test_text, "Évaluation finale des quatre modèles"],
    ])
    paragraph(
        "La séparation par personne est préférable à une séparation aléatoire des images pour "
        "tester le transfert vers un participant non vu. Elle réduit le risque qu’une même "
        "séquence ou qu’un style individuel apparaisse dans les deux partitions. Le jeu de test "
        "ne doit pas être utilisé pour choisir les hyperparamètres."
    )
    heading("4.1 Répartition des gestes", 2)
    if dataset:
        gesture_rows = [["Geste", "P01", "P02", "P03 test", "Total"]]
        for gesture in C.GESTURES:
            gesture_rows.append(
                [GESTURE_TEXT[gesture]]
                + [dataset["detail"][f"participant_{participant:02d}"][gesture]
                   for participant in (1, 2, 3)]
                + [sum(dataset["detail"][f"participant_{participant:02d}"][gesture]
                       for participant in (1, 2, 3))]
            )
        add_table(doc, gesture_rows)

    # 5. Evaluation protocol
    heading("5. Métriques et protocole d’évaluation", 1)
    paragraph(
        "Les prédictions actuelles sont calculées image par image sur les silhouettes locales du "
        "participant 03. L’accuracy est la proportion de classes correctement prédites. La "
        "précision, le rappel et le F1 sont calculés en moyenne macro sur les cinq gestes, chaque "
        "classe ayant ainsi le même poids indépendamment de son effectif. Les métriques sont "
        "définies par :"
    )
    add_bullets(doc, [
        "Accuracy = nombre de prédictions correctes / nombre total d’exemples.",
        "Précision macro = moyenne non pondérée des précisions par classe.",
        "Rappel macro = moyenne non pondérée des rappels par classe.",
        "F1 macro = moyenne non pondérée des F1 calculés séparément pour chaque classe.",
    ])
    paragraph(
        "Le temps en ms/image rapporté par evaluate.py comprend l’extraction du descripteur et "
        "l’appel predict pour une image, mesurés dans une boucle séquentielle. Ce n’est ni le "
        "temps total de capture webcam ni une mesure matérielle universelle."
    )
    heading("5.1 Résultats des classificateurs", 2)
    if metrics:
        model_rows = [["Modèle", "Descripteur", "Classifieur", "Accuracy",
                       "Précision macro", "Rappel macro", "F1 macro", "ms/image"]]
        for name in ("M1", "M2", "M3", "M4"):
            result = metrics[name]
            model_rows.append([
                name, result["features"], result["classifier"],
                fmt_percent(result["accuracy"]), fmt_percent(result["precision"]),
                fmt_percent(result["recall"]), fmt_percent(result["f1"]),
                f"{result['time_ms']:.3f}".replace(".", ","),
            ])
        add_table(doc, model_rows)
        paragraph(
            f"M2 obtient le meilleur score sur le test indépendant : accuracy "
            f"{fmt_percent(metrics['M2']['accuracy'])} et F1 macro "
            f"{fmt_percent(metrics['M2']['f1'])}. M4 atteint "
            f"{fmt_percent(metrics['M4']['accuracy'])} d’accuracy et "
            f"{fmt_percent(metrics['M4']['f1'])} de F1 macro, avec "
            f"{metrics['M4']['time_ms']:.3f}".replace(".", ",")
            + " ms/image pour le traitement évalué."
        )
        paragraph(
            "M4 est conservé comme modèle final conformément au choix défini dans le projet ; "
            "M2 est signalé comme meilleur résultat comparatif observé, sans le substituer "
            "après observation du jeu de test."
        )
        fastest_model = min(
            ("M1", "M2", "M3", "M4"),
            key=lambda name: metrics[name]["time_ms"],
        )
        paragraph(
            f"Pour cette exécution sur la machine de mesure, {fastest_model} a le temps "
            f"moyen le plus faible ({metrics[fastest_model]['time_ms']:.3f}".replace(".", ",")
            + " ms/image). Ces temps varient selon l’environnement matériel et l’exécution."
        )
        pixel_accuracy = (metrics["M1"]["accuracy"] + metrics["M2"]["accuracy"]) / 2
        hog_accuracy = (metrics["M3"]["accuracy"] + metrics["M4"]["accuracy"]) / 2
        knn_accuracy = (metrics["M1"]["accuracy"] + metrics["M3"]["accuracy"]) / 2
        svm_accuracy = (metrics["M2"]["accuracy"] + metrics["M4"]["accuracy"]) / 2
        pixel_f1 = (metrics["M1"]["f1"] + metrics["M2"]["f1"]) / 2
        hog_f1 = (metrics["M3"]["f1"] + metrics["M4"]["f1"]) / 2
        knn_f1 = (metrics["M1"]["f1"] + metrics["M3"]["f1"]) / 2
        svm_f1 = (metrics["M2"]["f1"] + metrics["M4"]["f1"]) / 2
        heading("5.2 Effet descriptif du descripteur et du classifieur", 2)
        add_table(doc, [
            ["Facteur moyen (deux niveaux de l’autre facteur)",
             "Accuracy moyenne", "F1 macro moyen"],
            ["Pixels", fmt_percent(pixel_accuracy), fmt_percent(pixel_f1)],
            ["HOG", fmt_percent(hog_accuracy), fmt_percent(hog_f1)],
            ["k-NN", fmt_percent(knn_accuracy), fmt_percent(knn_f1)],
            ["SVM", fmt_percent(svm_accuracy), fmt_percent(svm_f1)],
        ])
        paragraph(
            "En moyenne descriptive sur ces quatre modèles, les accuracy Pixels et HOG sont "
            f"{fmt_percent(pixel_accuracy)} et {fmt_percent(hog_accuracy)} ; l’écart moyen est "
            f"{(hog_accuracy - pixel_accuracy) * 100:+.2f} point(s). Le F1 macro moyen est "
            f"{fmt_percent(pixel_f1)} pour Pixels et {fmt_percent(hog_f1)} pour HOG."
        )
        paragraph(
            f"Pour le classifieur, l’accuracy moyenne de SVM est {fmt_percent(svm_accuracy)}, "
            f"contre {fmt_percent(knn_accuracy)} pour k-NN ; le F1 macro moyen est "
            f"{fmt_percent(svm_f1)} contre {fmt_percent(knn_f1)}. L’effet du descripteur dépend "
            "cependant du classifieur : HOG améliore les scores de k-NN par rapport aux pixels, "
            "mais les réduit pour SVM sur ce test indépendant."
        )
        paragraph(
            "Ces moyennes sont une décomposition descriptive d’un plan 2 × 2, pas un test "
            "statistique. L’interaction apparente entre représentation et classifieur interdit "
            "de conclure à un effet général sans répéter l’analyse sur d’autres participants."
        )
    else:
        paragraph("Fichier results/metrics.json absent : relancer evaluate.py.")
    add_figure(doc, "results/confusions.png",
               f"Figure 9 — Matrices de confusion des quatre modèles sur le test indépendant de {test_text} images.", width=15)
    add_figure(doc, "results/erreurs.png",
               "Figure 10 — Exemples d’erreurs du modèle final M4 sur le test indépendant.", width=14)
    add_figure(doc, "results/hog_gestes.png",
               "Figure 11 — Silhouettes et visualisation des descripteurs HOG.", width=15)
    if confusions and "M4" in confusions.get("matrices", {}):
        labels = confusions["labels"]
        matrix = confusions["matrices"]["M4"]
        error_pairs = sorted(
            (
                (matrix[row][column], labels[row], labels[column])
                for row in range(len(labels))
                for column in range(len(labels))
                if row != column and matrix[row][column] > 0
            ),
            reverse=True,
        )
        paragraph(
            "Les confusions les plus fréquentes de M4 sur ce test sont présentées ci-dessous. "
            "Elles proviennent de la matrice recalculée par evaluate.py sur les 274 images."
        )
        add_table(doc, [["Geste attendu", "Geste prédit", "Effectif"]] + [
            [GESTURE_TEXT[expected], GESTURE_TEXT[predicted], count]
            for count, expected, predicted in error_pairs[:5]
        ])
        paragraph(
            f"Les principales confusions sont « deux doigts → poing » "
            f"({matrix[labels.index('two_fingers')][labels.index('fist')]} cas) et "
            f"« index levé → pouce levé » "
            f"({matrix[labels.index('one_finger')][labels.index('thumbs_up')]} cas). "
            "Une proximité visuelle entre silhouettes peut contribuer à ces erreurs, mais cette "
            "explication demeure une hypothèse ; la matrice établit les confusions, pas leur cause."
        )

    # 6. Live system and trials
    heading("6. Application temps réel et essais webcam", 1)
    paragraph(
        "L’application charge le bundle final, applique la chaîne de prétraitement et actualise "
        "une démonstration de diaporama interne à OpenCV. Elle associe le poing à Pause, l’index "
        "à Sélectionner, deux doigts à Suivant, la main ouverte à Lecture et le pouce levé à "
        "Valider. Ce prototype ne pilote pas directement un fichier PowerPoint."
    )
    paragraph(
        "Pour réduire les oscillations de prédiction, les cinq dernières sorties sont conservées "
        "et la classe majoritaire est confirmée à partir de trois votes. Une même classe ne "
        "déclenche pas de nouveau la commande tant que la main n’a pas été retirée ; l’absence "
        "de main vide l’historique et réarme le système."
    )
    paragraph(
        "Lors d’un essai où un geste est attendu, un échec de segmentation est enregistré comme "
        "« aucune_main » et compte donc comme une erreur, pas comme un essai à exclure. Pour un "
        "essai où aucune main est attendue, cette sortie est correcte. À l’inverse, les métriques "
        "hors ligne portent sur des silhouettes déjà segmentées et ne comptabilisent pas les "
        "échecs d’acquisition ou de segmentation de la webcam."
    )
    if trials:
        correct = sum(row["attendu"] == row["reconnu"] for row in trials)
        overall = correct / len(trials)
        tester_counts = defaultdict(lambda: [0, 0])
        condition_counts = defaultdict(lambda: [0, 0])
        gesture_counts = defaultdict(lambda: [0, 0])
        confusion = Counter()
        for row in trials:
            ok = row["attendu"] == row["reconnu"]
            tester_counts[row["testeur"]][0] += int(ok)
            tester_counts[row["testeur"]][1] += 1
            condition_counts[(row["condition"], row["testeur"])][0] += int(ok)
            condition_counts[(row["condition"], row["testeur"])][1] += 1
            gesture_counts[row["attendu"]][0] += int(ok)
            gesture_counts[row["attendu"]][1] += 1
            confusion[(row["attendu"], row["reconnu"])] += 1
        paragraph(
            f"Le journal results/tests.csv contient {len(trials)} essais, dont {correct} "
            f"réussites ({fmt_percent(overall)}). Le testeur étiqueté « connu » obtient "
            f"{tester_counts['connu'][0]}/{tester_counts['connu'][1]} ; le testeur étiqueté "
            f"« inconnu », {tester_counts['inconnu'][0]}/{tester_counts['inconnu'][1]}. "
            "Ces résultats sont ceux du journal fourni par l’équipe et ne constituent pas une "
            "estimation statistique robuste compte tenu du faible nombre de répétitions."
        )
        if historical_trials:
            historical_correct = sum(
                row["attendu"] == row["reconnu"] for row in historical_trials
            )
            previous_no_hand = [
                row for row in historical_trials if row["attendu"] == "aucune_main"
            ]
            previous_no_hand_correct = sum(
                row["attendu"] == row["reconnu"] for row in previous_no_hand
            )
            current_no_hand = [
                row for row in trials if row["attendu"] == "aucune_main"
            ]
            current_no_hand_correct = sum(
                row["attendu"] == row["reconnu"] for row in current_no_hand
            )
            add_table(doc, [
                ["Série du journal", "Réussites globales", "Sans main"],
                ["Historique (tests_ancien_1.csv)",
                 f"{historical_correct}/{len(historical_trials)}",
                 f"{previous_no_hand_correct}/{len(previous_no_hand)}"],
                ["Actuelle (tests.csv)", f"{correct}/{len(trials)}",
                 f"{current_no_hand_correct}/{len(current_no_hand)}"],
            ])
            paragraph(
                "Les deux séries sont rapportées séparément. La série actuelle a été enregistrée "
                "après la correction du stabilisateur, qui empêche la répétition d’une commande "
                "avant le retrait de la main. Cette correction concerne le déclenchement des "
                "commandes, pas les poids du classifieur. Comme les effectifs et les conditions "
                "diffèrent, l’écart entre les séries ne permet pas d’attribuer à lui seul "
                "l’amélioration observée."
            )
        heading("6.1 Résultats par condition", 2)
        condition_rows = [["Condition", "Testeur connu", "Testeur inconnu", "Total"]]
        for condition in CONDITIONS:
            parts = []
            total_ok, total_n = 0, 0
            for tester in TESTERS:
                ok, count = condition_counts[(condition, tester)]
                parts.append(f"{ok}/{count}" if count else "—")
                total_ok += ok
                total_n += count
            condition_rows.append([
                CONDITION_TEXT[condition], parts[0], parts[1],
                f"{total_ok}/{total_n}" if total_n else "—",
            ])
        add_table(doc, condition_rows)
        heading("6.2 Résultats par classe attendue", 2)
        add_table(doc, [["Classe attendue", "Réussites", "Essais"]] + [
            [GESTURE_TEXT.get(label, label), gesture_counts[label][0],
             gesture_counts[label][1]] for label in LABELS
        ])
        heading("6.3 Matrice des essais webcam", 2)
        add_table(doc, [["Attendu / reconnu"] + [GESTURE_TEXT[x] for x in LABELS]] + [
            [GESTURE_TEXT[expected]]
            + [confusion[(expected, predicted)] for predicted in LABELS]
            for expected in LABELS
        ])
        mistakes = [row for row in trials if row["attendu"] != row["reconnu"]]
        if mistakes:
            paragraph("Erreur(s) consignées :")
            add_table(doc, [["Testeur", "Condition", "Attendu", "Reconnu"]] + [
                [row["testeur"], CONDITION_TEXT[row["condition"]],
                 GESTURE_TEXT.get(row["attendu"], row["attendu"]),
                 GESTURE_TEXT.get(row["reconnu"], row["reconnu"])]
                for row in mistakes
            ])
    else:
        paragraph("Aucun essai webcam n’est disponible dans results/tests.csv.")
    if fps and "fps_moyen" in fps:
        if fps.get("nombre_images") and fps.get("duree_secondes"):
            fps_count_text = f"{fps['nombre_images']:,}".replace(",", " ")
            paragraph(
                f"Débit moyen de la dernière session : {fps['fps_moyen']:.2f}".replace(".", ",")
                + f" images/seconde, calculé comme {fps_count_text} images / "
                f"{fps['duree_secondes']:.2f}".replace(".", ",")
                + " secondes après calibration."
            )
        else:
            paragraph(
                "Le débit moyen global n’est pas rapporté : l’ancien fichier de mesure ne "
                "contient ni le nombre d’images traitées ni la durée totale de la session. "
                "L’application enregistre désormais ces données pour calculer le débit moyen "
                "global ; aucune nouvelle mesure webcam n’a été réalisée dans cette évaluation."
            )
    for index, gesture in enumerate(C.GESTURES, start=12):
        add_figure(doc, f"captures/app_{gesture}.png",
                   f"Figure {index} — Démonstration webcam : {GESTURE_TEXT[gesture]}.", width=11)
    add_figure(doc, "captures/app_aucune_main.png",
               "Figure 17 — Démonstration webcam : absence de main.", width=11)

    # 7. Discussion
    heading("7. Discussion", 1)
    paragraph(
        "Sur le test indépendant, Pixels-SVM obtient l’accuracy et le F1 macro les plus élevés, "
        "tandis que HOG-SVM est moins performant sur ces deux métriques. Les temps d’inférence "
        "mesurés diffèrent selon le modèle ; ils illustrent un compromis entre qualité prédictive "
        "et coût de calcul et doivent être interprétés dans l’environnement de cette exécution."
    )
    paragraph(
        "Le résultat webcam est élevé (61/62), mais il porte sur deux catégories de testeurs et "
        "un nombre limité d’essais. Il ne doit pas être comparé directement au taux d’accuracy "
        f"du test de {test_text} images : les deux protocoles n’ont ni le même nombre d’observations, ni "
        "le même mode de collecte, ni nécessairement les mêmes conditions."
    )
    paragraph(
        "L’erreur webcam enregistrée — un index levé reconnu comme un pouce levé chez le testeur "
        "inconnu en condition normale — constitue une observation concrète. Une proximité "
        "visuelle entre silhouettes est une explication possible, mais elle n’est pas démontrée "
        "par cette seule observation."
    )
    heading("7.1 Limites", 2)
    add_bullets(doc, [
        "La soustraction d’arrière-plan suppose une caméra fixe et une calibration sans main ; les changements de fond et d’exposition perturbent le masque.",
        "La ROI fixe, le seuil et l’aire minimale peuvent exclure des mains trop éloignées, trop petites ou partiellement hors champ.",
        "Le plus grand contour externe peut inclure une partie du poignet ou de l’avant-bras ; une seule main est supposée.",
        "Trois participants seulement sont représentés, dont un seul dans le test indépendant ; la diversité des utilisateurs reste limitée.",
        "Les mesures webcam ont peu de répétitions par classe et condition ; les étiquettes de condition sont saisies lors des essais.",
        "Les versions précises des dépendances ne sont pas verrouillées dans requirements.txt, ce qui limite la reproductibilité exacte.",
        "La détection de l’absence de main est fondée sur la segmentation et le seuil d’aire, et non sur une classe négative apprise.",
    ])
    # 8. Reproducibility
    heading("8. Reproductibilité et ressources", 1)
    add_table(doc, [
        ["Étape", "Commande", "Résultat principal"],
        ["Extraction des caractéristiques", "python features.py", "Matrices, contrôle du dataset et visualisation HOG"],
        ["Apprentissage", "python train.py", "M1–M4 et bundle final dans models/"],
        ["Évaluation", "python evaluate.py", "metrics.json, matrices de confusion et erreurs"],
        ["Essais webcam", "python app.py --testeur connu|inconnu", "Journal results/tests.csv et FPS"],
        ["Génération du rapport", "python make_report.py", "rapport.docx"],
        ["Tests unitaires", "python -m unittest discover -s tests -v", "Vérifications du pipeline et du stabilisateur"],
    ])
    unit_test_result = info.get("tests_unitaires")
    if unit_test_result:
        paragraph("Dernière vérification automatisée consignée : " + unit_test_result + ".")
    paragraph(
        "Les résultats présentés proviennent des artefacts actuels du dossier results/. Les "
        "temps d’inférence et le FPS dépendent de la machine, de la webcam et des fenêtres "
        "OpenCV ouvertes ; ils ne sont pas directement comparables sans décrire le matériel."
    )
    for key, label in (("github_douae", "Dépôt GitHub — Douae Lamrini"),
                       ("github_alae", "Dépôt GitHub — Alae Hmimina"),
                       ("lien_prive", "Dataset et modèles — Google Drive")):
        url = info.get(key)
        if url:
            p = doc.add_paragraph()
            p.add_run(label + " : ")
            add_hyperlink(p, url, url)

    # 9. Conclusion
    heading("9. Conclusion et perspectives", 1)
    paragraph(
        "Le projet met en œuvre une chaîne complète de reconnaissance gestuelle classique, "
        "depuis l’acquisition et la segmentation jusqu’à la commande d’un diaporama. Le corpus "
        f"de {total_text} silhouettes est séparé par participant : {train_text} images pour "
        f"l’apprentissage et {test_text} images de test indépendantes. M2 obtient la meilleure "
        f"performance mesurée ({m2_accuracy} d’accuracy), tandis que M4, retenu comme "
        f"configuration finale, atteint {m4_accuracy} d’accuracy et {m4_f1} de F1 macro. "
        "Les essais webcam consignés totalisent "
        "61 réussites sur 62."
    )
    paragraph(
        "Les résultats répondent aux objectifs techniques du mini-projet, mais ne permettent "
        "pas encore de conclure à une robustesse générale : un seul participant est réservé au "
        "test hors entraînement et l’évaluation webcam demeure de petite taille. Les suites "
        "prioritaires sont d’augmenter le nombre de participants et de répétitions, de rapporter "
        "les conditions d’acquisition avec davantage de contrôle, de verrouiller les versions "
        "logicielles et d’étudier une validation distincte pour le choix du modèle."
    )
    paragraph(
        "Dans Word, actualiser le champ du sommaire (clic droit → Mettre à jour les champs, "
        "ou sélectionner le champ et appuyer sur F9) avant l’export PDF."
    )

    # References
    heading("Références bibliographiques", 1)
    references = [
        "[1] Dalal, N. et Triggs, B. (2005). Histograms of Oriented Gradients for Human Detection. "
        "IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 886–893. "
        "https://doi.org/10.1109/CVPR.2005.177",
        "[2] Cover, T. M. et Hart, P. E. (1967). Nearest Neighbor Pattern Classification. "
        "IEEE Transactions on Information Theory, 13(1), 21–27. "
        "https://doi.org/10.1109/TIT.1967.1053964",
        "[3] Cortes, C. et Vapnik, V. (1995). Support-Vector Networks. Machine Learning, 20, "
        "273–297. https://doi.org/10.1007/BF00994018",
        "[4] Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. "
        "Journal of Machine Learning Research, 12, 2825–2830. "
        "https://jmlr.org/papers/v12/pedregosa11a.html",
        "[5] van der Walt, S. et al. (2014). scikit-image: Image processing in Python. "
        "PeerJ, 2:e453. https://doi.org/10.7717/peerj.453",
        "[6] Documentation du projet scikit-image, fonction HOG : "
        "https://scikit-image.org/docs/stable/api/skimage.feature.html#skimage.feature.hog",
        "[7] Documentation scikit-learn, SVC : "
        "https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVC.html",
    ]
    for reference in references:
        p = doc.add_paragraph(reference)
        p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.first_line_indent = Cm(-0.7)

    doc.core_properties.title = "Reconnaissance de gestes de la main en temps réel"
    doc.core_properties.subject = "Rapport académique de mini-projet de vision artificielle"
    doc.core_properties.author = ", ".join(info.get("membres", []))
    doc.save(REPORT_PATH)
    return missing, len(trials)


def main():
    missing, trial_count = build_report()
    print(f"{REPORT_PATH} généré ; {trial_count} essais webcam intégrés.")
    if missing:
        print(f"{len(missing)} élément(s) à compléter :")
        for item in missing:
            print(f" - {item}")
    else:
        print("Aucun champ manquant détecté.")


if __name__ == "__main__":
    main()
