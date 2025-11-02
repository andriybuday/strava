"""Example: build an authorize URL and optionally exchange a code for a token.

Run without --code to print the authorize URL. After you visit that URL and
authorize, Strava will redirect to your `redirect_uri` with `?code=...`.
Run this script again with `--code` to exchange the code for a token.
"""
import argparse
from src.strava_plugin.oauth import build_authorize_url, exchange_code_for_token


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--client-id", type=int, required=True)
    p.add_argument("--redirect-uri", required=True)
    p.add_argument("--code", required=False, help="Authorization code returned to your redirect URI")
    p.add_argument("--client-secret", required=False, help="Client secret (required if exchanging code for token)")
    return p.parse_args()


def main():
    args = parse_args()
    url = build_authorize_url(args.client_id, args.redirect_uri)
    print("Authorize URL (visit in browser):")
    print(url)

    if args.code:
        if not args.client_secret:
            print("To exchange a code for a token you must provide --client-secret")
            return
        token = exchange_code_for_token(args.client_id, args.client_secret, args.code)
        print("Token response:")
        print(token)


if __name__ == '__main__':
    main()
