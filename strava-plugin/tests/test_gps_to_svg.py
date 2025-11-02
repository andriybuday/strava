import os
from src.strava_plugin.gps_to_svg import track_to_svg


def test_track_to_svg(tmp_path):
    pts = [
        (37.0, -122.0),
        (37.0001, -122.0001),
        (37.0002, -122.0002),
    ]
    out = tmp_path / "track.svg"
    track_to_svg(pts, str(out))
    assert out.exists() and out.stat().st_size > 0
