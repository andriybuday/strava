"""Example runner: fetch a Strava activity and write an SVG."""
import argparse
import os
from src.strava_plugin.fetch_activity import fetch_latlng, StravaFetchError
from src.strava_plugin.gps_to_svg import track_to_svg


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--activity-id", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--token", required=False, help="Strava access token (optional; falls back to STRAVA_TOKEN env var)")
    return p.parse_args()


def main():
    args = parse_args()
    token = args.token or os.environ.get("STRAVA_TOKEN")
    if not token:
        print("Please set STRAVA_TOKEN environment variable with your Strava access token, or pass --token.")
        return

    try:
        pts = fetch_latlng(args.activity_id, access_token=token)
    except StravaFetchError as e:
        print(f"Failed to fetch activity: {e}")
        return

    out_dir = os.path.dirname(args.out)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    track_to_svg(pts, args.out)
    print(f"Wrote SVG to {args.out}")


if __name__ == '__main__':
    main()
