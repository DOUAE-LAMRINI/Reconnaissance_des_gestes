import unittest

import numpy as np

import preprocessing as P
import features as F
import ui as UI
from app import Stabilizer


class PreprocessingTests(unittest.TestCase):
    def test_normalize_preserves_aspect_ratio_and_binary_values(self):
        silhouette = np.full((100, 50), 255, dtype=np.uint8)

        normalized = P.normalize(silhouette)

        self.assertEqual(normalized.shape, (64, 64))
        self.assertTrue(np.all(normalized[:, :16] == 0))
        self.assertTrue(np.all(normalized[:, 48:] == 0))
        self.assertEqual(set(np.unique(normalized)), {0, 255})

    def test_empty_difference_is_detected_as_no_hand(self):
        roi = np.zeros((300, 300, 3), dtype=np.uint8)
        background = P.preprocess(roi)

        result = P.process(roi, background)

        self.assertIsNone(result["contour"])
        self.assertIsNone(result["normalized"])

    def test_dataset_rejects_non_binary_and_blank_silhouettes(self):
        non_binary = np.zeros((64, 64), dtype=np.uint8)
        non_binary[20:40, 20:40] = 128
        blank = np.zeros((64, 64), dtype=np.uint8)
        no_background = np.full((64, 64), 255, dtype=np.uint8)

        for image in (non_binary, blank, no_background):
            with self.subTest(values=np.unique(image)):
                with self.assertRaises(ValueError):
                    F.validate_silhouette(image, "synthetic.png")

    def test_pink_mask_display_does_not_change_the_binary_mask(self):
        mask = np.zeros((8, 8), dtype=np.uint8)
        mask[2:6, 2:6] = 255
        original = mask.copy()

        rendered = UI.colorize_mask(mask)
        panel = UI.compose_panel(rendered, "TEST MASK")

        self.assertEqual(rendered.shape, (8, 8, 3))
        self.assertTrue(np.array_equal(mask, original))
        self.assertFalse(np.array_equal(rendered[0, 0], rendered[3, 3]))
        self.assertEqual(panel.shape, (8 + UI.HEADER_HEIGHT, 8, 3))


class StabilizerTests(unittest.TestCase):
    def test_requires_five_predictions_and_three_votes(self):
        stabilizer = Stabilizer()
        predictions = ["fist", "fist", "open_hand", "fist"]

        for prediction in predictions:
            self.assertIsNone(stabilizer.update(prediction))

        self.assertEqual(stabilizer.update("open_hand"), "fist")
        self.assertIsNone(stabilizer.update("fist"))

    def test_hand_removal_rearms_confirmed_gesture(self):
        stabilizer = Stabilizer()
        for _ in range(5):
            command = stabilizer.update("fist")
        self.assertEqual(command, "fist")

        self.assertIsNone(stabilizer.update(None))
        for _ in range(4):
            self.assertIsNone(stabilizer.update("fist"))
        self.assertEqual(stabilizer.update("fist"), "fist")


if __name__ == "__main__":
    unittest.main()
