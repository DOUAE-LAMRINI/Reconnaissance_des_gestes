import argparse
import csv
import json
import time
from collections import Counter, deque
from pathlib import Path
import cv2
import joblib
import numpy as np
import config as C
import features as F
import preprocessing as P
import ui as UI

CONDITIONS = ["normal", "rotation", "distance", "eclairage", "nouveau_fond", "sans_main"]


class Stabilizer:
    """Vote 3/5 ; chaque geste ne déclenche qu'une fois avant le retrait de la main."""

    def __init__(self):
        self.history = deque(maxlen=5)
        self.current = None
        self.triggered = set()

    def update(self, prediction):
        """Retourne le geste à déclencher, sinon None. prediction=None : pas de main."""
        if prediction is None:
            self.history.clear()
            self.current = None
            self.triggered.clear()
            return None
        self.history.append(prediction)
        if len(self.history) < 5:
            return None
        label, count = Counter(self.history).most_common(1)[0]
        if count >= 3:
            self.current = label
            if label not in self.triggered:
                self.triggered.add(label)
                return label
        return None


class Slideshow:
    """Visionneuse d'images : dossier slides/ ou diapositives générées."""

    def __init__(self, folder="slides"):
        self.slides = [cv2.resize(img, (640, 400)) for p in sorted(Path(folder).glob("*"))
                       if (img := cv2.imread(str(p))) is not None]
        palette = [(244, 235, 248), (242, 229, 244), (238, 239, 251),
                   (247, 235, 240), (235, 238, 248)]
        for i in range(0 if self.slides else 5):
            img = np.full((400, 640, 3), palette[i], np.uint8)
            cv2.putText(img, f"Diapo {i + 1}", (200, 220), 0, 2, UI.TEXT, 3,
                        cv2.LINE_AA)
            self.slides.append(img)
        self.index, self.playing, self.status, self.last = 0, False, "Pret", time.time()
        self.selected = set()

    def command(self, gesture):
        if gesture == "two_fingers":
            self.index = (self.index + 1) % len(self.slides)
        elif gesture == "open_hand":
            self.playing, self.last = True, time.time()
        elif gesture == "fist":
            self.playing = False
        elif gesture == "one_finger":
            self.selected.add(self.index)
        self.status = C.COMMANDS[gesture]
        if gesture == "thumbs_up":
            self.status = f"Selection validee ({len(self.selected)} diapo)"

    def render(self):
        if self.playing and time.time() - self.last > 2:
            self.index, self.last = (self.index + 1) % len(self.slides), time.time()
        img = self.slides[self.index].copy()
        mark = " [selectionnee]" if self.index in self.selected else ""
        text = f"{self.index + 1}/{len(self.slides)} {self.status}{mark}"
        cv2.rectangle(img, (0, 360), (640, 400), UI.BACKGROUND, -1)
        cv2.line(img, (0, 360), (640, 360), UI.ACCENT, 2)
        cv2.putText(img, text, (10, 388), 0, 0.7, UI.TEXT, 2, cv2.LINE_AA)
        return img


def log_trial(row):
    path = Path("results/tests.csv")
    path.parent.mkdir(exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if new:
            writer.writeheader()
        writer.writerow(row)


def average_fps(frame_count, duration_seconds):
    if frame_count <= 0 or duration_seconds <= 0:
        raise ValueError("Le nombre d'images et la durée doivent être positifs.")
    return frame_count / duration_seconds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--testeur", choices=["connu", "inconnu"], default="connu")
    args = ap.parse_args()
    bundle = joblib.load("models/final.joblib")
    model, extract = bundle["model"], F.EXTRACTORS[bundle["features"]]
    stabilizer, show = Stabilizer(), Slideshow()
    background, condition = None, 0
    fps_count, fps_started = 0, None
    previous = time.perf_counter()
    cap = P.open_camera()
    try:
        while True:
            frame_started = time.perf_counter()
            frame = P.read_frame(cap)
            roi = P.extract_roi(frame)
            res = None if background is None else P.process(roi, background)
            label = "Appuyer sur b (ROI vide)"
            if res is not None:
                if res["normalized"] is None:
                    stabilizer.update(None)
                    label = "Aucune main"
                else:
                    x = extract(res["normalized"]).reshape(1, -1)
                    command = stabilizer.update(model.predict(x)[0])
                    if command:
                        show.command(command)
                    label = stabilizer.current or "..."
                UI.show_panel("masque", UI.colorize_mask(res["mask"]), "MASQUE NETTOYE")
                UI.show_panel("contour", P.draw_contour(roi, res["contour"]),
                              "CONTOUR DE LA MAIN")
            now = time.perf_counter()
            fps = 1 / max(now - previous, 1e-6)
            previous = now
            if background is not None:
                fps_count += 1
                if fps_started is None:
                    fps_started = frame_started
            P.annotate(frame, f"{label} | FPS {fps:.0f} | {CONDITIONS[condition]}")
            UI.show_panel("webcam", frame, "RECONNAISSANCE EN TEMPS REEL")
            UI.show_panel("ROI", roi, "ZONE D'INTERET")
            UI.show_panel("diaporama", show.render(), "COMMANDES PAR GESTES")
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("b"):
                background = P.preprocess(roi)
                stabilizer.update(None)
            if key == ord("c"):
                condition = (condition + 1) % len(CONDITIONS)
            if key == ord("s") and res is not None:
                name = "aucune_main" if res["normalized"] is None else stabilizer.current
                if name:
                    Path("captures").mkdir(exist_ok=True)
                    view = frame.copy()
                    _, y1, _, _ = C.ROI
                    view[y1 + 50:y1 + 150, 10:110] = cv2.resize(
                        UI.colorize_mask(res["mask"]), (100, 100))
                    path = Path("captures") / f"app_{name}.png"
                    if not cv2.imwrite(str(path), view):
                        raise OSError(f"Impossible d'enregistrer la capture : {path}")
                    print("Capture", name)
            if ord("0") <= key <= ord("5") and res is not None:
                expected = "aucune_main" if key == ord("0") else C.GESTURES[key - ord("1")]
                # Échec de segmentation = « aucune_main » : compté comme erreur
                got = ("aucune_main" if res["normalized"] is None
                       else stabilizer.current or "non_confirme")
                log_trial({"testeur": args.testeur, "condition": CONDITIONS[condition],
                           "attendu": expected, "reconnu": got})
                print(expected, "->", got)
    finally:
        fps_finished = time.perf_counter()
        cap.release()
        cv2.destroyAllWindows()
        if fps_count and fps_started is not None:
            duration = fps_finished - fps_started
            Path("results").mkdir(exist_ok=True)
            Path("results/fps.json").write_text(json.dumps(
                {"fps_moyen": average_fps(fps_count, duration),
                 "nombre_images": fps_count,
                 "duree_secondes": duration}), encoding="utf-8")


if __name__ == "__main__":
    main()
