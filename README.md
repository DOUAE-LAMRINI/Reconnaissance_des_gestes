# Reconnaissance de gestes de la main en temps réel

Projet de vision artificielle basé sur une segmentation par soustraction d'arrière-plan, des silhouettes normalisées et des classificateurs classiques. Aucune dépendance à MediaPipe, YOLO, un détecteur de mains préentraîné ou un réseau de neurones.

## Environnement et installation

Python 3.10 ou plus récent est recommandé. Depuis le dossier du projet :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Une webcam est nécessaire pour la collecte et l'application temps réel. Prévoir un arrière-plan uni et stable, un éclairage constant et une ROI de 300 × 300 pixels.

## Parcours d'exécution

Exécuter les commandes depuis la racine du projet, dans l'ordre :

| # | Commande | Touches |
|---|---|---|
| 1 | `python preprocessing.py` | b, s, q |
| 2 | `python collect_data.py --participant 1 --session 1` | b, 1-5, r, espace, p, q |
| 3 | `python features.py` | Vérification du dataset et extraction HOG |
| 4 | `python train.py` | Entraînement M1 à M4 |
| 5 | `python evaluate.py` | Métriques et matrices de confusion |
| 6 | `python app.py --testeur connu` puis `--testeur inconnu` | b, s, c, 0-5, q |
| 7 | Remplir `infos.json`, puis `python make_report.py` | Génération du rapport DOCX |

### Dataset requis

Collecter au minimum 50 images pour chacun des cinq gestes et chacun des trois participants consentants, réparties sur au moins deux sessions par participant (750 images au total).

La séparation est fixée à l'avance : participants 01 et 02 pour l'entraînement, participant 03 pour le test.

La configuration finale est M4 (HOG + SVM).

### Fichiers générés

- `captures/` : étapes de traitement et captures des gestes.
- `results/` : matrices de caractéristiques, métriques et résultats.
- `models/` : modèles comparés et modèle final.
- `rapport.docx` : rapport technique généré à partir des résultats et de `infos.json`.

## Essais en temps réel

Les touches permettent de changer les conditions, d'enregistrer les captures et de tester les cinq gestes ainsi que l'absence de main.

Les essais sont ajoutés dans `results/tests.csv`.

## Résultats obtenus

- Dataset : 2 275 silhouettes.
- Entraînement : 2 001 images.
- Test : 274 images.
- Modèle final : M4 (HOG + SVM).
- Accuracy : 79,93 %.
- F1-score macro : 79,52 %.

| Modèle | Caractéristiques | Classificateur | Accuracy |
|---|---|---|---|
| M1 | Pixels | KNN | 75,55 % |
| M2 | Pixels | SVM | 85,77 % |
| M3 | HOG | KNN | 80,66 % |
| M4 | HOG | SVM | 79,93 % |

M4 est retenu conformément à la configuration finale par défaut du cahier des charges, en l'absence d'une validation supplémentaire.

## Tests unitaires

```bash
python -m unittest discover -s tests -v
```

Résultat : 6 tests réussis sur 6.

## Limites

- Sensibilité aux variations de l'arrière-plan.
- Confusion possible entre certains gestes.
- Fausses détections en l'absence de main.
- Nécessité de recalibrer le fond lorsque l'environnement change.