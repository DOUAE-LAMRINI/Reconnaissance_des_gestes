"""Pastel OpenCV display helpers; processing images remain unchanged."""
import cv2
import numpy as np

BACKGROUND = (247, 241, 248)
PANEL = (255, 250, 255)
ACCENT = (188, 88, 211)
ACCENT_LIGHT = (215, 164, 230)
TEXT = (79, 49, 76)
MASK_FOREGROUND = (177, 69, 198)
HEADER_HEIGHT = 42


def colorize_mask(mask):
    """Render a binary mask in pink without changing the source mask."""
    if mask.ndim != 2:
        raise ValueError("Le masque à afficher doit être une image en niveaux de gris.")
    display = np.empty((*mask.shape, 3), dtype=np.uint8)
    display[:] = BACKGROUND
    display[mask > 0] = MASK_FOREGROUND
    return display


def colorize_gray(image):
    """Apply a subtle pink tint for display only."""
    if image.ndim == 2:
        gray = image
    elif image.ndim == 3 and image.shape[2] == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        raise ValueError("L'image à afficher doit être en niveaux de gris ou BGR.")
    bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    tint = np.empty_like(bgr)
    tint[:] = ACCENT_LIGHT
    return cv2.addWeighted(bgr, 0.72, tint, 0.28, 0)


def compose_panel(image, title):
    """Create a compact pastel display panel without changing the source image."""
    if image.ndim == 2:
        image = colorize_gray(image)
    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Le panneau OpenCV attend une image BGR.")

    height, width = image.shape[:2]
    panel = np.empty((height + HEADER_HEIGHT, width, 3), dtype=np.uint8)
    panel[:] = BACKGROUND
    panel[HEADER_HEIGHT:, :] = image
    cv2.rectangle(panel, (0, 0), (width, HEADER_HEIGHT - 1), PANEL, cv2.FILLED)
    for x, color in ((14, ACCENT), (27, ACCENT_LIGHT), (40, MASK_FOREGROUND)):
        cv2.circle(panel, (x, HEADER_HEIGHT // 2), 4, color, cv2.FILLED)
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.55
    available_width = max(1, width - 64)
    text_width = cv2.getTextSize(title, font, scale, 1)[0][0]
    if text_width > available_width:
        scale = max(0.32, scale * available_width / text_width)
    cv2.putText(panel, title, (54, 28), font, scale, TEXT, 1, cv2.LINE_AA)
    cv2.line(panel, (0, HEADER_HEIGHT - 1), (width, HEADER_HEIGHT - 1), ACCENT, 1)
    return panel


def show_panel(window_name, image, title):
    """Show an image in a compact panel with a consistent pastel header."""
    cv2.imshow(window_name, compose_panel(image, title))
