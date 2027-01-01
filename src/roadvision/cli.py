"""Command-line entry point for RoadVision."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from .video import VideoInspectionError, inspect_video


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="roadvision",
        description="Local traffic-video utilities.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    inspect = subparsers.add_parser("inspect", help="Inspect a local video.")
    inspect.add_argument("video", type=Path, help="Path to a local video file")
    inspect.add_argument("--json", action="store_true", help="Print JSON metadata")
    args = parser.parse_args(argv)

    try:
        info = inspect_video(args.video)
    except VideoInspectionError as exc:
        print(f"roadvision: {exc}", file=sys.stderr)
        return 1

    def shown(value: float | None) -> str:
        if value is None:
            return "unknown"
        return f"{value:.3f}" if isinstance(value, float) else str(value)

    if args.json:
        print(json.dumps(asdict(info), indent=2, allow_nan=False))
    else:
        print(f"File: {info.filename}")
        print(f"First-frame resolution: {info.width} x {info.height}")
        print(f"FPS (reported): {shown(info.reported_fps)}")
        print(f"Frame count (reported): {shown(info.reported_frame_count)}")
        print(f"Duration (estimated seconds): {shown(info.estimated_duration_seconds)}")
    return 0
