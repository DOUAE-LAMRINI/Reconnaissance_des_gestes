"""Étapes 1 à 7 : acquisition, ROI, segmentation, morphologie, contour, normalisation.
Lancer `python preprocessing.py` : b = fond, s = captures pour le rapport, q = quitter."""
from pathlib import Path
import cv2
import numpy as np
import config as C
import ui as UI


def open_camera(index=0):
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        raise SystemExit("Erreur : impossible d'ouvrir la caméra.")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, C.FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, C.FRAME_H)
    return cap


def read_frame(cap):
    ok, frame = cap.read()
    if not ok or frame is None:
        raise RuntimeError("Image non acquise depuis la caméra.")
    # Même taille et même effet miroir à la collecte et à l'inférence
    return cv2.flip(cv2.resize(frame, (C.FRAME_W, C.FRAME_H)), 1)


def extract_roi(frame):
    x1, y1, x2, y2 = C.ROI
    return frame[y1:y2, x1:x2].copy()      # copie faite AVANT les annotations


def preprocess(roi, k=C.BLUR_K):
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    return cv2.GaussianBlur(gray, (k, k), 0)


def segment(gray, background, t=C.THRESH_T):
    difference = cv2.absdiff(gray, background)
    _, mask = cv2.threshold(difference, t, 255, cv2.THRESH_BINARY)
    return difference, mask


def clean_mask(mask, k=C.MORPH_K):
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    opened = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    return cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel)


def extract_hand(mask, min_area=C.MIN_AREA):
    """Plus grand contour externe -> (contour, silhouette recadrée), sinon (None, None)."""
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None, None
    contour = max(contours, key=cv2.contourArea)
    if cv2.contourArea(contour) < min_area:
        return None, None
    region = np.zeros_like(mask)
    cv2.drawContours(region, [contour], -1, 255, thickness=cv2.FILLED)
    silhouette = cv2.bitwise_and(mask, region)   # exclut les autres régions, garde les trous
    x, y, w, h = cv2.boundingRect(contour)
    return contour, silhouette[y:y + h, x:x + w]


def normalize(silhouette, size=C.SIZE):
    """Redimensionne en gardant le rapport L/H puis centre sur un fond noir size x size."""
    h, w = silhouette.shape
    scale = size / max(h, w)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    small = cv2.resize(silhouette, (nw, nh), interpolation=cv2.INTER_NEAREST)
    top, left = (size - nh) // 2, (size - nw) // 2
    return cv2.copyMakeBorder(small, top, size - nh - top, left, size - nw - left,
                              cv2.BORDER_CONSTANT, value=0)


def process(roi, background):
    """Chaîne complète ; retourne toutes les images intermédiaires."""
    gray = preprocess(roi)
    difference, raw = segment(gray, background)
    mask = clean_mask(raw)
    contour, crop = extract_hand(mask)
    return {"roi": roi, "difference": difference, "mask_raw": raw, "mask": mask,
            "contour": contour, "normalized": None if crop is None else normalize(crop)}


def draw_contour(roi, contour):
    out = roi.copy()
    if contour is not None:
        cv2.drawContours(out, [contour], -1, UI.ACCENT, 2)
        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(out, (x, y), (x + w, y + h), UI.ACCENT_LIGHT, 2)
    return out


def write_capture(path, image):
    if not cv2.imwrite(str(path), image):
        raise OSError(f"Impossible d'enregistrer la capture : {path}")


def annotate(frame, text):
    x1, y1, x2, y2 = C.ROI
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (C.FRAME_W, 52), UI.BACKGROUND, cv2.FILLED)
    cv2.addWeighted(overlay, 0.88, frame, 0.12, 0, frame)
    cv2.rectangle(frame, (x1, y1), (x2, y2), UI.ACCENT, 2)
    cv2.putText(frame, text, (12, 34), cv2.FONT_HERSHEY_SIMPLEX,
                0.62, UI.TEXT, 2, cv2.LINE_AA)
    return frame


def save_stages(res, background, out="captures"):
    """Captures des étapes + comparaison des paramètres T, gaussien et morphologie."""
    out = Path(out)
    out.mkdir(exist_ok=True)
    images = {"1_roi": res["roi"], "2_difference": res["difference"],
              "3_masque_avant": res["mask_raw"], "4_masque_apres": res["mask"],
              "5_contour": draw_contour(res["roi"], res["contour"])}
    if res["normalized"] is not None:
        images["6_silhouette_64"] = cv2.resize(res["normalized"], (300, 300),
                                               interpolation=cv2.INTER_NEAREST)
    for name, img in images.items():
        write_capture(out / f"{name}.png", img)

    def tile(img, label):
        img = cv2.copyMakeBorder(img, 30, 4, 4, 4, cv2.BORDER_CONSTANT, value=128)
        cv2.putText(img, label, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, 0, 1)
        return img

    bg_gray = cv2.cvtColor(background, cv2.COLOR_BGR2GRAY)
    rows = []
    for k in (3, 5):
        bg = cv2.GaussianBlur(bg_gray, (k, k), 0)
        rows.append(np.hstack([tile(segment(preprocess(res["roi"], k), bg, t)[1],
                                    f"T={t} gauss={k}") for t in (15, 30, 50)]))
    write_capture(out / "comparaison_seuil_gauss.png", np.vstack(rows))
    morph = [tile(res["mask_raw"], "avant")] + [
        tile(clean_mask(res["mask_raw"], k), f"noyau {k}x{k}") for k in (3, 5)]
    write_capture(out / "comparaison_morphologie.png", np.hstack(morph))


def main():
    cap = open_camera()
    background_bgr = None
    try:
        while True:
            frame = read_frame(cap)
            roi = extract_roi(frame)
            res = None
            if background_bgr is not None:      # pas de segmentation avant calibration
                res = process(roi, preprocess(background_bgr))
                UI.show_panel("difference", UI.colorize_gray(res["difference"]),
                              "DIFFERENCE ABSOLUE")
                UI.show_panel("masque avant", UI.colorize_mask(res["mask_raw"]),
                              "MASQUE AVANT MORPHOLOGIE")
                UI.show_panel("masque apres", UI.colorize_mask(res["mask"]),
                              "MASQUE APRES MORPHOLOGIE")
                UI.show_panel("contour", draw_contour(roi, res["contour"]),
                              "CONTOUR RETENU")
                if res["normalized"] is not None:
                    silhouette = cv2.resize(res["normalized"], (192, 192),
                                             interpolation=cv2.INTER_NEAREST)
                    UI.show_panel("silhouette", UI.colorize_mask(silhouette),
                                  "SILHOUETTE NORMALISEE 64x64")
            UI.show_panel("webcam", annotate(frame, "b: fond vide | s: captures | q: quitter"),
                          "PRETRAITEMENT - WEBCAM")
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("b"):
                background_bgr = roi
            if key == ord("s") and res is not None:
                save_stages(res, background_bgr)
                print("Captures enregistrées dans captures/")
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
