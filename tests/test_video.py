"""Synthetic-video and error-path tests; no private footage is required."""

import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import cv2
import numpy as np

from roadvision import VideoInspectionError, inspect_video


class VideoInspectionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def make_video(self) -> Path:
        video = self.root / "synthetic.avi"
        writer = cv2.VideoWriter(
            str(video), cv2.VideoWriter_fourcc(*"MJPG"), 10.0, (64, 48)
        )
        try:
            self.assertTrue(writer.isOpened(), "MJPG encoder is required for this test")
            for index in range(12):
                frame = np.zeros((48, 64, 3), dtype=np.uint8)
                frame[:, index : index + 8] = 255
                writer.write(frame)
        finally:
            writer.release()
        return video

    def test_synthetic_video_metadata(self):
        result = inspect_video(self.make_video())
        self.assertEqual((result.width, result.height), (64, 48))
        self.assertEqual(result.reported_frame_count, 12)
        self.assertAlmostEqual(result.reported_fps, 10.0)
        self.assertAlmostEqual(result.estimated_duration_seconds, 1.2)
        self.assertEqual(result.filename, "synthetic.avi")

    def test_cli_json(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "roadvision",
                "inspect",
                str(self.make_video()),
                "--json",
            ],
            text=True,
            capture_output=True,
            check=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(report["reported_frame_count"], 12)
        self.assertEqual(report["filename"], "synthetic.avi")
        self.assertNotIn(str(self.root), result.stdout)

    def test_cli_human_report(self):
        result = subprocess.run(
            [sys.executable, "-m", "roadvision", "inspect", str(self.make_video())],
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertIn("First-frame resolution: 64 x 48", result.stdout)
        self.assertIn("Duration (estimated seconds): 1.200", result.stdout)

    def test_missing_and_nonfile(self):
        for source in (
            self.root / "missing.avi",
            self.root,
            "https://example.org/video.mp4",
        ):
            with self.subTest(source=source), self.assertRaises(VideoInspectionError):
                inspect_video(source)

    def test_corrupt_file(self):
        bad = self.root / "broken.avi"
        bad.write_bytes(b"not a video")
        with self.assertRaises(VideoInspectionError):
            inspect_video(bad)

    def test_cli_error_exit(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "roadvision",
                "inspect",
                str(self.root / "missing.avi"),
                "--json",
            ],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertFalse(result.stdout)
        self.assertIn("unavailable", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_unknown_metadata_is_none_and_capture_is_released(self):
        path = self.root / "fixture.avi"
        path.touch()
        capture = MagicMock()
        capture.isOpened.return_value = True
        capture.read.return_value = (True, np.zeros((2, 4, 3), dtype=np.uint8))
        capture.get.side_effect = [math.nan, 0.0]
        with patch("roadvision.video.cv2.VideoCapture", return_value=capture):
            result = inspect_video(path)
        self.assertEqual((result.width, result.height), (4, 2))
        self.assertIsNone(result.reported_fps)
        self.assertIsNone(result.reported_frame_count)
        self.assertIsNone(result.estimated_duration_seconds)
        capture.release.assert_called_once_with()

    def test_release_on_decode_failure(self):
        path = self.root / "fixture.avi"
        path.touch()
        capture = MagicMock()
        capture.isOpened.return_value = True
        capture.read.return_value = (False, None)
        with (
            patch("roadvision.video.cv2.VideoCapture", return_value=capture),
            self.assertRaises(VideoInspectionError),
        ):
            inspect_video(path)
        capture.release.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
