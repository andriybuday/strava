"""Fetch GPS streams for a Strava activity.

Simple helper that requires an access token. Returns a list of [lat, lon] pairs.
"""
from typing import List, Tuple
import os
import requests

STRAVA_API_BASE = "https://www.strava.com/api/v3"


class StravaFetchError(Exception):
    pass


def fetch_latlng(activity_id: int, access_token: str = None) -> List[Tuple[float, float]]:
    """Fetch the `latlng` stream for an activity.

    Returns:
        List of (lat, lon) tuples in decimal degrees.

    Raises StravaFetchError on failure.
    """
    if access_token is None:
        access_token = os.environ.get("STRAVA_TOKEN")
    if not access_token:
        raise StravaFetchError("Strava access token not provided via parameter or STRAVA_TOKEN env var")

    url = f"{STRAVA_API_BASE}/activities/{activity_id}/streams"
    params = {"keys": "latlng", "key_by_type": "true"}
    headers = {"Authorization": f"Bearer {access_token}"}

    r = requests.get(url, headers=headers, params=params, timeout=20)
    if r.status_code != 200:
        raise StravaFetchError(f"Strava API error {r.status_code}: {r.text}")

    data = r.json()
    if "latlng" not in data:
        raise StravaFetchError("No latlng stream returned for activity")

    # latlng stream for Strava is an array of [lat, lon] arrays
    latlng = data["latlng"]["data"] if isinstance(data["latlng"], dict) and "data" in data["latlng"] else data["latlng"]

    # Ensure tuples
    return [tuple(p) for p in latlng]
