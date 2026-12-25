import unittest

import numpy as np

import preprocessing as P
import features as F
import ui as UI
from app import Stabilizer, average_fps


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

    def test_same_gesture_does_not_retrigger_until_hand_removal(self):
        stabilizer = Stabilizer()

        def present_gesture(gesture):
            return [stabilizer.update(gesture) for _ in range(5)]

        self.assertEqual(present_gesture("fist")[-1], "fist")
        open_hand_results = present_gesture("open_hand")
        self.assertEqual(open_hand_results.count("open_hand"), 1)
        self.assertTrue(all(result is None for result in present_gesture("fist")))

        self.assertIsNone(stabilizer.update(None))
        self.assertEqual(present_gesture("fist")[-1], "fist")


class PerformanceTests(unittest.TestCase):
    def test_average_fps_uses_total_frames_over_elapsed_duration(self):
        self.assertEqual(average_fps(60, 2.0), 30.0)

    def test_average_fps_rejects_invalid_measurements(self):
        for frame_count, duration in ((0, 1.0), (10, 0.0), (10, -1.0)):
            with self.subTest(frame_count=frame_count, duration=duration):
                with self.assertRaises(ValueError):
                    average_fps(frame_count, duration)


if __name__ == "__main__":
    unittest.main()
