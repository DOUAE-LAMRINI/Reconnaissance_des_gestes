GESTURES = ["fist", "one_finger", "two_fingers", "open_hand", "thumbs_up"]
COMMANDS = {"fist": "Pause", "one_finger": "Selectionner", "two_fingers": "Suivant",
            "open_hand": "Lecture", "thumbs_up": "Valider"}
FRAME_W, FRAME_H = 640, 480
ROI = (320, 90, 620, 390)
BLUR_K = 5
THRESH_T = 30
MORPH_K = 3
MIN_AREA = 3000
SIZE = 64
HOG_PARAMS = dict(orientations=9, pixels_per_cell=(8, 8),
                  cells_per_block=(2, 2), block_norm="L2-Hys")
TRAIN_PARTICIPANTS = [1, 2]
TEST_PARTICIPANT = 3
