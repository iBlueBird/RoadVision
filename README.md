# RoadVision

An early-stage open-source computer vision toolkit for traffic monitoring,
object tracking, and pedestrian analytics under [BlueBird](https://github.com/iBlueBird).

## What works today

Inspect a **local video** before using it in a computer vision pipeline.
The tool decodes the first frame and reports its resolution, the backend's
reported FPS and frame count, and an estimated duration. It needs no GPU,
pretrained weights, API credentials, or network access at runtime.

## Quick start (Python 3.10+)

```bash
git clone https://github.com/iBlueBird/RoadVision.git
cd RoadVision
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
roadvision inspect path/to/clip.mp4
roadvision inspect path/to/clip.mp4 --json
```

The package is installed from the checked-out repository, not a published
PyPI release. `python -m roadvision inspect` is also available.

Example JSON for a synthetic 12-frame clip:

```json
{
  "filename": "synthetic.avi",
  "width": 64,
  "height": 48,
  "reported_fps": 10.0,
  "reported_frame_count": 12,
  "estimated_duration_seconds": 1.2
}
```

Unknown FPS, frame count or duration is `null` in JSON rather than an
invented value. The report contains only the filename, not the absolute path.
A nonzero exit status indicates an unavailable or unreadable input.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests generate temporary synthetic clips. No real traffic footage is required.

## Scope and limitations

- Codec support depends on OpenCV's backend. First-frame decoding is not a
  full video integrity check.
- FPS and frame count are reported metadata, not independently measured;
  duration is an estimate and may be inaccurate with variable frame rates.
- Object detection, tracking, counting, road-divider event analysis, and
  research evaluation are **not implemented yet**.
- Process only authorized videos. Never commit private footage, identifiable
  faces or number plates, or location-sensitive research data. The tool
  does not upload footage, save frames, or perform person identification.

## License

MIT. See [LICENSE](LICENSE).
