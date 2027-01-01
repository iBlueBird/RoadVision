"""Inspect a local video without saving frames or downloading a model."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import cv2


class VideoInspectionError(ValueError):
    """Raised when the requested local video cannot be inspected."""


@dataclass(frozen=True, slots=True)
class VideoInfo:
    """First-frame dimensions and optional container/backend metadata."""

    filename: str
    width: int
    height: int
    reported_fps: float | None
    reported_frame_count: int | None
    estimated_duration_seconds: float | None


def _positive_finite(value: float) -> float | None:
    return value if math.isfinite(value) and value > 0 else None


def inspect_video(path: str | Path) -> VideoInfo:
    """Decode the first frame of a local file and read reported metadata.

    Frame count and FPS may be missing or inaccurate, especially for
    variable-frame-rate video. The estimated duration is not a measured
    timestamp span. No full-file integrity scan is performed.
    """
    source = Path(path)
    try:
        local = source.resolve(strict=True)
        if not local.is_file():
            raise VideoInspectionError("Expected a regular local video file.")
    except (OSError, RuntimeError) as exc:
        raise VideoInspectionError("Local video file is unavailable.") from exc

    capture = None
    try:
        capture = cv2.VideoCapture(str(local))
        if not capture.isOpened():
            raise VideoInspectionError("Could not open video with OpenCV.")
        ok, frame = capture.read()
        if not ok or frame is None or frame.size == 0:
            raise VideoInspectionError("Could not decode the first video frame.")

        height, width = map(int, frame.shape[:2])
        fps = _positive_finite(capture.get(cv2.CAP_PROP_FPS))
        count = _positive_finite(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        frames = int(count) if count is not None and count.is_integer() else None
        duration = (
            _positive_finite(frames / fps)
            if frames is not None and fps is not None
            else None
        )
        return VideoInfo(
            filename=source.name,
            width=width,
            height=height,
            reported_fps=fps,
            reported_frame_count=frames,
            estimated_duration_seconds=duration,
        )
    except cv2.error as exc:
        raise VideoInspectionError("OpenCV could not inspect this video.") from exc
    finally:
        if capture is not None:
            capture.release()
