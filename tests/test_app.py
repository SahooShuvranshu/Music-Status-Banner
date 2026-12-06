import concurrent.futures
import unittest
from unittest.mock import MagicMock, patch

from app import create_app
from app.modules.base64 import BASE_64
from app.modules.functions import (
    ART_URL_CACHE,
    BASE64_CACHE,
    COLOR_CACHE,
    LASTFM_PLACEHOLDER_HASH,
    SPOTIFY_TOKEN_CACHE,
    TRACK_CACHE,
    LastFMAPI,
    ListenBrainzAPI,
    SpotifyAPI,
    get_base_64_track_image,
    get_listenbrainz_track,
    get_track_with_provider,
    normalize_lastfm_track,
    normalize_listenbrainz_track,
    parse_request_args,
)
from app.modules.parsed_arguments import PROVIDER
from werkzeug.datastructures import MultiDict


class TestMusicStatusBanner(unittest.TestCase):
    def setUp(self) -> None:
        TRACK_CACHE.clear()
        ART_URL_CACHE.clear()
        BASE64_CACHE.clear()
        COLOR_CACHE.clear()
        SPOTIFY_TOKEN_CACHE.clear()
        self.app = create_app()
        self.client = self.app.test_client()

    def test_health_and_favicon(self) -> None:
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.data, b"OK")

        favicon = self.client.get("/favicon.ico")
        self.assertEqual(favicon.status_code, 200)
        self.assertEqual(favicon.mimetype, "image/svg+xml")

    def test_about_page(self) -> None:
        resp = self.client.get("/about")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Music Status Banner", resp.data)
        self.assertIn(b"ListenBrainz", resp.data)
        self.assertIn(b"contact@sahooshuvranshu.is-a.dev", resp.data)
        self.assertNotIn(b"Spotify Live Banner", resp.data)
        self.assertNotIn(b"tthn0", resp.data)

    def test_lastfm_placeholder_filtered(self) -> None:
        track = normalize_lastfm_track(
            {
                "name": "Track A",
                "artist": {"#text": "Artist A"},
                "image": [
                    {
                        "#text": f"https://lastfm.freetls.fastly.net/i/u/300x300/{LASTFM_PLACEHOLDER_HASH}.png"
                    }
                ],
            }
        )
        self.assertEqual(track["album"]["images"], [])

    def test_lastfm_json_error_raises_runtime_error(self) -> None:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"error": 10, "message": "Invalid API key"}
        with patch("app.modules.functions.HTTP_SESSION.get", return_value=mock_resp):
            api = LastFMAPI("bad-key", "user")
            with self.assertRaises(RuntimeError):
                api.get_recent_tracks()

