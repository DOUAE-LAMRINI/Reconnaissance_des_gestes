"""Entraînement des modèles M1 à M4 avec un mode test temporaire."""

from pathlib import Path
import argparse
import joblib
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
import config as C
import features as F

MODELS = {
    "M1": ("pixels", "knn"),
    "M2": ("pixels", "svm"),
    "M3": ("hog", "knn"),
    "M4": ("hog", "svm"),
}

FINAL = "M4"


def build(kind):
    if kind == "knn":
        return KNeighborsClassifier(n_neighbors=5)

    return SVC(kernel="rbf", C=10, gamma="scale")


def split(participants):
    train = np.isin(participants, C.TRAIN_PARTICIPANTS)
    test = participants == C.TEST_PARTICIPANT
    return train, test


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Autoriser un dataset incomplet pour un essai technique"
    )
    args = parser.parse_args()

    images, y, participants, paths = F.load_dataset()

    train, test = split(participants)

    _, warnings = F.check_dataset(y, participants, paths)

    if warnings:
        details = "\n".join(
            f"  - {warning}" for warning in warnings
        )

        if not args.demo:
            raise SystemExit(
                "Dataset incomplet : entraînement annulé.\n"
                + details
            )

        print("ATTENTION : mode démonstration temporaire.")
        print(details)

    if not train.any() or not test.any():
        raise SystemExit(
            "Il faut des images des participants "
            "01 ou 02 pour l'entraînement et 03 pour le test."
        )

    if train.sum() < 5:
        raise SystemExit(
            "Il faut au moins 5 images d'entraînement pour k-NN."
        )

    if len(np.unique(y[train])) < 2:
        raise SystemExit(
            "Il faut au moins deux gestes différents "
            "dans les données d'entraînement."
        )

    print(
        f"Train : {train.sum()} images | "
        f"Test : {test.sum()} images"
    )

    output = Path("models")
    output.mkdir(exist_ok=True)

    X = {
        name: np.array([fn(i) for i in images])
        for name, fn in F.EXTRACTORS.items()
    }

    for name, (feat, kind) in MODELS.items():

        model = build(kind).fit(X[feat][train], y[train])

        bundle = {
            "model": model,
            "features": feat,
            "name": name,
            "demo": args.demo,
            "params": {
                "classifier": model.get_params(),
                "hog": C.HOG_PARAMS,
                "size": C.SIZE
            }
        }

        prefix = "demo_" if args.demo else ""

        joblib.dump(
            bundle,
            output / f"{prefix}{name}.joblib"
        )

        if name == FINAL:
            joblib.dump(
                bundle,
                output / f"{prefix}final.joblib"
            )

        print(name, feat, kind, "entraîné")

    print("Entraînement terminé avec succès !")


if __name__ == "__main__":
    main()