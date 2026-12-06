import logging
import re
import threading
from base64 import b64decode, b64encode
from collections import OrderedDict
from collections.abc import Callable
from datetime import datetime
from hashlib import blake2b
from io import BytesIO
from time import sleep, time
from typing import Any, Generic, TypeVar
from urllib.parse import parse_qs, quote, urlparse

from app.modules.base64 import BASE_64
from app.modules.colors import COLORS
from app.modules.environment_variables import ENV_VARS
from app.modules.parsed_arguments import EQ_STYLE, LAYOUT, PROVIDER, SOURCE, ParsedArgs
from flask import render_template, request
from PIL import Image, UnidentifiedImageError
from requests import Response, Session
from requests.adapters import HTTPAdapter
from requests.exceptions import RequestException
from werkzeug.datastructures import MultiDict

SPOTIFY_TRACK_PATTERN = re.compile(r"(?:open\.spotify\.com/track/|spotify:track:)([A-Za-z0-9]{22})")
YT_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
TITLE_NOISE_PATTERN = re.compile(
    r"\s*[\(\[](?:official\s*(?:music\s*)?(?:video|audio|lyric(?:s)?(?:\s*video)?|visualizer)|"
    r"lyric(?:s)?(?:\s*video)?|visualizer|audio|hd|4k|hq|mv|live\s*(?:session|video)?)[\)\]]",
    re.IGNORECASE,
)

logger = logging.getLogger(__name__)

USER_AGENT = "Music-Status-Banner/1.0 (+https://github.com/SahooShuvranshu/Music-Status-Banner)"
LASTFM_PLACEHOLDER_HASH = "2a96cbd8b46e442fc41c2b86b821562f"

HTTP_TIMEOUT_SECONDS = 8
REQUEST_RETRIES = 2
RETRY_BACKOFF_SECONDS = 0.5
CACHE_TTL_SECONDS = 300
TRACK_CACHE_TTL_SECONDS = 10
ART_CACHE_TTL_SECONDS = 3600
CACHE_MAX_ITEMS = 256

T = TypeVar("T")


class TTLCache(Generic[T]):
    """Thread-safe bounded LRU cache with per-entry TTL."""

    def __init__(self, max_items: int, ttl_seconds: float) -> None:
        self._max_items = max_items
        self._ttl_seconds = ttl_seconds
        self._data: OrderedDict[str, tuple[float, T]] = OrderedDict()
        self._lock = threading.RLock()

    def get(self, key: str) -> T | None:
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return None
            expires_at, value = entry
            if time() > expires_at:
                self._data.pop(key, None)
                return None
            self._data.move_to_end(key)
            return value

    def set(self, key: str, value: T, ttl_seconds: float | None = None) -> None:
        ttl = self._ttl_seconds if ttl_seconds is None else ttl_seconds
        with self._lock:
            self._data[key] = (time() + ttl, value)
            self._data.move_to_end(key)
            while len(self._data) > self._max_items:
                self._data.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._data.clear()


_THREAD_LOCAL = threading.local()


def get_http_session() -> Session:
    """Return a thread-local requests.Session with pooled HTTP adapters."""
    session: Session | None = getattr(_THREAD_LOCAL, "session", None)
    if session is None:
        session = Session()
        session.headers.update({"User-Agent": USER_AGENT})
        adapter = HTTPAdapter(pool_connections=16, pool_maxsize=16)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        _THREAD_LOCAL.session = session
    return session


# Kept for backwards-compatible monkeypatching in tests/external callers
HTTP_SESSION = get_http_session()

BASE64_CACHE: TTLCache[str] = TTLCache(CACHE_MAX_ITEMS, CACHE_TTL_SECONDS)
COLOR_CACHE: TTLCache[str] = TTLCache(CACHE_MAX_ITEMS, ART_CACHE_TTL_SECONDS)
TRACK_CACHE: TTLCache[tuple[dict[str, Any], str]] = TTLCache(CACHE_MAX_ITEMS, TRACK_CACHE_TTL_SECONDS)
ART_URL_CACHE: TTLCache[str] = TTLCache(CACHE_MAX_ITEMS, ART_CACHE_TTL_SECONDS)
SPOTIFY_TOKEN_CACHE: TTLCache[str] = TTLCache(64, 3600)


def get_cached_base64(cache_key: str) -> str | None:
    return BASE64_CACHE.get(cache_key)


def set_cached_base64(cache_key: str, value: str) -> None:
    BASE64_CACHE.set(cache_key, value)


def request_with_retry(request_fn: Callable[[], Response]) -> Response:
    last_error: RequestException | None = None
    for attempt in range(REQUEST_RETRIES):
        try:
            response = request_fn()
            response.raise_for_status()
            return response
        except RequestException as exc:
            last_error = exc
            if attempt < REQUEST_RETRIES - 1:
                sleep(RETRY_BACKOFF_SECONDS * (2**attempt))
            else:
                raise
    if last_error:
        raise last_error
    raise RuntimeError("Request failed without an error.")


def response_json_object(response: Response) -> dict[str, Any]:
    if response.status_code == 204 or not response.text.strip():
        return {}
    data = response.json()
    if not isinstance(data, dict):
        raise TypeError("Unexpected response payload.")
    return data


class SpotifyAPI:
    def __init__(self, client_id: str, client_secret: str, refresh_token: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token

    def get_token(self) -> str:
        """Get a new or cached access token."""
        cache_key = f"{self.client_id}:{self.refresh_token}"
        cached = SPOTIFY_TOKEN_CACHE.get(cache_key)
        if cached is not None:
            return cached

        response = request_with_retry(
            lambda: HTTP_SESSION.post(
                url="https://accounts.spotify.com/api/token",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self.refresh_token,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
                timeout=HTTP_TIMEOUT_SECONDS,
            )
        )
        token_data = response_json_object(response)
        access_token = token_data.get("access_token")
        if not isinstance(access_token, str):
            raise TypeError("Spotify access token missing.")
        expires_in = int(token_data.get("expires_in", 3600))
        SPOTIFY_TOKEN_CACHE.set(cache_key, access_token, ttl_seconds=max(60, expires_in - 60))
        return access_token

    def make_request(self, endpoint: str) -> dict[str, Any]:
        """Make a request to the specified Spotify endpoint."""
        token = self.get_token()
        response = request_with_retry(
            lambda: HTTP_SESSION.get(
                url=f"https://api.spotify.com/v1/{endpoint}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=HTTP_TIMEOUT_SECONDS,
            )
        )
        return {} if response.status_code == 204 else response_json_object(response)


class LastFMAPI:
    def __init__(self, api_key: str, username: str):
        self.api_key = api_key
        self.username = username

    def get_recent_tracks(self, limit: int = 1) -> dict[str, Any]:
        """Get the most recent tracks for the user."""
        params: dict[str, str] = {
            "method": "user.getrecenttracks",
            "user": self.username,
            "api_key": self.api_key,
            "format": "json",
            "limit": str(max(1, min(limit, 10))),
        }
        response = request_with_retry(
            lambda: HTTP_SESSION.get(
                url="https://ws.audioscrobbler.com/2.0/",
                params=params,
                timeout=HTTP_TIMEOUT_SECONDS,
            )
        )
        data = response_json_object(response)
        if "error" in data:
            raise RuntimeError(
                f"Last.fm API error {data.get('error')}: {data.get('message', 'Unknown error')}"
            )
        return data


class ListenBrainzAPI:
    BASE_URL = "https://api.listenbrainz.org/1"

    def __init__(self, username: str):
        self.username = username
        self._encoded_user = quote(username, safe="")

    def get_playing_now(self) -> dict[str, Any]:
        """Get the currently playing track from ListenBrainz."""
        response = request_with_retry(
            lambda: HTTP_SESSION.get(
                url=f"{self.BASE_URL}/user/{self._encoded_user}/playing-now",
                timeout=HTTP_TIMEOUT_SECONDS,
            )
        )
        try:
            return response_json_object(response)
        except ValueError:
            return {}

    def get_recent_listens(self, count: int = 1) -> dict[str, Any]:
        """Get the most recent listens from ListenBrainz."""
        response = request_with_retry(
            lambda: HTTP_SESSION.get(
                url=f"{self.BASE_URL}/user/{self._encoded_user}/listens",
                params={"count": str(max(1, min(count, 10)))},
                timeout=HTTP_TIMEOUT_SECONDS,
            )
        )
        try:
            return response_json_object(response)
        except ValueError:
            return {}


