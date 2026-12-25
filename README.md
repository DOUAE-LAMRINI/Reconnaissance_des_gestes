# 👋 Reconnaissance de Gestes de la Main en Temps Réel

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/OpenCV-Vision%20par%20ordinateur-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV"/>
  <img src="https://img.shields.io/badge/Machine%20Learning-KNN%20%7C%20SVM-orange?style=for-the-badge" alt="Machine Learning"/>
  <img src="https://img.shields.io/badge/Projet-Vision%20Artificielle-00A98F?style=for-the-badge" alt="Vision artificielle"/>
</p>

<p align="center">
  <b>✋ Donner du sens aux gestes, une image à la fois.</b>
  <br/>
  Un système de reconnaissance de gestes de la main en temps réel, fondé sur la vision artificielle, le traitement d'image et l'apprentissage automatique classique.
</p>

---

## 🌟 À propos du projet

Comment permettre à une machine de comprendre les gestes de la main sans recourir à des réseaux de neurones profonds ni à des détecteurs préentraînés ?

Ce projet propose une approche de **reconnaissance automatique des gestes de la main en temps réel**, à partir d'une webcam et de techniques classiques de vision par ordinateur et de Machine Learning.

Le système repose sur une chaîne de traitement qui transforme les images capturées en silhouettes binaires, extrait des caractéristiques discriminantes, puis utilise plusieurs classificateurs pour identifier les gestes.

🎯 **Objectif principal :** concevoir, entraîner et évaluer un système de reconnaissance gestuelle capable de fonctionner dans des conditions réelles, tout en comparant différentes représentations des données et différents algorithmes de classification.

## ✨ Fonctionnalités principales

- 📷 **Acquisition vidéo en temps réel** à partir d'une webcam.
- 🎨 **Segmentation de la main** par soustraction d'arrière-plan.
- 🖼️ **Prétraitement des images** et normalisation des silhouettes.
- 📐 **Extraction de caractéristiques** à partir des pixels et des descripteurs HOG.
- 🧠 **Comparaison de quatre modèles** combinant KNN et SVM.
- 🔍 **Évaluation expérimentale** à l'aide de métriques et de matrices de confusion.
- 🖥️ **Reconnaissance gestuelle en direct** et enregistrement des essais.
- 📄 **Génération automatique d'un rapport technique**.

## 🖐️ Les gestes reconnus

Le système est conçu pour reconnaître cinq gestes de la main ainsi que l'absence de main.

| Geste | Classe |
|---|---|
| ✊ | `fist` |
| ☝️ | `one_finger` |
| ✌️ | `two_fingers` |
| 🖐️ | `open_hand` |
| 👍 | `thumbs_up` |
| ⚫ | `no_hand` |

## ⚙️ Architecture du système

Le projet suit une chaîne de traitement organisée en plusieurs étapes :

```text
       📷 Webcam
           │
           ▼
  ┌─────────────────────┐
  │ Acquisition vidéo   │
  └─────────────────────┘
           │
           ▼
  ┌─────────────────────┐
  │ Prétraitement       │
  │ et segmentation     │
  └─────────────────────┘
           │
           ▼
  ┌─────────────────────┐
  │ Silhouette binaire  │
  │ et normalisation    │
  └─────────────────────┘
           │
           ▼
  ┌─────────────────────┐
  │ Extraction des      │
  │ caractéristiques    │
  │ Pixels / HOG        │
  └─────────────────────┘
           │
           ▼
  ┌─────────────────────┐
  │ Apprentissage       │
  │ KNN / SVM           │
  └─────────────────────┘
           │
           ▼
  ┌─────────────────────┐
  │ Évaluation          │
  │ et comparaison      │
  └─────────────────────┘
           │
           ▼
  ┌─────────────────────┐
  │ Reconnaissance      │
  │ en temps réel       │
  └─────────────────────┘
```

## 🧪 Méthodologie expérimentale

### 1. Prétraitement et segmentation

La première étape consiste à isoler la main du reste de l'image grâce à une méthode de soustraction d'arrière-plan.

Les images obtenues sont ensuite transformées en silhouettes binaires et normalisées afin de fournir des entrées cohérentes aux algorithmes d'apprentissage.

### 2. Extraction des caractéristiques

Deux représentations sont étudiées :

- **Pixels :** utilisation directe des valeurs de la silhouette normalisée.
- **HOG (Histogram of Oriented Gradients) :** représentation fondée sur la distribution des orientations des gradients, permettant de décrire la structure et les contours de la main.

### 3. Comparaison des modèles

Quatre configurations sont expérimentées :

| Modèle | Caractéristiques | Classificateur |
|:---:|---|---|
| M1 | Pixels | KNN |
| M2 | Pixels | SVM |
| M3 | HOG | KNN |
| M4 | HOG | SVM |

Cette comparaison permet d'étudier l'influence du choix des caractéristiques et du classificateur sur les performances de reconnaissance.

## 📊 Résultats expérimentaux

### Dataset

| Indicateur | Résultat |
|---|---:|
| Nombre total de silhouettes | 2 275 |
| Données d'entraînement | 2 001 |
| Données de test | 274 |
| Nombre de gestes | 5 |
| Participants prévus pour le protocole | 3 |

### Performances des modèles

| Modèle | Accuracy |
|:---:|:---:|
| M1 – Pixels + KNN | 75,55 % |
| M2 – Pixels + SVM | **85,77 %** |
| M3 – HOG + KNN | 80,66 % |
| M4 – HOG + SVM | 79,93 % |

### Modèle de référence retenu

🏆 **M4 – HOG + SVM**

| Métrique | Résultat |
|---|---:|
| Accuracy | 79,93 % |
| F1-score macro | 79,52 % |

Le modèle M4 est retenu comme configuration finale conformément au choix défini dans le cahier des charges. Il ne présente toutefois pas la meilleure accuracy parmi les quatre configurations testées : M2 obtient 85,77 %.

Ces résultats permettent de mettre en évidence l'intérêt de comparer plusieurs combinaisons de caractéristiques et de classificateurs plutôt que de supposer qu'une méthode est systématiquement supérieure aux autres.

## 🛠️ Technologies et outils

| Technologie | Utilisation |
|---|---|
| 🐍 Python | Langage principal |
| 👁️ OpenCV | Acquisition vidéo et traitement d'image |
| 📊 NumPy | Manipulation des données numériques |
| 🧠 Scikit-learn | Algorithmes de Machine Learning |
| 📐 HOG | Extraction des caractéristiques |
| 🔎 KNN | Classification |
| ⚙️ SVM | Classification |
| 📄 Python-docx | Génération du rapport DOCX |

## 🚀 Installation et configuration

### Prérequis

- Python 3.10 ou version ultérieure.
- Une webcam fonctionnelle.
- Git.
- Un environnement Windows, Linux ou macOS.

### 1. Cloner le dépôt

```bash
git clone https://github.com/DOUAE-LAMRINI/Reconnaissance_des_gestes.git
```

### 2. Accéder au projet

```bash
cd Reconnaissance_des_gestes
```

### 3. Créer un environnement virtuel

```bash
python -m venv .venv
```

### 4. Activer l'environnement

**Windows :**

```powershell
.venv\Scripts\activate
```

**Linux / macOS :**

```bash
source .venv/bin/activate
```

### 5. Installer les dépendances

```bash
pip install -r requirements.txt
```

## ▶️ Exécution du projet

Les différentes étapes doivent être exécutées depuis la racine du projet et dans l'ordre suivant.

| Étape | Commande | Description |
|:---:|---|---|
| 01 | `python preprocessing.py` | Prétraitement et calibration du fond |
| 02 | `python collect_data.py --participant 1 --session 1` | Collecte des données |
| 03 | `python features.py` | Extraction des caractéristiques |
| 04 | `python train.py` | Entraînement des quatre modèles |
| 05 | `python evaluate.py` | Évaluation des performances |
| 06 | `python app.py --testeur connu` | Essais avec un testeur connu |
| 07 | `python app.py --testeur inconnu` | Essais avec un testeur inconnu |
| 08 | `python make_report.py` | Génération du rapport technique |

### ⌨️ Commandes clavier

| Touche | Action |
|---|---|
| `b` | Calibrer l'arrière-plan |
| `s` | Enregistrer une capture |
| `c` | Changer de condition de test |
| `r` | Activer / désactiver la capture automatique |
| `1` à `5` | Sélectionner un geste |
| `0` | Indiquer l'absence de main |
| `Espace` | Déclencher une capture manuelle |
| `p` | Commande de contrôle de la collecte |
| `q` | Quitter l'application |

💡 **Conseil :** pour obtenir une segmentation stable, utiliser un arrière-plan uni et mat, un éclairage constant et une position relativement stable de la webcam. Cliquer sur la fenêtre OpenCV avant d'utiliser les raccourcis clavier.

## 📁 Structure du projet

```text
Reconnaissance_des_gestes/
│
├── 📄 preprocessing.py       # Prétraitement et segmentation
├── 📄 collect_data.py        # Collecte des silhouettes
├── 📄 features.py            # Extraction des caractéristiques
├── 📄 train.py               # Entraînement des modèles
├── 📄 evaluate.py            # Évaluation expérimentale
├── 📄 app.py                 # Application temps réel
├── 📄 make_report.py         # Génération du rapport
├── 📄 config.py              # Paramètres du système
├── 📄 requirements.txt       # Dépendances Python
├── 📄 infos.json             # Informations du rapport
│
├── 📂 captures/              # Captures et étapes de traitement
├── 📂 models/                # Modèles entraînés
├── 📂 results/               # Résultats et métriques
├── 📂 tests/                 # Tests unitaires
│
├── 📄 .gitignore
└── 📄 README.md
```

## 🧫 Tests unitaires

Pour exécuter les tests :

```bash
python -m unittest discover -s tests -v
```

**Dernier résultat documenté :** 6 tests réussis sur 6.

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

## 👩‍💻 Réalisé par

**Douae Lamrini**

Étudiante ingénieure en Intelligence Artificielle  
École Nationale de l'Intelligence Artificielle et du Digital – Berkane (ENIAD)

🔗 **GitHub :** [DOUAE-LAMRINI](https://github.com/DOUAE-LAMRINI)

---

<p align="center">
  <b>✨ Explorer. Expérimenter. Reconnaître.</b>
  <br/>
  <i>Un projet à la rencontre de la vision artificielle et de l'intelligence artificielle.</i>
</p>
