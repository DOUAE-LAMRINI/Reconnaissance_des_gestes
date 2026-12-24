# Reconnaissance de gestes de la main en temps réel

Projet de vision artificielle basé sur une segmentation par soustraction d'arrière-plan,
des silhouettes normalisées et des classificateurs classiques. Aucune dépendance à
MediaPipe, YOLO, un détecteur de mains préentraîné ou un réseau de neurones.

## Environnement et installation

Python 3.10 ou plus récent est recommandé. Depuis le dossier du projet :

    python -m venv .venv
    .venv\Scripts\activate        # Windows (Linux/macOS : source .venv/bin/activate)
    pip install -r requirements.txt

Une webcam est nécessaire pour la collecte et l'application temps réel. Prévoir un
arrière-plan uni et stable, un éclairage constant et une ROI de 300 x 300 pixels.
Les fenêtres OpenCV ont un habillage rose pastel ; les masques sont recolorés uniquement
à l'écran. Les fichiers collectés et les masques utilisés pour l'apprentissage restent
binaires et inchangés.

## Parcours d'exécution

Exécuter les commandes depuis la racine du projet, dans l'ordre :

| # | Commande | Touches |
|---|----------|---------|
| 1 | `python preprocessing.py` | b fond, s captures des étapes, q |
| 2 | `python collect_data.py --participant 1 --session 1` | b, 1-5 geste, r auto, espace, p, q |
| 3 | `python features.py` | vérifie le dataset, matrices, figure HOG |
| 4 | `python train.py` | M1 à M4 + `models/final.joblib` |
| 5 | `python evaluate.py` | métriques, matrices de confusion, erreurs |
| 6 | `python app.py --testeur connu` puis `--testeur inconnu` | b, s, c, 0-5, q |
| 7 | remplir `infos.json`, puis `python make_report.py` | crée rapport.docx |

Les étapes 1 et 2 utilisent la webcam : appuyer sur `b` avec la ROI vide pour calibrer
l'arrière-plan. À l'étape 2, sélectionner le geste (touches `1` à `5`) et enregistrer
manuellement avec espace ou activer/désactiver la capture automatique avec `r`.
La capture automatique espace les prises d'au moins 0,5 seconde. Les silhouettes
quasi identiques sont ignorées.

### Dataset requis

Collecter au minimum 50 images pour chacun des cinq gestes et chacun des trois
participants consentants, réparties sur au moins deux sessions par participant
(750 images au total). Exemple : 25 images par geste et par session. Varier la
position, la distance et légèrement l'orientation. `train.py` refuse de créer les
modèles si les effectifs ou le nombre de sessions sont insuffisants.

La séparation est fixée à l'avance : participants 01 et 02 pour l'entraînement,
participant 03 pour le test. Ne pas utiliser le participant de test pour régler le
modèle. La configuration finale est M4 (HOG + SVM). Le dataset et les modèles sont
ignorés par Git via `.gitignore` ; ne pas publier de données de participants sans
leur autorisation.

### Fichiers générés

- `captures/` : étapes de traitement et captures des gestes en direct.
- `results/` : matrices de caractéristiques, métriques, confusions, exemples
  d'erreurs, journal des essais et FPS.
- `models/` : quatre modèles comparés et le modèle final.
- `rapport.docx` : rapport technique généré à partir de ces résultats et de
  `infos.json`. Compléter les champs manquants et vérifier le rapport avant dépôt.

## Essais en temps réel

`c` change la condition. Faire le geste, attendre qu'il s'affiche, puis taper son numéro :
1 fist, 2 one_finger, 3 two_fingers, 4 open_hand, 5 thumbs_up, 0 aucune main.
`s` enregistre la capture du geste affiché (faire les 5 gestes et « aucune main »).
Les essais sont ajoutés dans `results/tests.csv`. En condition `nouveau_fond`, retirer la
main et appuyer sur `b`. Le participant « inconnu » doit être différent des participants
01 et 02.

## Conseils de prise en main

Cliquer sur une fenêtre OpenCV avant d'utiliser les touches. Utiliser un fond uni et mat,
une lumière constante, des manches contrastées et désactiver l'exposition automatique
si possible. Si la main est mal segmentée, ajuster `THRESH_T` ou `MIN_AREA` dans
`config.py`, puis refaire la collecte afin que toutes les données et l'inférence utilisent
la même configuration.
## Résultats obtenus

- Dataset : 2 275 silhouettes.
- Entraînement : 2 001 images.
- Test : 274 images.
- Modèle final : M4 (HOG + SVM).
- Accuracy du modèle final : 79,93 %.
- F1-score macro : 79,52 %.

|mdl |caracter|class| Accuracy|
|--- |---     |---  |---      |
| M1 | Pixels | KNN | 75,55 % |
| M2 | Pixels | SVM | 85,77 % |
| M3 | HOG    | KNN | 80,66 % |
| M4 | HOG    | SVM | 79,93 % |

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