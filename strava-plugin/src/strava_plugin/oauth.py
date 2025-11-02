"""OAuth helpers for Strava.

Provides helpers to build the Strava authorization URL (including `activity:read`
scope) and to exchange an authorization code for an access token.

Usage:
1. Build the authorize URL and visit it in a browser to authorize the app.
2. After redirect you'll get a `code` parameter — exchange it with
   `exchange_code_for_token` to get an access token.

Note: For production use implement proper redirect handling and secure
storage of client secrets.
"""
from typing import Optional, Dict
import urllib.parse
import requests

AUTH_BASE = "https://www.strava.com/oauth/authorize"
TOKEN_URL = "https://www.strava.com/oauth/token"


def build_authorize_url(client_id: int, redirect_uri: str, scope: str = "activity:read", response_type: str = "code", approval_prompt: str = "auto") -> str:
    """Return a Strava authorization URL.

    Args:
        client_id: Strava application client id
        redirect_uri: Redirect URI configured for your Strava app
        scope: Scopes requested (defaults to 'activity:read')
        response_type: Usually 'code'
        approval_prompt: 'auto' or 'force'

    Returns:
        Full URL the user should visit to authorize the app.
    """
    params = {
        "client_id": str(client_id),
        "redirect_uri": redirect_uri,
        "response_type": response_type,
        "scope": scope,
        "approval_prompt": approval_prompt,
    }
    return AUTH_BASE + "?" + urllib.parse.urlencode(params)


def exchange_code_for_token(client_id: int, client_secret: str, code: str) -> Dict:
    """Exchange an authorization code for an access token.

    Returns the parsed JSON response from Strava which contains `access_token`, `refresh_token`, and `expires_at`.
    Raises requests.HTTPError on HTTP errors.
    """
    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
        "grant_type": "authorization_code",
    }
    r = requests.post(TOKEN_URL, data=payload, timeout=20)
    r.raise_for_status()
    return r.json()
