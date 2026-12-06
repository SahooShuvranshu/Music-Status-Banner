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

    def test_listenbrainz_caa_release_mbid_and_fallback(self) -> None:
        track = normalize_listenbrainz_track(
            {
                "track_metadata": {
                    "track_name": "Midnight City",
                    "artist_name": "M83",
                    "mbid_mapping": {"caa_release_mbid": "caa-1234"},
                }
            }
        )
        self.assertEqual(track["name"], "Midnight City")
        self.assertEqual(track["artists"][0]["name"], "M83")
        self.assertIn("caa-1234", track["album"]["images"][0]["url"])

        with patch(
            "app.modules.functions.get_itunes_cover_art",
            return_value="https://is1-ssl.mzstatic.com/image/thumb/600x600bb.jpg",
        ):
            fallback_track = normalize_listenbrainz_track(
                {
                    "track_metadata": {
                        "track_name": "Untagged Song",
                        "artist_name": "Indie Artist",
                    }
                }
            )
            self.assertIn("600x600bb.jpg", fallback_track["album"]["images"][0]["url"])

    def test_listenbrainz_recent_fallback(self) -> None:
        lb_api = ListenBrainzAPI("tester")
        with patch.object(
            lb_api, "get_playing_now", return_value={"payload": {"listens": []}}
        ), patch.object(
            lb_api,
            "get_recent_listens",
            return_value={
                "payload": {
                    "listens": [
                        {
                            "track_metadata": {
                                "track_name": "Recent Song",
                                "artist_name": "Recent Artist",
                                "additional_info": {"release_mbid": "rel-999"},
                            }
                        }
                    ]
                }
            },
        ):
            self.assertIsNone(get_listenbrainz_track(lb_api, recently_playing=False))
            recent = get_listenbrainz_track(lb_api, recently_playing=True)
            self.assertIsNotNone(recent)
            assert recent is not None
            self.assertEqual(recent["name"], "Recent Song")

    def test_spotify_token_cached(self) -> None:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"access_token": "tok_123", "expires_in": 3600}
        with patch("app.modules.functions.HTTP_SESSION.post", return_value=mock_resp) as post_mock:
            api = SpotifyAPI("cid", "csec", "rtok")
            self.assertEqual(api.get_token(), "tok_123")
            self.assertEqual(api.get_token(), "tok_123")
            self.assertEqual(post_mock.call_count, 1)

    def test_track_cache_and_svg_render(self) -> None:
        with patch("app.modules.functions.ENV_VARS.LISTENBRAINZ_USERNAME", "testuser"), \
             patch(
                 "app.modules.functions.ListenBrainzAPI.get_playing_now",
                 return_value={
                     "payload": {
                         "listens": [
                             {
                                 "track_metadata": {
                                     "track_name": "Cached Track",
                                     "artist_name": "Cached Artist",
                                     "additional_info": {"release_mbid": "mbid-1"},
                                 }
                             }
                         ]
                     }
                 },
             ) as lb_mock, \
             patch("app.modules.functions.ImageLoader.load_base_64_image_from_url", return_value="AAAA"):
            t1, p1 = get_track_with_provider(PROVIDER.LISTENBRAINZ, False)
            t2, _p2 = get_track_with_provider(PROVIDER.LISTENBRAINZ, False)
            self.assertEqual(p1, "listenbrainz")
            self.assertEqual(t1["name"], t2["name"])
            self.assertEqual(lb_mock.call_count, 1)

            svg_resp = self.client.get("/?provider=listenbrainz&theme=glass")
            self.assertEqual(svg_resp.status_code, 200)
            self.assertEqual(svg_resp.mimetype, "image/svg+xml")
            self.assertIn(b"Cached Track", svg_resp.data)
            etag = svg_resp.headers.get("ETag")
            self.assertIsNotNone(etag)

            cond_resp = self.client.get(
                "/?provider=listenbrainz&theme=glass",
                headers={"If-None-Match": etag or ""},
            )
            self.assertEqual(cond_resp.status_code, 304)
            self.assertEqual(cond_resp.data, b"")

