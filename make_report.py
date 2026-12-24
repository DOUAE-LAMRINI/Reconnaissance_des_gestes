"""Génère rapport.docx à partir de infos.json, results/ et captures/."""
import csv
import json
from pathlib import Path
from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.shared import Cm, Pt, RGBColor
import config as C


def main():
    info = json.loads(Path("infos.json").read_text(encoding="utf-8"))
    missing = []
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    for s in ("Title", "Heading 1", "Heading 2"):
        doc.styles[s].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)


    def load(path):
        p = Path(path)
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


    def todo(text):
        missing.append(text)
        doc.add_paragraph().add_run(f"[À COMPLÉTER : {text}]").font.highlight_color = \
            WD_COLOR_INDEX.YELLOW


    def field(key, label):
        value = info.get(key)
        if value:
            doc.add_paragraph(f"{label} : {value}")
        else:
            todo(label)


    def image(path, caption, width=15):
        if Path(path).exists():
            doc.add_picture(str(path), width=Cm(width))
            doc.add_paragraph(caption, style="Caption")
        else:
            todo(f"{caption} ({path})")


    def table(rows):
        t = doc.add_table(rows=len(rows), cols=len(rows[0]), style="Light Grid Accent 1")
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                t.cell(i, j).text = str(value)


    def bullets(items):
        for item in items:
            doc.add_paragraph(item, style="List Bullet")


    doc.add_heading("Reconnaissance de gestes de la main en temps réel", 0)
    doc.add_paragraph("Rapport technique · Mini-projet de vision artificielle")
    if info.get("membres"):
        doc.add_paragraph("Membres du groupe : " + ", ".join(info["membres"]))
    else:
        todo("noms et prénoms de tous les membres du groupe")
    field("depot_git", "Dépôt Git (code, requirements.txt, README.md)")
    field("lien_prive", "Accès privé au dataset et aux modèles")

    doc.add_heading("1. Objectif et gestes", 1)
    doc.add_paragraph("Segmenter la main dans un flux vidéo, reconnaître le geste avec des "
                      "méthodes classiques et déclencher une commande dans un diaporama.")
    table([["Geste", "Description", "Commande"]] + [
        [g, d, C.COMMANDS[g]] for g, d in zip(C.GESTURES, [
            "Poing fermé", "Index levé", "Index et majeur levés",
            "Main ouverte, doigts écartés", "Pouce levé"])])
    doc.add_paragraph("L'absence de main est également détectée.")

    doc.add_heading("2. Chaîne de traitement", 1)
    doc.add_paragraph("Webcam → ROI → Prétraitement → Segmentation → Morphologie → Extraction "
                      "de la main → Normalisation → Pixels ou HOG → k-NN ou SVM → Geste → Commande")
    bullets([
        "Acquisition : cv2.VideoCapture, vérification de chaque image, image 640×480 en miroir.",
        "ROI : carré 300×300 extrait par slicing NumPy avant toute annotation.",
        "Calibration (touche b) : ROI vide mémorisée en référence ; aucune segmentation avant.",
        f"Prétraitement : niveaux de gris et filtre gaussien {C.BLUR_K}×{C.BLUR_K}, identiques "
        "pour le fond et chaque image.",
        f"Segmentation : |image − fond| puis seuil binaire T = {C.THRESH_T}.",
        f"Morphologie : ouverture puis fermeture, noyau {C.MORPH_K}×{C.MORPH_K}.",
        f"Extraction : plus grand contour externe, aire minimale {C.MIN_AREA} pixels.",
        "Normalisation : rapport largeur/hauteur conservé, INTER_NEAREST, centrage sur 64×64.",
    ])
    doc.add_paragraph("Conditions d'acquisition : caméra fixe, fond stable et contrasté, une "
                      "seule main, poignet visible et avant-bras réduit au minimum.")
    for i, name in enumerate(["1_roi", "2_difference", "3_masque_avant", "4_masque_apres",
                              "5_contour", "6_silhouette_64"]):
        image(f"captures/{name}.png", ["ROI originale", "Image des différences",
              "Masque avant morphologie", "Masque après morphologie", "Contour retenu",
              "Silhouette normalisée"][i], 6)
    image("captures/comparaison_seuil_gauss.png", "Comparaison des seuils et noyaux gaussiens")
    image("captures/comparaison_morphologie.png", "Comparaison des noyaux morphologiques", 12)
    field("justification_parametres",
          "Justification des paramètres (doigts conservés, espaces non comblés)")

    doc.add_heading("3. Dataset", 1)
    doc.add_paragraph("Silhouettes binaires 64×64 en PNG, noms uniques indiquant participant et "
                      "session, images quasi identiques écartées, collecte avec consentement, "
                      "aucune publication sans autorisation.")
    data = load("results/dataset.json")
    if data:
        table([["Participant"] + C.GESTURES + ["Sessions"]] + [
            [p] + [v[g] for g in C.GESTURES] + [v["sessions"]] for p, v in data["detail"].items()])
        doc.add_paragraph(f"Total : {data['total']} images.")
        for w in data["avertissements"]:
            todo("dataset incomplet, " + w)
    else:
        todo("tableau du dataset (lancer features.py)")

    doc.add_heading("4. Caractéristiques", 1)
    bullets(["Pixels bruts (baseline) : 4 096 valeurs entre 0 et 1.",
             "HOG : 9 orientations, cellules 8×8, blocs 2×2, L2-Hys ; "
             "7×7×4×9 = 1 764 valeurs."])
    doc.add_paragraph("Matrices : X_pixels (N, 4096), X_hog (N, 1764), y (N,) et participants (N,), "
                      "dans le même ordre.")
    image("results/hog_gestes.png", "Silhouettes et visualisation HOG par geste")

    doc.add_heading("5. Entraînement et évaluation", 1)
    doc.add_paragraph("Entraînement : participants 01 et 02. Test : participant 03, jamais "
                      "utilisé pour régler les paramètres. k-NN (k = 5) ; SVM (RBF, C = 10, "
                      "gamma = scale). M4 (HOG + SVM) est le modèle final fixé à l'avance, "
                      "sauvegardé avec joblib avec le type de caractéristiques et ses paramètres.")
    metrics = load("results/metrics.json")
    if metrics:
        names = ["M1", "M2", "M3", "M4"]
        table([["Modèle", "Représentation", "Classifieur", "Accuracy", "Précision macro",
                "Rappel macro", "F1 macro", "ms/image"]] + [
            [n, metrics[n]["features"], metrics[n]["classifier"]]
            + [f"{metrics[n][k]:.3f}" for k in ("accuracy", "precision", "recall", "f1")]
            + [f"{metrics[n]['time_ms']:.2f}"] for n in names])
        mean = lambda a, b: (metrics[a]["f1"] + metrics[b]["f1"]) / 2
        best = max(names, key=lambda n: metrics[n]["f1"])
        doc.add_paragraph(
            f"F1 moyen : pixels {mean('M1', 'M2'):.3f}, HOG {mean('M3', 'M4'):.3f} ; "
            f"k-NN {mean('M1', 'M3'):.3f}, SVM {mean('M2', 'M4'):.3f}. Meilleur F1 observé : "
            f"{best}. Le modèle final reste M4 afin de ne pas choisir sur le jeu de test.")
    else:
        todo("tableau comparatif (lancer train.py puis evaluate.py)")
    image("results/confusions.png", "Matrices de confusion des quatre modèles")
    image("results/erreurs.png", "Silhouettes mal classées par M4")
    field("analyse_erreurs", "Explication des erreurs et impact représentation/classifieur")

    doc.add_heading("6. Application temps réel", 1)
    doc.add_paragraph("app.py applique la même chaîne que la collecte. Sans main, « Aucune main » "
                      "s'affiche et le classifieur n'est pas appelé. Les 5 dernières prédictions "
                      "sont conservées (deque) ; la classe majoritaire est retenue à partir de 3 "
                      "votes (Counter). La commande part une seule fois ; le retrait de la main "
                      "vide l'historique et réarme.")
    for g in C.GESTURES + ["aucune_main"]:
        image(f"captures/app_{g}.png", f"Détection en temps réel : {g}", 10)

    doc.add_heading("7. Tests du système final", 1)
    tests = Path("results/tests.csv")
    if tests.exists():
        with tests.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        groups = {}
        for r in rows:
            g = groups.setdefault((r["testeur"], r["condition"]), [0, 0])
            g[0] += r["attendu"] == r["reconnu"]
            g[1] += 1
        table([["Testeur", "Condition", "Réussites", "Essais"]] +
              [[a, b, ok, n] for (a, b), (ok, n) in groups.items()])
        for who in ("connu", "inconnu"):
            if not any(a == who for a, _ in groups):
                todo(f"essais avec un participant {who}")
        for cond in ("rotation", "distance", "eclairage", "nouveau_fond", "sans_main"):
            if not any(b == cond for _, b in groups):
                todo(f"essais dans la condition {cond}")
        doc.add_heading("Détail des essais", 2)
        table([["Testeur", "Condition", "Attendu", "Reconnu"]] +
              [list(r.values()) for r in rows])
    else:
        todo("journal des tests (app.py, touches 0 à 5)")
    fps = load("results/fps.json")
    if fps:
        doc.add_paragraph(f"FPS moyen mesuré : {fps['fps_moyen']:.1f}.")
    else:
        todo("FPS moyen (quitter app.py avec q)")

    doc.add_heading("8. Limites et conclusion", 1)
    bullets(["La soustraction de fond exige une caméra et un arrière-plan fixes.",
             "Les changements de lumière, les ombres et l'auto-exposition perturbent le masque.",
             "La méthode suppose une seule main ; l'avant-bras modifie la silhouette.",
             "Deux participants d'entraînement limitent la généralisation."])
    field("limites_observees", "Limites observées pendant vos tests")
    field("conclusion", "Conclusion")

    doc.save("rapport.docx")
    print(f"rapport.docx créé, {len(missing)} élément(s) à compléter :")
    for m in missing:
        print(" -", m)


if __name__ == "__main__":
    main()
