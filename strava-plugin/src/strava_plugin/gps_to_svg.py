"""Convert GPS tracks (lat/lon) into a simple SVG path.

This module provides a fast equirectangular projection and writes a single path
containing the track. It does not perform map reprojection or geodetic
corrections—fine for relatively small tracks.
"""
from typing import List, Tuple, Optional
import math
import svgwrite


def _project_equirectangular(lat: float, lon: float, lat0: float) -> Tuple[float, float]:
    """Simple equirectangular projection: returns x (meters), y (meters).

    Uses lat0 (reference latitude) to scale longitude.
    """
    # Earth's radius in meters
    R = 6371000.0
    x = math.radians(lon) * R * math.cos(math.radians(lat0))
    y = math.radians(lat) * R
    return x, y


def track_to_svg(points: List[Tuple[float, float]], out_path: str, stroke: str = "black", stroke_width: float = 2.0, padding: int = 10) -> None:
    """Write an SVG file from a list of (lat, lon) points.

    Args:
        points: list of (lat, lon)
        out_path: output filename
        stroke: stroke color
        stroke_width: stroke width in px
        padding: padding in pixels around track
    """
    if not points:
        raise ValueError("No points to write")

    # Compute reference latitude for projection
    lat0 = sum(p[0] for p in points) / len(points)

    projected = [_project_equirectangular(lat, lon, lat0) for lat, lon in points]

    xs = [p[0] for p in projected]
    ys = [p[1] for p in projected]

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    width = max_x - min_x
    height = max_y - min_y

    if width == 0 or height == 0:
        raise ValueError("Degenerate track with zero area")

    # Map projected meters into SVG pixels with padding; keep aspect ratio
    svg_w = width + 2 * padding
    svg_h = height + 2 * padding

    # Create svg drawing
    dwg = svgwrite.Drawing(out_path, size=(f"{svg_w}px", f"{svg_h}px"))

    # Build path string
    def to_svg_coords(x, y):
        # translate so min maps to padding and invert y (SVG y grows down)
        sx = (x - min_x) + padding
        sy = (max_y - y) + padding
        return sx, sy

    d = []
    for i, (x, y) in enumerate(projected):
        sx, sy = to_svg_coords(x, y)
        cmd = "M" if i == 0 else "L"
        d.append(f"{cmd}{sx},{sy}")

    path = " ".join(d)
    dwg.add(dwg.path(d=path, stroke=stroke, fill="none", stroke_width=stroke_width))

    # Optionally, add a tiny marker at start and end
    start = to_svg_coords(*projected[0])
    end = to_svg_coords(*projected[-1])
    dwg.add(dwg.circle(center=start, r=2, fill="green"))
    dwg.add(dwg.circle(center=end, r=2, fill="red"))

    dwg.save()
