"""Étape 15 : métriques macro, temps d'inférence, matrices de confusion, erreurs."""
import json
import time
from pathlib import Path
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, confusion_matrix,
                             precision_recall_fscore_support)
import config as C
import features as F
from train import MODELS, FINAL, split


def main():
    Path("results").mkdir(exist_ok=True)
    images, y, participants, _ = F.load_dataset()
    _, test = split(participants)
    index = np.flatnonzero(test)
    if not len(index):
        raise SystemExit("Aucune image du participant de test.")
    results, predictions, confusion_results = {}, {}, {}
    fig, axes = plt.subplots(2, 2, figsize=(11, 10))
    for ax, name in zip(axes.flat, MODELS):
        bundle = joblib.load(f"models/{name}.joblib")
        extract = F.EXTRACTORS[bundle["features"]]
        preds, start = [], time.perf_counter()
        for i in index:          # image par image : extraction + prédiction
            preds.append(bundle["model"].predict(extract(images[i]).reshape(1, -1))[0])
        ms = (time.perf_counter() - start) * 1000 / len(index)
        preds = np.array(preds)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y[index], preds, labels=C.GESTURES, average="macro", zero_division=0)
        results[name] = {"features": MODELS[name][0], "classifier": MODELS[name][1],
                         "accuracy": accuracy_score(y[index], preds),
                         "precision": precision, "recall": recall, "f1": f1,
                         "time_ms": ms}
        predictions[name] = preds
        matrix = confusion_matrix(y[index], preds, labels=C.GESTURES)
        confusion_results[name] = matrix.tolist()
        ConfusionMatrixDisplay(matrix,
                               display_labels=C.GESTURES).plot(
            ax=ax, colorbar=False, xticks_rotation=45, cmap="Blues")
        ax.set_title(f"{name} : {MODELS[name][0]} + {MODELS[name][1]}")
        print(name, {k: round(v, 3) for k, v in results[name].items()
                     if isinstance(v, float)})
    fig.tight_layout()
    fig.savefig("results/confusions.png", dpi=150)

    wrong = [(images[i], y[i], p) for i, p in zip(index, predictions[FINAL]) if p != y[i]]
    fig, axes = plt.subplots(2, 4, figsize=(11, 6))
    for k, ax in enumerate(axes.flat):
        ax.axis("off")
        if k < len(wrong):
            img, true, pred = wrong[k]
            ax.imshow(img, cmap="gray")
            ax.set_title(f"vrai : {true}\nprédit : {pred}", fontsize=9)
    fig.tight_layout()
    fig.savefig("results/erreurs.png", dpi=150)
    results["_meta"] = {"n_test": int(len(index)), "errors_final": len(wrong)}
    Path("results/metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    Path("results/confusions.json").write_text(json.dumps(
        {"labels": C.GESTURES, "matrices": confusion_results}, indent=2),
        encoding="utf-8")


if __name__ == "__main__":
    main()
