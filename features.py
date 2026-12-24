"""Étapes 10-12 : pixels bruts, HOG et matrices.
`python features.py` vérifie le dataset et crée results/matrices.npz + figure HOG."""
import json
import re
from pathlib import Path
import cv2
import numpy as np
from skimage.feature import hog
import config as C


def pixel_features(image):
    return image.flatten() / 255.0


def hog_features(image):
    return hog(image, **C.HOG_PARAMS)


EXTRACTORS = {"pixels": pixel_features, "hog": hog_features}


def validate_silhouette(image, path):
    """Rejects malformed files and images that cannot represent a binary hand mask."""
    if image is None or image.shape != (C.SIZE, C.SIZE):
        raise ValueError(f"Image invalide (taille attendue {C.SIZE}x{C.SIZE}) : {path}")
    if not np.isin(image, (0, 255)).all():
        raise ValueError(f"Silhouette non binaire : {path}")
    if not np.any(image) or np.all(image == 255):
        raise ValueError(f"Silhouette vide ou sans arrière-plan : {path}")


def load_dataset(root="dataset"):
    images, y, participants, paths = [], [], [], []
    for p in (1, 2, 3):
        for g in C.GESTURES:
            for path in sorted(Path(root, f"participant_{p:02d}", g).glob("*.png")):
                img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
                validate_silhouette(img, path)
                images.append(img)
                y.append(g)
                participants.append(p)
                paths.append(str(path))
    if not images:
        raise SystemExit("Dataset vide : lancer d'abord collect_data.py")
    return images, np.array(y), np.array(participants), paths


def check_dataset(y, participants, paths):
    """Effectifs par classe, nombre de sessions ; signale ce qui manque."""
    report, warnings = {}, []
    for p in (1, 2, 3):
        counts = {g: int(np.sum((participants == p) & (y == g))) for g in C.GESTURES}
        sessions = {m.group(1) for path, q in zip(paths, participants) if q == p
                    for m in [re.search(r"_s(\d+)_", Path(path).name)] if m}
        report[f"participant_{p:02d}"] = dict(counts, sessions=len(sessions))
        warnings += [f"P{p:02d}/{g} : {n}/50 images" for g, n in counts.items() if n < 50]
        if len(sessions) < 2:
            warnings.append(f"P{p:02d} : moins de 2 sessions")
    return report, warnings


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    Path("results").mkdir(exist_ok=True)
    images, y, participants, paths = load_dataset()
    report, warnings = check_dataset(y, participants, paths)
    for w in warnings:
        print("ATTENTION", w)
    X_pixels = np.array([pixel_features(i) for i in images])
    X_hog = np.array([hog_features(i) for i in images])
    expected_shapes = ((len(y), 4096), (len(y), 1764))
    if X_pixels.shape != expected_shapes[0] or X_hog.shape != expected_shapes[1]:
        raise RuntimeError(
            "Dimensions de caractéristiques inattendues : "
            f"pixels={X_pixels.shape}, HOG={X_hog.shape}, "
            f"attendues={expected_shapes}."
        )
    print("X_pixels", X_pixels.shape, "X_hog", X_hog.shape, "y", y.shape)
    np.savez_compressed("results/matrices.npz", X_pixels=X_pixels, X_hog=X_hog,
                        y=y, participants=participants)
    Path("results/dataset.json").write_text(json.dumps(
        {"total": len(y), "detail": report, "avertissements": warnings}, indent=2),
        encoding="utf-8")

    fig, axes = plt.subplots(2, 5, figsize=(12, 5))
    for i, g in enumerate(C.GESTURES):
        found = np.flatnonzero(y == g)
        for row in axes:
            row[i].axis("off")
        if len(found):
            img = images[found[0]]
            _, hog_image = hog(img, visualize=True, **C.HOG_PARAMS)
            axes[0, i].imshow(img, cmap="gray")
            axes[1, i].imshow(hog_image, cmap="magma")
            axes[0, i].set_title(g)
    fig.tight_layout()
    fig.savefig("results/hog_gestes.png", dpi=150)


if __name__ == "__main__":
    main()
