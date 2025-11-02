"""One-shot OAuth helper: open browser, capture redirect, exchange code for token.

This script starts a small HTTP server on localhost and opens the Strava
authorize URL in your default browser. After you authorize, Strava will
redirect to the local server which captures the `code` parameter and
exchanges it for an access token.

Usage:
    python examples/get_token_local.py --client-id 12345 --client-secret SECRET --port 5000

Notes:
- Requests the `activity:read_all` scope by default so tokens can access private activities.
- Keep your client secret safe; this script prints the token JSON to stdout once exchanged.
"""
import argparse
import http.server
import socketserver
import threading
import webbrowser
import urllib.parse
import json
import sys
from src.strava_plugin.oauth import build_authorize_url, exchange_code_for_token


class OAuthHandler(http.server.BaseHTTPRequestHandler):
    server_version = "StravaOAuthLocal/0.1"

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if parsed.path != "/callback":
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not found")
            return

        if "code" not in qs:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Missing code parameter")
            return

        code = qs["code"][0]
        # Exchange the code and print the result to stdout (the main thread will pick it up)
        self.server.code = code

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"<html><body><h2>Authorization received.</h2><p>You can close this window and return to the terminal.</p></body></html>")

    def log_message(self, format, *args):
        # Keep output quiet
        return


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--client-id", type=int, required=True)
    p.add_argument("--client-secret", required=True)
    p.add_argument("--port", type=int, default=5000)
    p.add_argument("--approval-prompt", choices=("auto","force"), default="auto")
    return p.parse_args()


def main():
    args = parse_args()
    redirect_uri = f"http://localhost:{args.port}/callback"
    scope = "activity:read_all"

    auth_url = build_authorize_url(args.client_id, redirect_uri, scope=scope, approval_prompt=args.approval_prompt)
    print("Opening browser to authorize (scope=activity:read_all)...")
    print("If the browser does not open automatically, visit this URL:")
    print(auth_url)

    # Start local server
    handler = OAuthHandler
    with socketserver.TCPServer(("", args.port), handler) as httpd:
        # run server in background thread
        httpd.code = None
        thread = threading.Thread(target=httpd.serve_forever)
        thread.daemon = True
        thread.start()

        # open browser
        try:
            webbrowser.open(auth_url)
        except Exception:
            pass

        print(f"Waiting for redirect on http://localhost:{args.port}/callback ...")
        try:
            # busy wait until code is set or interrupted
            while httpd.code is None:
                thread.join(0.1)
        except KeyboardInterrupt:
            print("Interrupted, exiting")
            httpd.shutdown()
            sys.exit(1)

        code = httpd.code
        httpd.shutdown()

    print("Got code, exchanging for token...")
    token_resp = exchange_code_for_token(args.client_id, args.client_secret, code)
    print(json.dumps(token_resp, indent=2))


if __name__ == '__main__':
    main()
