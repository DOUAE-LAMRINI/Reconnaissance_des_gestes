"""Étapes 8-9 : collecte du dataset.
python collect_data.py --participant 1 --session 1
b = fond | 1-5 = geste | p = participant suivant | espace = une image
r = capture automatique | q = quitter"""
import argparse
import time
from datetime import datetime
from pathlib import Path
import cv2
import numpy as np
import config as C
import preprocessing as P
import ui as UI


def is_duplicate(img, last):
    """Moins de 3 % de pixels différents : image quasi identique."""
    return last is not None and np.mean(img != last) < 0.03


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--participant", type=int, choices=[1, 2, 3], required=True)
    ap.add_argument("--session", type=int, required=True, help="1, 2, ...")
    args = ap.parse_args()
    participant, gesture, auto = args.participant, 0, False
    last, last_time, background = None, 0.0, None
    image_counts = {}
    cap = P.open_camera()
    try:
        while True:
            frame = P.read_frame(cap)
            roi = P.extract_roi(frame)
            res = None if background is None else P.process(roi, background)
            folder = Path("dataset") / f"participant_{participant:02d}" / C.GESTURES[gesture]
            folder.mkdir(parents=True, exist_ok=True)
            if folder not in image_counts:
                image_counts[folder] = len(list(folder.glob("*.png")))
            img = None if res is None else res["normalized"]
            P.annotate(frame, f"P{participant:02d} S{args.session} {C.GESTURES[gesture]} "
                              f"n={image_counts[folder]} {'AUTO' if auto else ''}")
            UI.show_panel("collecte", frame,
                          "COLLECTE - 1-5 geste | espace capture | r auto | b fond | q quitter")
            if res is not None:
                UI.show_panel("masque", UI.colorize_mask(res["mask"]), "MASQUE SEGMENTE")
            if img is not None:
                silhouette = cv2.resize(img, (192, 192), interpolation=cv2.INTER_NEAREST)
                UI.show_panel("silhouette", UI.colorize_mask(silhouette),
                              "SILHOUETTE NORMALISEE")
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("b"):
                background, auto = P.preprocess(roi), False
            elif ord("1") <= key <= ord("5"):
                gesture, auto, last = key - ord("1"), False, None
            elif key == ord("p"):
                participant, auto, last = participant % 3 + 1, False, None
            elif key == ord("r"):
                auto = not auto
            wanted = key == ord(" ") or (auto and time.time() - last_time > 0.5)
            # Sauvegarde uniquement si une main est correctement segmentée
            if wanted and img is not None and not is_duplicate(img, last):
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                name = f"p{participant:02d}_s{args.session}_{C.GESTURES[gesture]}_{stamp}.png"
                path = folder / name
                if not cv2.imwrite(str(path), img):
                    raise OSError(f"Impossible d'enregistrer l'image collectée : {path}")
                image_counts[folder] += 1
                last, last_time = img, time.time()
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
