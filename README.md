# ✋ Reconnaissance des gestes de la main

<p align="center">
  <img src="assets/cover_template.png" alt="Hand Gesture Recognition" width="700"/>
</p>

<p align="center">
  <b>Un système intelligent de reconnaissance des gestes de la main en temps réel.</b>
  <br/>
  Basé sur la vision par ordinateur, le traitement d'image et le Machine Learning.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/OpenCV-Computer%20Vision-green?logo=opencv&logoColor=white" alt="OpenCV"/>
  <img src="https://img.shields.io/badge/Scikit--learn-Machine%20Learning-orange?logo=scikit-learn&logoColor=white" alt="Scikit-learn"/>
  <img src="https://img.shields.io/badge/Status-Completed-success" alt="Status"/>
</p>

---

## 📌 Présentation du projet

Ce projet consiste à concevoir et développer une application capable de reconnaître les gestes de la main à partir d'un flux vidéo provenant d'une webcam.

L'objectif est de transformer les mouvements et les positions de la main en informations interprétables par un système informatique, en s'appuyant sur des techniques classiques de vision par ordinateur et des algorithmes de Machine Learning.

Contrairement aux approches reposant sur des modèles de détection préentraînés ou des réseaux de neurones profonds, le système développé repose sur une chaîne de traitement construite autour de la segmentation de l'avant-plan, de l'extraction de caractéristiques visuelles et de la classification.

### 🎯 Objectifs

- Détecter la présence d'une main dans un flux vidéo.
- Segmenter la main à partir de la différence entre l'image courante et l'arrière-plan.
- Générer une silhouette binaire exploitable.
- Extraire des caractéristiques visuelles à partir des silhouettes.
- Comparer plusieurs combinaisons de descripteurs et de classificateurs.
- Reconnaître les gestes en temps réel.
- Stabiliser les prédictions afin d'éviter les déclenchements répétitifs.

## ✨ Fonctionnalités principales

| Fonctionnalité | Description |
|---|---|
| 📷 Acquisition vidéo | Capture des images à partir d'une webcam. |
| 🎯 Détection de la main | Identification de la présence d'un avant-plan. |
| 🖼️ Segmentation | Extraction de la région correspondant à la main. |
| ⚫ Silhouette binaire | Transformation de la main en représentation binaire. |
| 📐 Extraction de caractéristiques | Utilisation des pixels normalisés et des descripteurs HOG. |
| 🧠 Classification | Reconnaissance à l'aide des algorithmes KNN et SVM. |
| ⚡ Temps réel | Prédiction des gestes à partir du flux vidéo. |
| 🔄 Stabilisation | Validation des prédictions sur plusieurs images successives. |
| 📊 Évaluation | Comparaison des modèles et analyse des performances. |
| 📄 Rapport | Génération d'un rapport expérimental au format DOCX. |

## 🤚 Gestes reconnus

Le système est conçu pour reconnaître les catégories de gestes suivantes :

| Geste | Étiquette |
|---|---|
| ✊ Poing fermé | `fist` |
| ☝️ Un doigt | `one_finger` |
| ✌️ Deux doigts | `two_fingers` |
| 🖐️ Main ouverte | `open_hand` |
| 👍 Pouce levé | `thumbs_up` |
| 🚫 Absence de main | `no_hand` |

La situation `no_hand` correspond à l'absence de main détectée et est traitée par la logique de prétraitement.

## ⚙️ Architecture et pipeline de traitement

Le système suit une chaîne de traitement composée de plusieurs étapes successives.

```text
       📷 Webcam
           │
           ▼
   Acquisition vidéo
           │
           ▼
   Soustraction du fond
           │
           ▼
    Segmentation de la main
           │
           ▼
    Génération du masque
           │
           ▼
    Silhouette binaire
           │
           ▼
   Normalisation de l'image
           │
           ▼
  Extraction des caractéristiques
           │
           ▼
       Classification
           │
           ▼
    Stabilisation du résultat
           │
           ▼
   ✋ Geste reconnu en temps réel
```

### 1. 📷 Acquisition vidéo

La webcam fournit les images utilisées par le système. Chaque image est récupérée et transmise au pipeline de traitement.

### 2. 🎯 Soustraction de l'arrière-plan

Le système utilise une référence de l'arrière-plan pour identifier les différences entre la scène initiale et l'image courante.

Cette opération permet de mettre en évidence les éléments en mouvement, notamment la main.

### 3. 🖼️ Segmentation

Le masque obtenu est traité afin de réduire le bruit et d'isoler la région d'intérêt.

Les opérations de traitement morphologique contribuent à améliorer la qualité de la segmentation.

### 4. ⚫ Génération de la silhouette

La région détectée est transformée en image binaire afin de représenter la forme de la main.

Cette représentation facilite l'extraction des caractéristiques nécessaires à la classification.

### 5. 📐 Normalisation

Les silhouettes sont redimensionnées selon les dimensions attendues par les modèles, tout en préservant leur rapport d'aspect.

### 6. 🧠 Classification

Les caractéristiques extraites sont transmises au classificateur entraîné afin de déterminer le geste correspondant.

### 7. 🔄 Stabilisation

Un mécanisme de stabilisation exploite plusieurs prédictions successives pour confirmer un geste et limiter les déclenchements répétitifs.

---

## 🧪 Méthodologie expérimentale

L'expérimentation repose sur la comparaison de deux méthodes d'extraction de caractéristiques et de deux algorithmes de classification.

### 📊 1. Extraction des caractéristiques

**Méthode 1 : Pixels normalisés**

La silhouette binaire normalisée est représentée sous forme de vecteur de pixels.

Cette méthode conserve directement l'information spatiale de la silhouette.

**Méthode 2 : HOG (Histogram of Oriented Gradients)**

HOG permet de représenter les orientations des gradients locaux de l'image afin de caractériser les contours et les formes.

Cette représentation fournit des informations structurelles sur la silhouette.

### 🤖 2. Algorithmes de classification

**KNN (K-Nearest Neighbors)**

KNN classe une nouvelle observation en fonction des observations les plus proches dans l'espace des caractéristiques.

**SVM (Support Vector Machine)**

SVM cherche à construire une frontière de décision permettant de séparer les différentes catégories de gestes.

### 🔬 3. Configurations comparées

Quatre configurations expérimentales ont été évaluées :

| Modèle | Caractéristiques | Classificateur |
|:---:|---|---|
| M1 | Pixels normalisés | KNN |
| M2 | Pixels normalisés | SVM |
| M3 | HOG | KNN |
| M4 | HOG | SVM |

Cette comparaison permet d'étudier l'influence du choix des caractéristiques et du classificateur sur les performances de reconnaissance.

---

## 📊 Résultats expérimentaux

### 📁 Dataset

Le dataset utilisé pour l'expérimentation contient les données suivantes :

| Indicateur | Résultat |
|---|---:|
| Nombre total de silhouettes | 2 275 |
| Données d'entraînement | 2 001 |
| Données de test | 274 |
| Nombre de gestes | 5 |
| Participants prévus pour le protocole | 3 |

### 📈 Performances des modèles

Les quatre configurations ont été comparées selon plusieurs métriques :

| Modèle | Accuracy | Précision macro | Rappel macro | F1 macro | Temps/image |
|:---:|---:|---:|---:|---:|---:|
| M1 – Pixels + KNN | 75,55 % | 79,20 % | 74,80 % | 74,14 % | 10,856 ms |
| M2 – Pixels + SVM | **85,77 %** | 86,15 % | 85,88 % | **85,64 %** | 3,443 ms |
| M3 – HOG + KNN | 80,66 % | 82,03 % | 80,54 % | 80,65 % | 5,705 ms |
| M4 – HOG + SVM | 79,93 % | 82,39 % | 79,84 % | 79,52 % | **2,100 ms** |

### 🏆 Modèle de référence retenu

**M4 – HOG + SVM**

| Métrique | Résultat |
|---|---:|
| Accuracy | 79,93 % |
| F1-score macro | 79,52 % |
| Temps moyen par image | 2,100 ms |

Le modèle M4 est retenu comme configuration finale conformément au choix défini dans le cahier des charges.

Il est important de noter que M4 ne présente pas la meilleure accuracy parmi les quatre configurations testées : M2 obtient une accuracy de 85,77 % et un F1 macro de 85,64 %.

En revanche, M4 présente le temps d'inférence le plus faible parmi les configurations évaluées, avec une moyenne mesurée de 2,100 ms par image.

Le choix de M4 permet ainsi de respecter la configuration de référence retenue tout en mettant en évidence le compromis entre représentation des caractéristiques, classification et temps d'exécution.

### 🎥 Essais webcam consignés

Les essais webcam ont permis d'évaluer le comportement du système dans des conditions d'utilisation réelles.

**Journal de tests antérieur :**

- 53 réussites sur 65 essais.
- 3 réussites sur 10 essais en absence de main.

**Journal de tests actuel :**

- 62 essais enregistrés.
- 31/31 réussites pour le testeur étiqueté `connu`.
- 30/31 réussites pour le testeur étiqueté `inconnu`.
- 61/62 réussites au total.
- 12/12 réussites en absence de main.

L'unique erreur observée dans la série actuelle correspond au geste `one_finger` reconnu comme `thumbs_up` en condition normale.

Cette série a été enregistrée après la correction du stabilisateur empêchant la répétition d'une même commande avant le retrait de la main.

Les effectifs et les conditions des deux séries étant différents, leur comparaison ne permet pas de mesurer isolément l'effet de cette correction.

### ⚡ Mesure des performances en temps réel

**FPS moyen global : 29,98 images/s**

Cette mesure a été obtenue sur 3 825 images pendant 127,567 secondes.

Elle dépend notamment de la machine, de la webcam et des conditions d'exécution.

---

## 🛠️ Technologies et outils

| Technologie | Utilisation |
|---|---|
| 🐍 Python | Langage principal |
| 👁️ OpenCV | Acquisition vidéo et traitement d'image |
| 🔢 NumPy | Manipulation des données numériques |
| 🧠 Scikit-learn | Entraînement et classification |
| 📐 HOG | Extraction des caractéristiques visuelles |
| 🔎 KNN | Classification |
| ⚙️ SVM | Classification |
| 📄 Python-docx | Génération du rapport DOCX |

## 🚀 Installation et configuration

### 1. Cloner le dépôt

```bash
git clone https://github.com/DOUAE-LAMRINI/Reconnaissance_des_gestes.git
cd Reconnaissance_des_gestes
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
```

### 3. Activer l'environnement virtuel

**Windows :**

```powershell
.venv\Scripts\activate
```

**Linux / macOS :**

```bash
source .venv/bin/activate
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

## ▶️ Exécution du projet

Les principaux scripts du projet sont :

| Script | Rôle |
|---|---|
| `collect_data.py` | Collecte des silhouettes et constitution du dataset |
| `preprocessing.py` | Prétraitement et segmentation |
| `features.py` | Extraction des caractéristiques |
| `train.py` | Entraînement des modèles |
| `evaluate.py` | Évaluation des performances |
| `app.py` | Exécution de l'application de reconnaissance |
| `make_report.py` | Génération du rapport expérimental |

Pour lancer l'application de reconnaissance :

```bash
python app.py
```

Les scripts de collecte, d'entraînement et d'évaluation peuvent être exécutés selon les besoins du protocole expérimental.

## 📂 Structure du projet

```text
Reconnaissance_des_gestes/
│
├── 📄 app.py                 # Application de reconnaissance en temps réel
├── 📄 collect_data.py        # Collecte des silhouettes
├── 📄 config.py              # Paramètres du système
├── 📄 evaluate.py            # Évaluation expérimentale
├── 📄 features.py            # Extraction des caractéristiques
├── 📄 make_report.py         # Génération du rapport
├── 📄 preprocessing.py       # Prétraitement et segmentation
├── 📄 train.py               # Entraînement des modèles
├── 📄 ui.py                  # Interface utilisateur
│
├── 📂 assets/                # Ressources graphiques
│   └── cover_template.png
│
├── 📂 tests/                 # Tests unitaires
│   └── test_pipeline.py
│
├── 📂 dataset/               # Données et silhouettes collectées
├── 📂 models/                # Modèles entraînés
├── 📂 captures/              # Captures et étapes de traitement
├── 📂 results/               # Résultats et métriques
│
├── 📄 requirements.txt       # Dépendances Python
├── 📄 infos.json             # Informations du rapport
├── 📄 .gitignore
└── 📄 README.md
```

*Remarque : les dossiers contenant les données expérimentales, les modèles générés et les résultats locaux sont exclus du dépôt Git lorsqu'ils sont ignorés par `.gitignore`.*

## 🧫 Tests unitaires

Le projet dispose d'une suite de tests unitaires permettant de vérifier plusieurs éléments essentiels du pipeline.

Pour exécuter les tests :

```bash
python -m unittest discover -s tests -v
```

**Dernier résultat documenté :**

<p align="center">
  <img src="https://img.shields.io/badge/Tests-9%2F9%20Passed-success?style=for-the-badge" alt="9 tests passed"/>
</p>

Les tests couvrent notamment :

- La validation des silhouettes binaires.
- La normalisation des images.
- La détection de l'absence de main.
- La stabilité des prédictions.
- La gestion du retrait de la main.
- Le calcul du FPS moyen.
- La validation des mesures de performance.

## ⚠️ Limites et perspectives d'amélioration

Malgré les résultats obtenus, certaines limites restent à prendre en considération :

- Sensibilité aux variations de l'arrière-plan.
- Confusion possible entre certains gestes visuellement proches.
- Fausses détections en l'absence de main.
- Dépendance à la qualité de l'éclairage et aux conditions de capture.
- Nécessité de recalibrer l'arrière-plan lorsque l'environnement change.

### 🔮 Perspectives

Plusieurs pistes peuvent être explorées pour améliorer le système :

- Optimiser les paramètres des classificateurs.
- Étudier d'autres descripteurs visuels.
- Améliorer la robustesse de la segmentation.
- Étudier des méthodes de classification supplémentaires.
- Optimiser les performances de l'application en temps réel.
- Évaluer la généralisation sur des participants et des environnements supplémentaires.

---

## 👩‍💻 Réalisé par

**Douae Lamrini & Alae Hmimina**

<p align="center">
  <b>✨ Explorer. Expérimenter. Reconnaître.</b>
  <br/>
  <i>Un projet à la rencontre de la vision artificielle et de l'intelligence artificielle.</i>
</p>